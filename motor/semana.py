"""Arma las piezas de una semana a partir de un plan JSON.

Uso:  python3 motor/semana.py planes/2026-12-07.json
Salida: semanas/<semana>/<orden>_<slug>.mp4 o semanas/<semana>/<orden>_<slug>/<n>.jpg
        + semanas/<semana>/manifest.json (lo que hay que cargar en la página de aprobación)

Formato del plan (ver planes/EJEMPLO.json):
{
  "semana": "2026-12-07",            # lunes de la semana
  "piezas": [
    {"orden": 1, "dia": "2026-12-07", "hora": "19:00", "tipo": "reel", "slug": "hilux_led",
     "titulo": "Reel Hilux LED (3999CP)", "caption": "...",
     "escenas": [ {"foto": "3999CP/2", "titulo": "Línea 1\nLínea 2", "pill": "texto", "accent": 1, "fit": "cover", "seg": 2.6},
                  {"comparar": ["3338VA/1", "3999CP/3"], "titulo": "...", "accent": 0, "seg": 3.4} ],
     "cierre": {"line1": "Consultá stock y precio", "line2": "Envíos a todo el país · Factura A y B", "extra": "¿Tenés taller? Escribinos"}},
    {"orden": 2, "dia": "2026-12-08", "hora": "12:00", "tipo": "carrusel", "slug": "talleres",
     "titulo": "...", "caption": "...",
     "slides": [
        {"tipo": "portada", "pill": "PARA TALLERES", "titulo": ["Línea 1", "Línea 2"], "accent": 1, "sub": "...", "fotos": ["6889/6", "3999CP/5"]},
        {"tipo": "producto", "titulo": ["...", "..."], "accent": 1, "sub": "...", "foto": "OP-1618-19/6"},
        {"tipo": "lista", "titulo": ["...", "..."], "accent": 1, "items": [["Título", "Detalle"], ["...", "..."]], "foto": "3999CP/2"},
        {"tipo": "grilla", "titulo": ["...", "..."], "accent": 1, "items": [["3999CP/5", "Hilux 20-25"], ["6889/1", "Ranger 12-19"]], "nota": "..."},
        {"tipo": "cta", "titulo": "¿No estás seguro?", "sub": "Mandanos una foto...", "nota": "Guardá este post"}
     ]}
  ]
}
Fotos: carpeta fotos/<CODIGO>/<n>.jpg del repo (ya limpias, sin etiquetas del proveedor).
"""
import json, os, sys, base64, io, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib import *          # noqa
import reels as R          # noqa
import carruseles as C     # noqa
from upgrade import compare_scene, sharp_up  # noqa

REPO = os.path.dirname(HERE)


def foto(ref):
    code, n = ref.split('/')
    im = photo(code, n)
    if im.width < 700:
        im = sharp_up(im, 800)
    return im


def thumb_from_image(path, w=420):
    im = Image.open(path).convert('RGB')
    im.thumbnail((w, int(w * 1.25)))
    b = io.BytesIO(); im.save(b, 'JPEG', quality=72)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()


def thumb_from_video(path, t=2.0):
    tmp = path + '.thumb.jpg'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', path, '-frames:v', '1', tmp], check=True)
    out = thumb_from_image(tmp)
    os.remove(tmp)
    return out


def hacer_reel(p, out):
    r = Reel(out)
    for e in p['escenas']:
        seg = e.get('seg', 2.6)
        if 'comparar' in e:
            a, b = e['comparar']
            r.add(compare_scene(foto(a), foto(b), e['titulo'], accent=e.get('accent', 1)), seg)
        else:
            r.add(R.photo_scene(foto(e['foto']), e['titulo'], e.get('pill'), accent=e.get('accent', 1),
                                fit=e.get('fit', 'contain')), seg)
    c = p.get('cierre', {})
    r.add(R.end_scene(line1=c.get('line1', 'Consultá stock y precio'),
                      line2=c.get('line2', 'Envíos a todo el país · Factura A y B'),
                      extra=c.get('extra', '¿Tenés taller? Escribinos')), 3.4)
    return r.build(R.AUDIO)


