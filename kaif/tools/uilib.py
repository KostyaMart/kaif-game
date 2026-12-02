# -*- coding: utf-8 -*-
"""Общие процедурные примитивы для рисованного интерфейса (только Pillow)."""
import math
import random
from PIL import Image, ImageDraw, ImageFilter, ImageChops

ACC = (196, 196, 196)
HOV = (255, 255, 255)
WHITE = (255, 255, 255)
G88 = (136, 136, 136)
GAA = (170, 170, 170)
GC4 = (196, 196, 196)
GD4 = (212, 212, 212)
BLACK = (0, 0, 0)

rnd = random.Random(20240611)


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / float(b - a)))
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- шум
def white_noise(w, h):
    return Image.frombytes("L", (w, h), rnd.randbytes(w * h))


def soft_noise(w, h, cx, cy=None):
    """Размытый шум с ячейкой cx x cy, среднее около 128, заметно ниже контраст."""
    cy = cy or cx
    sw, sh = max(2, w // cx + 3), max(2, h // cy + 3)
    n = white_noise(sw, sh).resize((sw * cx, sh * cy), Image.BICUBIC)
    n = n.crop((0, 0, w, h))
    return n


def contrast(img, k):
    """Сжимает отклонение от 128 в k раз."""
    return img.point(lambda v: int(128 + (v - 128) * k))


def add_signed(base, noise, k=1.0):
    """base + (noise-128)*k, всё L."""
    n = contrast(noise, k)
    return ImageChops.add(base, n, 1.0, -128)


def texture(w, h, streak=0.35, blot=0.25, grain=0.18, fibre=0.12):
    """Бумажно-чернильная фактура, L со средним 128."""
    t = Image.new("L", (w, h), 128)
    t = add_signed(t, soft_noise(w, h, 90, 60), blot)
    t = add_signed(t, soft_noise(w, h, 28, 20), blot * 0.7)
    # сухая кисть: длинные горизонтальные мазки
    t = add_signed(t, soft_noise(w, h, 260, 3), streak)
    t = add_signed(t, soft_noise(w, h, 90, 2), streak * 0.6)
    # волокна
    t = add_signed(t, soft_noise(w, h, 14, 1), fibre)
    # зерно
    t = add_signed(t, white_noise(w, h).filter(ImageFilter.GaussianBlur(0.6)), grain * 2.2)
    return t


def gradient_v(w, h, top, bottom):
    """RGB-вертикальный градиент."""
    g = Image.linear_gradient("L").resize((w, h), Image.BICUBIC)
    chans = []
    for i in range(3):
        lo, hi = top[i], bottom[i]
        chans.append(g.point(lambda v, lo=lo, hi=hi: int(lo + (hi - lo) * v / 255.0)))
    return Image.merge("RGB", chans)


def tint_texture(rgb, tex, k):
    """Накладывает фактуру на RGB: значения +-k."""
    chans = []
    for c in rgb.split():
        chans.append(ImageChops.add(c, tex.point(lambda v: int((v - 128) * k + 128)), 1.0, -128))
    return Image.merge("RGB", chans)


# ---------------------------------------------------------------- линия края
def profile(n, amps=((1100, 5.0), (330, 4.0), (110, 2.6), (37, 1.6)), jitter=0.8, notches=0, notch_depth=(5, 11)):
    p = [0.0] * n
    for wl, amp in amps:
        ph = rnd.uniform(0, math.tau)
        ph2 = rnd.uniform(0, math.tau)
        for x in range(n):
            p[x] += amp * 0.65 * math.sin(math.tau * x / wl + ph) + amp * 0.35 * math.sin(math.tau * x / (wl * 0.61) + ph2)
    j = [rnd.uniform(-1, 1) * jitter for _ in range(n)]
    for _ in range(2):
        j = [(j[max(0, i - 1)] + 2 * j[i] + j[min(n - 1, i + 1)]) / 4 for i in range(n)]
    p = [p[i] + j[i] * 1.8 for i in range(n)]
    for _ in range(notches):
        c = rnd.randrange(n)
        wid = rnd.randint(14, 48)
        d = rnd.uniform(*notch_depth)
        for x in range(max(0, c - wid), min(n, c + wid)):
            p[x] += d * (1 - abs(x - c) / float(wid)) ** 1.5
    return p


def smooth_profile(n):
    return profile(n, amps=((1300, 4.5), (420, 2.6)), jitter=0.0)


# ---------------------------------------------------------------- рисование
def new_layer(size):
    return Image.new("RGBA", size, (0, 0, 0, 0))


def solid(size, color, mask, opacity=1.0):
    l = Image.new("RGBA", size, tuple(color) + (255,))
    if opacity != 1.0:
        mask = mask.point(lambda v: int(v * opacity))
    l.putalpha(mask)
    return l


def mask_scale(mask, k):
    return mask.point(lambda v: min(255, int(v * k)))


def shift(img, dx, dy, fill=0):
    out = Image.new(img.mode, img.size, fill)
    out.paste(img, (dx, dy))
    return out


def stroke(draw, pts, w0, w1=None, fill=255, wfun=None):
    """Мазок по ломаной со сменой толщины: штамп кругов."""
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        t = i / float(max(1, n - 1))
        w = wfun(t) if wfun else (w0 + ((w1 if w1 is not None else w0) - w0) * t)
        r = max(0.5, w / 2.0)
        draw.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def line_pts(x0, y0, x1, y1, step=1.0):
    d = math.hypot(x1 - x0, y1 - y0)
    n = max(2, int(d / step))
    return [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n + 1)]


def diamond(draw, cx, cy, r, fill=255, outline=None, width=1):
    pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
    draw.polygon(pts, fill=fill, outline=outline)


def teardrop(cx, cy, length, width, ang):
    """Лист: острый нос, круглое основание. Возвращает полигон."""
    pts = []
    n = 40
    for i in range(n):
        ph = math.tau * i / n
        x = length * 0.5 * math.cos(ph)
        y = width * 0.5 * math.sin(ph) * (0.55 + 0.45 * math.cos(ph))
        x += length * 0.5
        pts.append((x, y))
    ca, sa = math.cos(ang), math.sin(ang)
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]


def spiral_pts(cx, cy, r0, turns, step=1.0, ccw_up=True):
    """Спираль, начинающаяся внизу круга (касательная вправо), закручивается вверх."""
    tmax = math.tau * turns
    pts = []
    th = 0.0
    while th < tmax:
        r = r0 * (1 - th / tmax) ** 0.85
        pts.append((cx + r * math.sin(th), cy + r * math.cos(th)))
        th += step / max(r, 3.0)
    return pts


def flourish_half(L=240, r0=46, turns=1.55, S=1):
    """Половина «S»-завитка: линия вправо от центра и спираль на конце. Координаты локальные."""
    pts = []
    n = int(L * S)
    for i in range(n + 1):
        t = i / float(n)
        x = t * L
        y = 12 * math.sin(math.pi * t * 1.0) * (1 - t) - 4 * t
        pts.append((x * S, y * S))
    ex, ey = pts[-1][0] / S, pts[-1][1] / S
    sp = spiral_pts(ex, ey - r0, r0, turns, step=1.0 / S)
    pts += [(x * S, y * S) for x, y in sp]
    return pts, len(sp), (ex, ey - r0, r0)
