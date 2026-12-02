# -*- coding: utf-8 -*-
"""Нижняя панель диалога gui/textbox.png (3840x690): многослойная чернильная панель."""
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

# ---------- линии, засечки, орнамент (суперсэмплинг)
BW, BH = W * S, H * S
orn_g = Image.new("L", (BW, BH), 0)       # серые штрихи
orn_g2 = Image.new("L", (BW, BH), 0)      # приглушённые штрихи
orn_a = Image.new("L", (BW, BH), 0)       # акцент
orn_w = Image.new("L", (BW, BH), 0)       # белые блики
dg, dg2, da, dw = (ImageDraw.Draw(i) for i in (orn_g, orn_g2, orn_a, orn_w))
c_g = Image.new("L", (BW, BH), 0); c_g2 = Image.new("L", (BW, BH), 0); c_a = Image.new("L", (BW, BH), 0)
cg, cg2, ca = ImageDraw.Draw(c_g), ImageDraw.Draw(c_g2), ImageDraw.Draw(c_a)

def P(x, y):
    return (x * S, y * S)

# двойная линия вдоль верха, следует мягкой волне края
LX0, LX1 = 300, W - 300
for off, wd, dr in ((30, 3.0, cg), (42, 1.6, cg2)):
    pts = [P(x, Y0 + off + p_calm[x] * 0.9) for x in range(LX0, LX1)]
    stroke(dr, pts, wd * S)
# разрыв линий под орнаментом по центру
gap = 150
cxm = W // 2
for dr in (cg, cg2):
    dr.rectangle((P(cxm - gap, Y0 + 20) + P(cxm + gap, Y0 + 56)), fill=0)
# центральная виньетка: ромб-акцент, два малых ромба, засечки
yc = Y0 + 36 + p_calm[cxm] * 0.9
diamond(ca, *P(cxm, yc), 13 * S)
diamond(cg, *P(cxm, yc), 22 * S)
diamond(ca, *P(cxm, yc), 13 * S)
cg.polygon([P(cxm - 5, yc), P(cxm, yc - 6), P(cxm + 5, yc), P(cxm, yc + 6)], fill=0)
for sgn in (-1, 1):
    diamond(cg, *P(cxm + sgn * 62, yc), 6 * S)
    diamond(cg2, *P(cxm + sgn * 98, yc), 4 * S)
    stroke(cg, [P(cxm + sgn * (78 + i), yc) for i in range(0, 60)], 2.4 * S, 1.0 * S)
    for k in range(3):
        stroke(cg2, [P(cxm + sgn * (150 + 18 * k), yc - 8 + j) for j in range(16)], 1.8 * S)

# уголки (двойные «скобки») по четырём углам внутреннего поля
def bracket(x, y, sx, sy, long=130, inner=60):
    for off, wd, dr in ((0, 3.4, dg), (12, 1.8, dg2)):
        stroke(dr, [P(x + sx * (off + i), y + sy * off) for i in range(long - off)], wd * S, wd * S * 0.5)
        stroke(dr, [P(x + sx * off, y + sy * (off + i)) for i in range(long - off - 30)], wd * S, wd * S * 0.5)
    diamond(da, *P(x + sx * 28, y + sy * 28), 6 * S)
    dg.ellipse((P(x - 6, y - 6) + P(x + 6, y + 6)), fill=255)

bracket(LX0 - 70, Y0 + 30, 1, 1)
bracket(LX1 + 70, Y0 + 30, -1, 1)
bracket(LX0 - 70, H - 42, 1, -1, long=100)
bracket(LX1 + 70, H - 42, -1, -1, long=100)

# ---- завитки (S-виньетка) слева; справа зеркалим
def draw_flourish(cx, cy, L=250, r0=46):
    pts, nsp, (scx, scy, sr) = flourish_half(L, r0, 1.6, S)
    total = len(pts)
    def wf(t):
        return (1.5 + 9.0 * math.sin(math.pi * min(1, t * 1.0 + 0.04)) ** 1.3) * 0.62 * S if t < 0.62 else \
               (7.2 * (1 - (t - 0.62) / 0.38) ** 0.8 + 1.4) * 0.62 * S
    for rot in (0, 1):
        sgn = -1 if rot else 1
        P2 = [(cx + sgn * x, cy + sgn * y) for x, y in pts]
        P2 = [(x if True else x, y) for x, y in P2]
        # P2 в координатах суперсэмпла: смещаем центр
        P2 = [(cx * S + sgn * x, cy * S + sgn * y) for x, y in pts]
        stroke(dg, P2, 0, wfun=wf)
        # капля на конце завитка
        tx, ty = P2[-1]
        dg.ellipse((tx - 4.5 * S, ty - 4.5 * S, tx + 4.5 * S, ty + 4.5 * S), fill=255)
        # листья вдоль линии
        for k, (u, side, ln) in enumerate(((0.22, -1, 46), (0.42, 1, 34), (0.58, -1, 26))):
            i = int(u * L * S)
            bx, by = P2[i]
            ang = math.atan2(P2[min(total - 1, i + 6)][1] - P2[i][1], P2[min(total - 1, i + 6)][0] - P2[i][0])
            ang += sgn * side * 0.8 * (1 if rot == 0 else 1)
            dg2.polygon(teardrop(bx, by, ln * S, ln * 0.42 * S, ang), fill=255)
    # центр: ромб + кольцо
    diamond(dg, cx * S, cy * S, 26 * S)
    diamond(da, cx * S, cy * S, 17 * S)
    diamond(dg, cx * S, cy * S, 8 * S, fill=0)
    diamond(da, cx * S, cy * S, 9 * S)
    for sgn in (-1, 1):
        dg2.ellipse(((cx + sgn * 44) * S - 4 * S, cy * S - 4 * S, (cx + sgn * 44) * S + 4 * S, cy * S + 4 * S), fill=255)

