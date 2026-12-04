"""Faros Oeste — helpers de diseño para piezas de Instagram."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import subprocess, math, os

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(ROOT)
NAVY = (28, 38, 50)
NAVY2 = (17, 24, 33)
RED = (226, 40, 44)
ORANGE = (238, 86, 38)
WHITE = (255, 255, 255)
GREY = (176, 186, 198)
F = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'fonts') + '/'


def font(w, size):
    names = {'black': 'InterDisplay-Black.otf', 'xbold': 'InterDisplay-ExtraBold.otf',
             'bold': 'InterDisplay-Bold.otf', 'semi': 'Inter-SemiBold.otf', 'med': 'Inter-Medium.otf'}
    return ImageFont.truetype(F + names[w], size)


def photo(code, n):
    return Image.open(f'{REPO}/fotos/{code}/{n}.jpg').convert('RGB')


def _keyed(box):
    import numpy as np
    im = Image.open(f'{REPO}/brand/logo_limpio.jpg').convert('RGB').crop(box)
    a = np.asarray(im).astype(float)
    bgc = np.median(np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3)]), 0)
    dist = np.sqrt(((a - bgc) ** 2).sum(2))
    alpha = np.clip((dist - 6) * 8, 0, 255).astype('uint8')
    out = im.convert('RGBA'); out.putalpha(Image.fromarray(alpha))
    return out

_logo = None
def logo_full():
    global _logo
    if _logo is None:
        _logo = _keyed((380, 330, 1480, 1250))
    return _logo


def logo_icon():
    return _keyed((490, 355, 1480, 835))


def bg(w, h):
    """Fondo navy con gradiente vertical sutil y un halo rojo."""
    im = Image.new('RGB', (w, h), NAVY)
    px = im.load()
    for y in range(h):
        t = y / h
        c = tuple(int(NAVY[i] * (1 - t) + NAVY2[i] * t) for i in range(3))
        for x in range(w):
            px[x, y] = c
    return im


def glow(im, cx, cy, r, color=RED, alpha=70):
    g = Image.new('L', im.size, 0)
    ImageDraw.Draw(g).ellipse((cx - r, cy - r, cx + r, cy + r), fill=alpha)
    g = g.filter(ImageFilter.GaussianBlur(r / 2))
    layer = Image.new('RGB', im.size, color)
    return Image.composite(layer, im, g)


def wrap(draw, text, fnt, maxw):
    words, lines, cur = text.split(), [], ''
    for wd in words:
        t = (cur + ' ' + wd).strip()
        if draw.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = wd
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, xy, text, fnt, fill=WHITE, maxw=900, spacing=1.12, anchor='l'):
    """Dibuja texto con salto de línea automático. '\n' fuerza salto. Devuelve y final."""
    x, y = xy
    for para in text.split('\n'):
        for line in wrap(draw, para, fnt, maxw):
            if anchor == 'c':
                lx = x - draw.textlength(line, font=fnt) / 2
            else:
                lx = x
            draw.text((lx, y), line, font=fnt, fill=fill)
            y += int(fnt.size * spacing)
    return y


def rich_line(draw, x, y, parts, fnt, anchor='l'):
    """parts = [(texto, color), ...] en una misma línea."""
    total = sum(draw.textlength(t, font=fnt) for t, _ in parts)
    if anchor == 'c':
        x = x - total / 2
    for t, c in parts:
        draw.text((x, y), t, font=fnt, fill=c)
        x += draw.textlength(t, font=fnt)


def card(img, w, h, radius=36, pad=0, bgc=(244, 245, 247), fit='contain'):
    """Foto de producto dentro de una tarjeta clara con bordes redondeados."""
    c = Image.new('RGB', (w, h), bgc)
    p = img.copy()
    if fit == 'contain':
        p.thumbnail((w - 2 * pad, h - 2 * pad), Image.LANCZOS)
        if p.width < w - 2 * pad and p.height < h - 2 * pad:
            s = min((w - 2 * pad) / p.width, (h - 2 * pad) / p.height)
            p = p.resize((int(p.width * s), int(p.height * s)), Image.LANCZOS)
        c.paste(p, ((w - p.width) // 2, (h - p.height) // 2))
    else:
        c = ImageOps.fit(p, (w, h), Image.LANCZOS)
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=255)
    return c, m


def pill(draw, x, y, text, fnt, fg=WHITE, bgc=RED, padx=28, pady=14, anchor='l'):
    tw = draw.textlength(text, font=fnt)
    h = fnt.size + 2 * pady
    if anchor == 'c':
        x = x - (tw + 2 * padx) / 2
    draw.rounded_rectangle((x, y, x + tw + 2 * padx, y + h), h // 2, fill=bgc)
    draw.text((x + padx, y + pady - fnt.size * 0.08), text, font=fnt, fill=fg)
    return x + tw + 2 * padx, y + h


def brand_bar(im, y=None, small=False):
    """Logo chico + @farosoeste."""
    d = ImageDraw.Draw(im)
    ic = logo_icon()
    hh = 70 if small else 84
    ic = ic.resize((int(ic.width * hh / ic.height), hh), Image.LANCZOS)
    y = 70 if y is None else y
    im.paste(ic, (60, y), ic)
    d.text((60 + ic.width + 18, y + hh / 2 - 22), 'FAROS', font=font('black', 34), fill=WHITE)
    d.text((60 + ic.width + 18 + d.textlength('FAROS ', font=font('black', 34)), y + hh / 2 - 22), 'OESTE',
           font=font('black', 34), fill=ORANGE)


def save_jpg(im, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.convert('RGB').save(path, 'JPEG', quality=92, optimize=True)


# ---------- Video ----------
W, H, FPS = 1080, 1920, 30


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


class Reel:
    def __init__(self, path):
        self.path = path
        self.scenes = []

    def add(self, render, secs):
        """render(t_seconds, progress0to1) -> PIL Image WxH."""
        self.scenes.append((render, secs))

    def build(self, audio=None, xfade=0.3):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
               '-r', str(FPS), '-i', '-']
        if audio:
            xf_ = int(xfade * FPS)
            total = (sum(int(s * FPS) for _, s in self.scenes) - xf_ * (len(self.scenes) - 1)) / FPS
            cmd += ['-i', audio, '-t', f'{total:.2f}', '-af', f'afade=t=out:st={total-1.2:.2f}:d=1.2',
                    '-c:a', 'aac', '-b:a', '160k']
        cmd += ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                '-movflags', '+faststart', self.path]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        xf = int(xfade * FPS)
        prev_tail = None
        for si, (render, secs) in enumerate(self.scenes):
            n = int(secs * FPS)
            for i in range(n):
                fr = render(i / FPS, i / max(1, n - 1))
                if prev_tail is not None and i < xf:
                    fr = Image.blend(prev_tail[i], fr, (i + 1) / (xf + 1))
                if si < len(self.scenes) - 1 and i >= n - xf:
                    # guardamos la cola para el fundido, no la escribimos
                    if i == n - xf:
                        tail = []
                    tail.append(fr)
                    continue
                p.stdin.write(fr.convert('RGB').tobytes())
            prev_tail = tail if si < len(self.scenes) - 1 else None
        p.stdin.close(); p.wait()
        return self.path
