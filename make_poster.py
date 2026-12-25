#!/usr/bin/env python3
"""生成 DSH 圣诞海报：雪夜、彩灯、圣诞树、戴圣诞帽的 DeepSeek 鲸鱼。"""
import math, random, os, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "chrismas.png")
W, H = 1080, 1920
random.seed(20261225)
rng = np.random.default_rng(7)

# ---------------------------------------------------------------- 背景渐变
def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

top, mid, bot = (8, 18, 48), (26, 52, 108), (72, 104, 160)
arr = np.zeros((H, W, 3), dtype=np.float32)
for y in range(H):
    t = y / (H - 1)
    c = lerp(top, mid, t / 0.55) if t < 0.55 else lerp(mid, bot, (t - 0.55) / 0.45)
    arr[y, :, :] = c
img = Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")

# ---------------------------------------------------------------- 月亮
moon = Image.new("RGBA", (W, H), (0, 0, 0, 0))
md = ImageDraw.Draw(moon)
cx, cy, r = 820, 300, 96
for k in range(30, 0, -1):
    rr = r + k * 9
    md.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(255, 240, 200, int(4 + 10 * (1 - k / 30))))
md.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 246, 214, 255))
md.ellipse([cx - r * 0.55, cy - r * 0.6, cx - r * 0.1, cy - r * 0.15], fill=(246, 232, 190, 255))
md.ellipse([cx + r * 0.1, cy + r * 0.2, cx + r * 0.5, cy + r * 0.55], fill=(246, 232, 190, 255))
img = Image.alpha_composite(img, moon.filter(ImageFilter.GaussianBlur(2)))

# ---------------------------------------------------------------- 星星
stars = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sd = ImageDraw.Draw(stars)
for _ in range(260):
    x, y = random.randrange(W), random.randrange(0, int(H * 0.72))
    s = random.choice([1, 1, 1, 2, 2, 3])
    a = random.randint(90, 220)
    sd.ellipse([x, y, x + s, y + s], fill=(255, 255, 245, a))
img = Image.alpha_composite(img, stars)

# ---------------------------------------------------------------- 远山（雪）
def ridge(y0, amp, color, seed):
    rnd = random.Random(seed)
    pts = [(0, H)]
    x = 0
    ys = [y0]
    while x <= W:
        pts.append((x, y0 - rnd.uniform(0, amp)))
        x += rnd.randint(40, 90)
    pts += [(W, y0), (W, H)]
    return pts

far = ImageDraw.Draw(img)
far.polygon(ridge(H * 0.80, 110, (40, 62, 110), 11), fill=(34, 54, 98, 255))
far.polygon(ridge(H * 0.86, 70, (40, 62, 110), 23), fill=(22, 40, 80, 255))

# ---------------------------------------------------------------- 地面雪
gd = ImageDraw.Draw(img)
gd.rectangle([0, int(H * 0.90), W, H], fill=(232, 240, 252, 255))
gp = ridge(H * 0.905, 28, (255, 255, 255), 5)
gd.polygon(gp[:-2] + [(W, H), (0, H)], fill=(242, 248, 255, 255))

# ---------------------------------------------------------------- 圣诞树
def draw_tree(d, cx, base_y, hgt, wid, seed):
    rnd = random.Random(seed)
    # trunk
    d.rectangle([cx - wid * 0.07, base_y - hgt * 0.10, cx + wid * 0.07, base_y], fill=(110, 66, 38, 255))
    layers = 5
    for i in range(layers):
        f = i / (layers - 1)
        ty = base_y - hgt * 0.10 - hgt * 0.82 * f
        tw = wid * (0.42 + 0.58 * (1 - f) * 0.5 + 0.25 * (1 - f))
        th = hgt * 0.30
        pts = [(cx - tw * 0.5, ty + th * 1.0), (cx, ty - th * 0.15), (cx + tw * 0.5, ty + th * 1.0)]
        d.polygon(pts, fill=(20 + i * 4, 92 + i * 10, 44 + i * 6, 255))
        # snow on branches
        for j in range(4):
            t = rnd.uniform(0.15, 0.85)
            sx = cx - tw * 0.5 * (1 - t) + rnd.uniform(-6, 6)
            sy = ty + th * (0.35 + 0.55 * t)
            d.ellipse([sx - 7, sy - 4, sx + 14, sy + 5], fill=(245, 250, 255, 220))
    # top star
    d.ellipse([cx - 24, base_y - hgt * 0.99 - 24, cx + 24, base_y - hgt * 0.99 + 24], fill=(255, 214, 80, 255))
    # baubles
    for _ in range(22):
        f = rnd.uniform(0.18, 0.92)
        ty = base_y - hgt * 0.10 - hgt * 0.82 * f
        spread = wid * (0.42 + 0.25 * (1 - f))
        bx = cx + rnd.uniform(-spread, spread)
        by = ty + rnd.uniform(0, hgt * 0.14)
        col = rnd.choice([(229, 57, 53), (255, 210, 63), (66, 165, 245), (255, 112, 67), (255, 255, 255)])
        d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=col + (255,))

