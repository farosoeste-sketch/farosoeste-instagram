import sys
from lib import *

CW, CH, CY = 940, 900, 560          # tarjeta de foto
AUDIO = f'{REPO}/audio/loop40.mp3'


def base_frame():
    im = bg(W, H)
    im = glow(im, W // 2, CY + CH // 2, 520, RED, 55)
    return im

BASE = None
def get_base():
    global BASE
    if BASE is None:
        BASE = base_frame()
        brand_bar(BASE, y=150)
    return BASE


def photo_scene(img, headline, sub=None, accent=None, zoom=(1.0, 1.08), fit='contain'):
    c, m = card(img, CW, CH, fit=fit, pad=30)
    big = c.resize((int(CW * 1.15), int(CH * 1.15)), Image.LANCZOS)
    _d = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    fh = font('black', 84)
    for sz in range(84, 50, -2):
        fh = font('black', sz)
        if all(_d.textlength(l, font=fh) <= 980 for l in headline.split('\n')):
            break
    f_sub = font('bold', 44)

    def render(t, p):
        im = get_base().copy()
        z = zoom[0] + (zoom[1] - zoom[0]) * p
        bw, bh = int(CW * z), int(CH * z)
        zz = big.resize((bw, bh), Image.BILINEAR)
        ox, oy = (bw - CW) // 2, (bh - CH) // 2
        im.paste(zz.crop((ox, oy, ox + CW, oy + CH)), ((W - CW) // 2, CY), m)
        d = ImageDraw.Draw(im)
        # headline: entra deslizando
        a = ease(t / 0.45)
        layer = Image.new('RGBA', (W, 340), (0, 0, 0, 0))
        dl = ImageDraw.Draw(layer)
        y = 0
        for i, line in enumerate(headline.split('\n')):
            col = ORANGE if (accent is not None and i == accent) else WHITE
            y = text_block(dl, (W // 2, y), line, fh, fill=col, maxw=980, spacing=1.08, anchor='c')
        alpha = layer.getchannel('A').point(lambda v: int(v * a))
        layer.putalpha(alpha)
        im.paste(layer, (0, int(265 + 40 * (1 - a))), layer)
        if sub:
            b = ease((t - 0.35) / 0.4)
            if b > 0:
                sl = Image.new('RGBA', (W, 120), (0, 0, 0, 0))
                pill(ImageDraw.Draw(sl), W // 2, 10, sub, f_sub, anchor='c')
                sl.putalpha(sl.getchannel('A').point(lambda v: int(v * b)))
                im.paste(sl, (0, CY + CH + 40 + int(20 * (1 - b))), sl)
        return im
    return render


def end_scene(line1='Consultá stock y precio', line2='Envíos a todo el país · Factura A y B',
              extra='¿Tenés taller? Escribinos'):
    lg = logo_full().resize((640, int(640 * logo_full().height / logo_full().width)), Image.LANCZOS)
    f1, f2, f3, fw = font('black', 66), font('semi', 40), font('bold', 42), font('black', 58)

    def render(t, p):
        im = bg(W, H) if not hasattr(render, 'b') else render.b.copy()
        if not hasattr(render, 'b'):
            render.b = im.copy()
        a = ease(t / 0.5)
        s = 0.92 + 0.08 * a
        l2 = lg.resize((int(lg.width * s), int(lg.height * s)), Image.LANCZOS)
        im.paste(l2, ((W - l2.width) // 2, 240 + (lg.height - l2.height) // 2), l2)
        d = ImageDraw.Draw(im)
        b = ease((t - 0.3) / 0.5)
        if b > 0:
            y0 = 900 + int(30 * (1 - b))
            layer = Image.new('RGBA', (W, 700), (0, 0, 0, 0))
            dl = ImageDraw.Draw(layer)
            text_block(dl, (W // 2, 0), line1, f1, anchor='c', maxw=960)
            pill(dl, W // 2, 110, 'WhatsApp  11 7661-4459', fw, bgc=(37, 211, 102), padx=40, pady=22, anchor='c')
            text_block(dl, (W // 2, 270), line2, f2, fill=GREY, anchor='c', maxw=960)
            if extra:
                text_block(dl, (W // 2, 340), extra, f3, fill=ORANGE, anchor='c', maxw=960)
            layer.putalpha(layer.getchannel('A').point(lambda v: int(v * b)))
            im.paste(layer, (0, y0), layer)
        return im
    return render


def reel_lunes():
    r = Reel(f'{ROOT}/out/semana1/1_lunes_reel_hilux_3999CP.mp4')
    r.add(photo_scene(photo('3999CP', 2), '¿Se te rompió un faro\nde la Hilux?', 'Modelo 2020 a 2025', accent=1, fit='cover'), 2.6)
    r.add(photo_scene(photo('3999CP', 5), 'Faro trasero LED\nHilux 2020-2025', 'Derecho · Izquierdo · Par', accent=1), 2.6)
    r.add(photo_scene(photo('3999CP', 1), 'Viene con portalámparas\ny LEDs incluidos', 'Sin comprar nada aparte', accent=1), 3.0)
    r.add(photo_scene(photo('3999CP', 3), 'Lo sacás de la caja\ny lo colocás', 'Listo para instalar', accent=1), 2.6)
    r.add(end_scene(), 3.4)
    return r.build(AUDIO)


def reel_miercoles():
    r = Reel(f'{ROOT}/out/semana1/3_miercoles_reel_golpower_5940R.mp4')
    r.add(photo_scene(photo('5940R', 4), 'El faro trasero\nmás pedido del mes', 'VW Gol Power', accent=1), 2.6)
    r.add(photo_scene(photo('5940R', 2), 'Gol Power\n2005 a 2014', 'Base roja', accent=1), 2.4)
    r.add(photo_scene(photo('5940R', 3), 'Lado derecho,\nizquierdo o el par', 'Vos elegís', accent=1), 2.4)
    r.add(photo_scene(photo('5940R', 1), 'Stock real y\ndespacho en el día', 'Envío a todo el país', accent=1), 2.6)
    r.add(end_scene(), 3.4)
    return r.build(AUDIO)


def reel_viernes():
    r = Reel(f'{ROOT}/out/semana1/5_viernes_reel_confianza.mp4')
    r.add(photo_scene(photo('6889', 6), '¿Por qué comprarle\na Faros Oeste?', None, accent=1), 2.4)
    r.add(photo_scene(photo('3999CP', 5), 'MercadoLíder Platinum', 'Más de 1000 ventas', accent=0), 2.2)
    r.add(photo_scene(photo('025024A', 4), 'Despacho en el día', 'Envío a todo el país', accent=0), 2.0)
    r.add(photo_scene(photo('10032', 1), 'Faros y ópticas\npara todas las marcas', 'Toyota · Ford · VW · Nissan', accent=1), 1.8)
    r.add(photo_scene(photo('3321A', 5), 'Autos y camionetas,\nnuevas y clásicas', 'Renault · Chevrolet · Fiat', accent=1), 1.8)
    r.add(photo_scene(photo('3402', 7), 'De la Hilux 93\na la Corolla Cross', 'Consultá por tu modelo', accent=1), 2.0)
    r.add(end_scene(line1='Pedinos stock y precio', extra='Estamos en Ciudadela, zona Oeste'), 3.4)
    return r.build(AUDIO)




def reel_extra_ranger():
    r = Reel(f'{ROOT}/out/extra/A_jueves5_reel_ranger_6889.mp4')
    r.add(photo_scene(photo('6889', 3), '¿Rompiste el faro\nde la Ranger?', 'Modelo 2012 a 2019', accent=1, fit='cover'), 2.6)
    r.add(photo_scene(photo('6889', 6), 'Faro trasero\nFord Ranger 2012-2019', 'Derecho o izquierdo', accent=1), 2.6)
    r.add(photo_scene(photo('6889', 1), 'Uno de los más\npedidos por talleres', 'Stock y despacho en el día', accent=1), 2.6)
    r.add(end_scene(), 3.4)
    return r.build(AUDIO)


def reel_extra_sandero():
    r = Reel(f'{ROOT}/out/extra/B_viernes6_reel_sandero_4557.mp4')
    r.add(photo_scene(photo('4557', 2), '¿Tenés un Sandero\nStepway 2011-2015?', None, accent=1, fit='cover'), 2.4)
    r.add(photo_scene(photo('4557', 3), 'Kit x2 faros traseros', 'Rojo · Par completo', accent=0), 2.6)
    r.add(photo_scene(photo('4557', 1), 'Más vendido\nde la semana', 'Envío a todo el país', accent=1), 2.4)
    r.add(end_scene(), 3.4)
    return r.build(AUDIO)


if __name__ == '__main__':
    for name in sys.argv[1:]:
        print(globals()[name]())
