"""Vertical Short 1080x1920 «سباق البلدان» — 7 countries race on one winding road (side-scroller).
Morocco slips on a banana and knocks Egypt into the mud; the bridge breaks under Palestine + Saudi; Iraq pushes Algeria
and the fluffy monster hugs both; Syria beats Morocco by a hair (photo finish). Live ranking HUD on top.
Run from kit_short/short6:  python3 ../tools/short6.py [t0 t1 | t1,t2,...]"""
import sys, os, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H, FPS = 1080, 1920, 30
NAVY = (20, 35, 74); WHITE = (255, 255, 255); YEL = (255, 201, 40); RED = (232, 62, 62)
END = 57.8
GAP = 11.5                       # 5 s countdown pause inserted after «معك خمس ثواني!»
T0 = 17.59                       # «انطلق!»
V = 650.0                        # pack speed, world px / s
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Omnes.ttf")
TOPS = os.path.join(HERE, "..", "tops")
os.makedirs("out", exist_ok=True); os.makedirs("ref", exist_ok=True)

def cl(x): return max(0.0, min(1.0, x))
def ob(x, s=1.9):
    x = cl(x) - 1; return x * x * ((s + 1) * x + s) + 1
def oc(x): x = cl(x); return 1 - (1 - x) ** 3
def ic(x): x = cl(x); return x ** 3
def io(x): x = cl(x); return 3 * x * x - 2 * x * x * x
def lerp(a, b, k): return a + (b - a) * k
def bump(t, a, d=0.32, amt=0.15): return 1 + amt * math.sin(math.pi * cl((t - a) / d))

# ---------------------------------------------------------------- art helpers
@functools.lru_cache(None)
def img(name):
    p = f"cut/{name}.png" if os.path.exists(f"cut/{name}.png") else os.path.join(TOPS, f"{name}.png")
    return Image.open(p).convert("RGBA")

def with_shadow(im, blur=12, dy=12, op=0.22, pad=40):
    w, h = im.width + 2 * pad, im.height + 2 * pad
    a = Image.new("L", (w, h), 0); a.paste(im.getchannel("A"), (pad, pad + dy))
    a = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * op))
    s = Image.new("RGBA", (w, h), NAVY + (0,)); s.putalpha(a); s.alpha_composite(im, (pad, pad))
    return s

@functools.lru_cache(None)
def sh(name): return with_shadow(img(name))
@functools.lru_cache(None)
def font(size): return ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)