tree_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
td = ImageDraw.Draw(tree_layer)
draw_tree(td, 185, int(H * 0.93), 560, 330, 3)
draw_tree(td, 900, int(H * 0.945), 330, 200, 9)
img = Image.alpha_composite(img, tree_layer)

# ---------------------------------------------------------------- 礼物盒
gift_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd2 = ImageDraw.Draw(gift_layer)
def gift(x, y, w, h, col, ribbon):
    gd2.rectangle([x, y, x + w, y + h], fill=col + (255,))
    gd2.rectangle([x + w * 0.42, y, x + w * 0.58, y + h], fill=ribbon + (255,))
    gd2.rectangle([x, y + h * 0.40, x + w, y + h * 0.56], fill=ribbon + (255,))
    for sgn in (-1, 1):
        gd2.ellipse([x + w * 0.5 + sgn * 30 - 26, y - 26, x + w * 0.5 + sgn * 30 + 26, y + 8], outline=ribbon + (255,), width=9)
gift(60, int(H * 0.88), 120, 100, (229, 57, 53), (255, 214, 90))
gift(200, int(H * 0.895), 100, 84, (66, 165, 245), (255, 255, 255))
gift(380, int(H * 0.915), 90, 76, (46, 125, 50), (255, 214, 90))
img = Image.alpha_composite(img, gift_layer)

# ---------------------------------------------------------------- 鲸鱼
logo = open(os.path.join(BASE, "_logo.txt")).read().strip()

def flatten_path(d, steps=24):
    """Parse an SVG path (M/L/C/Z, absolute or relative) into a list of point lists."""
    toks = re.findall(r"[A-Za-z]|-?\d*\.?\d+", d)
    i = 0; cmd = None; x = y = sx = sy = 0.0
    subpaths = []; cur = None
    def nxt():
        nonlocal i
        v = float(toks[i]); i += 1
        return v
    while i < len(toks):
        if toks[i].isalpha():
            cmd = toks[i]; i += 1
            if cmd in "Zz" and cur:
                cur.append((sx, sy)); subpaths.append(cur); cur = None
                continue
        c = cmd.upper(); rel = cmd.islower()
        if c == "M":
            nx, ny = nxt(), nxt()
            if rel: nx += sx; ny += sy
            if cur: subpaths.append(cur)
            x = sx = nx; y = sy = ny
            cur = [(x, y)]
            cmd = "l" if rel else "L"
        elif c == "L":
            nx, ny = nxt(), nxt()
            if rel: nx += sx; ny += sy
            cur.append((nx, ny)); x, y = nx, ny
        elif c == "C":
            v = [nxt() for _ in range(6)]
            if rel:
                v = [v[0] + sx, v[1] + sy, v[2] + sx, v[3] + sy, v[4] + sx, v[5] + sy]
            p0 = (x, y); p1 = (v[0], v[1]); p2 = (v[2], v[3]); p3 = (v[4], v[5])
            for k in range(1, steps + 1):
                t = k / steps
                mt = 1 - t
                bx = mt**3*p0[0] + 3*mt*mt*t*p1[0] + 3*mt*t*t*p2[0] + t**3*p3[0]
                by = mt**3*p0[1] + 3*mt*mt*t*p1[1] + 3*mt*t*t*p2[1] + t**3*p3[1]
                cur.append((bx, by))
            x, y = p3
        elif c == "Z":
            if cur: cur.append((sx, sy)); subpaths.append(cur); cur = None
        else:
            raise ValueError("unsupported path cmd " + cmd)
    if cur: subpaths.append(cur)
    return subpaths

subpaths = flatten_path(logo, 26)
allv = [p for sp in subpaths for p in sp]
xs = [v[0] for v in allv]; ys = [v[1] for v in allv]
lw, lh = max(xs) - min(xs), max(ys) - min(ys)
target_w = 680
sc = target_w / lw
ax = (W - target_w) / 2 - min(xs) * sc
ay = 800 - min(ys) * sc
to_xy = lambda p: (ax + (p[0] - min(xs)) * sc, ay + (p[1] - min(ys)) * sc)

# Even-odd: winding direction decides adds vs holes (opposite sign = hole).
mask_img = Image.new("L", (W, H), 0)
md = ImageDraw.Draw(mask_img)
areas = []
for sp in subpaths:
    pp = [to_xy(p) for p in sp]
    a = sum(pp[k][0]*pp[(k+1) % len(pp)][1] - pp[(k+1) % len(pp)][0]*pp[k][1] for k in range(len(pp))) / 2
    areas.append(a)
