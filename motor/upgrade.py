from reels import *
from PIL import ImageFilter


def sharp_up(img, w):
    im = img.resize((w, int(img.height * w / img.width)), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2))


def compare_scene(before, after, headline, accent=1):
    """Antes (izq) / Después (der), el 'después' entra deslizando."""
    cw, ch, gap = 450, 620, 40
    x1 = (W - 2 * cw - gap) // 2; x2 = x1 + cw + gap; y = 640
    cb, mb = card(before, cw, ch, pad=24)
    ca, ma = card(after, cw, ch, pad=24)
    fh = font('black', 76)
    fl = font('black', 40)

    def render(t, p):
        im = get_base().copy()
        d = ImageDraw.Draw(im)
        a = ease(t / 0.4)
        lay = Image.new('RGBA', (W, 300), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); yy = 0
        for i, line in enumerate(headline.split('\n')):
            yy = text_block(dl, (W // 2, yy), line, fh, fill=ORANGE if i == accent else WHITE, maxw=980, spacing=1.08, anchor='c')
        lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a)))
        im.paste(lay, (0, int(280 + 30 * (1 - a))), lay)
        im.paste(cb, (x1, y), mb)
        pill(d, x1 + cw / 2, y + ch + 30, 'ANTES · Halógeno', fl, bgc=(70, 84, 102), anchor='c')
        b = ease((t - 0.6) / 0.5)
        if b > 0:
            off = int(140 * (1 - b))
            tmp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            tmp.paste(ca, (x2 + off, y), ma)
            dt = ImageDraw.Draw(tmp)
            pill(dt, x2 + off + cw / 2, y + ch + 30, 'DESPUÉS · LED', fl, bgc=RED, anchor='c')
            tmp.putalpha(tmp.getchannel('A').point(lambda v: int(v * b)))
            im.paste(tmp, (0, 0), tmp)
            # flecha
            ax = x1 + cw + gap // 2; ay = y + ch // 2
            d.polygon([(ax - 16, ay - 26), (ax + 18, ay), (ax - 16, ay + 26)], fill=ORANGE)
        return im
    return render


def reel_upgrade():
    old = sharp_up(photo('3338VA', 1), 800)
    r = Reel(f'{ROOT}/out/extra/C_reel_hilux_upgrade_led.mp4')
    r.add(photo_scene(old, '¿Tu Hilux 2016+ tiene\nfaros halógenos?', 'Hilux 2016 en adelante', accent=1), 2.6)
    r.add(compare_scene(old, photo('3999CP', 3), 'Pasala a LED\ncon el faro de la 2020', accent=0), 3.4)
    r.add(photo_scene(photo('3999CP', 2), 'El look de la Hilux nueva\nen tu camioneta', 'Upgrade a LED', accent=1, fit='cover'), 2.6)
    r.add(photo_scene(photo('3999CP', 1), 'Viene con portalámparas\ny LEDs incluidos', 'Listo para colocar', accent=1), 2.6)
    r.add(photo_scene(photo('3999CP', 5), 'Caso real: una Hilux 2017\nhalógena ya pasó a LED', 'Cliente de esta semana', accent=1), 2.8)
    r.add(end_scene(line1='¿Le va a tu Hilux?', line2='Envíos a todo el país · Factura A y B',
                    extra='Mandanos una foto y te lo confirmamos'), 3.6)
    return r.build(AUDIO)


if __name__ == '__main__':
    print(reel_upgrade())
