#!/usr/bin/env python3
"""Pasa fotos de fotos_crudas/<CODIGO>/ a fotos/<CODIGO>/, borrando etiquetas del proveedor.

Uso:
  python3 motor/limpiar.py --codigo 5940FF --cajas '{"1": [[x0,y0,x1,y1]], "2": []}' [--descartar 3,4]
  - cajas: por número de foto, rectángulos (en píxeles de la foto CRUDA) que rodean cada etiqueta, con un
    margen de ~10 px. Foto sin cajas = se copia tal cual. Si ninguna etiqueta, pasá '{}'.
  - descartar: números de fotos que no sirven (otro producto, borrosa, etiqueta imposible de sacar).
  - Después de borrar etiquetas pasa cada foto por motor/mejorar.py (HD x4 + fondo de estudio), salvo --sin-hd.
  - Además genera fotos/<CODIGO>/_revision.jpg con un zoom de cada zona limpiada para controlarla a ojo.
El borrado usa una máscara ajustada a la etiqueta (zonas claras dentro de la caja que no tocan el fondo)
para no comerse el borde del faro.
"""
import argparse, glob, json, os, shutil
import cv2, numpy as np
from PIL import Image, ImageFilter

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def limpiar(im, cajas):
    h, w = im.shape[:2]
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    white = ((hsv[..., 1] < 70) & (hsv[..., 2] > 150)).astype(np.uint8)
    n, lab = cv2.connectedComponents(white)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
    mask = np.zeros((h, w), np.uint8)
    for x0, y0, x1, y1 in cajas:
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(w, x1), min(h, y1)
        sub = lab[y0:y1, x0:x1]
        ids = [i for i in np.unique(sub) if i != 0 and i not in border]
        comp = np.isin(lab, ids).astype(np.uint8) * 255
        comp[:y0, :] = 0; comp[y1:, :] = 0; comp[:, :x0] = 0; comp[:, x1:] = 0
        cs, _ = cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        big = [c for c in cs if cv2.contourArea(c) > 20]
        if big:
            cv2.fillPoly(mask, [cv2.convexHull(np.vstack(big))], 255)
        else:  # etiqueta oscura o sin contraste: caja entera
            mask[y0:y1, x0:x1] = 255
    mask = cv2.dilate(mask, np.ones((7, 7), np.uint8))
    return cv2.inpaint(im, mask, 5, cv2.INPAINT_TELEA)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--codigo', required=True)
    ap.add_argument('--cajas', default='{}')
    ap.add_argument('--descartar', default='')
    ap.add_argument('--sin-hd', action='store_true', help='no pasar por mejorar.py (HD + fondo de estudio)')
    ap.add_argument('--fondo', default='estudio', choices=['estudio', 'blanco', 'original'])
    ap.add_argument('--originales', default='', help='fotos (números crudos) que conservan su fondo: faro colocado en el vehículo, ambiente')
    a = ap.parse_args()
    cajas = json.loads(a.cajas)
    desc = {x.strip() for x in a.descartar.split(',') if x.strip()}
    orig = {x.strip() for x in a.originales.split(',') if x.strip()}
    src = f'{REPO}/fotos_crudas/{a.codigo}'; dst = f'{REPO}/fotos/{a.codigo}'
    os.makedirs(dst, exist_ok=True)
    zooms, k = [], 0
    for f in sorted(glob.glob(f'{src}/*.jpg'), key=lambda p: int(os.path.basename(p).split('.')[0])):
        n = os.path.basename(f).split('.')[0]
        if n in desc:
            continue
        im = cv2.imread(f)
        bx = cajas.get(n, [])
        if bx:
            im = limpiar(im, bx)
            for x0, y0, x1, y1 in bx:
                z = im[max(0, y0 - 50):y1 + 50, max(0, x0 - 50):x1 + 50]
                zooms.append(cv2.resize(z, (int(z.shape[1] * 220 / max(1, z.shape[0])), 220)))
        pil = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
        k += 1
        pil.save(f'{dst}/{k}.jpg', quality=95)
        if not a.sin_hd:
            import sys as _s; _s.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            from mejorar import mejorar
            mejorar(f'{dst}/{k}.jpg', f'{dst}/{k}.jpg', fondo='original' if n in orig else a.fondo)
    if zooms:
        wsum = sum(z.shape[1] for z in zooms)
        sheet = np.full((220, wsum + 10 * len(zooms), 3), 255, np.uint8); x = 0
        for z in zooms:
            sheet[:, x:x + z.shape[1]] = z; x += z.shape[1] + 10
        cv2.imwrite(f'{dst}/_revision.jpg', sheet)
    print(json.dumps({'codigo': a.codigo, 'fotos_listas': k, 'revision': f'fotos/{a.codigo}/_revision.jpg' if zooms else None}))


if __name__ == '__main__':
    main()
