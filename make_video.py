#!/usr/bin/env python3
"""圣诞插件演示视频：1080x1920，6 秒，雪花飘落 + 彩灯闪烁 + 鲸鱼戴圣诞帽 + 🎅 祝福。"""
import math, random, os, re, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "christmas_demo.mp4")
W, H = 1080, 1920
FPS = 30
DUR = 6.0
N = int(FPS * DUR)
random.seed(20261225)

# ---------------------------------------------------------------- helpers
def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def flatten_path(d, steps=20):
    toks = re.findall(r"[A-Za-z]|-?\d*\.?\d+", d)
    i = 0; cmd = None; x = y = sx = sy = 0.0
    subs = []; cur = None
    def nxt():
        nonlocal i
        v = float(toks[i]); i += 1
        return v
    while i < len(toks):
        if toks[i].isalpha():
            cmd = toks[i]; i += 1
            if cmd in "Zz" and cur:
                cur.append((sx, sy)); subs.append(cur); cur = None
                continue
        c = cmd.upper(); rel = cmd.islower()
        if c == "M":
            nx, ny = nxt(), nxt()
            if rel: nx += sx; ny += sy
            if cur: subs.append(cur)
            x = sx = nx; y = sy = ny; cur = [(x, y)]
            cmd = "l" if rel else "L"
        elif c == "L":
            nx, ny = nxt(), nxt()
            if rel: nx += sx; ny += sy
            cur.append((nx, ny)); x, y = nx, ny
        elif c == "C":
            v = [nxt() for _ in range(6)]
            if rel:
                v = [v[0]+sx, v[1]+sy, v[2]+sx, v[3]+sy, v[4]+sx, v[5]+sy]
            p0 = (x, y); p1 = (v[0], v[1]); p2 = (v[2], v[3]); p3 = (v[4], v[5])
            for k in range(1, steps + 1):
                t = k / steps; mt = 1 - t
                cur.append((mt**3*p0[0] + 3*mt*mt*t*p1[0] + 3*mt*t*t*p2[0] + t**3*p3[0],
                            mt**3*p0[1] + 3*mt*mt*t*p1[1] + 3*mt*t*t*p2[1] + t**3*p3[1]))
            x, y = p3
        elif c == "Z":
            if cur: cur.append((sx, sy)); subs.append(cur); cur = None
        else:
            raise ValueError(cmd)
    if cur: subs.append(cur)
    return subs

def area2(pts):
    return sum(pts[k][0]*pts[(k+1) % len(pts)][1] - pts[(k+1) % len(pts)][0]*pts[k][1]
               for k in range(len(pts))) / 2

# ---------------------------------------------------------------- static background
top, mid, bot = (8, 16, 44), (24, 48, 104), (58, 90, 150)
arr = np.zeros((H, W, 3), dtype=np.float32)
for y in range(H):
    t = y / (H - 1)
    c = lerp(top, mid, t/0.55) if t < 0.55 else lerp(mid, bot, (t-0.55)/0.45)
    arr[y, :, :] = c
bg = Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")

stars = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sd = ImageDraw.Draw(stars)
for _ in range(220):
    x, y = random.randrange(W), random.randrange(0, int(H*0.7))
    s = random.choice([1, 1, 2, 2, 3])
    sd.ellipse([x, y, x+s, y+s], fill=(255, 255, 240, random.randint(80, 210)))
bg = Image.alpha_composite(bg, stars)

# moon
moon = Image.new("RGBA", (W, H), (0, 0, 0, 0))
md = ImageDraw.Draw(moon)
cx, cy, r = 860, 250, 72
md.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(255, 244, 200, 255))
md.ellipse([cx-r*0.5, cy-r*0.55, cx-r*0.1, cy-r*0.12], fill=(246, 232, 188, 255))
md.ellipse([cx+r*0.1, cy+r*0.2, cx+r*0.5, cy+r*0.55], fill=(246, 232, 188, 255))
bg = Image.alpha_composite(bg, moon.filter(ImageFilter.GaussianBlur(1.5)))

g = ImageDraw.Draw(bg)
def ridge(y0, amp, seed):
    rnd = random.Random(seed); pts = [(0, H)]; x = 0
    while x <= W:
        pts.append((x, y0 - rnd.uniform(0, amp))); x += rnd.randint(60, 120)
    pts += [(W, H)]
    return pts
