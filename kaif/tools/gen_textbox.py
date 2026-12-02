# -*- coding: utf-8 -*-
"""Нижняя панель диалога gui/textbox.png (3840x690): чернильная панель без орнаментов."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from uilib import *

W, H = 3840, 690
Y0 = 135            # номинальный верх панели; SPRITE_BAR_Y = 2160 - H + Y0 + 0 = 1605 (+ неровность)
OUT = os.path.join(os.path.dirname(__file__), "..", "game", "gui", "textbox.png")
S = 2               # суперсэмплинг для масок и орнамента
SZ = (W, H)

# ---------- маска панели (рваный рисованный верх)
def edge_mask(profile_pts, y0, fade=True, side=300):
    big = Image.new("L", (W * S, H * S), 0)
    d = ImageDraw.Draw(big)
    pts = [(x * S, (y0 + profile_pts[x]) * S) for x in range(W)]
    pts += [(W * S, H * S), (0, H * S)]
    d.polygon(pts, fill=255)
    m = big.resize(SZ, Image.LANCZOS)
    if fade:
        ramp = Image.new("L", (W, 1))
        vals = []
        for x in range(W):
            e = min(x, W - 1 - x)
            vals.append(int(255 * smoothstep(0, side, e) ** 0.9))
        ramp.putdata(vals)
        ramp = ramp.resize(SZ)
        m = ImageChops.multiply(m, ramp)
    return m

p_main = profile(W, notches=14)
p_wash = profile(W, amps=((900, 7.0), (260, 5.5), (70, 3.4), (26, 2.0)), notches=22, notch_depth=(6, 16))
p_wash = [v - 17 for v in p_wash]
p_calm = smooth_profile(W)

mask_main = edge_mask(p_main, Y0)
mask_wash = edge_mask(p_wash, Y0, side=420)

img = new_layer(SZ)

# ---------- тени и мягкое свечение над краем
sh = shift(mask_main, 0, -16)
sh1 = sh.filter(ImageFilter.GaussianBlur(34))
sh2 = shift(mask_main, 0, -6).filter(ImageFilter.GaussianBlur(95))
img = Image.alpha_composite(img, solid(SZ, BLACK, sh2, 0.55))
img = Image.alpha_composite(img, solid(SZ, BLACK, sh1, 0.62))

# едва заметное холодное свечение над краем (акцент, очень дозированно)
glow = mask_main.filter(ImageFilter.GaussianBlur(26))
glow = ImageChops.subtract(glow, mask_main.point(lambda v: int(v * 0.0)))
gl_fade = Image.new("L", (W, 1))
gl_fade.putdata([int(255 * (0.35 + 0.65 * math.sin(math.pi * x / (W - 1)) ** 0.8)) for x in range(W)])
gl_fade = gl_fade.resize(SZ)
glow = ImageChops.multiply(shift(glow, 0, -10), gl_fade)
img = Image.alpha_composite(img, solid(SZ, ACC, glow, 0.13))

# ---------- верхний мазок-«размыв» (второй слой ткани над основным краем)
body_top, body_bot = (14, 14, 14), (36, 36, 36)
tex = texture(W, H, streak=0.16, blot=0.40, grain=0.16, fibre=0.08)
body = tint_texture(gradient_v(W, H, body_top, body_bot), tex, 0.20)
wash = tint_texture(gradient_v(W, H, (10, 10, 10), (23, 23, 23)), tex, 0.25)
img = Image.alpha_composite(img, solid(SZ, (0, 0, 0), mask_scale(mask_wash.filter(ImageFilter.GaussianBlur(1.5)), 0.30)))
wash_rgba = wash.convert("RGBA"); wash_rgba.putalpha(mask_scale(mask_wash, 0.55))
img = Image.alpha_composite(img, wash_rgba)

# ---------- основное тело
body_rgba = body.convert("RGBA")
alpha_grad = Image.linear_gradient("L").resize(SZ).point(lambda v: int(232 + 20 * v / 255.0))
body_rgba.putalpha(ImageChops.multiply(mask_main, alpha_grad))
img = Image.alpha_composite(img, body_rgba)

# внутренняя тень у верха: глубина
inner = ImageChops.subtract(mask_main, shift(mask_main, 0, 34).filter(ImageFilter.GaussianBlur(14)))
img = Image.alpha_composite(img, solid(SZ, BLACK, inner, 0.0))
top_shade = Image.linear_gradient("L").resize((W, 120)).point(lambda v: int(150 * (1 - v / 255.0) ** 1.6))
ts = Image.new("L", SZ, 0); ts.paste(top_shade, (0, Y0 - 10))
img = Image.alpha_composite(img, solid(SZ, BLACK, ImageChops.multiply(ts, mask_main), 0.55))

# мягкая подсветка внизу-по центру (глубина панели)
cx_glow = Image.new("L", SZ, 0)
dg = ImageDraw.Draw(cx_glow)
dg.ellipse((700, H - 140, W - 700, H + 260), fill=255)
cx_glow = cx_glow.filter(ImageFilter.GaussianBlur(120))
img = Image.alpha_composite(img, solid(SZ, GC4, ImageChops.multiply(cx_glow, mask_main), 0.045))

# ---------- кромка: чернильный контур и светлая «подсветка» бумаги
rim = ImageChops.subtract(mask_main, shift(mask_main, 0, 4))
rim = ImageChops.multiply(rim, tex.point(lambda v: min(255, 150 + v // 2)))
img = Image.alpha_composite(img, solid(SZ, GAA, rim, 0.75))
rim2 = ImageChops.subtract(shift(mask_main, 0, 4), shift(mask_main, 0, 9))
img = Image.alpha_composite(img, solid(SZ, BLACK, rim2, 0.55))

# ---------- орнамента нет: только фактура, кромка и брызги туши
BW, BH = W * S, H * S
clip = mask_scale(mask_main, 1.0)

# ---------- брызги туши над краем
splat = Image.new("L", (BW, BH), 0)
ds = ImageDraw.Draw(splat)
for _ in range(34):
    x = rnd.choice([rnd.randint(280, 900), rnd.randint(W - 900, W - 280), rnd.randint(900, W - 900)])
    y = Y0 + p_main[x] - rnd.uniform(6, 34)
    r = rnd.uniform(1.2, 4.2) * S
    ds.ellipse((x * S - r, y * S - r * 0.8, x * S + r, y * S + r * 0.8), fill=255)
splat = splat.resize(SZ, Image.LANCZOS)
img = Image.alpha_composite(img, solid(SZ, (8, 8, 8), splat, 0.85))

# ---------- финальное зерно по всей панели (только яркость, цвета не меняем)
gr = white_noise(W, H).filter(ImageFilter.GaussianBlur(0.5))
gr_dark = gr.point(lambda v: max(0, 120 - v) * 2 if v < 120 else 0)
img = Image.alpha_composite(img, solid(SZ, BLACK, ImageChops.multiply(gr_dark, clip), 0.25))
gr_lt = gr.point(lambda v: max(0, v - 150) * 2)
img = Image.alpha_composite(img, solid(SZ, GAA, ImageChops.multiply(gr_lt, clip), 0.06))

img.save(OUT, optimize=True)
print("saved", OUT, img.size)
