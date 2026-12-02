# -*- coding: utf-8 -*-
"""Единый набор интерфейсных ассетов: тёмные чернильные панели с рваным краем.

Без орнаментов и цветов: только серая гамма, фактура, тонкая кромка.
Запуск: python3 tools/gen_ui.py [имя_группы ...]
Группы: choice namebox slot slider scrollbar bar frame strips marks menu title
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from uilib import *

GAME = os.path.join(os.path.dirname(__file__), "..", "game")
S = 2


def path(*p):
    return os.path.join(GAME, *p)


# ------------------------------------------------------------------ маска
def edge(n, amp):
    """Неровность одной стороны: значения 0..~2*amp."""
    p = profile(n, amps=((max(60.0, n / 3.0), amp * 0.45), (max(30.0, n / 9.0), amp * 0.35),
                         (37.0, amp * 0.28), (13.0, amp * 0.22)),
                jitter=0.6, notches=max(0, n // 420), notch_depth=(amp * 0.6, amp * 1.6))
    lo = min(p)
    return [v - lo for v in p]


def ragged_mask(w, h, amp=3.0, sides=(1, 1, 1, 1)):
    """sides: (верх, право, низ, лево); 0 = край без неровности (до границы холста)."""
    m = 1.5
    tp, rp, bp, lp = (edge(w, amp), edge(h, amp), edge(w, amp), edge(h, amp))
    sx = lambda on, v: (m + v) if on else 0.0
    pts = []
    pts += [(x, sx(sides[0], tp[x])) for x in range(w)]
    pts += [(w - sx(sides[1], rp[y]), y) for y in range(h)]
    pts += [(x, h - sx(sides[2], bp[x])) for x in range(w - 1, -1, -1)]
    pts += [(sx(sides[3], lp[y]), y) for y in range(h - 1, -1, -1)]
    big = Image.new("L", (w * S, h * S), 0)
    ImageDraw.Draw(big).polygon([(x * S, y * S) for x, y in pts], fill=255)
    return big.resize((w, h), Image.LANCZOS)


def fade_ramp(w, h, x0, x1, left=False):
    """Горизонтальная маска 255 -> 0 между x0 и x1 (справа; left=True зеркально)."""
    vals = []
    for x in range(w):
        xx = (w - 1 - x) if left else x
        vals.append(int(255 * (1 - smoothstep(x0, x1, xx))))
    r = Image.new("L", (w, 1)); r.putdata(vals)
    return r.resize((w, h))


# ------------------------------------------------------------------ панель
def panel(w, h, top=(16, 16, 16), bot=(16, 16, 16), alpha=0.86, rim=GAA, rim_a=0.4, rim_w=3,
          amp=3.0, sides=(1, 1, 1, 1), fade=None, tex_k=0.20, shade=0.0, rim_bottom_a=None):
    mask = ragged_mask(w, h, amp, sides)
    tex = texture(w, h, streak=0.14, blot=0.35, grain=0.14, fibre=0.06)
    body = tint_texture(gradient_v(w, h, top, bot), tex, tex_k).convert("RGBA")
    body.putalpha(mask_scale(mask, alpha))
    img = Image.alpha_composite(new_layer((w, h)), body)
    # мягкое затемнение к краю: объём
    if shade:
        blurred = mask.filter(ImageFilter.GaussianBlur(max(3, min(w, h) // 12)))
        edge_dark = ImageChops.multiply(mask, ImageChops.invert(blurred))
        img = Image.alpha_composite(img, solid((w, h), BLACK, edge_dark, shade))
    # кромка
    if rim_a > 0:
        er = mask.filter(ImageFilter.MinFilter(2 * rim_w + 1))
        rm = ImageChops.subtract(mask, er)
        rm = ImageChops.multiply(rm, tex.point(lambda v: min(255, 120 + v // 2)))
        img = Image.alpha_composite(img, solid((w, h), rim, rm, rim_a))
        if rim_bottom_a:
            lo = ImageChops.subtract(mask, shift(mask, 0, -rim_w - 1))  # нижняя кромка гуще
            lo = ImageChops.multiply(lo, tex.point(lambda v: min(255, 150 + v // 3)))
            img = Image.alpha_composite(img, solid((w, h), rim, lo, rim_bottom_a))
    # зерно по яркости
    gr = white_noise(w, h).filter(ImageFilter.GaussianBlur(0.5))
    gd = gr.point(lambda v: (120 - v) * 2 if v < 120 else 0)
    img = Image.alpha_composite(img, solid((w, h), BLACK, ImageChops.multiply(gd, mask), 0.22))
    gl = gr.point(lambda v: max(0, v - 150) * 2)
    img = Image.alpha_composite(img, solid((w, h), GAA, ImageChops.multiply(gl, mask), 0.05))
    if fade:
        a = ImageChops.multiply(img.getchannel("A"), fade_ramp(w, h, *fade))
        img.putalpha(a)
    return img


def save(img, *p):
    f = path(*p)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    img.save(f, optimize=True)
    print("saved", os.path.relpath(f, GAME), img.size)


def size_of(*p):
    return Image.open(path(*p)).size


# ------------------------------------------------------------------ состояния
# (верх тела, низ тела, непрозрачность, цвет кромки, прозрачность кромки)
CH = {
    "idle":           ((14, 14, 14), (24, 24, 24), 0.86, GAA, 0.35),
    "hover":          ((52, 52, 52), (70, 70, 70), 0.94, WHITE, 0.90),
    "selected_idle":  ((38, 38, 38), (50, 50, 50), 0.90, GC4, 0.65),
    "selected_hover": ((52, 52, 52), (70, 70, 70), 0.94, WHITE, 0.90),
    "insensitive":    ((14, 14, 14), (20, 20, 20), 0.45, G88, 0.15),
}


def gen_choice():
    for d, h in (("button", 120), ("phone/button", 105)):
        for st, (t, b, al, rc, ra) in CH.items():
            f = os.path.join("gui", d, "choice_%s_background.png" % st)
            if not os.path.exists(path(f)) and d != "button":
                continue
            img = panel(2370, h, t, b, al, rc, ra, rim_w=3, amp=2.6, shade=0.18)
            save(img, f)


def gen_namebox():
    img = panel(900, 108, (8, 8, 8), (20, 20, 20), 0.97, GC4, 0.30, rim_w=3, amp=2.4,
                rim_bottom_a=0.95)
    save(img, "gui", "namebox.png")


SLOT = {
    "idle":  ((18, 18, 18), (30, 30, 30), 0.80, GAA, 0.30),
    "hover": ((46, 46, 46), (62, 62, 62), 0.92, WHITE, 0.85),
}


def gen_slot():
    for d in ("button", "phone/button"):
        for st, (t, b, al, rc, ra) in SLOT.items():
            f = os.path.join("gui", d, "slot_%s_background.png" % st)
            if os.path.exists(path(f)):
                w, h = size_of(f)
                save(panel(w, h, t, b, al, rc, ra, rim_w=3, amp=3.0, shade=0.15), f)


def vert(img):
    return img.transpose(Image.ROTATE_90)


def gen_slider():
    for d in ("slider", "phone/slider"):
        for st in ("idle", "hover"):
            hov = st == "hover"
            bar = ("%s" % st)
            fh = os.path.join("gui", d, "horizontal_%s_bar.png" % st)
            if not os.path.exists(path(fh)):
                continue
            w, h = size_of(fh)
            t, b, al, rc, ra = ((40, 40, 40), (54, 54, 54), 0.94, WHITE, 0.70) if hov else \
                               ((38, 38, 38), (52, 52, 52), 0.95, GAA, 0.55)
            hb = panel(w, h, t, b, al, rc, ra, rim_w=2, amp=2.2)
            save(hb, fh)
            vw, vh = size_of("gui", d, "vertical_%s_bar.png" % st)
            save(vert(panel(vh, vw, t, b, al, rc, ra, rim_w=2, amp=2.2)), "gui", d, "vertical_%s_bar.png" % st)
            tw, th = size_of("gui", d, "horizontal_%s_thumb.png" % st)
            tt, tb_ = ((235, 235, 235), (200, 200, 200)) if hov else ((190, 190, 190), (150, 150, 150))
            save(panel(tw, th, tt, tb_, 1.0, WHITE, 0.0, amp=1.0, tex_k=0.08), "gui", d, "horizontal_%s_thumb.png" % st)
            vtw, vth = size_of("gui", d, "vertical_%s_thumb.png" % st)
            save(vert(panel(vth, vtw, tt, tb_, 1.0, WHITE, 0.0, amp=1.0, tex_k=0.08)), "gui", d, "vertical_%s_thumb.png" % st)


def gen_scrollbar():
    for d in ("scrollbar", "phone/scrollbar"):
        for st in ("idle", "hover"):
            hov = st == "hover"
            for orient in ("horizontal", "vertical"):
                for part in ("bar", "thumb"):
                    f = os.path.join("gui", d, "%s_%s_%s.png" % (orient, st, part))
                    if not os.path.exists(path(f)):
                        continue
                    w, h = size_of(f)
                    lw, lh = (w, h) if orient == "horizontal" else (h, w)
                    if part == "bar":
                        t, b, al, rc, ra = ((34, 34, 34), (46, 46, 46), 0.9, GAA, 0.4) if not hov else \
                                           ((34, 34, 34), (46, 46, 46), 0.92, GAA, 0.4)
                        img = panel(lw, lh, t, b, al, rc, ra, rim_w=2, amp=1.6)
                    else:
                        tt, tb_ = ((230, 230, 230), (200, 200, 200)) if hov else ((170, 170, 170), (140, 140, 140))
                        img = panel(lw, lh, tt, tb_, 1.0, WHITE, 0.0, amp=1.4, tex_k=0.08)
                    save(img if orient == "horizontal" else vert(img), f)


def gen_bar():
    for d in ("bar", "phone/bar"):
        for fn, filled in (("left", True), ("bottom", True), ("right", False), ("top", False)):
            f = os.path.join("gui", d, fn + ".png")
            if not os.path.exists(path(f)):
                continue
            w, h = size_of(f)
            horizontal = w > h
            lw, lh = (w, h) if horizontal else (h, w)
            t, b = ((150, 150, 150), (120, 120, 120)) if filled else ((30, 30, 30), (42, 42, 42))
            img = panel(lw, lh, t, b, 1.0, GC4, 0.3 if filled else 0.2, rim_w=2, amp=1.8, tex_k=0.1)
            save(img if horizontal else vert(img), f)


def gen_frame():
    save(panel(1800, 750, (10, 10, 10), (22, 22, 22), 0.95, GAA, 0.55, rim_w=3, amp=3.0, shade=0.25),
         "gui", "frame.png")


def gen_strips():
    """Индикаторы пропуска и уведомления: полоса с затуханием вправо."""
    save(panel(720, 129, (8, 8, 8), (20, 20, 20), 0.95, GC4, 0.5, rim_w=3, amp=2.2, sides=(1, 0, 1, 0),
               fade=(480, 719)), "gui", "skip.png")
    save(panel(2766, 129, (8, 8, 8), (20, 20, 20), 0.95, GC4, 0.5, rim_w=3, amp=2.2, sides=(1, 0, 1, 0),
               fade=(2500, 2765)), "gui", "notify.png")


def gen_marks():
    """Отметка выбранного пункта (радио/чекбокс): узкая рваная вертикальная полоса."""
    for d, h in (("button", 99), ("phone/button", 129)):
        for nm in ("check", "radio"):
            f = os.path.join("gui", d, nm + "_selected_foreground.png")
            if not os.path.exists(path(f)):
                continue
            w, hh = size_of(f)
            base = Image.new("RGBA", (w, hh), (0, 0, 0, 0))
            bar = panel(15, hh - 24, (210, 210, 210), (170, 170, 170), 1.0, WHITE, 0.0, amp=1.0, tex_k=0.08)
            base.alpha_composite(bar, (9, 12))
            save(base, f)


def gen_menu():
    """Фон игрового меню и разделитель под навигацией."""
    W, H = 3840, 2160
    tex = texture(W // 4, H // 4, streak=0.10, blot=0.50, grain=0.04, fibre=0.04).resize((W, H), Image.BICUBIC)
    base = tint_texture(gradient_v(W, H, (50, 50, 50), (36, 36, 36)), tex, 0.28)
    save(base.convert("RGBA"), "gui", "game_menu.png")
    save(base.convert("RGBA"), "gui", "main_menu.png")
    # оверлей: затемнение + рваная линия-разделитель
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 170))
    ln_h = 2070 - 360
    line = ragged_line(10, ln_h, amp=1.6)
    layer = solid((10, ln_h), GC4, mask_scale(line, 0.9))
    ov.alpha_composite(layer, (833, 360))
    save(ov, "gui", "overlay", "game_menu.png")


def ragged_line(w, h, amp=1.6, fade_ends=(True, True)):
    """Вертикальная кисть шириной ~4 px с неровными краями (маска L w x h)."""
    lp = edge(h, amp)
    big = Image.new("L", (w * S, h * S), 0)
    d = ImageDraw.Draw(big)
    pts_l = [(((w - 4) / 2.0 + lp[y] * 0.5) * S, y * S) for y in range(h)]
    pts_r = [(((w + 4) / 2.0 + lp[(y * 7) % h] * 0.5) * S, y * S) for y in range(h - 1, -1, -1)]
    d.polygon(pts_l + pts_r, fill=255)
    m = big.resize((w, h), Image.LANCZOS)
    # затухание к концам
    n = min(160, h // 2)
    top = Image.linear_gradient("L").resize((w, n))
    ramp = Image.new("L", (w, h), 255)
    if fade_ends[0]:
        ramp.paste(top, (0, 0))
    if fade_ends[1]:
        ramp.paste(top.transpose(Image.FLIP_TOP_BOTTOM), (0, h - n))
    return ImageChops.multiply(m, ramp)


def gen_title():
    """Линия под названием игры (1200x8): мазок, затухающий вправо."""
    m = ragged_line(8, 1200, amp=0.8, fade_ends=(False, True)).transpose(Image.ROTATE_90)
    save(solid((1200, 8), GC4, mask_scale(m, 0.95)), "images", "fx", "title_line.png")


GROUPS = dict(choice=gen_choice, namebox=gen_namebox, slot=gen_slot, slider=gen_slider,
              scrollbar=gen_scrollbar, bar=gen_bar, frame=gen_frame, strips=gen_strips,
              marks=gen_marks, menu=gen_menu, title=gen_title)

if __name__ == "__main__":
    which = sys.argv[1:] or list(GROUPS)
    for g in which:
        GROUPS[g]()