g.polygon(ridge(H*0.80, 120, 5), fill=(26, 42, 78, 255))
g.polygon(ridge(H*0.86, 70, 9), fill=(18, 30, 60, 255))
g.rectangle([0, int(H*0.92), W, H], fill=(238, 242, 250, 255))
g.polygon(ridge(H*0.915, 30, 13)[:-2] + [(W, H), (0, H)], fill=(248, 250, 255, 255))

# ---------------------------------------------------------------- whale (static)
logo = open(os.path.join(BASE, "_logo.txt")).read().strip()
subs = flatten_path(logo)
allv = [p for sp in subs for p in sp]
xs = [v[0] for v in allv]; ys = [v[1] for v in allv]
lw = max(xs)-min(xs)
target_w = 720
sc = target_w / lw
ax = (W - target_w)/2 - min(xs)*sc
ay = 830 - min(ys)*sc
def to_xy(p):
    return (ax + (p[0]-min(xs))*sc, ay + (p[1]-min(ys))*sc)
areas = [area2([to_xy(p) for p in sp]) for sp in subs]
base = 1 if areas[0] > 0 else -1
mask = Image.new("L", (W, H), 0)
md2 = ImageDraw.Draw(mask)
for i, sp in enumerate(subs):
    md2.polygon([to_xy(p) for p in sp], fill=255 if areas[i]*base > 0 else 0)
grad = np.zeros((H, W, 4), dtype=np.uint8)
for y in range(H):
    t = min(1.0, max(0.0, (y - 830) / target_w))
    grad[y, :, :3] = lerp((109, 141, 255), (61, 90, 240), t)
    grad[y, :, 3] = 255
filled = Image.composite(Image.fromarray(grad, "RGBA"), Image.new("RGBA", (W, H), (0, 0, 0, 0)), mask)
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
glow.paste((120, 170, 255, 110), mask=mask)
glow = glow.filter(ImageFilter.GaussianBlur(30))
bg = Image.alpha_composite(bg, glow)
bg = Image.alpha_composite(bg, filled)

# ---------------------------------------------------------------- santa hat (static svg image)
hat_svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 66" width="80" height="66">'
           '<path d="M8 58 C12 30 36 6 70 8 C60 18 56 30 56 46 L52 58 Z" fill="#d32f2f"/>'
           '<path d="M50 46 C56 36 62 24 70 8 C60 18 56 30 56 46 Z" fill="#b71c1c"/>'
           '<rect x="4" y="50" width="60" height="12" rx="6" fill="#ffffff"/>'
           '<circle cx="72" cy="10" r="9" fill="#ffffff"/></svg>')
hat_img = Image.new("RGBA", (160, 132), (0, 0, 0, 0))
hd = ImageDraw.Draw(hat_img)
hx0, hy0 = 32, 26
hd.polygon([(hx0, hy0+40), (hx0+28, hy0-8), (hx0+84, hy0+4), (hx0+58, hy0+36), (hx0+52, hy0+50)], fill=(211, 47, 47, 255))
hd.polygon([(hx0+52, hy0+30), (hx0+84, hy0+4), (hx0+58, hy0+36)], fill=(183, 28, 28, 255))
hd.rounded_rectangle([hx0-4, hy0+42, hx0+62, hy0+62], radius=10, fill=(255, 255, 255, 255))
hd.ellipse([hx0+76, hy0-16, hx0+100, hy0+8], fill=(255, 255, 255, 255))
hat_img = hat_img.resize((76, 62), Image.LANCZOS)

# ---------------------------------------------------------------- dynamic elements
FLAKES = []
for _ in range(70):
    FLAKES.append({
        'x': random.uniform(0, W),
        'y0': random.uniform(-H, 0),
        'speed': random.uniform(120, 420),
        'amp': random.uniform(10, 50),
        'freq': random.uniform(0.6, 1.6),
        'phase': random.uniform(0, 6.28),
        'size': random.choice([4, 5, 6, 8, 10, 12, 14]),
        'glyph': random.random() < 0.25,
        'drift': random.uniform(-30, 30),
    })

BULBS = []
for i in range(24):
    BULBS.append({
        'x': (i + 0.5) * W / 24,
        'y': 58 + abs(math.sin(i * 0.7)) * 40,
        'color': [(229, 57, 53), (255, 210, 63), (46, 125, 50), (66, 165, 245), (255, 112, 67), (255, 255, 255)][i % 6],
        'phase': i * 0.5,
    })

FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
f_big = ImageFont.truetype(FONT_B, 78)
f_mid = ImageFont.truetype(FONT_B, 46)
f_small = ImageFont.truetype(FONT_B, 34)

WISHES = ["圣诞快乐！", "圣诞老人来啦～", "堆个雪人吧", "叮叮当，叮叮当", "给你一颗糖", "愿望实现了吗？"]

def draw_centered(d, text, y, font, fill, shadow=None):
    bb = d.textbbox((0, 0), text, font=font)
    w = bb[2] - bb[0]
    x = (W - w) / 2
    if shadow:
        d.text((x + 3, y + 4), text, font=font, fill=shadow)
    d.text((x, y), text, font=font, fill=fill)

glow_cache = {}

cmd = [
    "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
    "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
    "-i", "-", "-an",
    "-vcodec", "libx264", "-preset", "medium", "-crf", "20",
    "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT,
]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

for frame in range(N):
    t = frame / FPS
    img = bg.copy()
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # ---- flames
    for f in FLAKES:
        y = (f['y0'] + f['speed'] * t) % (H + 60) - 30
        x = f['x'] + f['drift'] * t + f['amp'] * math.sin(t * f['freq'] * 2 + f['phase'])
        r = f['size']
        if f['glyph']:
            # six-armed snowflake from lines
            for a in range(3):
                ang = a * math.pi / 3
                dx, dy = math.cos(ang) * r * 1.5, math.sin(ang) * r * 1.5
                d.line([(x - dx, y - dy), (x + dx, y + dy)], fill=(255, 255, 255, 230), width=2)
        else:
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 210))

    # ---- lights
    for i, b in enumerate(BULBS):
        # wave shimmer
        a = 0.55 + 0.45 * math.sin(t * 3.2 + b['phase'])
        col = b['color']
        r = 11
        if i > 0:
            px = BULBS[i-1]['x']; py = BULBS[i-1]['y']
            d.line([(px, py), (b['x'], b['y'])], fill=(20, 20, 20, 200), width=3)
        d.ellipse([b['x']-r, b['y']-r, b['x']+r, b['y']+r], fill=col + (int(255*a),))
        # glow
        d.ellipse([b['x']-r*2, b['y']-r*2, b['x']+r*2, b['y']+r*2], fill=col + (int(60*a),))

    # ---- santa hat on whale (static position)
    hx = ax + 0.34 * W - 38
    hy = 688
    ov.alpha_composite(hat_img, (int(hx), int(hy)))

    # ---- title
    draw_centered(d, "圣诞快乐", H - 470, f_big, (255, 255, 255, 255), (8, 14, 36, 200))
    draw_centered(d, "Merry Christmas", H - 370, f_mid, (255, 228, 150, 255), (8, 14, 36, 200))
    draw_centered(d, "圣诞插件 · 雪花 + 彩灯 + 圣诞帽", H - 300, f_small, (200, 220, 255, 255))

    # ---- wish card popping every 1.5s
    k = int(t / 1.5) % len(WISHES)
    local = t % 1.5
    if local < 1.2:
        text = WISHES[k]
        bb = d.textbbox((0, 0), text, font=f_mid)
        tw = bb[2] - bb[0]
        pad = 28
        bx0 = (W - tw) / 2 - pad
        by0 = H - 210
        d.rounded_rectangle([bx0, by0, bx0 + tw + pad*2, by0 + 96], radius=22,
                            fill=(183, 28, 28, 235), outline=(255, 255, 255, 200), width=3)
        d.text(((W - tw)/2, by0 + 16), text, font=f_mid, fill=(255, 255, 255, 255))

    img = Image.alpha_composite(img, ov)
    # soft glow: blur a copy of the whole overlay and add it underneath —
    # use screen-ish alpha by compositing at 50% so text stays sharp
    if glow_cache.get('frame') != frame:
        glow_cache['frame'] = frame
    proc.stdin.write(img.convert("RGB").tobytes())
    if frame % 30 == 0:
        print("frame", frame, "/", N, flush=True)

proc.stdin.close()
proc.wait()
print("saved", OUT, os.path.getsize(OUT))
