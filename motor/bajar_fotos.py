#!/usr/bin/env python3
"""Corre dentro de la GitHub Action. Lee pedidos/*.json y baja las fotos a fotos_crudas/<CODIGO>/.
Fuente 1: URLs de fotos de las publicaciones propias (vienen en el pedido, sacadas de la API de ML).
Fuente 1b: la página de la publicación (MLA) -> suele estar bloqueada para robots.
Fuente 2 (si no hubo fotos): la web del proveedor, buscando el código.
Las fotos crudas NO se usan directo: el agente las revisa, borra etiquetas del proveedor y las pasa a fotos/.
"""
import glob, io, json, os, re, sys, time
import requests
from PIL import Image

UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
                    'Chrome/131.0 Safari/537.36', 'Accept-Language': 'es-AR,es;q=0.9'}
MAX = 8


def get(url, **kw):
    for i in range(3):
        try:
            r = requests.get(url, headers=UA, timeout=30, **kw)
            if r.status_code == 200:
                return r
        except Exception:
            pass
        time.sleep(2 + i * 3)
    return None


def fotos_ml(mla):
    num = re.sub(r'^MLA', '', mla)
    urls = []
    for page in (f'https://articulo.mercadolibre.com.ar/MLA-{num}', f'https://www.mercadolibre.com.ar/p/MLA{num}'):
        try:
            r = requests.get(page, headers=UA, timeout=30)
        except Exception as ex:
            print('ML', page, 'error', ex, file=sys.stderr); continue
        print('ML', page, r.status_code, len(r.text), 'mlstatic' in r.text, r.url[:120], file=sys.stderr)
        if r.status_code != 200:
            print('ML snippet', r.text[:300].replace('\n', ' '), file=sys.stderr)
            continue
        ids = re.findall(r'https://http2\.mlstatic\.com/D_NQ_NP_(?:2X_)?(\d+-MLA\d+_\d+)-[A-Z]\.(?:webp|jpg)', r.text)
        for i in dict.fromkeys(ids):
            urls.append(f'https://http2.mlstatic.com/D_NQ_NP_2X_{i}-F.jpg')
        if urls:
            break
    return urls


def fotos_proveedor(codigo):
    base = 'https://autopartesfal.com'
    r = get(f'{base}/?s={codigo}&post_type=product')
    if not r:
        return []
    links = list(dict.fromkeys(re.findall(r'href="(https://autopartesfal\.com/producto/[^"]+)"', r.text)))[:2]
    urls = []
    cod = codigo.lower()
    for l in links:
        p = get(l)
        if not p:
            continue
        skus = [x.strip().lower() for x in re.findall(r'class="sku"[^>]*>\s*([^<\s]+)', p.text)]
        ok = any(s == cod or (s.endswith(cod) and re.fullmatch(r'0\d{0,3}', s[:len(s) - len(cod)] or '0')) for s in skus)
        print('PROV', l, skus, 'match' if ok else 'NO', file=sys.stderr)
        if ok:
            urls += re.findall(r'data-large_image="(https://[^"]+)"', p.text)
    return list(dict.fromkeys(urls))


def variantes(url):
    """Fotos de ML: probar primero la versión grande (2X, -F) y después la original."""
    m = re.match(r'https://http2\.mlstatic\.com/D_(?:NQ_NP_(?:2X_)?)?(\d+-MLA\d+_\d+)-[A-Z]\.(webp|jpg)', url)
    if not m:
        return [url]
    i = m.group(1)
    return [f'https://http2.mlstatic.com/D_NQ_NP_2X_{i}-F.webp', f'https://http2.mlstatic.com/D_NQ_NP_2X_{i}-F.jpg',
            f'https://http2.mlstatic.com/D_{i}-F.jpg', url]


def guardar(url, path):
    best = None
    for u in variantes(url):
        r = get(u)
        if not r:
            continue
        try:
            im = Image.open(io.BytesIO(r.content)).convert('RGB')
        except Exception:
            continue
        if best is None or max(im.size) > max(best.size):
            best = im
        if max(im.size) >= 1000:
            break
    if best is None or min(best.size) < 250:
        return False
    best.save(path, 'JPEG', quality=94)
    return True


def _guardar_viejo(url, path):
    r = get(url)
    if not r:
        return False
    try:
        im = Image.open(io.BytesIO(r.content)).convert('RGB')
    except Exception:
        return False
    if min(im.size) < 250:
        return False
    im.save(path, 'JPEG', quality=92)
    return True


def main():
    # los más nuevos primero: un pedido nuevo (con fotos de las publicaciones) manda sobre uno viejo
    pedidos = sys.argv[1:] or sorted(glob.glob('pedidos/*.json'), key=os.path.getmtime, reverse=True)
    resumen = {}
    for pf in pedidos:
        data = json.load(open(pf))
        for e in data.get('pedido', []):
            cod = e['codigo']; out = f'fotos_crudas/{cod}'
            if glob.glob(f'{out}/*.jpg'):
                resumen[cod] = 'ya estaba'; continue
            os.makedirs(out, exist_ok=True)
            urls, origen = list(e.get('urls', [])), ('mercadolibre' if e.get('urls') else '')
            for m in ([] if urls else e.get('mla', [])):
                urls += [u for u in fotos_ml(m) if u not in urls]
                origen = 'mercadolibre'
                if len(urls) >= MAX:
                    break
            if not urls and e.get('proveedor_buscar'):
                urls = fotos_proveedor(e['proveedor_buscar']); origen = 'proveedor'
            n = 0
            for u in urls[:MAX * 2]:
                if n >= MAX:
                    break
                if guardar(u, f'{out}/{n + 1}.jpg'):
                    n += 1
            json.dump({'origen': origen if n else 'sin_fotos', 'urls': urls[:MAX * 2], 'bajadas': n},
                      open(f'{out}/origen.json', 'w'), indent=1)
            resumen[cod] = f'{n} fotos ({origen or "sin fuente"})'
    print(json.dumps(resumen, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
