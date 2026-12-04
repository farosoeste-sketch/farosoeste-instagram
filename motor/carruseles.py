from lib import *

CW_, CH_ = 1080, 1350
OUT = f'{ROOT}/out/semana1'


def slide():
    im = bg(CW_, CH_)
    return im


def footer(im, n, total):
    d = ImageDraw.Draw(im)
    brand_bar(im, y=CH_ - 130, small=True)
    f = font('semi', 30)
    t = f'{n}/{total}'
    d.text((CW_ - 60 - d.textlength(t, font=f), CH_ - 108), t, font=f, fill=GREY)
    if n < total:
        a = font('bold', 30)
        s = 'Deslizá →'
        d.text((CW_ - 60 - d.textlength(s, font=a), CH_ - 160), s, font=a, fill=ORANGE)


def paste_card(im, img, box, fit='contain', pad=24):
    x0, y0, x1, y1 = box
    c, m = card(img, x1 - x0, y1 - y0, fit=fit, pad=pad, radius=28)
    im.paste(c, (x0, y0), m)


def headline(d, y, lines, size=88, accent=None, x=70, maxw=940):
    f = font('black', size)
    for i, line in enumerate(lines):
        col = ORANGE if i == accent else WHITE
        y = text_block(d, (x, y), line, f, fill=col, maxw=maxw, spacing=1.06)
    return y


def bullets(d, y, items, size=44, x=70, maxw=880, gap=34):
    f = font('bold', size)
    fs = font('med', size - 10)
    for it in items:
        title, sub = it if isinstance(it, tuple) else (it, None)
        d.rounded_rectangle((x, y + 12, x + 16, y + size - 4), 4, fill=RED)
        y = text_block(d, (x + 40, y), title, f, maxw=maxw)
        if sub:
            y = text_block(d, (x + 40, y + 2), sub, fs, fill=GREY, maxw=maxw)
        y += gap
    return y