@functools.lru_cache(None)
def txt(text, size, fill=WHITE, pill=None, padx=36, pady=14, outline=NAVY, shadow=True):
    stroke = max(5, size // 9); f = font(size)
    bb = ImageDraw.Draw(Image.new("RGBA", (10, 10))).textbbox((0, 0), text, font=f, stroke_width=stroke)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    w, h = tw + 2 * padx, th + 2 * pady + 12
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if pill: d.rounded_rectangle((3, 3, w - 4, h - 4), radius=min(h // 2, 44), fill=pill, outline=outline, width=7)
    d.text((w / 2, h / 2 + 2), text, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=NAVY)
    return with_shadow(im, 9, 9, 0.22, 30) if shadow else im

_RS = {}
def scaled(key, im, s):
    q = round(s, 3); k = (key, q)
    if k not in _RS:
        if len(_RS) > 1500: _RS.clear()
        _RS[k] = im.resize((max(1, int(im.width * q)), max(1, int(im.height * q))), Image.BICUBIC) if q != 1 else im
    return _RS[k]

def paste_clip(cv, im, x0, y0, clip_y=None):
    if clip_y is not None:
        hh = int(clip_y - y0)
        if hh <= 0: return
        if hh < im.height: im = im.crop((0, 0, im.width, hh))
    cx0, cy0 = max(0, x0), max(0, y0); cx1, cy1 = min(cv.width, x0 + im.width), min(cv.height, y0 + im.height)
    if cx1 <= cx0 or cy1 <= cy0: return
    cv.alpha_composite(im.crop((cx0 - x0, cy0 - y0, cx1 - x0, cy1 - y0)), (cx0, cy0))

def put(cv, key, im, x, y, s=1.0, o=1.0, rot=0.0):
    if s <= 0.01 or o <= 0.004: return
    im2 = scaled(key, im, s)
    if rot: im2 = im2.rotate(rot, Image.BICUBIC, expand=True)
    if o < 0.999:
        im2 = im2.copy(); im2.putalpha(im2.getchannel("A").point(lambda v: int(v * o)))
    paste_clip(cv, im2, int(round(x - im2.width / 2)), int(round(y - im2.height / 2)))

# ---------------------------------------------------------------- people
#           key        cut       Arabic        colour            head (cut px)
PEOPLE = [("syria", "سوريا", (30, 140, 70), (165, 215)), ("palestine", "فلسطين", (200, 45, 50), (185, 228)),
          ("saudi", "السعودية", (20, 120, 65), (215, 240)), ("egypt", "مصر", (205, 40, 50), (205, 80)),
          ("iraq", "العراق", (40, 40, 40), (215, 85)), ("algeria", "الجزائر", (30, 140, 70), (205, 80)),
          ("morocco", "المغرب", (195, 30, 40), (215, 118))]
AR = {k: a for k, a, c, h in PEOPLE}; COL = {k: c for k, a, c, h in PEOPLE}; HEAD = {k: h for k, a, c, h in PEOPLE}
KEYS = [k for k, *_ in PEOPLE]
BODY_SRC = 405.0           # head-top → feet in the cut pictures (same for both sheets)
BODY = 330.0               # on screen while racing
NAMED = {"syria": 3.48, "palestine": 4.23, "saudi": 5.04, "egypt": 5.94, "iraq": 6.63, "algeria": 7.41, "morocco": 8.23}

SWAP = {"morocco": "morocco_sw", "egypt": "egypt_sw"}      # the riddle: flags mixed up in the crash
def sprite_of(k, t):
    return SWAP[k] if (k in SWAP and T_HIT <= t < T_FINALE) else k
@functools.lru_cache(None)
def pivot_sprite(name, body, src=None):
    """character scaled so the body is `body` px, padded so the image centre = body centre (rotation pivot)."""
    im = img(src or name); s = body / BODY_SRC
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    hx = HEAD[name][0] * s; py = im.height - body * 0.5
    half_w = int(max(hx, im.width - hx)) + 4; half_h = int(max(py, im.height - py)) + 4
    out = Image.new("RGBA", (2 * half_w, 2 * half_h), (0, 0, 0, 0))
    out.alpha_composite(im, (int(half_w - hx), int(half_h - py)))
    return with_shadow(out, 8, 8, 0.2, 20)

def draw_person(cv, name, fx, fy, body=BODY, rot=0.0, clip_y=None, o=1.0, sq=1.0, src=None):
    """feet at (fx, fy) when upright; pivot = body centre."""
    sp = pivot_sprite(name, round(body), src)
    if sq != 1.0: sp = sp.resize((sp.width, max(1, int(sp.height * sq))), Image.BICUBIC)
    lie = abs(math.sin(math.radians(rot)))
    py = fy - lerp(body * 0.5 * sq, body * 0.22, lie)
    if rot: sp = sp.rotate(rot, Image.BICUBIC, expand=False)
    if o < 0.999:
        sp = sp.copy(); sp.putalpha(sp.getchannel("A").point(lambda v: int(v * o)))
    paste_clip(cv, sp, int(round(fx - sp.width / 2)), int(round(py - sp.height / 2)), clip_y)

@functools.lru_cache(None)
def token(name, D=112):
    ch = img(name); hx, hy = HEAD[name]; s = D * 0.95 / 150
    c = ch.resize((int(ch.width * s), int(ch.height * s)), Image.LANCZOS)
    col = COL[name]
    inner = Image.new("RGBA", (D, D), tuple(int(lerp(v, 255, 0.7)) for v in col) + (255,))
    inner.alpha_composite(c, (int(D / 2 - hx * s), int(D * 0.56 - hy * s)))
    m = Image.new("L", (D, D), 0); ImageDraw.Draw(m).ellipse((0, 0, D - 1, D - 1), fill=255)
    out = Image.new("RGBA", (D + 24, D + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    d.ellipse((0, 0, D + 23, D + 23), fill=NAVY); d.ellipse((5, 5, D + 18, D + 18), fill=col)
    inn = inner.resize((D - 8, D - 8), Image.LANCZOS); mm = m.resize((D - 8, D - 8), Image.LANCZOS)
    inn.putalpha(mm); out.alpha_composite(inn, (16, 16))
    return out

@functools.lru_cache(None)
def token_out(name):
    t = token(name).copy()
    g = ImageEnhance.Color(t).enhance(0.15); g = ImageEnhance.Brightness(g).enhance(0.8)
    g.alpha_composite(xmark(int(t.width * 0.9)), (int(t.width * 0.05), int(t.width * 0.05)))
    return g

@functools.lru_cache(None)
def xmark(size=150, col=RED):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im); m = size * 0.2
    for p, q in [((m, m), (size - m, size - m)), ((size - m, m), (m, size - m))]:
        d.line([p, q], fill=NAVY, width=int(size * 0.2)); d.line([p, q], fill=col, width=int(size * 0.12))
    return im

@functools.lru_cache(None)
def rank_badge(n):
    im = Image.new("RGBA", (52, 52), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fill = YEL if n == 1 else ((205, 212, 225) if n == 2 else WHITE)
    d.ellipse((2, 2, 49, 49), fill=fill, outline=NAVY, width=5)
    d.text((26, 28), "٠١٢٣٤٥٦٧"[n], font=font(30), fill=NAVY, anchor="mm")
    return im

@functools.lru_cache(None)
def crown():
    im = Image.new("RGBA", (120, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(8, 80), (14, 22), (38, 50), (60, 8), (82, 50), (106, 22), (112, 80)]
    d.polygon(pts, fill=YEL); d.line(pts + [pts[0]], fill=NAVY, width=6, joint="curve")
    return im

# ---------------------------------------------------------------- code-drawn props
@functools.lru_cache(None)
def puff(col=(250, 240, 225)):
    im = Image.new("RGBA", (100, 100), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((6, 6, 94, 94), fill=col + (255,), outline=(170, 140, 110), width=5); return im
@functools.lru_cache(None)
def sparkle(col=YEL):
    im = Image.new("RGBA", (90, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    p = [(45, 2), (55, 35), (88, 45), (55, 55), (45, 88), (35, 55), (2, 45), (35, 35)]
    d.polygon(p, fill=col); d.line(p + [p[0]], fill=NAVY, width=5); return im
@functools.lru_cache(None)
def heart(col=(255, 95, 150)):
    im = Image.new("RGBA", (100, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((6, 6, 52, 52), fill=col, outline=NAVY, width=5); d.ellipse((48, 6, 94, 52), fill=col, outline=NAVY, width=5)
    d.polygon([(9, 38), (91, 38), (50, 86)], fill=col)
    d.line([(9, 38), (50, 86), (91, 38)], fill=NAVY, width=5)
    d.ellipse((11, 11, 47, 47), fill=col); d.ellipse((53, 11, 89, 47), fill=col)
    d.arc((6, 6, 52, 52), 150, 320, fill=NAVY, width=5); d.arc((48, 6, 94, 52), 220, 30, fill=NAVY, width=5)
    return im
@functools.lru_cache(None)
def drop(col=(110, 195, 250)):
    im = Image.new("RGBA", (60, 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(30, 4), (52, 46), (8, 46)], fill=col); d.ellipse((8, 26, 52, 74), fill=col, outline=NAVY, width=4)
    d.line([(30, 4), (8, 46)], fill=NAVY, width=4); d.line([(30, 4), (52, 46)], fill=NAVY, width=4)
    d.ellipse((12, 30, 48, 70), fill=col); d.ellipse((20, 40, 30, 52), fill=WHITE); return im
@functools.lru_cache(None)
def blob(col=(120, 80, 45)):
    im = Image.new("RGBA", (80, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((4, 6, 76, 56), fill=col, outline=NAVY, width=4); d.ellipse((18, 14, 32, 26), fill=(170, 125, 80)); return im
@functools.lru_cache(None)
def bush(w=300, col=(70, 165, 70)):
    im = Image.new("RGBA", (w, int(w * 0.6)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); h = im.height
    for bx, by, r in [(0.22, 0.62, 0.22), (0.5, 0.45, 0.3), (0.78, 0.62, 0.22)]:
        d.ellipse(((bx - r) * w, by * h - r * w, (bx + r) * w, by * h + r * w), fill=col, outline=NAVY, width=7)
    for bx, by, r in [(0.22, 0.62, 0.2), (0.5, 0.45, 0.28), (0.78, 0.62, 0.2)]:
        d.ellipse(((bx - r) * w, by * h - r * w, (bx + r) * w, by * h + r * w), fill=col)
    d.rectangle((0.05 * w, 0.8 * h, 0.95 * w, h), fill=(0, 0, 0, 0))
    d.line([(0.05 * w, 0.8 * h), (0.95 * w, 0.8 * h)], fill=NAVY, width=7)
    return im
@functools.lru_cache(None)
def flower(kind):
    im = Image.new("RGBA", (70, 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    col = [(255, 110, 150), (255, 210, 60), (255, 255, 255), (180, 120, 255)][kind % 4]
    for a in range(5):
        x, y = 35 + 18 * math.cos(a * 1.2566), 35 + 18 * math.sin(a * 1.2566)
        d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=col, outline=NAVY, width=3)
    d.ellipse((25, 25, 45, 45), fill=(255, 190, 40), outline=NAVY, width=3); return im
@functools.lru_cache(None)
def tuft():
    im = Image.new("RGBA", (60, 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for x0, x1 in [(10, 4), (24, 22), (36, 46), (48, 56)]:
        d.line([(x0 + 4, 38), (x1, 6)], fill=(50, 130, 50), width=5)
    return im

@functools.lru_cache(None)
def countdown_img(n, frac, D=270):
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((4, 4, D - 4, D - 4), fill=WHITE, outline=NAVY, width=10)
    d.arc((22, 22, D - 22, D - 22), -90, -90 + 360 * frac / 60, fill=RED if n <= 2 else YEL, width=26)
    d.text((D / 2, D / 2 + 6), "٠١٢٣٤٥"[n], font=font(140), fill=NAVY, anchor="mm")
    return with_shadow(im, 12, 12, 0.3, 30)

@functools.lru_cache(None)
def comment_bar(text):
    t = txt(text, 60, WHITE, shadow=False, padx=0, pady=0)
    w, h = t.width + 190, 146
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=34, fill=NAVY, outline=WHITE, width=6)
    bx = w - 120
    d.rounded_rectangle((bx, 38, bx + 84, 98), radius=14, fill=WHITE)
    d.polygon([(bx + 18, 96), (bx + 40, 96), (bx + 14, 118)], fill=WHITE)
    for k in range(3): d.ellipse((bx + 18 + k * 20, 62, bx + 28 + k * 20, 72), fill=NAVY)
    im.alpha_composite(t, (40, (h - t.height) // 2))
    return with_shadow(im)
@functools.lru_cache(None)
def sub_btn(done):
    t = txt("مشترك ✓" if done else "اشترك", 76, WHITE, None, 6, 4, shadow=False)
    w, h = t.width + 110, 150
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=70, fill=(120, 128, 150) if done else (230, 33, 23), outline=NAVY, width=8)
    im.alpha_composite(t, ((w - t.width) // 2, (h - t.height) // 2)); return with_shadow(im)
@functools.lru_cache(None)
def bell(on):
    im = Image.new("RGBA", (220, 240), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    col = YEL if on else (205, 210, 225)
    d.pieslice((30, 20, 190, 200), 180, 360, fill=col, outline=NAVY, width=9)
    d.polygon([(30, 110), (190, 110), (205, 175), (15, 175)], fill=col)
    d.line([(30, 110), (15, 175), (205, 175), (190, 110)], fill=NAVY, width=9)
    d.ellipse((85, 170, 135, 220), fill=col, outline=NAVY, width=8); d.ellipse((95, 5, 125, 35), fill=col, outline=NAVY, width=7)
    return with_shadow(im)

# ---------------------------------------------------------------- background (sky + hills, parallax, mirrored tiles)
def _sky():
    b = Image.open("raw/B36.jpg").convert("RGB").crop((0, 0, 1344, 515))
    b = ImageEnhance.Color(b).enhance(1.4); b = ImageEnhance.Contrast(b).enhance(1.06)
    s = 1180 / 515; b = b.resize((int(b.width * s), 1180), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
    t = Image.new("RGB", (b.width * 2, 1180)); t.paste(b, (0, 0)); t.paste(b.transpose(Image.FLIP_LEFT_RIGHT), (b.width, 0))
    return t
SKY = _sky(); SKYW = SKY.width
GRASS_TOP = tuple(int(v) for v in np.array(SKY.crop((0, 1150, SKYW, 1180))).reshape(-1, 3).mean(0))
def sky_layer(camx):
    ox = int(camx * 0.22) % SKYW
    if ox + W <= SKYW: return SKY.crop((ox, 0, ox + W, 1180))
    a = SKY.crop((ox, 0, SKYW, 1180)); out = Image.new("RGB", (W, 1180)); out.paste(a, (0, 0)); out.paste(SKY.crop((0, 0, W - a.width, 1180)), (a.width, 0))
    return out
@functools.lru_cache(None)
def grass_base():
    g = Image.new("RGBA", (W, H - 1180)); d = ImageDraw.Draw(g)
    c0 = tuple(min(255, int(v * 1.0)) for v in GRASS_TOP); c1 = (92, 178, 70)
    for y in range(g.height):
        k = y / g.height; d.line([(0, y), (W, y)], fill=tuple(int(lerp(a, b, k)) for a, b in zip(c0, c1)) + (255,))
    return g

# ---------------------------------------------------------------- the race (all positions precomputed on a fine grid)
DT = 1 / 240
TG = np.arange(0, END + 2, DT)
vpack = np.clip((TG - T0) / 0.6, 0, 1) * V
PARR = np.cumsum(vpack) * DT
def P(t): return float(np.interp(t, TG, PARR))

def kf(keys, t):
    if t <= keys[0][0]: return keys[0][1], keys[0][2]
    for (a, o0, d0), (b, o1, d1) in zip(keys, keys[1:]):
        if a <= t <= b:
            k = io((t - a) / (b - a)); return lerp(o0, o1, k), lerp(d0, d1, k)
    return keys[-1][1], keys[-1][2]

KEYS_OFF = {
    "syria":     [(0, 336, -45), (21.8, 336, -45), (23.2, 627, -40), (30.5, 426, -40), (38.4, 426, -40), (39.6, 146, -30), (42.47, 134, -30)],
    "palestine": [(0, 213, 45), (21.8, 213, 45), (23.2, 526, 45), (30.5, 123, 40), (33.6, 123, 40)],
    "saudi":     [(0, 90, -45), (21.8, 90, -45), (23.2, 448, -45), (30.5, 22, -35), (33.6, 22, -35)],
    "egypt":     [(0, -258, 45), (21.8, -258, 45), (23.0, 168, 40), (24.9, 291, 40)],
    "iraq":      [(0, -34, 45), (21.8, -34, 45), (23.0, -403, 50), (30.5, -280, 45), (35.0, -280, 45), (36.2, -123, 20)],
    "algeria":   [(0, -146, -45), (21.8, -146, -45), (23.0, -482, -45), (30.5, -370, -40), (35.0, -370, -40), (36.2, -22, -20)],
    "morocco":   [(0, -370, -20), (21.8, -370, -20), (23.3, -45, 15)],
}
PH = {k: i * 0.9 + 0.3 for i, k in enumerate(KEYS)}
NOWOB = {"morocco": [(21.6, 99)], "egypt": [(21.6, 99)], "iraq": [(35.2, 99)], "algeria": [(35.2, 99)],
         "syria": [(41.8, 99)], "palestine": [(32.4, 99)], "saudi": [(32.4, 99)]}
def wob(k, t):
    if t < T0: return 0.0
    f = cl((t - T0 - 0.6) / 1.0)
    for a, b in NOWOB.get(k, []):
        f *= 1 - cl((t - a) / 0.5) * (1 - cl((t - b) / 0.5))
    tt = t - T0; p = PH[k]
    return f * (34 * math.sin(1.3 * tt + p) + 16 * math.sin(2.9 * tt + 2 * p))
def pack(k, t, keys=None):
    off, d = kf(keys or KEYS_OFF[k], t)
    return P(t) + off + wob(k, t), d

# --- event constants
T_SLIP, T_HIT, T_LAND = 23.45, 24.95, 25.70
BAN = pack("morocco", T_SLIP)[0] + 55; BAN_D = 15
M_SLIDE0 = KEYS_OFF["morocco"][-1][1]                      # off at slip
W1 = P(T_HIT) + M_SLIDE0 + 150
WMS = W1 + V * 0.3 - V * 0.3 / 2                           # Morocco stops lying here
E0, E_D = pack("egypt", T_HIT); MUD = E0 + 300
CAM_S = P(25.2) + V * 0.7 / 2
T_RISE, T_RUN = 28.70, 29.10
def m_sprint(t):
    tau = t - T_RUN
    return WMS + (1750 * tau * tau / 0.7 if tau < 0.35 else 1750 * (tau - 0.175))
TJ = next(t for t in TG if t > T_RUN and m_sprint(t) >= P(t) - 470)
CJ = m_sprint(TJ) + 240 - P(TJ)
KEYS_M2 = [(TJ, -470, -20), (34.0, -430, 5), (40.67, -430, 5), (42.47, 120, 30)]
T_BREAK, T_SPLASH = 33.60, 34.25
L_BR = 440; BX = P(T_BREAK) + 65 - L_BR / 2; BCX = BX + L_BR / 2
T_PUSH, T_MON, T_HUG = 36.40, 37.36, 38.12
T_H2H, T_FIN, T_FREEZE, T_FINALE = 42.47, 44.48, 44.52, 46.58

ROAD_C = 1470
def road_y(wx):
    flat = 1 - io(1 - abs(wx - BCX) / (L_BR / 2 + 320)) if abs(wx - BCX) < L_BR / 2 + 320 else 1.0
    return ROAD_C + flat * (42 * math.sin(wx / 560) + 24 * math.sin(wx / 250 + 1.3))

def h2h(k, t):
    tau = t - T_H2H; s = 22 * math.sin(2.6 * tau + 2.0) * io(tau / 0.4)
    return 120 + (s if k == "syria" else -s)

def state(k, t):
    """→ dict(x world, d, rot, yoff, mode)"""
    if t >= T_FREEZE and t < T_FINALE: t = T_FREEZE
    st = dict(rot=0.0, yoff=0.0, mode="run", clip=None, sq=1.0)
    if t < T0:
        x, d = KEYS_OFF[k][0][1], KEYS_OFF[k][0][2]
        st.update(x=x, d=d, mode="idle"); return st
    if k == "morocco":
        if t < T_SLIP: x, d = pack(k, t)
        elif t < 24.30:
            u = (t - T_SLIP) / 0.85; d = BAN_D
            x = P(t) + M_SLIDE0 + 60 * oc(u); st.update(yoff=-150 * math.sin(math.pi * u), rot=105 * oc(min(1, u * 1.15)), mode="fall")
        elif t < T_HIT:
            u = (t - 24.30) / 0.65; d = BAN_D
            x = P(t) + M_SLIDE0 + lerp(60, 150, io(u)); st.update(rot=105 + 4 * math.sin(t * 20), mode="slide")
        elif t < T_RISE:
            tau = min(t - T_HIT, 0.3); d = BAN_D
            x = W1 + V * (tau - tau * tau / 0.6); st.update(rot=105 + 3 * math.sin(t * 6), mode="lie")
        elif t < T_RUN:
            u = (t - T_RISE) / 0.4; d = BAN_D; x = WMS
            st.update(rot=105 * (1 - ob(u, 1.2)), yoff=-90 * math.sin(math.pi * u), mode="rise")
        elif t < TJ:
            x = m_sprint(t); d = lerp(BAN_D, -20, io((t - T_RUN) / 1.0)); st.update(mode="sprint")
        elif t < T_H2H:
            x, d = pack(k, t, KEYS_M2)
            if t > 40.67: st["mode"] = "sprint"
        else:
            x = P(t) + h2h(k, t); d = lerp(30, -35, io((t - T_H2H) / 0.6))
    elif k == "egypt":
        if t < T_HIT: x, d = pack(k, t)
        elif t < T_LAND:
            u = (t - T_HIT) / (T_LAND - T_HIT); d = E_D
            x = E0 + 300 * oc(u); st.update(yoff=-230 * math.sin(math.pi * u), rot=-360 * io(u), mode="fly")
        else:
            x, d = MUD, E_D; st.update(mode="mud", rot=6 * math.sin(t * 9), yoff=0)
    elif k in ("palestine", "saudi"):
        if t < T_BREAK: x, d = pack(k, t)
        else:
            x0, d0 = pack(k, T_BREAK); d = d0; u = (t - T_BREAK) / (T_SPLASH - T_BREAK)
            x = x0 + 120 * oc(min(u, 1))
            sgn = 1 if k == "palestine" else -1
            if t < T_SPLASH:
                st.update(yoff=lerp(0, 175, u * u) - 70 * math.sin(math.pi * u), rot=sgn * 28 * u, mode="fall")
            else:
                st.update(yoff=175 + 7 * math.sin(3 * t + sgn), rot=sgn * 8 * math.sin(2.2 * t), mode="water")
    elif k in ("iraq", "algeria"):
        if t < T_PUSH: x, d = pack(k, t)
        elif t < T_HUG:
            x, d = pack(k, T_PUSH); u = t - T_PUSH; x = P(t) + (x - P(T_PUSH))
            if k == "algeria":
                x += 70 * oc(u / 0.6); d = lerp(-20, 25, io(u / 0.7))
                st.update(rot=22 * math.sin(9 * u) * (1 - 0.5 * cl(u / 1.7)), mode="stumble")
            else:
                st.update(rot=-16 * math.sin(math.pi * cl(u / 0.35)) + 12 * math.sin(7 * u) * cl((u - 0.3) / 0.3), mode="stumble")
                x += 50 * io(u / 1.2); d = lerp(20, -5, io(u / 1.0))
        else:
            xh = hug_x(); d = 10 if k == "algeria" else 0
            x = xh + (52 if k == "algeria" else -52)
            st.update(yoff=-34 - 6 * math.sin(t * 6), rot=(-9 if k == "algeria" else 9), mode="hug")
    else:  # syria
        if t < T_H2H: x, d = pack(k, t)
        else: x = P(t) + h2h(k, t); d = lerp(-30, 35, io((t - T_H2H) / 0.6))
    st.update(x=x, d=d)
    # hops over obstacles / the gap
    if st["mode"] in ("run", "sprint"):
        for cx, half, hh, a, b, excl in ZONES:
            if k in excl or not (a <= t <= b): continue
            if cx - half < x < cx + half:
                u = (x - (cx - half)) / (2 * half)
                st["yoff"] -= hh * 4 * u * (1 - u); st["rot"] -= 10 * math.sin(math.pi * u); st["mode"] = "jump"
    return st

@functools.lru_cache(None)
def hug_x():
    xi, _ = pack("iraq", T_PUSH); xa, _ = pack("algeria", T_PUSH)
    xi = P(T_HUG) + (xi - P(T_PUSH)) + 50; xa = P(T_HUG) + (xa - P(T_PUSH)) + 70
    return (xi + xa) / 2
ZONES = [(BAN, 80, 110, T_SLIP + 0.1, 99, {"morocco"}),
         (WMS + 40, 170, 170, T_HIT, T_RUN, {"morocco"}),
         (MUD, 170, 160, T_LAND - 0.2, 99, {"egypt"}),
         (BCX, L_BR / 2 + 70, 240, T_BREAK - 0.05, 99, {"palestine", "saudi"})]

def cam(t):
    if t >= T_FREEZE: t = T_FREEZE
    if t < 25.2: return P(t)
    if t < 25.9: tau = t - 25.2; return P(25.2) + V * (tau - tau * tau / 1.4)
    if t < T_RUN: return CAM_S
    if t < TJ: return lerp(CAM_S, m_sprint(t) + 240, io((t - T_RUN) / 0.5))
    lag = 760 * io((t - 33.25) / 1.3) * (1 - io((t - 35.3) / 0.9))
    return P(t) + CJ * (1 - io((t - TJ) / 0.8)) - lag

def scr(wx, t): return wx - cam(t) + W / 2

# ---------------------------------------------------------------- drawing the world
def draw_world(cv, t):
    cx = cam(t)
    cv.paste(sky_layer(cx), (0, 0))
    cv.alpha_composite(grass_base(), (0, 1180))
    d = ImageDraw.Draw(cv)
    # far-side tufts (parallax 0.85)
    for i in range(int((cx * 0.85 - 200) // 140), int((cx * 0.85 + W + 200) // 140) + 1):
        rnd = (i * 7919) % 97
        x = i * 140 + rnd - cx * 0.85
        put(cv, ("tuft",), tuft(), x, 1235 + rnd % 40, 1.0)
    # road
    xs = np.arange(-24, W + 25, 8); wxs = xs + cx - W / 2
    ys = np.array([road_y(w) for w in wxs])
    top = list(zip(xs, ys - 100)); bot = list(zip(xs[::-1], (ys + 100)[::-1]))
    d.polygon(top + bot, fill=(240, 152, 72))
    d.polygon(list(zip(xs, ys - 38)) + list(zip(xs[::-1], (ys + 38)[::-1])), fill=(248, 172, 96))
    d.line(top, fill=NAVY, width=9); d.line(bot, fill=NAVY, width=9)
    # dashed white edge lines (world-locked)
    for y_off in (-72, 72):
        for i in range(int((cx - W) // 110), int((cx + W) // 110) + 1):
            a = i * 110 - cx + W / 2; b = a + 55
            if b < -20 or a > W + 20: continue
            d.line([(a, road_y(i * 110) + y_off), (b, road_y(i * 110 + 55) + y_off)], fill=WHITE, width=9)
    # pebbles
    for i in range(int((cx - W) // 75), int((cx + W) // 75) + 1):
        r = (i * 2654435761) % 1000
        x = i * 75 + r % 60 - cx + W / 2; y = road_y(i * 75) + (r % 150) - 75
        if -20 < x < W + 20: d.ellipse((x - 9, y - 5, x + 9, y + 5), fill=(205, 120, 60))
    # start line + finish line
    for lx, rows in ((430, 1), (FIN_X, 1)):
        x = scr(lx, t)
        if -60 < x < W + 60:
            y0 = road_y(lx) - 100
            for j in range(10):
                for c in range(2):
                    col = WHITE if (j + c) % 2 == 0 else NAVY
                    d.rectangle((x - 20 + c * 20, y0 + j * 20, x + c * 20, y0 + j * 20 + 20), fill=col)
            for py in (y0 - 4, y0 + 204):
                d.line([(x, py), (x, py - 170)], fill=NAVY, width=12); d.line([(x, py), (x, py - 170)], fill=(230, 230, 240), width=6)
                for j in range(3):
                    for c in range(4):
                        col = WHITE if (j + c) % 2 == 0 else NAVY
                        d.rectangle((x + 4 + c * 16, py - 170 + j * 16, x + 20 + c * 16, py - 154 + j * 16), fill=col)
    # pond + bridge
    px0, px1 = scr(BX, t), scr(BX + L_BR, t)
    if px1 > -80 and px0 < W + 80:
        ry = road_y(BCX); ys_ = ry + 62
        pit = [(px0 - 34, ry - 101), (px0 - 6, ry + 60), (px0 + 30, ry + 190), (px0 + 110, ry + 245), ((px0 + px1) / 2, ry + 262),
               (px1 - 110, ry + 245), (px1 - 30, ry + 190), (px1 + 6, ry + 60), (px1 + 34, ry - 101)]
        d.polygon(pit, fill=(165, 105, 60)); d.line(pit, fill=NAVY, width=9)
        wat = [(px0 + 2, ys_)] + [(px0 + 2 + j * (px1 - px0 - 4) / 16, ys_ + 6 * math.sin(t * 4 + j)) for j in range(17)] + \
              [(px1 - 2, ys_), (px1 - 24, ry + 182), (px1 - 100, ry + 232), ((px0 + px1) / 2, ry + 246), (px0 + 100, ry + 232), (px0 + 24, ry + 182)]
        d.polygon(wat, fill=(70, 168, 238))
        d.line(wat[1:18], fill=(215, 240, 255), width=7)
        for j in range(3):
            yy = ys_ + 50 + j * 50; ph = t * 2 + j
            d.arc((px0 + 50 + 30 * math.sin(ph), yy - 9, px0 + 140 + 30 * math.sin(ph), yy + 9), 200, 340, fill=(190, 228, 255), width=6)
            d.arc((px1 - 150 + 30 * math.cos(ph), yy - 9, px1 - 60 + 30 * math.cos(ph), yy + 9), 200, 340, fill=(190, 228, 255), width=6)
        draw_bridge(cv, t, px0, px1, ry)
    # banana + mud
    put(cv, ("ban",), sh("banana"), scr(BAN, t), road_y(BAN) + BAN_D - 10, 0.36, 1, rot=0)
    put(cv, ("mud",), sh("mud"), scr(MUD, t), road_y(MUD) + E_D + 8, 0.78, 1)
    # photo-finish line
    if t >= T_FREEZE:
        x = scr(FIN_X, t)
        for j in range(12):
            y = road_y(FIN_X) - 330 + j * 46; d.line([(x, y), (x, y + 26)], fill=RED, width=8)
    # monster bush on the far road edge
    xb = scr(hug_x() + 40, t)
    if -200 < xb < W + 200:
        put(cv, ("bush", 300), bush(300), xb, road_y(hug_x()) - 140, 1.0)

def foreground(cv, t):
    cx = cam(t) * 1.35
    for i in range(int((cx - 300) // 210), int((cx + W + 300) // 210) + 1):
        r = (i * 2654435761) % 1000; x = i * 210 + r % 90 - cx + W / 2
        if r % 3 == 0: put(cv, ("fb", 260), bush(260, (60, 155, 62)), x, 1905 - (r % 40), 1.0)
        else:
            put(cv, ("fl", r % 4), flower(r % 4), x, 1700 + r % 160, 1.0)
            put(cv, ("fl", (r + 1) % 4), flower((r + 1) % 4), x + 55, 1730 + (r * 7) % 150, 0.8)

def draw_bridge(cv, t, px0, px1, ry):
    d = ImageDraw.Draw(cv); deck = ry - 6
    def half(xa, xb, pivot, ang):
        pts = [(xa, deck - 16), (xb, deck - 16), (xb, deck + 18), (xa, deck + 18)]
        a = math.radians(ang); c, s = math.cos(a), math.sin(a); out = []
        for x, y in pts:
            dx, dy = x - pivot[0], y - pivot[1]; out.append((pivot[0] + dx * c - dy * s, pivot[1] + dx * s + dy * c))
        d.polygon(out, fill=(176, 116, 62), outline=NAVY); d.line(out + [out[0]], fill=NAVY, width=7)
        for j in range(1, 6):
            k = j / 6; p = (lerp(out[0][0], out[1][0], k), lerp(out[0][1], out[1][1], k)); q = (lerp(out[3][0], out[2][0], k), lerp(out[3][1], out[2][1], k))
            d.line([p, q], fill=(120, 75, 40), width=4)
    mid = (px0 + px1) / 2
    if t < T_BREAK:
        for x in (px0 + 60, px1 - 60, mid):
            d.line([(x, deck + 18), (x, ry + 190)], fill=NAVY, width=16); d.line([(x, deck + 18), (x, ry + 190)], fill=(150, 100, 55), width=9)
        half(px0 - 10, px1 + 10, (px0, deck), 0)
    else:
        u = io((t - T_BREAK) / 0.45)
        for x in (px0 + 60, px1 - 60):
            d.line([(x, deck + 18), (x, ry + 190)], fill=NAVY, width=16); d.line([(x, deck + 18), (x, ry + 190)], fill=(150, 100, 55), width=9)
        half(px0 - 10, mid - 8, (px0, deck), 62 * u)
        half(mid + 8, px1 + 10, (px1, deck), -62 * u)
        if t < T_BREAK + 0.5:
            for i in range(6):
                a = i * 1.05; r = 140 * oc((t - T_BREAK) / 0.5)
                put(cv, ("blob2",), blob((176, 116, 62)), mid + math.cos(a) * r, deck + math.sin(a) * r * 0.6, 0.6, 1 - cl((t - T_BREAK - 0.3) / 0.2), rot=a * 50)

# ---------------------------------------------------------------- effects
def stride_puffs(cv, k, t):
    if t < T0 + 0.3: return
    om = 2 * math.pi * 2.6; ph = PH[k] * 3
    m0 = math.floor((om * t + ph) / math.pi)
    for j in range(4):
        tk = (math.pi * (m0 - j) - ph) / om; age = t - tk
        if age < 0 or age > 0.55 or tk < T0 + 0.3: continue
        sk = state(k, tk)
        if sk["mode"] not in ("run", "sprint") or sk["yoff"] < -5: continue
        x = scr(sk["x"] - 70 - 60 * age, t); y = road_y(sk["x"]) + sk["d"] - 10 - 30 * age
        put(cv, ("puff",), puff(), x, y, (0.35 + 0.5 * age) * (1.4 if sk["mode"] == "sprint" else 1), 0.85 * (1 - age / 0.55))

def speed_lines(cv, x, y, t, o=1.0):
    d = ImageDraw.Draw(cv)
    for i in range(6):
        r = (i * 37) % 11
        yy = y - 150 + i * 55 + 6 * math.sin(t * 10 + i)
        L = 120 + r * 12; x0 = x - 160 - ((t * 1400 + i * 90) % 220)
        d.line([(x0 - L, yy), (x0, yy)], fill=(255, 255, 255, int(230 * o)), width=7)

def particles(cv, t):
    # banana slip sparkles
    if T_SLIP <= t < T_SLIP + 0.6:
        x, y = scr(BAN, t), road_y(BAN) + BAN_D - 30
        for i in range(6):
            a = i * 1.047; r = 120 * oc((t - T_SLIP) / 0.5)
            put(cv, ("spk",), sparkle(), x + math.cos(a) * r, y + math.sin(a) * r * 0.6, 0.5, 1 - cl((t - T_SLIP - 0.4) / 0.2))
    # crash stars
    if T_HIT <= t < T_HIT + 0.6:
        x = scr(state("egypt", T_HIT)["x"] - 60, t); y = road_y(E0) + E_D - 140
        for i in range(7):
            a = i * 0.9; r = 160 * oc((t - T_HIT) / 0.45)
            put(cv, ("spk",), sparkle(), x + math.cos(a) * r, y + math.sin(a) * r, 0.65, 1 - cl((t - T_HIT - 0.4) / 0.2))
    # Morocco dizzy stars
    if T_HIT + 0.3 <= t < T_RISE:
        s = state("morocco", t); x = scr(s["x"], t) - 120; y = road_y(s["x"]) + s["d"] - 80
        for i in range(3):
            a = t * 5 + i * 2.09
            put(cv, ("spk",), sparkle(), x + math.cos(a) * 70, y + math.sin(a) * 22, 0.42, 1)
    # mud splats
    if T_LAND <= t < T_LAND + 0.8:
        x, y = scr(MUD, t), road_y(MUD) + E_D - 30
        for i in range(8):
            a = math.pi + i * 0.4 - 0.2; u = (t - T_LAND) / 0.7
            put(cv, ("blob",), blob(), x + math.cos(a) * 190 * u, y + math.sin(a) * 160 * u + 260 * u * u, 0.6, 1 - cl((t - T_LAND - 0.55) / 0.25))
    if t >= T_LAND:
        x, y = scr(MUD, t), road_y(MUD) + E_D + 4
        for i in range(3):
            ph = (t * 0.9 + i * 0.33) % 1
            put(cv, ("bub",), puff((150, 105, 65)), x - 80 + i * 80, y - 10 - 30 * ph, 0.18 + 0.1 * ph, 1 - ph)
    # splash
    if T_SPLASH <= t < T_SPLASH + 0.9:
        for k in ("palestine", "saudi"):
            s = state(k, T_SPLASH); x = scr(s["x"], t); y = road_y(BCX) + 60
            for i in range(9):
                a = -math.pi * (0.1 + 0.8 * i / 8); u = (t - T_SPLASH) / 0.8
                put(cv, ("drop",), drop(), x + math.cos(a) * 230 * u, y + math.sin(a) * 300 * u + 420 * u * u, 0.7, 1 - cl((u - 0.7) / 0.3), rot=-math.degrees(a) - 90)
    # hearts
    if t >= T_HUG and t < T_FREEZE:
        x = scr(hug_x(), t); y = road_y(hug_x()) - 330
        for i in range(5):
            ph = ((t - T_HUG) * 0.8 + i * 0.2) % 1
            put(cv, ("hrt",), heart(), x + 60 * math.sin(i * 2.3 + t * 2), y - 260 * ph, 0.45 + 0.2 * ph, 1 - ph)

def monster(cv, t):
    if t < T_MON or t >= T_FREEZE: return
    xh = hug_x(); ry = road_y(xh)
    if t < 37.80:
        u = ob((t - T_MON) / 0.4); x = scr(xh + 40, t); fy = ry - 120 - 150 * u + 150
        put(cv, ("mon",), sh("monster"), x, fy - 150, 1.15 * max(0.3, u), 1)
    elif t < T_HUG:
        u = (t - 37.80) / (T_HUG - 37.80); x = scr(lerp(xh + 40, xh, u), t); y = lerp(ry - 270, ry - 230, u) - 120 * math.sin(math.pi * u)
        put(cv, ("mon",), sh("monster"), x, y, 1.15, 1, rot=-8 * math.sin(math.pi * u))
    else:
        x = scr(xh, t); s = 1.15 * (1 + 0.04 * math.sin(t * 8))
        put(cv, ("mon",), sh("monster"), x, ry - 230, s, 1)

def draw_runners(cv, t):
    sts = {k: state(k, t) for k in KEYS}
    order = sorted(KEYS, key=lambda k: (sts[k]["mode"] == "water", sts[k]["d"]))
    if T_MON <= t < T_FREEZE: monster(cv, t)
    d = ImageDraw.Draw(cv)
    for k in order:
        s = sts[k]; x = scr(s["x"], t)
        if x < -250 or x > W + 250: continue
        gy = road_y(s["x"]) + s["d"]
        fy = gy + s["yoff"]; rot = s["rot"]; clip = None; sq = 1.0
        if s["mode"] in ("run", "sprint", "idle"):
            om = 2 * math.pi * (2.6 if s["mode"] != "idle" else 1.6)
            hop = abs(math.sin(om * t + PH[k] * 3)) * (16 if s["mode"] != "idle" else 10)
            if t < T0 and t >= 16.65: hop *= 0.3; sq = 0.92
            fy -= hop; rot += 4 * math.sin(om * t + PH[k] * 3)
        if s["mode"] == "mud": fy = gy + BODY * 0.42; clip = gy + 10
        if s["mode"] == "water": clip = road_y(BCX) + 62 + 5 * math.sin(t * 3)
        if s["mode"] not in ("fall", "fly", "water") or s["yoff"] > -40:
            sw = 120 * (1 - cl(-s["yoff"] / 300)) if s["mode"] not in ("water", "mud") else 0
            if sw > 10: d.ellipse((x - sw, gy - 16, x + sw, gy + 16), fill=(150, 90, 45))
        if s["mode"] == "sprint": speed_lines(cv, x, fy - 150, t)
        draw_person(cv, k, x, fy, BODY, rot, clip, 1.0, sq, sprite_of(k, t))
        if s["mode"] == "water":
            yw = clip; d = ImageDraw.Draw(cv)
            d.arc((x - 110, yw - 18, x + 110, yw + 18), 0, 180, fill=(220, 240, 255), width=7)
    # mud front lip over Egypt's legs
    if t >= T_LAND:
        x = scr(MUD, t); gy = road_y(MUD) + E_D
        put(cv, ("mudf",), img("mud").crop((0, 40, 363, 118)), x, gy + 14, 0.78, 1)
    return sts

# ---------------------------------------------------------------- HUD ranking
SLOT_X = [1080 - 78 - i * 154 for i in range(7)]          # rank 1 on the right
OUT_T = {"egypt": (25.70, 27.51), "palestine": (T_SPLASH, 34.66), "saudi": (T_SPLASH, 34.66),
         "iraq": (T_HUG, 38.50), "algeria": (T_HUG, 38.50)}
def ranking(t):
    if t < T0 + 0.5: return {k: i for i, k in enumerate(KEYS)}
    if t >= T_FINALE - 0.1: t = T_FREEZE
    alive = [k for k in KEYS if not (k in OUT_T and t >= OUT_T[k][0])]
    alive.sort(key=lambda k: -state(k, t)["x"])
    if t >= T_FIN: alive.sort(key=lambda k: {"syria": 0, "morocco": 1}.get(k, 2))
    out = sorted([k for k in KEYS if k not in alive], key=lambda k: -OUT_T[k][0])
    return {k: i for i, k in enumerate(alive + out)}
def slot_pos(k, t):
    acc = 0.0
    for j in range(6): acc += ranking(t - j * 0.05)[k]
    return acc / 6

def hud(cv, t):
    a_ = cl((t - 3.3) / 0.3)
    if a_ <= 0: return
    pan = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(pan).rounded_rectangle((14, 22, W - 14, 236), radius=40, fill=(255, 255, 255, int(225 * a_)), outline=NAVY + (int(255 * a_),), width=6)
    cv.alpha_composite(pan)
    for k in KEYS:
        if t < NAMED[k] - 0.05: continue
        sp = slot_pos(k, t); fl = math.floor(sp); fr = sp - fl
        x = lerp(SLOT_X[int(fl)], SLOT_X[min(6, int(fl) + 1)], fr)
        out = k in OUT_T and t >= OUT_T[k][1]
        s = ob((t - NAMED[k]) / 0.35) * bump(t, NAMED[k], 0.3, 0.2)
        if 11.5 <= t < 16.5:
            ph = ((t - 11.5) / 0.3) % 7
            if int(ph) == ranking(t)[k]: s *= 1 + 0.12 * math.sin(math.pi * (ph - int(ph)))
        if out: s *= bump(t, OUT_T[k][1], 0.3, 0.25)
        put(cv, ("tok", k, out), token_out(k) if out else token(k), x, 104, s, 1)
        put(cv, ("hn", k), txt(AR[k], 27, WHITE, None, 4, 2, shadow=False), x, 196, s, 1)
        if t >= T0 + 0.5 and not out:
            put(cv, ("rb", ranking(t)[k] + 1), rank_badge(ranking(t)[k] + 1), x - 50, 56, s * 0.9, 1)
        if k == "syria" and t >= T_FIN:
            put(cv, ("crown",), crown(), x + 38, 40, 0.6 * ob((t - T_FIN - 0.2) / 0.4), 1, rot=-20)

# ---------------------------------------------------------------- titles
TITLES = [
    (0.00, 2.35, "السباق الكبير…", 110, YEL, 330, None),
    (1.46, 2.40, "مين بيفوز؟", 100, WHITE, 460, None),
    (2.49, 8.95, "سبع دول:", 92, WHITE, 330, None),
    (9.12, 16.50, "اختار بلدك!", 116, YEL, 330, None),
    (10.22, 16.50, "معك خمس ثواني!", 84, WHITE, 460, None),
    (16.65, 17.50, "استعدّوا…", 124, WHITE, 400, None),
    (17.59, 18.30, "انطلق!", 180, YEL, 420, None),
    (18.39, 21.90, "يا سلام!", 110, YEL, 330, None),
    (19.52, 20.55, "الكل يركض…", 86, WHITE, 460, None),
    (20.62, 21.90, "والمنافسة نار!", 92, (255, 150, 50), 460, None),
    (22.12, 22.65, "أوووه!", 150, YEL, 330, None),
    (22.70, 24.85, "المغرب تزحلق!", 100, WHITE, 330, None),
    (23.40, 24.85, "على قشرة موز!", 86, YEL, 460, None),
    (24.88, 26.30, "ودزّ مصر…", 104, WHITE, 330, None),
    (25.69, 26.30, "في الطين!", 104, (205, 140, 80), 460, None),
    (26.43, 28.55, "بسبب المغرب…", 100, WHITE, 330, None),
    (27.51, 28.55, "مصر خرجت!", 104, RED, 460, None),
    (28.70, 30.85, "بس المغرب قام…", 96, WHITE, 330, None),
    (29.83, 30.85, "وكمّل الركض!", 96, YEL, 460, None),
    (30.97, 31.62, "الجسر!", 160, YEL, 330, None),
    (31.73, 33.45, "فلسطين والسعودية", 86, WHITE, 330, None),
    (32.30, 33.45, "مع بعض…", 92, YEL, 460, None),
    (33.54, 35.60, "الجسر انكسر!", 112, RED, 330, None),
    (34.66, 35.60, "طاحوا في الماي!", 96, (110, 195, 250), 460, None),
    (35.71, 37.25, "العراق دزّ الجزائر…", 84, WHITE, 330, None),
    (37.36, 38.05, "لا لا!", 160, RED, 330, None),
    (38.12, 39.60, "الوحش حضن الاثنين!", 86, (200, 140, 255), 330, None),
    (39.73, 40.60, "بقت سوريا…", 104, WHITE, 330, None),
    (40.67, 42.35, "والمغرب جاي بسرعة!", 86, YEL, 330, None),
    (42.47, 43.40, "راس براس!", 140, YEL, 330, None),
    (43.47, 44.42, "خط النهاية…", 112, WHITE, 330, None),
    (44.48, 46.50, "سوريا تفوز!", 130, YEL, 330, None),
    (45.90, 46.50, "بشعرة!", 130, RED, 470, None),
    (46.68, 48.90, "مبروك سوريا!", 116, YEL, 330, None),
    (47.76, 48.90, "والمغرب ثاني!", 96, WHITE, 460, None),
    (48.99, 51.60, "أكثر بلدين يتابعون", 86, WHITE, 330, None),
    (49.70, 51.60, "قناتنا!", 120, YEL, 460, None),
    (51.73, 53.00, "والكل أبطال!", 124, YEL, 330, None),
    (53.09, END, "بلدك خسر بسبب مين؟", 88, WHITE, 330, None),
]
def title(cv, t, title_max=99.0):
    for a, b, text, size, fill, y, pill in TITLES:
        if a > title_max: continue
        if not (a <= t <= b + 0.2): continue
        put(cv, ("T", text, size, fill, pill), txt(text, size, fill, pill), 540, y, ob((t - a) / 0.35), 1 - cl((t - b) / 0.2))
    # intro: each country name as it is called
    for k in KEYS:
        a = NAMED[k]; b = a + 0.78 if k != "morocco" else 8.95
        if a <= t <= b + 0.15:
            put(cv, ("NM", k), txt(AR[k], 104, WHITE, COL[k], 40, 10), 540, 470, ob((t - a) / 0.3), 1 - cl((t - b) / 0.15))

# ---------------------------------------------------------------- zoom / shake
def zoom_focus(t):
    def fM(tt):
        s = state("morocco", tt); return scr(s["x"], tt), road_y(s["x"]) - 180
    def fCrash(tt): return (scr(WMS, tt) + scr(MUD, tt)) / 2, road_y(MUD) - 160
    def fBr(tt): return scr(BCX, tt), road_y(BCX) - 60
    def fHug(tt): return scr(hug_x(), tt), road_y(hug_x()) - 200
    def fFin(tt): return scr(FIN_X, tt), road_y(FIN_X) - 170
    Z = [(23.35, 24.95, 1.14, fM), (24.95, 28.55, 1.2, fCrash), (33.45, 35.2, 1.16, fBr), (37.30, 39.0, 1.16, fHug),
         (43.55, T_FINALE, 1.32, fFin)]
    best = (0, 1.0, (W / 2, H / 2))
    for a, b, z, f in Z:
        e = io((t - a) / 0.35) * (1 - io((t - b) / 0.45))
        if e > best[0]: best = (e, z, f(min(t, T_FREEZE)))
    e, z, (fx, fy) = best
    return 1 + (z - 1) * e, lerp(W / 2, fx, e), lerp(H / 2 + 200, fy, e) if e > 0 else H / 2
SHAKES = [(T_SLIP, 6), (T_HIT, 16), (T_LAND, 12), (T_BREAK, 14), (T_SPLASH, 16), (T_PUSH, 8), (T_HUG, 12), (T_FIN, 10)]
def shake(t):
    dx = dy = 0.0
    for ts, a in SHAKES:
        if 0 <= t - ts < 0.6:
            e = a * math.exp(-(t - ts) / 0.16); dx += e * math.sin(70 * (t - ts)); dy += e * math.cos(55 * (t - ts))
    return dx, dy

# ---------------------------------------------------------------- finale
FINALE = {"syria": (540, 1690, 380), "morocco": (225, 1690, 320), "algeria": (850, 1690, 290),
          "palestine": (160, 1400, 250), "saudi": (400, 1400, 250), "egypt": (680, 1400, 250), "iraq": (920, 1400, 250)}
FIN_IN = {"syria": T_FINALE, "morocco": 47.76, "palestine": 51.73, "saudi": 51.83, "egypt": 51.93, "iraq": 52.03, "algeria": 52.13}
def finale(cv, t):
    order = ["palestine", "saudi", "egypt", "iraq", "morocco", "algeria", "syria"]
    d = ImageDraw.Draw(cv)
    for k in order:
        a = FIN_IN[k]
        if t < a: continue
        x, fy, body = FINALE[k]
        u = ob((t - a) / 0.45); hop = abs(math.sin(2 * math.pi * 1.7 * t + PH[k] * 2)) * 22
        sw = body * 0.38; d.ellipse((x - sw, fy - 14, x + sw, fy + 14), fill=(70, 140, 55))
        draw_person(cv, k, x, fy - hop - (1 - u) * 300, body * max(0.2, u), 6 * math.sin(2 * math.pi * 1.7 * t + PH[k]), None, cl((t - a) / 0.2))
    if t >= T_FINALE + 0.2:
        x, fy, body = FINALE["syria"]; hop = abs(math.sin(2 * math.pi * 1.7 * t + PH["syria"] * 2)) * 22
        put(cv, ("trophy",), sh("trophy"), x + 150, fy - body * 1.05 - hop, 0.62 * ob((t - T_FINALE - 0.2) / 0.4), 1, rot=-10 + 5 * math.sin(t * 4))
    if t >= 47.95:
        x, fy, body = FINALE["morocco"]; hop = abs(math.sin(2 * math.pi * 1.7 * t + PH["morocco"] * 2)) * 22
        put(cv, ("medal",), sh("medal"), x + 20, fy - body * 0.5 - hop, 0.8 * ob((t - 47.95) / 0.4), 1, rot=4 * math.sin(t * 3))
    if 48.99 <= t < 51.8:
        for i in range(8):
            ph = ((t - 48.99) * 0.6 + i / 8) % 1
            x = [235, 540][i % 2] + 120 * math.sin(i * 1.9 + t)
            put(cv, ("hrt",), heart(), x, 1250 - 380 * ph, 0.4 + 0.2 * ph, (1 - ph) * cl((51.6 - t) / 0.3))

def confetti(cv, t, t0):
    if t < t0: return
    d = ImageDraw.Draw(cv); cols = [YEL, RED, (60, 170, 90), (90, 160, 240), (255, 120, 180), WHITE]
    for i in range(70):
        r = (i * 2654435761) % 10007
        x0 = r % W; sp = 260 + r % 260; ph = (r % 97) / 97
        y = -40 + ((t - t0) * sp + ph * 600) % (H + 80)
        if (t - t0) * sp + ph * 600 < y + 40 - 1e-6 and t - t0 < 0.01: continue
        x = x0 + 40 * math.sin(t * 3 + i); a = t * 6 + i
        w, h = 14 * abs(math.cos(a)) + 4, 22
        d.polygon([(x - w, y - h / 2), (x + w, y - h / 2 + 6), (x + w, y + h / 2), (x - w, y + h / 2 - 6)], fill=cols[i % 6], outline=NAVY)

def tops(cv, t):
    if 0.3 <= t < 16.6:
        pose = "T13" if t < 9.12 else ("T12" if t < 11.5 else "T28")
        im = img(pose); s = 340 / im.height * ob((t - 0.3) / 0.45) * bump(t, 9.12, 0.3, 0.06) * (1 - ic((t - 16.3) / 0.3))
        put(cv, ("tops", pose), with_shadow(im), 125, 1915 - im.height * s / 2, s, 1)

# ---------------------------------------------------------------- frame
FIN_X = 0.0
def _fin():
    return state("syria", T_FIN)["x"] + 45
def frame(t, hud_t=None, replay=False, ui=True, title_max=99.0, cta=True):
    if t < T_FINALE:
        sc = Image.new("RGBA", (W, H), WHITE + (255,))
        draw_world(sc, t)
        draw_runners(sc, t)
        if T_FIN - 0.3 < t: pass
        for k in KEYS:
            if t < T_FREEZE: stride_puffs(sc, k, t)
        particles(sc, t)
        foreground(sc, t)
        # «خرج» stamps
        for ks, b, word in ((("egypt",), 27.51, "خرجت!"), (("palestine", "saudi"), 34.66, "خرجوا!"), (("iraq", "algeria"), 38.50, "خرجوا!")):
            if b <= t < b + 1.4 and t < T_FREEZE and not replay:
                xs_ = [state(k, t)["x"] for k in ks]; wx = sum(xs_) / len(xs_)
                x = scr(wx, t); y = road_y(wx) - BODY * 1.35
                put(sc, ("out", word), txt(word, 70, WHITE, RED, 28, 6), x, y, ob((t - b) / 0.3), 1 - cl((t - b - 1.2) / 0.2), rot=-8)
        z, fx, fy = zoom_focus(t)
        if z > 1.001:
            bw, bh = W / z, H / z
            x0 = min(max(fx - bw / 2, 0), W - bw); y0 = min(max(fy - bh / 2, 0), H - bh)
            sc = sc.crop((int(x0), int(y0), int(x0 + bw), int(y0 + bh))).resize((W, H), Image.BICUBIC)
        dx, dy = shake(t)
        if abs(dx) + abs(dy) > 0.5:
            cv = Image.new("RGBA", (W, H), WHITE + (255,)); cv.alpha_composite(sc, (int(dx), int(dy)))
            if dx > 0: cv.alpha_composite(sc.crop((0, 0, int(dx) + 1, H)), (0, int(dy)))
        else: cv = sc
        if t >= T_FREEZE:      # photo-finish frame
            fr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(fr)
            d.rectangle((0, 0, W - 1, H - 1), outline=WHITE, width=34); d.rectangle((34, 34, W - 35, H - 35), outline=NAVY, width=6)
            cv.alpha_composite(fr)
    else:
        cv = Image.new("RGBA", (W, H), WHITE + (255,))
        draw_world(cv, T_FREEZE + 0.0) if False else None
        cxf = cam(T_FREEZE)
        cv.paste(sky_layer(cxf), (0, 0)); cv.alpha_composite(grass_base(), (0, 1180))
        d = ImageDraw.Draw(cv)
        xs = np.arange(-24, W + 25, 8); ys = np.array([1400 + 18 * math.sin((x + cxf) / 300) for x in xs])
        d.polygon(list(zip(xs, ys - 70)) + list(zip(xs[::-1], (ys + 70)[::-1])), fill=(240, 152, 72))
        d.line(list(zip(xs, ys - 70)), fill=NAVY, width=9); d.line(list(zip(xs, ys + 70)), fill=NAVY, width=9)
        for i in range(9):
            x = 60 + i * 125; put(cv, ("fl", i), flower(i), x, 1830 + 30 * (i % 2), 1.0)
        finale(cv, t)
        confetti(cv, t, T_FINALE)
    if replay:
        cv.alpha_composite(vignette())
        hud(cv, hud_t)
        put(cv, ("rp",), replay_badge(), 540, 340, bump(hud_t, hud_t, 0.3, 0.0), 1)
        return cv
    # flashes
    for c, a in ((17.59, 0.5), (T_FIN, 1.0), (T_FINALE, 0.8)):
        f = (1 - abs(t - c) / 0.22) * a
        if f > 0: cv.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * f))))
    if not ui: return cv
    hud(cv, t)
    title(cv, t, title_max)
    if 10.22 <= t < 16.8:
        rem = max(0.0, 16.5 - max(t, 11.5)); n = min(5, math.ceil(rem - 1e-6)) if t >= 11.5 else 5
        frac = int(round(rem / 5 * 60)); s = ob((t - 10.22) / 0.4) * (bump(t, 16.5 - n, 0.25, 0.1) if 11.5 <= t < 16.5 else 1)
        put(cv, ("cd", n, frac), countdown_img(n, frac), 540, 680, s, 1 - cl((t - 16.5) / 0.25))
    tops(cv, t)
    if t >= 54.76 and cta:
        put(cv, ("cbar",), comment_bar("اكتب في التعليقات 👇".replace(" 👇", "")), 540, 490 + 6 * math.sin(t * 3), ob((t - 54.76) / 0.4) * 0.92, 1)
    if t >= 56.02 and cta:
        S = 56.02; done = t >= S + 0.6
        put(cv, ("sub", done), sub_btn(done), 470, 670, ob((t - S) / 0.35) * bump(t, S + 0.6, 0.3, 0.15), 1)
        on = t >= S + 0.9
        put(cv, ("bell", on), bell(on), 760, 668, 0.55 * ob((t - S) / 0.4), 1, rot=(14 * math.sin(t * 22) * cl(1 - (t - S - 0.9) / 1.0)) if on else 0)
    return cv

FIN_X = _fin()

# ---------------------------------------------------------------- slow-motion replays (inserted; the voice pauses meanwhile)
@functools.lru_cache(None)
def vignette():
    a = np.zeros((H, W), np.float32); yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
    a = np.clip((r - 0.55) / 0.5, 0, 1) * 150
    im = Image.new("RGBA", (W, H), (10, 20, 50, 0)); im.putalpha(Image.fromarray(a.astype(np.uint8)))
    tint = Image.new("RGBA", (W, H), (255, 230, 180, 28)); im.alpha_composite(tint); return im
@functools.lru_cache(None)
def replay_badge():
    t = txt("إعادة بالتصوير البطيء", 62, WHITE, None, 6, 4, shadow=False)
    w, h = t.width + 120, 120
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=40, fill=NAVY, outline=WHITE, width=6)
    d.ellipse((w - 82, 38, w - 38, 82), fill=RED, outline=WHITE, width=5)
    im.alpha_composite(t, (30, (h - t.height) // 2)); return with_shadow(im)
#        insert at   replay a → b   rate
INS = [(28.40, 23.30, 25.95, 0.75), (35.62, 33.35, 34.95, 0.55), (39.62, 36.25, 38.65, 0.80), (46.52, 43.55, 44.52, 0.33)]
INS = [(ti, a, b, r, (b - a) / r) for ti, a, b, r in INS]
END_V = END + sum(i[4] for i in INS)
def v_of(t):            # story time → video time
    return t + sum(i[4] for i in INS if i[0] <= t)
def frame_v(tv):
    off = 0.0
    for ti, a, b, r, dur in INS:
        if tv < ti + off: break
        if tv < ti + off + dur:
            u = tv - (ti + off); ts = a + u * r
            cv = frame(ts, hud_t=ti, replay=True)
            f = max(1 - u / 0.18, 1 - (dur - u) / 0.18)
            if f > 0: cv.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(220 * f))))
            return cv
        off += dur
    return frame(tv - off)

def render(path, t0=0.0, t1=None):
    t1 = END_V if t1 is None else t1
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-color_primaries", "bt709",
           "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(round(t0 * FPS)), int(round(t1 * FPS))):
        p.stdin.write(frame_v(i / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()

# ---------------------------------------------------------------- sound
sys.path.insert(0, HERE)
import sfx
SR = sfx.SR
def _noise(dur, seed=1): return np.random.RandomState(seed).normal(0, 1, int(SR * dur))
def whistle():
    n = int(SR * 0.7); tt = np.arange(n) / SR
    f = 2600 + 120 * np.sign(np.sin(2 * np.pi * 28 * tt))
    return 0.22 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, tt / 0.02) * np.minimum(1, (0.7 - tt) / 0.08)
def splash():
    x = sfx.lowpass(_noise(0.9, 3), 1800); n = len(x); tt = np.arange(n) / SR
    return 0.6 * x * np.exp(-tt / 0.25) / (np.abs(x).max() + 1e-9)
def squish():
    x = sfx.lowpass(_noise(0.5, 5), 500); tt = np.arange(len(x)) / SR
    return 0.7 * x * np.exp(-tt / 0.15) * (1 + 0.5 * np.sin(2 * np.pi * 18 * tt)) / (np.abs(x).max() + 1e-9)
def shutter():
    a = sfx.click(); b = sfx.lowpass(_noise(0.12, 7), 4000) * 0.3
    out = np.zeros(int(SR * 0.25)); out[:len(a)] += a; out[int(SR * 0.08):int(SR * 0.08) + len(b)] += b; return out
def cheer():
    x = _noise(2.4, 9); x = sfx.lowpass(x, 2200) - sfx.lowpass(x, 500); tt = np.arange(len(x)) / SR
    return 0.5 * x * np.minimum(1, tt / 0.4) * np.minimum(1, (2.4 - tt) / 0.8) / (np.abs(x).max() + 1e-9)
def crack():
    x = sfx.lowpass(_noise(0.3, 11), 3000); tt = np.arange(len(x)) / SR
    return 0.8 * x * np.exp(-tt / 0.06) / (np.abs(x).max() + 1e-9)
def tick():
    n = int(SR * 0.08); tt = np.arange(n) / SR
    return 0.5 * np.sin(2 * np.pi * 1900 * tt) * np.exp(-tt / 0.015)
sfx.FX.update(thud=sfx.thud, whistle=whistle, splash=splash, squish=squish, shutter=shutter, cheer=cheer, crack=crack, tick=tick)

EVENTS = [
    (0.1, "whooshS", .6), (1.46, "popB", .7),
    *[(NAMED[k], "pop", .85) for k in KEYS], (9.12, "ding", .5), (10.22, "popB", .8),
    *[(11.5 + i, "tick", 1.0) for i in range(5)],
    (16.65, "drum", .6), (T0, "whistle", 1.0), (T0 + 0.05, "whoosh", .7), (18.39, "cheer", .35),
    (T_SLIP, "boing", .9), (T_SLIP + 0.05, "whooshS", .7), (T_HIT, "thud", 1.0), (T_HIT + 0.02, "rattle", .6),
    (T_LAND, "squish", .9), (27.51, "wrong", .5), (T_RISE, "rise", .5), (T_RUN, "whoosh", .8),
    (30.97, "drum", .7), (T_BREAK, "crack", 1.0), (T_BREAK + 0.05, "thud", .6), (T_SPLASH, "splash", 1.0), (34.66, "wrong", .4),
    (T_PUSH, "thud", .7), (T_MON, "boing", .8), (T_HUG, "popB", .9), (T_HUG + 0.1, "chime", .6) if False else (T_HUG + 0.1, "ding", .5),
    (38.5, "wrong", .4), (40.67, "whoosh", .8), (42.47, "drum", .8), (43.47, "rise", .6),
    (T_FIN, "shutter", 1.0), (T_FIN + 0.05, "ding", .7), (45.9, "pop", .8), (T_FINALE, "cheer", .55), (T_FINALE + 0.05, "coin", .8),
    (47.95, "coin", .7), (48.99, "pop", .6), (51.73, "popB", .8), *[(FIN_IN[k], "pop", .7) for k in ("palestine", "saudi", "egypt", "iraq", "algeria")],
    (53.09, "popB", .7), (54.76, "popB", .9), (56.02, "popB", .8), (56.62, "click", .9), (56.92, "ding", .7)]

if __name__ == "__main__":
    if len(sys.argv) == 3:
        a, b = float(sys.argv[1]), float(sys.argv[2])
        for tt in np.arange(a, b, 0.5): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    if len(sys.argv) == 2:
        for tt in map(float, sys.argv[1].split(",")): frame_v(tt).convert("RGB").save(f"ref/v_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    render("out/short6_raw.mp4")
    EV = [(v_of(t), n, vol) for t, n, vol in EVENTS]
    off = 0.0
    for ti, a, b, r, dur in INS:
        st = ti + off
        EV += [(st, "whooshD", .7), (st + 0.05, "click", .6), (st + dur - 0.15, "whooshS", .6)]
        EV += [(st + (te - a) / r, n, vol * 0.7) for te, n, vol in EVENTS if a <= te < b and n not in ("cheer",)]
        off += dur
    sfx.build(EV, END_V, "out/Short6_SFX.wav")
    parts, prev, flt = [], 0.0, []
    for j, (ti, a, b, r, dur) in enumerate(INS):
        flt.append(f"[0:a]atrim={prev}:{ti},asetpts=N/SR/TB[p{j}];anullsrc=r=44100:cl=mono,atrim=0:{dur:.3f}[s{j}]"); parts += [f"[p{j}]", f"[s{j}]"]; prev = ti
    flt.append(f"[0:a]atrim={prev},asetpts=N/SR/TB[pz]"); parts.append("[pz]")
    flt.append("".join(parts) + f"concat=n={len(parts)}:v=0:a=1[o]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "audio/voice_edit.mp3", "-filter_complex", ";".join(flt),
                    "-map", "[o]", "-ar", "44100", "-ac", "1", "-b:a", "192k", "audio/voice_long.mp3"])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/short6_raw.mp4", "-i", "audio/voice_long.mp3",
                    "-i", "out/Short6_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Short6_CountryRace_preview.mp4"])
