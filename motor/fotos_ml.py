#!/usr/bin/env python3
"""Arma un pedido de fotos para los códigos dados: primero las fotos de las PUBLICACIONES propias de
Mercado Libre (API de ítems), y además las publicaciones (MLA) de las ventas como dato. La descarga la hace la GitHub Action (bajar-fotos.yml),
que entra a la publicación y baja sus fotos; si no puede, busca el código en la web del proveedor.

Uso: python3 motor/fotos_ml.py --creds CREDS.json --codigos 5940FF,3999CP --out pedidos/<fecha>.json [--dias 120]
- CREDS.json: credenciales de la app de ML (NUNCA van al repo). Si el token se refresca, el archivo se
  reescribe y la salida dice "creds_actualizadas": true: hay que guardarlo de vuelta (el refresh_token rota).
- Solo lectura en Mercado Libre.
"""
import argparse, json, re, subprocess, sys, time
from datetime import datetime, timedelta, timezone

API = 'https://api.mercadolibre.com'


def curl(args):
    r = subprocess.run(['curl', '-sS', '-m', '40'] + args, capture_output=True, text=True)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {'_error': (r.stdout[:200] + r.stderr[:200])}


def refresh_if_needed(path):
    c = json.load(open(path))
    if time.time() - c.get('obtained_at', 0) < 5 * 3600 and c.get('access_token'):
        return c, False
    d = curl(['-X', 'POST', API + '/oauth/token', '-H', 'content-type: application/x-www-form-urlencoded',
              '--data-urlencode', 'grant_type=refresh_token',
              '--data-urlencode', 'client_id=' + c['client_id'],
              '--data-urlencode', 'client_secret=' + c['client_secret'],
              '--data-urlencode', 'refresh_token=' + c['refresh_token']])
    if 'access_token' not in d:
        print(json.dumps({'error': 'refresh_fallo'}, ensure_ascii=False)); sys.exit(2)
    c.update(access_token=d['access_token'], refresh_token=d['refresh_token'],
             obtained_at=int(time.time()), expires_in=d.get('expires_in'))
    json.dump(c, open(path, 'w'), indent=1)
    return c, True


def base(s):
    s = (s or '').lower().replace(' ', '')
    s = re.sub(r'(1x1|2x2|x2|i/d|der|izq|izquierdo|derecho)$', '', s)
    return {'1206h': '1216h', '3999ff': '3999f'}.get(s, s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--creds', required=True)
    ap.add_argument('--codigos', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--dias', type=int, default=120)
    a = ap.parse_args()
    want = {base(c): c.strip() for c in a.codigos.split(',') if c.strip()}
    creds, upd = refresh_if_needed(a.creds)
    seller = creds.get('user_id')
    H = ['-H', 'Authorization: Bearer ' + creds['access_token']]
    desde = (datetime.now(timezone(timedelta(hours=-3))) - timedelta(days=a.dias)).strftime('%Y-%m-%d')
    mla = {}
    for off in range(0, 2000, 50):
        o = curl([f'{API}/orders/search?seller={seller}&sort=date_desc&limit=50&offset={off}'
                  f'&order.date_created.from={desde}T00:00:00.000-03:00'] + H)
        if 'results' not in o:
            print(json.dumps({'error': 'orders_search', 'detalle': str(o)[:300], 'creds_actualizadas': upd})); sys.exit(3)
        for x in o['results']:
            for it in x.get('order_items', []):
                i = it.get('item') or {}
                b = base(i.get('seller_sku') or i.get('seller_custom_field') or '')
                if b in want and i.get('id'):
                    lst = mla.setdefault(want[b], [])
                    if i['id'] not in lst:
                        lst.append(i['id'])
        if len(o['results']) < 50:
            break
    # Fotos de las publicaciones propias (permiso de lectura de publicaciones, desde 04/12/2026)
    urls = {}
    ids, off = [], 0
    while off < 1000:
        r = curl([f'{API}/users/{seller}/items/search?status=active&limit=100&offset={off}'] + H)
        if 'results' not in r:
            break
        ids += r['results']; off += 100
        if off >= r.get('paging', {}).get('total', 0):
            break
    for i in range(0, len(ids), 20):
        r = curl([f'{API}/items?ids={",".join(ids[i:i+20])}&attributes=id,title,seller_custom_field,attributes,pictures'] + H)
        for row in r if isinstance(r, list) else []:
            it = row.get('body') or {}
            sku = it.get('seller_custom_field') or ''
            for at in it.get('attributes') or []:
                if at.get('id') == 'SELLER_SKU' and at.get('value_name'):
                    sku = at['value_name']
            b = base(sku)
            if b not in want:
                continue
            lst = urls.setdefault(want[b], [])
            for p in it.get('pictures') or []:
                u = p.get('secure_url') or ''
                if u.startswith('https://') and u not in lst and len(lst) < 10:
                    lst.append(u)
    pedido = [{'codigo': c, 'urls': urls.get(c, []), 'mla': mla.get(c, [])[:3], 'proveedor_buscar': b}
              for b, c in want.items()]
    json.dump({'pedido': pedido}, open(a.out, 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({'creds_actualizadas': upd, 'publicaciones_revisadas': len(ids),
                      'fotos_de_publicaciones': {c: len(v) for c, v in urls.items()},
                      'con_publicacion': {c: len(v) for c, v in mla.items()},
                      'sin_ventas_recientes': [c for c in want.values() if c not in mla]}, ensure_ascii=False))


if __name__ == '__main__':
    main()