# ---------------- Martes: talleres ----------------
def talleres():
    T = 5; files = []
    # 1 portada
    im = slide(); im = glow(im, 860, 980, 420, RED, 70); d = ImageDraw.Draw(im)
    pill(d, 70, 120, 'PARA TALLERES', font('black', 34), bgc=RED)
    y = headline(d, 220, ['¿Tenés un taller', 'en zona Oeste?'], 104, accent=1)
    text_block(d, (70, y + 30), 'Te conseguimos el faro o la óptica que necesitás, sin vueltas.', font('semi', 46), fill=GREY, maxw=900)
    paste_card(im, photo('6889', 6), (70, 760, 520, 1150), pad=14)
    paste_card(im, photo('3999CP', 5), (560, 760, 1010, 1150), pad=14)
    footer(im, 1, T); files.append(im)

    # 2 catálogo
    im = slide(); d = ImageDraw.Draw(im)
    headline(d, 110, ['Stock de las líneas', 'que más se piden'], 74, accent=1)
    items = [('3999CP', 5, 'Toyota Hilux 20-25'), ('6889', 1, 'Ford Ranger 12-19'), ('5940R', 4, 'VW Gol Power'),
             ('4557', 3, 'Sandero Stepway'), ('3660', 3, 'Toyota Etios'), ('10032', 1, 'Nissan Frontier')]
    gw, gh, gx, gy = 300, 300, 70, 330
    fl = font('bold', 30)
    for i, (c, n, lab) in enumerate(items):
        x = gx + (i % 3) * (gw + 40); y = gy + (i // 3) * (gh + 90)
        paste_card(im, photo(c, n), (x, y, x + gw, y + gh), pad=12)
        text_block(d, (x + gw / 2, y + gh + 14), lab, fl, anchor='c', maxw=gw + 30)
    text_block(d, (70, 1100), '+ ópticas delanteras, terceros stops, giros y parrillas', font('semi', 36), fill=ORANGE, maxw=940)
    footer(im, 2, T); files.append(im)

    # 3 por qué
    im = slide(); im = glow(im, 1000, 300, 380, RED, 45); d = ImageDraw.Draw(im)
    y = headline(d, 110, ['Por qué los talleres', 'nos eligen'], 80, accent=1)
    bullets(d, y + 60, [
        ('Despacho en el día', 'Lo que pedís hoy, sale hoy.'),
        ('Factura A y B', 'Para tu contabilidad, sin problemas.'),
        ('MercadoLíder Platinum', 'Más de 1000 ventas nos respaldan.'),
        ('Estamos en Ciudadela', 'Zona Oeste, cerca de tu taller. Envíos a todo el país.'),
    ])
    paste_card(im, photo('3999CP', 2), (70, 850, 1010, 1160), fit='cover')
    footer(im, 3, T); files.append(im)

    # 4 marcas
    im = slide(); d = ImageDraw.Draw(im)
    y = headline(d, 110, ['Todas las marcas,', 'autos y camionetas'], 80, accent=1)
    marcas = ['Toyota', 'Ford', 'Volkswagen', 'Renault', 'Chevrolet', 'Fiat', 'Nissan', 'Peugeot', 'Honda', 'Hyundai']
    fx = font('bold', 44); x, yy = 70, y + 70
    for m_ in marcas:
        tw = d.textlength(m_, font=fx) + 64
        if x + tw > CW_ - 70:
            x = 70; yy += 100
        d.rounded_rectangle((x, yy, x + tw, yy + 78), 39, outline=(70, 84, 102), width=3)
        d.text((x + 32, yy + 13), m_, font=fx, fill=WHITE)
        x += tw + 22
    text_block(d, (70, yy + 160), 'Faros traseros, ópticas delanteras, terceros stops, giros y parrillas.',
               font('semi', 42), fill=GREY, maxw=940)
    paste_card(im, photo('3402', 7), (70, 820, 1010, 1150), pad=16)
    footer(im, 4, T); files.append(im)

    # 5 CTA
    im = slide(); im = glow(im, CW_ // 2, 500, 450, RED, 55); d = ImageDraw.Draw(im)
    lg = logo_full(); lg = lg.resize((520, int(520 * lg.height / lg.width)), Image.LANCZOS)
    im.paste(lg, ((CW_ - lg.width) // 2, 90), lg)
    y = text_block(d, (CW_ / 2, 620), 'Mandanos marca, modelo y año', font('black', 62), anchor='c', maxw=960)
    y = text_block(d, (CW_ / 2, y + 6), 'y te respondemos con stock y precio.', font('semi', 44), fill=GREY, anchor='c', maxw=960)
    pill(d, CW_ / 2, y + 50, 'WhatsApp  11 7661-4459', font('black', 56), bgc=(37, 211, 102), padx=40, pady=22, anchor='c')
    text_block(d, (CW_ / 2, y + 220), 'Link directo en nuestro perfil', font('bold', 40), fill=ORANGE, anchor='c', maxw=960)
    footer(im, 5, T); files.append(im)

    out = []
    for i, im in enumerate(files):
        p = f'{OUT}/2_martes_carrusel_talleres/{i+1}.jpg'; save_jpg(im, p); out.append(p)
    return out


# ---------------- Jueves: mono vs bi ----------------
def monobi():
    T = 5; files = []
    im = slide(); im = glow(im, 540, 1000, 450, RED, 55); d = ImageDraw.Draw(im)
    pill(d, 70, 120, 'GOL TREND · VOYAGE', font('black', 34), bgc=RED)
    y = headline(d, 220, ['¿Monoparábola', 'o biparábola?'], 104, accent=1)
    text_block(d, (70, y + 30), 'Mirá esto antes de comprar la óptica de tu auto.', font('semi', 46), fill=GREY, maxw=900)
    paste_card(im, photo('OP-1618-19', 3), (70, 700, 1010, 1150), fit='cover')
    footer(im, 1, T); files.append(im)

    im = slide(); d = ImageDraw.Draw(im)
    y = headline(d, 140, ['Se parecen mucho.', 'Pero no son iguales.'], 82, accent=1)
    y = text_block(d, (70, y + 50), 'El Gol Trend y el Voyage salieron con dos tipos de óptica delantera. Por fuera se ven casi idénticas, pero por dentro cambian el reflector, las lámparas y las fichas.',
                   font('semi', 46), fill=WHITE, maxw=940, spacing=1.3)
    y = text_block(d, (70, y + 40), 'Si comprás la que no corresponde, no la vas a poder colocar.', font('bold', 46), fill=ORANGE, maxw=940, spacing=1.3)
    paste_card(im, photo('OP-1618-19', 4), (70, 790, 1010, 1150), fit='cover')
    footer(im, 2, T); files.append(im)

    im = slide(); d = ImageDraw.Draw(im)
    y = headline(d, 110, ['Cómo saber', 'cuál tiene tu auto'], 80, accent=1)
    y = bullets(d, y + 60, [
        ('Monoparábola', 'Un solo reflector grande adentro: la misma lámpara hace luz baja y alta.'),
        ('Biparábola', 'Dos reflectores separados: uno para la baja y otro para la alta.'),
        ('¿No sabés cuál es?', 'No te compliques: mandanos una foto y te lo resolvemos nosotros.'),
    ], size=48, gap=44)
    paste_card(im, photo('OP-1618-19', 5), (70, 900, 1010, 1160), fit='cover')
    footer(im, 3, T); files.append(im)

    im = slide(); d = ImageDraw.Draw(im)
    y = headline(d, 110, ['Esta es la', 'monoparábola'], 84, accent=1)
    text_block(d, (70, y + 14), 'Kit x2 ópticas · Gol Trend / Voyage 2009 a 2012', font('bold', 40), fill=GREY, maxw=940)
    paste_card(im, photo('OP-1618-19', 6), (70, 470, 1010, 1130), pad=20)
    footer(im, 4, T); files.append(im)

    im = slide(); im = glow(im, CW_ // 2, 500, 450, RED, 55); d = ImageDraw.Draw(im)
    lg = logo_full(); lg = lg.resize((480, int(480 * lg.height / lg.width)), Image.LANCZOS)
    im.paste(lg, ((CW_ - lg.width) // 2, 90), lg)
    y = text_block(d, (CW_ / 2, 590), '¿No estás seguro?', font('black', 70), anchor='c', maxw=960)
    y = text_block(d, (CW_ / 2, y + 6), 'Mandanos una foto de tu óptica y te decimos cuál es antes de que compres.', font('semi', 44), fill=GREY, anchor='c', maxw=900, spacing=1.25)
    pill(d, CW_ / 2, y + 50, 'WhatsApp  11 7661-4459', font('black', 56), bgc=(37, 211, 102), padx=40, pady=22, anchor='c')
    text_block(d, (CW_ / 2, y + 220), 'Guardá este post para cuando lo necesites', font('bold', 38), fill=ORANGE, anchor='c', maxw=960)
    footer(im, 5, T); files.append(im)

    out = []
    for i, im in enumerate(files):
        p = f'{OUT}/4_jueves_carrusel_mono_bi/{i+1}.jpg'; save_jpg(im, p); out.append(p)
    return out


if __name__ == '__main__':
    a = talleres(); b = monobi()
    sheet = Image.new('RGB', (5 * 432, 2 * 540), 'white')
    for r, fs in enumerate([a, b]):
        for i, f in enumerate(fs):
            t = Image.open(f).resize((432, 540)); sheet.paste(t, (i * 432, r * 540))
    sheet.save(f'{ROOT}/review/carruseles.jpg', quality=85)
    print('ok')