def hacer_carrusel(p, outdir):
    slides = p['slides']; T = len(slides); files = []
    for i, s in enumerate(slides, 1):
        im = C.slide(); d = ImageDraw.Draw(im); t = s['tipo']
        if t == 'portada':
            im = glow(im, 860, 980, 420, RED, 70); d = ImageDraw.Draw(im)
            if s.get('pill'): pill(d, 70, 120, s['pill'], font('black', 34), bgc=RED)
            y = C.headline(d, 220, s['titulo'], 100, accent=s.get('accent', 1))
            if s.get('sub'): text_block(d, (70, y + 30), s['sub'], font('semi', 46), fill=GREY, maxw=900)
            fs = s.get('fotos', [])
            if len(fs) >= 2:
                C.paste_card(im, foto(fs[0]), (70, 760, 520, 1150), pad=14)
                C.paste_card(im, foto(fs[1]), (560, 760, 1010, 1150), pad=14)
            elif fs:
                C.paste_card(im, foto(fs[0]), (70, 720, 1010, 1150), pad=14)
        elif t == 'producto':
            y = C.headline(d, 110, s['titulo'], 84, accent=s.get('accent', 1))
            if s.get('sub'): y = text_block(d, (70, y + 14), s['sub'], font('bold', 40), fill=GREY, maxw=940)
            C.paste_card(im, foto(s['foto']), (70, max(470, y + 40), 1010, 1150), pad=20)
        elif t == 'lista':
            im = glow(im, 1000, 300, 380, RED, 45); d = ImageDraw.Draw(im)
            y = C.headline(d, 110, s['titulo'], 80, accent=s.get('accent', 1))
            y = C.bullets(d, y + 60, [tuple(x) for x in s['items']], size=46, gap=38)
            if s.get('foto') and y < 830:
                C.paste_card(im, foto(s['foto']), (70, max(860, y + 30), 1010, 1160), fit='cover')
        elif t == 'grilla':
            C.headline(d, 110, s['titulo'], 74, accent=s.get('accent', 1))
            gw, gh, gx, gy = 300, 300, 70, 330
            for k, (ref, lab) in enumerate(s['items'][:6]):
                x = gx + (k % 3) * (gw + 40); yy = gy + (k // 3) * (gh + 90)
                C.paste_card(im, foto(ref), (x, yy, x + gw, yy + gh), pad=12)
                text_block(d, (x + gw / 2, yy + gh + 14), lab, font('bold', 30), anchor='c', maxw=gw + 30)
            if s.get('nota'): text_block(d, (70, 1100), s['nota'], font('semi', 36), fill=ORANGE, maxw=940)
        elif t == 'cta':
            im = glow(im, 1080 // 2, 500, 450, RED, 55); d = ImageDraw.Draw(im)
            lg = logo_full(); lg = lg.resize((480, int(480 * lg.height / lg.width)), Image.LANCZOS)
            im.paste(lg, ((1080 - lg.width) // 2, 90), lg)
            y = text_block(d, (540, 590), s['titulo'], font('black', 66), anchor='c', maxw=960)
            if s.get('sub'): y = text_block(d, (540, y + 6), s['sub'], font('semi', 44), fill=GREY, anchor='c', maxw=900, spacing=1.25)
            pill(d, 540, y + 50, 'WhatsApp  11 7661-4459', font('black', 56), bgc=(37, 211, 102), padx=40, pady=22, anchor='c')
            if s.get('nota'): text_block(d, (540, y + 220), s['nota'], font('bold', 38), fill=ORANGE, anchor='c', maxw=960)
        C.footer(im, i, T)
        f = f'{outdir}/{i}.jpg'; save_jpg(im, f); files.append(f)
    return files


def main(plan_path):
    plan = json.load(open(plan_path))
    sem = plan['semana']; base = f'{REPO}/semanas/{sem}'; os.makedirs(base, exist_ok=True)
    man = []
    for p in plan['piezas']:
        name = f"{p['orden']}_{p['slug']}"
        if p['tipo'] == 'reel':
            out = hacer_reel(p, f'{base}/{name}.mp4')
            media = [f'semanas/{sem}/{name}.mp4']; th = thumb_from_video(out)
        else:
            fs = hacer_carrusel(p, f'{base}/{name}')
            media = [os.path.relpath(f, REPO) for f in fs]; th = thumb_from_image(fs[0])
        man.append({'orden': p['orden'], 'dia': p['dia'], 'hora': p['hora'],
                    'tipo': 'Reel' if p['tipo'] == 'reel' else 'Carrusel',
                    'titulo': p['titulo'], 'caption': p['caption'], 'media': media, 'thumb': th})
        print('ok', name)
    json.dump({'semana': sem, 'piezas': man}, open(f'{base}/manifest.json', 'w'), ensure_ascii=False, indent=1)
    # hoja de contacto para revisar visualmente
    tiles = []
    for p in man:
        im = Image.open(io.BytesIO(base64.b64decode(p['thumb'].split(',', 1)[1])))
        tiles.append(im)
    sheet = Image.new('RGB', (420 * len(tiles), 525), 'white')
    for k, t in enumerate(tiles): sheet.paste(t, (k * 420, 0))
    sheet.save(f'{base}/revision.jpg', quality=80)
    print('manifest', f'{base}/manifest.json')


if __name__ == '__main__':
    main(sys.argv[1])