FY = Y0 + 300
draw_flourish(425, FY)

# засечки-«линейка» вдоль левой границы текста
TX = 742
for i, y in enumerate(range(Y0 + 120, H - 40, 17)):
    ln = (26 if i % 4 == 0 else (14 if i % 2 == 0 else 8))
    dr = dg if i % 4 == 0 else dg2
    stroke(dr, [P(TX - j, y) for j in range(ln)], 2.0 * S)
# левая вертикальная направляющая
stroke(dg2, [P(TX + 1, y) for y in range(Y0 + 110, H - 36)], 1.6 * S)

# мелкие точки-капли
for _ in range(70):
    x = rnd.choice([rnd.randint(180, 780), rnd.randint(W - 780, W - 180)])
    y = rnd.randint(Y0 + 70, H - 20)
    r = rnd.uniform(0.8, 2.6) * S
    dg2.ellipse((x * S - r, y * S - r, x * S + r, y * S + r), fill=255)

# зеркало левых элементов на правую сторону (кроме центрального и линейки справа)
def mirror_half(im, keep_center=True):
    m = im.transpose(Image.FLIP_LEFT_RIGHT)
    # левая половина исходного + зеркальная
    out = im.copy()
    half = BW // 2
    right = m.crop((half, 0, BW, BH))
    out.paste(right, (half, 0))
    return out

# левая часть (x < W/2 - 600) отражается; центр остаётся прежним
def mirror_sides(im):
    lim = BW // 2 - 600 * S
    m = im.transpose(Image.FLIP_LEFT_RIGHT)
    out = im.copy()
    out.paste(m.crop((BW - lim, 0, BW, BH)).transpose(Image.FLIP_LEFT_RIGHT).transpose(Image.FLIP_LEFT_RIGHT), (BW - lim, 0))
    return out

orn_masks = {}
for name, im, cim in (("g", orn_g, c_g), ("g2", orn_g2, c_g2), ("a", orn_a, c_a)):
    left = im.crop((0, 0, 1150 * S, BH))
    ml = left.transpose(Image.FLIP_LEFT_RIGHT)
    im.paste(ImageChops.lighter(im.crop((BW - 1150 * S, 0, BW, BH)), ml), (BW - 1150 * S, 0))
    orn_masks[name] = ImageChops.lighter(im, cim).resize(SZ, Image.LANCZOS)

mg, mg2, ma = orn_masks["g"], orn_masks["g2"], orn_masks["a"]
clip = mask_scale(mask_main, 1.0)
img = Image.alpha_composite(img, solid(SZ, BLACK, ImageChops.multiply(ImageChops.offset(mg, 0, 3), clip), 0.55))
img = Image.alpha_composite(img, solid(SZ, G88, ImageChops.multiply(mg2, clip), 0.62))
img = Image.alpha_composite(img, solid(SZ, GC4, ImageChops.multiply(mg, clip), 0.80))
img = Image.alpha_composite(img, solid(SZ, ACC, ImageChops.multiply(ma, clip), 0.95))
# тонкий светлый блик на акцентных ромбах
img = Image.alpha_composite(img, solid(SZ, HOV, ImageChops.multiply(ma.filter(ImageFilter.MinFilter(5)), clip), 0.5))

# ---------- крупные призрачные дуги по низу углов (глубина, силуэтный орнамент)
ghost = Image.new("L", (BW, BH), 0)
dgh = ImageDraw.Draw(ghost)
for cxg, sgn in ((0, 1), (W, -1)):
    for r in (240, 300, 360, 430):
        dgh.arc(((cxg - r) * S, (H + 20 - r) * S, (cxg + r) * S, (H + 20 + r) * S), 180, 360, fill=255, width=3 * S)
    for r in (270, 330, 395):
        for a in range(180, 360, 6):
            ang = math.radians(a)
            x = cxg + r * math.cos(ang); y = H + 20 + r * math.sin(ang)
            dgh.ellipse(((x - 3) * S, (y - 3) * S, (x + 3) * S, (y + 3) * S), fill=255)
ghost = ghost.resize(SZ, Image.LANCZOS)
img = Image.alpha_composite(img, solid(SZ, GAA, ImageChops.multiply(ghost, clip), 0.10))

# ---------- брызги туши над краем
splat = Image.new("L", (BW, BH), 0)
ds = ImageDraw.Draw(splat)
for _ in range(34):
    x = rnd.choice([rnd.randint(280, 900), rnd.randint(W - 900, W - 280), rnd.randint(900, W - 900)])
    y = Y0 + p_main[x] - rnd.uniform(6, 34)
    r = rnd.uniform(1.2, 4.2) * S
    ds.ellipse((x * S - r, y * S - r * 0.8, x * S + r, y * S + r * 0.8), fill=255)
splat = splat.resize(SZ, Image.LANCZOS)
img = Image.alpha_composite(img, solid(SZ, (8, 10, 11), splat, 0.85))

# ---------- финальное зерно по всей панели (только яркость, цвета не меняем)
gr = white_noise(W, H).filter(ImageFilter.GaussianBlur(0.5))
gr_dark = gr.point(lambda v: max(0, 120 - v) * 2 if v < 120 else 0)
img = Image.alpha_composite(img, solid(SZ, BLACK, ImageChops.multiply(gr_dark, clip), 0.25))
gr_lt = gr.point(lambda v: max(0, v - 150) * 2)
img = Image.alpha_composite(img, solid(SZ, GAA, ImageChops.multiply(gr_lt, clip), 0.06))

img.save(OUT, optimize=True)
print("saved", OUT, img.size)
