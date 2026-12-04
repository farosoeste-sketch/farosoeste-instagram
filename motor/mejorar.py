#!/usr/bin/env python3
"""Post-procesado HD de fotos de producto: recorte de fondo (IA), super-resolución x4 (Real-ESRGAN)
y fondo de estudio limpio con sombra suave.

Uso: python3 motor/mejorar.py ENTRADA.jpg SALIDA.jpg [--lado 1600] [--fondo estudio|blanco|original]
     python3 motor/mejorar.py --carpeta fotos/COD   (procesa todas las <n>.jpg de la carpeta, en el lugar)
Requisitos: pip install "rembg[cpu]" spandrel torch (CPU) ; pesos RealESRGAN_x4plus.pth en ~/.cache/faros/
(se bajan solos de GitHub la primera vez).
Usar SIEMPRE la foto cruda/original (no una ya agrandada): la IA sobre una foto ya agrandada deja aspecto pintado.
Siempre revisar el resultado a ojo: si el recorte se comió parte del faro, usar --fondo original.
"""
import argparse, glob, os, sys, urllib.request
import numpy as np
from PIL import Image, ImageFilter, ImageOps

PESOS_URL = 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth'
CACHE = os.path.expanduser('~/.cache/faros')
_model = None
_sess = None


def modelo():
    global _model
    if _model is None:
        import torch
        from spandrel import ModelLoader
        os.makedirs(CACHE, exist_ok=True)
        p = f'{CACHE}/RealESRGAN_x4plus.pth'
        if not os.path.exists(p):
            urllib.request.urlretrieve(PESOS_URL, p)
        _model = ModelLoader().load_from_file(p).eval()
        torch.set_num_threads(max(1, os.cpu_count() or 1))
    return _model


def upscale(img, tile=256, pad=12):
    """Real-ESRGAN x4 por tiles (CPU)."""
    import torch
    m = modelo()
    a = np.asarray(img.convert('RGB')).astype(np.float32) / 255.0
    h, w, _ = a.shape
    out = np.zeros((h * 4, w * 4, 3), np.float32)
    for y in range(0, h, tile):
        for x in range(0, w, tile):
            y0, x0 = max(0, y - pad), max(0, x - pad)
            y1, x1 = min(h, y + tile + pad), min(w, x + tile + pad)
            t = torch.from_numpy(a[y0:y1, x0:x1].transpose(2, 0, 1)).unsqueeze(0)
            with torch.no_grad():
                r = m(t).squeeze(0).clamp(0, 1).numpy().transpose(1, 2, 0)
            oy, ox = (y - y0) * 4, (x - x0) * 4
            th, tw = min(tile, h - y) * 4, min(tile, w - x) * 4
            out[y * 4:y * 4 + th, x * 4:x * 4 + tw] = r[oy:oy + th, ox:ox + tw]
    return Image.fromarray((out * 255).round().astype(np.uint8))


def recorte(img):
    global _sess
    from rembg import remove, new_session
    if _sess is None:
        _sess = new_session('isnet-general-use')
    return remove(img.convert('RGB'), session=_sess)  # RGBA


def fondo_estudio(W, H):
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(-1, 1, W)[None, :]
    top, bot = np.array([246, 247, 249]), np.array([226, 230, 236])
    g = top + (bot - top) * (y ** 1.3)[..., None]
    g = g - (x ** 2)[..., None] * 6  # viñeta suave a los costados
    return Image.fromarray(np.clip(g, 0, 255).astype(np.uint8))


def componer(rgba, lado, fondo):
    bbox = rgba.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox()
    if bbox:
        rgba = rgba.crop(bbox)
    W, H = lado, int(lado * 1.0)
    bg = fondo_estudio(W, H) if fondo == 'estudio' else Image.new('RGB', (W, H), 'white')
    s = min(W * 0.82 / rgba.width, H * 0.78 / rgba.height)
    p = rgba.resize((int(rgba.width * s), int(rgba.height * s)), Image.LANCZOS)
    px, py = (W - p.width) // 2, int(H * 0.08) + (int(H * 0.80) - p.height) // 2
    # sombra de contacto
    sh = Image.new('L', (W, H), 0)
    a = p.getchannel('A').resize((p.width, max(1, p.height // 10)))
    sh.paste(a.point(lambda v: int(v * 0.35)), (px, py + p.height - a.height // 2))
    sh = sh.filter(ImageFilter.GaussianBlur(W * 0.02))
    bg = Image.composite(Image.new('RGB', (W, H), (90, 96, 106)), bg, sh)
    bg.paste(p, (px, py), p)
    return bg


def levantar_oscuros(im):
    """Productos oscuros (fumé, negros): recupera detalle en sombras con CLAHE suave + gamma,
    solo si el objeto (lo que no es fondo claro) es muy oscuro."""
    import cv2
    a = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2LAB)
    L = a[..., 0]
    m = L < 200
    obj = L[m]
    if obj.size < L.size * 0.05 or np.median(obj) > 70:
        return im, False
    croma = np.hypot(a[..., 1].astype(float) - 128, a[..., 2].astype(float) - 128)[m]
    if np.median(croma) > 15:  # tiene color (rojo, ámbar): no es fumé/negro
        return im, False
    l2 = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(L)
    l2 = np.clip(255 * ((l2 / 255.0) ** 0.85), 0, 255).astype(np.uint8)
    a[..., 0] = l2
    return Image.fromarray(cv2.cvtColor(a, cv2.COLOR_LAB2RGB)), True


def mejorar(src, dst, lado=1600, fondo='estudio'):
    im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
    im, _ = levantar_oscuros(im)
    if max(im.size) < 1100:
        ai = upscale(im)
        # 70% IA + 30% ampliación clásica: nitidez sin el aspecto "pintado" de la IA pura
        im = Image.blend(im.resize(ai.size, Image.LANCZOS), ai, 0.7)
    if fondo == 'original':
        im.thumbnail((lado, lado), Image.LANCZOS)
        out = im
    else:
        out = componer(recorte(im), lado, fondo)
    out = out.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
    out.save(dst, 'JPEG', quality=94)
    return out.size


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src', nargs='?')
    ap.add_argument('dst', nargs='?')
    ap.add_argument('--carpeta')
    ap.add_argument('--lado', type=int, default=1600)
    ap.add_argument('--fondo', default='estudio', choices=['estudio', 'blanco', 'original'])
    a = ap.parse_args()
    if a.carpeta:
        for f in sorted(glob.glob(f'{a.carpeta}/[0-9]*.jpg')):
            print(f, mejorar(f, f, a.lado, a.fondo))
    else:
        print(mejorar(a.src, a.dst, a.lado, a.fondo))


if __name__ == '__main__':
    main()