base_sign = 1 if max(areas, key=abs) > 0 else -1
# Draw the body outline, then cut the belly hole, then paint the two eye
# subpaths (curve + dot) as SOLID body color on top — the mask is binary,
# so later white polygons simply overwrite the hole, giving one clean
# eye detail instead of a dark cutout that read as a second eye.
# Body + belly hole + BOTH eye shapes filled solid (dot and curve).
# Earlier "hole" variants cut the belly out of the body; the eye then read
# as one dark eye. Here the eye shapes are filled with body color, so the
# whale shows one clean eye shape (curve) plus dot, on top of the hole.
# Whale mark as in the official logo: body outline + belly cutout + curved
# eye cutout (sub3). Sub2 (the eye dot) is NOT drawn — drawing it as a
# cutout gave a dot + curve that read as two eyes; filled it disappeared.
md.polygon([to_xy(p) for p in subpaths[0]], fill=255)
md.polygon([to_xy(p) for p in subpaths[1]], fill=0)
md.polygon([to_xy(p) for p in subpaths[3]], fill=0)
mask = mask_img
filled = Image.new("RGBA", (W, H), (0, 0, 0, 0))
grad = np.zeros((H, W, 4), dtype=np.uint8)
for y in range(H):
    t = min(1.0, max(0.0, (y - 800) / target_w))
    grad[y, :, :3] = lerp((109, 141, 255), (61, 90, 240), t)
    grad[y, :, 3] = 255
filled = Image.composite(Image.fromarray(grad, "RGBA"), filled, mask)
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
glow.paste((120, 160, 255, 120), mask=mask)
glow = glow.filter(ImageFilter.GaussianBlur(28))
img = Image.alpha_composite(img, glow)
img = Image.alpha_composite(img, filled)


# 圣诞帽（盖在鲸鱼头顶）
hat = Image.new("RGBA", (W, H), (0, 0, 0, 0))
hd = ImageDraw.Draw(hat)
hx = ax + (30 - min(xs)) * sc
hy = ay + (6 - min(ys)) * sc
hat_pts = [(hx - 110, hy + 30), (hx - 40, hy - 80), (hx + 130, hy - 100), (hx + 60, hy - 40), (hx + 50, hy + 22)]
hd.polygon(hat_pts, fill=(211, 47, 47, 255))
hd.polygon([(hx + 50, hy - 60), (hx + 130, hy - 100), (hx + 60, hy - 40), (hx + 50, hy + 22)], fill=(183, 28, 28, 255))
hd.rounded_rectangle([hx - 128, hy + 6, hx + 68, hy + 52], radius=24, fill=(255, 255, 255, 255))
hd.ellipse([hx + 112, hy - 128, hx + 168, hy - 72], fill=(255, 255, 255, 255))
img = Image.alpha_composite(img, hat)

# ---------------------------------------------------------------- 顶部彩灯
light = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ld = ImageDraw.Draw(light)
cols = [(229, 57, 53), (255, 210, 63), (46, 125, 50), (66, 165, 245), (255, 112, 67), (255, 255, 255)]
n = 26
for i in range(n):
    x = int(W * (i + 0.5) / n)
    y = 70 + int(abs(math.sin(i * 0.9)) * 40)
    c = cols[i % len(cols)]
    ld.ellipse([x - 11, y - 11, x + 11, y + 11], fill=c + (255,))
img = Image.alpha_composite(img, light.filter(ImageFilter.GaussianBlur(3)))
img = Image.alpha_composite(img, light)
# wire
wire = Image.new("RGBA", (W, H), (0, 0, 0, 0))
wd2 = ImageDraw.Draw(wire)
pts = [(int(W * (i + 0.5) / n), 70 + int(abs(math.sin(i * 0.9)) * 40) - 18) for i in range(n)]
wd2.line(pts, fill=(20, 20, 20, 220), width=3)
img = Image.alpha_composite(img, wire)

# ---------------------------------------------------------------- 雪花
snow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sd2 = ImageDraw.Draw(snow)
for _ in range(320):
    x, y = random.randrange(W), random.randrange(H)
    rr = random.choice([2, 2, 3, 4, 5, 7])
    a = random.randint(120, 235)
    sd2.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 255, 255, a))
img = Image.alpha_composite(img, snow.filter(ImageFilter.GaussianBlur(0.6)))

# ---------------------------------------------------------------- 文字
txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
tdr = ImageDraw.Draw(txt)
font_path = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
try:
    f1 = ImageFont.truetype(font_path, 128)
    f2 = ImageFont.truetype(font_path, 46)
except Exception:
    f1 = ImageFont.load_default()
    f2 = f1

def center(text, y, font, fill, shadow=True):
    bbox = tdr.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    x = (W - tw) / 2
    if shadow:
        tdr.text((x + 4, y + 5), text, font=font, fill=(10, 20, 50, 200))
    tdr.text((x, y), text, font=font, fill=fill)

# soft dark band behind the title so it stays readable on snow
band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
bd = ImageDraw.Draw(band)
for i in range(40):
    a = int(150 * (1 - abs(i - 20) / 20))
    bd.rectangle([0, H - 420 + i * 9, W, H - 420 + i * 9 + 9], fill=(12, 24, 60, a))
img = Image.alpha_composite(img, band)
center("圣诞快乐", (H - 390), f1, (255, 255, 255, 255))
center("Merry Christmas", (H - 232), f2, (255, 228, 150, 255))
img = Image.alpha_composite(img, txt)

img.convert("RGB").save(OUT, "PNG")
print("saved", OUT, img.size)
