"""Long-format riddle 5, 1920x1080: «الصادق الوحيد» — logic riddle in the classroom.
The window is broken; Laila: «Samer did it», Samer: «Laila is lying», Karim: «I did not». Only one tells the truth:
Laila & Samer contradict, so one of them is truthful -> Karim lies -> Karim broke it; Samer is the truthful one.
Speech bubbles, link arrow, stamp and badges are drawn in code; the ball is cut out of the background.
Synced to r5/audio/voice_edit.mp3 (original voice + one inserted 5 s silence after «معك خمس ثوانٍ!»).
Run from r5/:  python3 ../tools/long5.py [t0 t1] | [t1,t2,...]  (stills)"""
import sys, os, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import scipy.signal as ss

W, H, FPS = 1920, 1080, 30
NAVY = (20, 35, 74); WHITE = (255, 255, 255)
YEL = (255, 201, 40); BLU = (52, 120, 230); RED = (232, 62, 62); GRN = (40, 175, 90)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "Omnes.ttf")
TOPS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tops")
CUT = "cut"
END = 66.8
os.makedirs("out", exist_ok=True); os.makedirs("ref", exist_ok=True)

# ---------------------------------------------------------------- easing
def cl(x): return max(0.0, min(1.0, x))
def ob(x, s=1.9):
    x = cl(x) - 1; return x * x * ((s + 1) * x + s) + 1
def oc(x): x = cl(x); return 1 - (1 - x) ** 3
def ic(x): x = cl(x); return x ** 3
def io(x): x = cl(x); return 3 * x * x - 2 * x * x * x
def lerp(a, b, k): return a + (b - a) * k
def bump(t, a, d=0.3, amt=0.15): return 1 + amt * math.sin(math.pi * cl((t - a) / d))
def life(t, a, b, fi=0.35, fo=0.25):
    if t < a or t > b: return 0.0
    return ob((t - a) / fi) * (1 - ic((t - (b - fo)) / fo))

# ---------------------------------------------------------------- art
def with_shadow(im, blur=12, dy=12, op=0.22, pad=40):
    w, h = im.width + 2 * pad, im.height + 2 * pad
    a = Image.new("L", (w, h), 0); a.paste(im.getchannel("A"), (pad, pad + dy))
    a = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * op))
    sh = Image.new("RGBA", (w, h), NAVY + (0,)); sh.putalpha(a); sh.alpha_composite(im, (pad, pad))
    return sh

@functools.lru_cache(None)
def img(name):
    p = f"{CUT}/{name}.png" if os.path.exists(f"{CUT}/{name}.png") else f"{TOPS}/{name}.png"
    return Image.open(p).convert("RGBA")
@functools.lru_cache(None)
def sh(name): return with_shadow(img(name))
@functools.lru_cache(None)
def sil(name, col=(38, 52, 96, 255)):
    im = img(name); s = Image.new("RGBA", im.size, col); s.putalpha(im.getchannel("A"))
    return s

@functools.lru_cache(None)
def font(size): return ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)

@functools.lru_cache(None)
def txt(text, size, fill=WHITE, pill=None, padx=36, pady=14, outline=NAVY, shadow=True):
    stroke = max(5, size // 9)
    f = font(size)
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
        if len(_RS) > 2500: _RS.clear()
        _RS[k] = im.resize((max(1, int(im.width * q)), max(1, int(im.height * q))), Image.BICUBIC) if q != 1 else im
    return _RS[k]

def put(cv, key, im, x, y, s=1.0, o=1.0, rot=0.0, anchor="c"):
    if s <= 0.01 or o <= 0.004: return
    im2 = scaled(key, im, s)
    if rot: im2 = im2.rotate(rot, Image.BICUBIC, expand=True)
    if o < 0.999:
        im2 = im2.copy(); im2.putalpha(im2.getchannel("A").point(lambda v: int(v * o)))
    x0 = int(round(x - im2.width / 2))
    y0 = int(round(y - im2.height / 2)) if anchor == "c" else int(round(y - im2.height))
    cx0, cy0 = max(0, x0), max(0, y0); cx1, cy1 = min(W, x0 + im2.width), min(H, y0 + im2.height)
    if cx1 <= cx0 or cy1 <= cy0: return
    cv.alpha_composite(im2.crop((cx0 - x0, cy0 - y0, cx1 - x0, cy1 - y0)), (cx0, cy0))

# ---- drawn kit (shared look with riddle 1) ----
@functools.lru_cache(None)
def card(n, col=NAVY, D=150):
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, D - 5, D - 5), radius=30, fill=col, outline=WHITE, width=7)
    d.text((D / 2, D / 2 + 4), str(n), font=font(int(D * 0.5)), fill=WHITE, anchor="mm", stroke_width=6, stroke_fill=NAVY)
    return with_shadow(im, 10, 10, 0.25, 30)

@functools.lru_cache(None)
def star(D=200):
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = D / 2; pts = []
    for i in range(10):
        r = D * (0.47 if i % 2 == 0 else 0.2); a = -math.pi / 2 + i * math.pi / 5
        pts.append((c + r * math.cos(a), c + r * math.sin(a) + D * 0.03))
    d.polygon(pts, fill=YEL); d.line(pts + [pts[0]], fill=NAVY, width=max(5, D // 22), joint="curve")
    return with_shadow(im, 8, 8, 0.22, 24)

@functools.lru_cache(None)
def hud_score(n):
    t = txt(str(n), 64, WHITE, None, 6, 4, shadow=False)
    w, h = 250, 110
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=50, fill=NAVY, outline=WHITE, width=6)
    s = star(110).resize((100, 100), Image.LANCZOS); im.alpha_composite(s, (8, 4))
    im.alpha_composite(t, (int(160 - t.width / 2 + 10), int(h / 2 - t.height / 2)))
    return with_shadow(im, 9, 9, 0.22, 30)

@functools.lru_cache(None)
def lens_icon():
    im = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(190, 190), (280, 280)], fill=NAVY, width=44); d.line([(195, 195), (275, 275)], fill=(150, 90, 50), width=28)
    d.ellipse((20, 20, 210, 210), fill=(210, 235, 255), outline=NAVY, width=18)
    d.ellipse((55, 55, 95, 95), fill=WHITE)
    return im

@functools.lru_cache(None)
def shadow_icon():
    im = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((40, 60, 260, 280), fill=(30, 40, 60, 230))
    d.ellipse((90, 20, 210, 140), fill=(30, 40, 60, 230))
    return im

@functools.lru_cache(None)
def badge(text, col, iconname):
    icon = lens_icon() if iconname == "lens" else shadow_icon()
    t = txt(text, 64, WHITE, None, 10, 8, shadow=False)
    w, h = max(400, t.width + 80), 330
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=46, fill=col, outline=NAVY, width=9)
    ic_ = icon.resize((150, int(icon.height * 150 / icon.width)), Image.LANCZOS)
    im.alpha_composite(ic_, (int(w / 2 - ic_.width / 2), 30))
    im.alpha_composite(t, (int(w / 2 - t.width / 2), h - t.height - 22))
    return with_shadow(im)

@functools.lru_cache(None)
def puff():
    im = Image.new("RGBA", (120, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((6, 6, 114, 114), fill=(238, 240, 246), outline=NAVY, width=6); return im

@functools.lru_cache(None)
def sparkle(col=YEL):
    im = Image.new("RGBA", (90, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    p = [(45, 2), (55, 35), (88, 45), (55, 55), (45, 88), (35, 55), (2, 45), (35, 35)]
    d.polygon(p, fill=col); d.line(p + [p[0]], fill=NAVY, width=5); return im

@functools.lru_cache(None)
def mark(kind, D=180):
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if kind == "x":
        m = D * 0.18
        for p, q in [((m, m), (D - m, D - m)), ((D - m, m), (m, D - m))]:
            d.line([p, q], fill=NAVY, width=int(D * .24)); d.line([p, q], fill=RED, width=int(D * .15))
    elif kind == "ok":
        d.ellipse((6, 6, D - 6, D - 6), fill=GRN, outline=NAVY, width=10)
        d.line([(D * .27, D * .52), (D * .44, D * .68), (D * .74, D * .34)], fill=WHITE, width=int(D * .11), joint="curve")
    elif kind == "pause":
        d.ellipse((6, 6, D - 6, D - 6), fill=WHITE, outline=NAVY, width=12)
        for x in (D * .36, D * .58): d.rounded_rectangle((x, D * .3, x + D * .11, D * .7), radius=8, fill=NAVY)
    return with_shadow(im)

@functools.lru_cache(None)
def stamp(text):
    t = txt(text, 84, RED, None, 10, 4, shadow=False)
    w, h = t.width + 60, t.height + 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, w - 7, h - 7), radius=20, fill=WHITE, outline=RED, width=12)
    im.alpha_composite(t, (30, 20)); return with_shadow(im)

def ring_timer(n, frac):
    D = 230; im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((6, 6, D - 6, D - 6), fill=WHITE, outline=NAVY, width=10)
    col = RED if n <= 1 else YEL
    d.arc((22, 22, D - 22, D - 22), -90, -90 + 360 * frac, fill=col, width=26)
    d.text((D / 2, D / 2 + 4), str(n), font=font(110), fill=NAVY if n > 1 else RED, anchor="mm")
    return with_shadow(im)

# ================================================================ riddle 5: «الصادق الوحيد» (logic: only one tells the truth)
@functools.lru_cache(None)
def classroom(): return Image.open(f"{CUT}/B18.jpg").convert("RGBA").resize((1920, 1080), Image.LANCZOS)
@functools.lru_cache(None)
def ball():
    """the football, cut out of the classroom picture itself (circle mask)"""
    bg = classroom(); cx, cy, r = 1686, 957, 62
    im = bg.crop((cx - r, cy - r, cx + r, cy + r)).copy()
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).ellipse((1, 1, 2 * r - 2, 2 * r - 2), fill=255)
    im.putalpha(m); return with_shadow(im, 8, 8, 0.25, 24)

# ---------------------------------------------------------------- audio timeline
GAPS = [(29.30, 5.0)]                       # think countdown, right after «معك خمس ثوانٍ!» (ends 29.13)
def T(x): return x + sum(d for g, d in GAPS if x >= g)
CD = T(29.30) - 5.0

# ---------------------------------------------------------------- camera
FULL_CAM = (960, 540, 1.0, 960, 540)
WIN_CAM = (1640, 664, 1.6, 1190, 540)
def cam_at(t):
    keys = [(0, FULL_CAM), (T(4.42), FULL_CAM), (T(4.42) + 0.55, WIN_CAM), (T(6.45), WIN_CAM), (T(6.45) + 0.7, FULL_CAM)]
    c = keys[0][1]
    for (a, ca), (b, cb) in zip(keys, keys[1:]):
        if a <= t < b:
            k = io((t - a) / (b - a)) if b > a else 1
            return tuple(lerp(u, v, k) for u, v in zip(ca, cb))
        c = cb
    return c
def cam(t):
    fx, fy, z, ax, ay = cam_at(t)
    ox, oy = ax - fx * z, ay - fy * z
    ox = min(0, max(W - 1920 * z, ox)); oy = min(0, max(H - 1080 * z, oy))   # never show past the background
    return ox, oy, z
def wpt(c, x, y): ox, oy, z = c; return ox + x * z, oy + y * z

# ---------------------------------------------------------------- people (feet x, y, height, pop time)
TEACH = ("E119_teacher", 1780, 1045, 600, T(6.63))
KIDS = {"laila": ("E119_laila", 760, 1040, 470, T(8.81)),
        "samer": ("E119_samer", 1120, 1040, 470, T(9.15)),
        "karim": ("E119_karim", 1480, 1040, 470, T(9.50))}
LEAVE = T(60.05)                            # everybody leaves before the «استعد!» card

# ---------------------------------------------------------------- speech bubbles (drawn in code)
PINK = (245, 110, 170); ORNG = (255, 160, 50)
SAY = {"laila": ("ليلى", ("سامر هو", "الذي كسرها!"), PINK, T(14.21)),
       "samer": ("سامر", ("ليلى تكذب!",), (80, 175, 255), T(17.07)),
       "karim": ("كريم", ("أنا لم", "أكسرها!"), ORNG, T(19.55))}
BUB_Y = 395; BUB_W = 340
@functools.lru_cache(None)
def bubble(name, lines, col):
    fn, fl = font(42), font(54)
    lh = 66; h = 26 + 52 + lh * len(lines) + 22
    w, tail = BUB_W, 46
    im = Image.new("RGBA", (w, h + tail), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(w / 2 - 30, h - 12), (w / 2 + 30, h - 12), (w / 2 + 4, h + tail - 4)], fill=WHITE, outline=NAVY)
    d.line([(w / 2 - 30, h - 8), (w / 2 + 2, h + tail - 6), (w / 2 + 30, h - 8)], fill=NAVY, width=7, joint="curve")
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=38, fill=WHITE, outline=NAVY, width=7)
    d.polygon([(w / 2 - 25, h - 14), (w / 2 + 25, h - 14), (w / 2 + 3, h + tail - 14)], fill=WHITE)
    d.text((w / 2, 26 + 26), name, font=font(48), fill=col, anchor="mm", stroke_width=8, stroke_fill=NAVY)   # coloured name, navy stroke
    for i, ln in enumerate(lines):
        d.text((w / 2, 26 + 52 + lh * i + lh / 2), ln, font=fl, fill=NAVY, anchor="mm")
    return with_shadow(im, 9, 9, 0.22, 30)
def bub_anchor(k): return KIDS[k][1], BUB_Y        # centre of the bubble body

# ---------------------------------------------------------------- answer visuals
@functools.lru_cache(None)
def link_arc():
    """yellow double arrow from Laila's bubble to Samer's bubble (over their tops)"""
    x0, x1 = KIDS["laila"][1], KIDS["samer"][1]; w = x1 - x0 + 120; h = 100
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(60 + (w - 120) * s, h - 22 - 48 * math.sin(math.pi * s)) for s in np.linspace(0, 1, 40)]
    d.line(pts, fill=NAVY, width=22, joint="curve"); d.line(pts, fill=YEL, width=12, joint="curve")
    for (ax, ay), (bx, by) in ((pts[0], pts[3]), (pts[-1], pts[-4])):
        ang = math.atan2(ay - by, ax - bx)
        tri = [(ax + 10 * math.cos(ang), ay + 10 * math.sin(ang)),
               (ax - 30 * math.cos(ang) + 20 * math.cos(ang + 1.57), ay - 30 * math.sin(ang) + 20 * math.sin(ang + 1.57)),
               (ax - 30 * math.cos(ang) - 20 * math.cos(ang + 1.57), ay - 30 * math.sin(ang) - 20 * math.sin(ang + 1.57))]
        d.polygon(tri, fill=YEL, outline=NAVY)
    return im

def badge_state(k, t):
    """small ✓ / ✗ on a bubble's top corner while the logic is explained, then the final verdict"""
    if k == "laila":
        if T(35.65) <= t < T(38.08): return "ok", T(35.65)
        if T(38.08) <= t < T(40.70): return "x", T(38.08)
        if T(52.31) <= t: return "x", T(52.31)
    if k == "samer":
        if T(37.02) <= t < T(39.57): return "x", T(37.02)
        if T(39.57) <= t < T(40.70): return "ok", T(39.57)
        if T(52.31) <= t: return "ok", T(52.31)
    return None, 0

# ---------------------------------------------------------------- Tops host
POSES = [(0, "T02"), (T(3.35), "T28"), (T(4.42), "T34"), (T(6.63), "T12"), (T(10.64), "T29"), (T(13.04), "T20"),
         (T(16.00), "T08"), (T(18.42), "T20"), (T(20.97), "T10"), (T(24.52), "T29"), (CD, "T31"), (T(30.21), "T22"),
         (T(31.14), "T13"), (T(32.04), "T08"), (T(35.65), "T20"), (T(40.80), "T10"), (T(44.06), "T22"), (T(45.95), "T13"),
         (T(49.10), "T08"), (T(50.95), "T12"), (T(52.31), "T46"), (T(54.57), "T10"), (T(55.60), "T14"), (T(60.40), "T55")]
def tops(cv, t):
    pose, a = POSES[0][1], 0
    for tt, p_ in POSES:
        if t >= tt: pose, a = p_, tt
    im = img(pose); h = 760 * bump(t, a, 0.25, 0.06)
    if t < 0.5: h *= ob(t / 0.45)
    s = h / im.height
    put(cv, ("tops", pose), sh(pose), 290, 1075 + 40 * s + 3 * math.sin(t * 2.5), s, 1, anchor="b")

CX = 1190
t_now = [0.0]
def top(cv, key, text, a, b, size=84, col=WHITE, y=180, pulse=False):
    t = t_now[0]
    if a <= t < b:
        o = life(t, a, b, 0.3, 0.25) * (bump(t, a, 0.4, 0.1) if pulse else 1)
        put(cv, ("T", key), txt(text, size, col), CX, y, o)

@functools.lru_cache(None)
def glow_ring(D=260):
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((10, 10, D - 10, D - 10), outline=YEL, width=16); d.ellipse((10, 10, D - 10, D - 10), outline=NAVY, width=5)
    return im

def shake(t):
    k = t - T(4.42)
    if 0 <= k < 0.45: return 14 * math.sin(k * 70) * (1 - k / 0.45), 9 * math.cos(k * 55) * (1 - k / 0.45)
    return 0, 0

def frame(t):
    t_now[0] = t
    cv = Image.new("RGBA", (W, H), WHITE + (255,))
    c = cam(t); ox, oy, z = c
    sx_, sy_ = shake(t); ox += sx_ * z; oy += sy_ * z
    if sx_ or sy_: ox = min(0, max(W - 1920 * z, ox)); oy = min(0, max(H - 1080 * z, oy))
    c = (ox, oy, z)
    ko = cl((t - 2.95) / 0.45)
    # ---- classroom (full frame, never shows past its edges)
    if ko > 0: put(cv, ("bg", round(z, 3)), classroom(), ox + 960 * z, oy + 540 * z, z, ko)
    gone = ic((t - LEAVE) / 0.3)
    # ---- teacher
    nm, x, y, h, a = TEACH
    if a <= t < T(13.25):                       # she asks, then leaves (so the ball stays visible)
        sx, sy = wpt(c, x, y); im = img(nm)
        put(cv, ("w", nm), sh(nm), sx, sy, h / im.height * z * ob((t - a) / 0.4) * bump(t, T(10.64), 0.4, 0.07) * (1 - ic((t - T(12.95)) / 0.3)), 1, anchor="b")
    # ---- kids
    for k, (nm, x, y, h, a) in KIDS.items():
        if t < a or t >= LEAVE + 0.3: continue
        sx, sy = wpt(c, x, y); im = img(nm)
        talk = {"laila": T(13.04), "samer": T(16.00), "karim": T(18.42)}[k]
        b = bump(t, a, 0.35, 0.08) * bump(t, talk, 0.4, 0.07)
        if k == "karim": b *= bump(t, T(31.14), 0.45, 0.12) * bump(t, T(45.95), 0.4, 0.08)
        if k == "samer": b *= bump(t, T(52.31), 0.45, 0.12)
        if k == "karim" and T(31.14) <= t < T(32.0):
            put(cv, ("gk",), glow_ring(), sx, sy - (h - 105) * z, 1.0 * z * ob((t - T(31.14)) / 0.3) * (1 - ic((t - T(31.75)) / 0.25)))
        put(cv, ("w", nm), sh(nm), sx, sy, h / im.height * z * ob((t - a) / 0.4) * b * (1 - gone), 1, anchor="b")
    # ---- the ball flies back to Karim ("إذن هو الذي كسرها!")
    if T(49.10) <= t < T(51.0):                 # the ball (cut from the picture, same spot) pops + yellow ring
        sx, sy = wpt(c, 1686, 957); o = 1 - ic((t - T(50.7)) / 0.3)
        put(cv, ("ball",), ball(), sx, sy, z * bump(t, T(49.10), 0.5, 0.3) * bump(t, T(49.9), 0.4, 0.15), 1)
        put(cv, ("bring",), glow_ring(), sx, sy, 0.85 * z * ob((t - T(49.10)) / 0.35), o)
    # ---- bubbles (only after the kid speaks; never cover anyone)
    for k, (name, lines, col, a) in SAY.items():
        if t < a or t >= LEAVE + 0.3: continue
        bx, by = bub_anchor(k)
        o = 1.0
        if k == "karim" and T(32.04) <= t < T(44.06): o = lerp(1, 0.35, cl((t - T(32.04)) / 0.4)) if t < T(43.8) else lerp(0.35, 1, cl((t - T(43.8)) / 0.3))
        if k in ("laila", "samer") and T(44.06) <= t < T(50.95): o = lerp(1, 0.45, cl((t - T(44.06)) / 0.4))
        if k == "laila" and t >= T(50.95): o = 0.45
        pulse = bump(t, T(21.83) + 0.35 * list(SAY).index(k), 0.4, 0.1) * bump(t, T(46.80), 0.4, 0.1 if k == "karim" else 0)
        if k in ("laila", "samer"): pulse *= bump(t, T(32.04) + (0.4 if k == "samer" else 0), 0.4, 0.1) * bump(t, T(40.80), 0.45, 0.1)
        if k == "samer": pulse *= bump(t, T(52.31), 0.45, 0.14)
        im = bubble(name, lines, col)
        put(cv, ("bub", k), im, bx, by + (im.height - 76) / 2 - 135, ob((t - a) / 0.35) * pulse * (1 - gone), o)
        st, sa = badge_state(k, t)
        if st:
            D = 104 if t >= T(52.31) else 90
            put(cv, ("bd", k, st, D), mark(st, D), bx - BUB_W / 2 + 40, 282, ob((t - sa) / 0.3) * (1 - gone))
    # ---- the link between Laila and Samer ("كلامهما عكس بعضه")
    if T(32.04) <= t < T(44.0):
        im = link_arc(); x0 = KIDS["laila"][1] - 60
        o = cl((t - T(32.3)) / 0.4) * (1 - cl((t - T(43.7)) / 0.3))
        put(cv, ("link",), im, x0 + im.width / 2, 217, bump(t, T(33.83), 0.4, 0.06) * bump(t, T(40.80), 0.45, 0.08), o)
    # ---- Karim's bubble gets stamped
    if T(45.95) <= t < LEAVE + 0.3:
        bx, by = bub_anchor("karim")
        put(cv, ("stmp",), stamp("كذب!"), bx, by - 10, ob((t - T(45.95)) / 0.25, 2.6) * (1.6 - 0.6 * cl((t - T(45.95)) / 0.2)) * (1 - gone), 1, rot=12)

    # ---- title (white, like riddles 1-4)
    if t < T(3.2):
        put(cv, ("lvl5",), card(5, NAVY, 380), CX, 560, life(t, 0.0, T(3.2), 0.35, 0.35), rot=6 * math.sin(math.pi * cl(t / 0.5)))
    top(cv, "l5", "اللغز الخامس", 0.0, 1.4, 110)
    top(cv, "tt", "الصادق الوحيد!", 1.5, T(3.2), 120, YEL, 200)
    # ---- HUD (same layout as riddles 1-4)
    if t >= 0.3:
        n = 5 if t >= T(55.2) else 4
        put(cv, ("hud", n), hud_score(n), 175, 70, ob((t - 0.3) / 0.3) * bump(t, T(55.2), 0.35, 0.25))
        nxt = t >= T(60.40)
        put(cv, ("T", "lvl", nxt), txt("لغز 6 من 10" if nxt else "لغز 5 من 10", 54, WHITE, NAVY, 32, 8, WHITE),
            1730, 72, ob((t - 0.3) / 0.35) * bump(t, T(60.40), 0.35, 0.2))
    # ---- story text
    top(cv, "brk", "في الاستراحة…", T(3.35), T(4.3), 90)
    top(cv, "win", "انكسر زجاج النافذة!", T(4.42), T(6.45), 100, RED, 185, True)
    top(cv, "tch", "وعادت المعلّمة…", T(6.63), T(7.95), 90)
    top(cv, "three", "ثلاثة طلاب في الصف", T(8.08), T(10.4), 90)
    top(cv, "ask", "من كسر النافذة؟", T(10.64), T(12.85), 100, YEL, 185, True)
    top(cv, "att", "انتبه!", T(20.97), T(21.75), 110, RED, 185, True)
    top(cv, "one", "واحدٌ فقط يقول الحقيقة!", T(21.83), T(24.35), 90, YEL, 185, True)
    top(cv, "who", "من كسر النافذة؟", T(24.52), T(25.85), 100, RED, 185, True)
    top(cv, "pause", "أوقف الفيديو وفكّر!", T(26.01), T(27.65), 90, WHITE, 120)
    top(cv, "5s", "معك 5 ثوانٍ!", T(27.79), CD, 100, YEL, 120)
    if CD <= t < CD + 5:
        k = t - CD; n = 5 - int(k); fr = 1 - (k - int(k))
        put(cv, ("ring", n, round(fr, 2)), ring_timer(max(1, n), fr), CX, 128,
            0.86 * ob(k / 0.3) * bump(t, CD + int(k), 0.25, 0.12) * (1 - ic((t - (CD + 4.75)) / 0.25)))
    top(cv, "ans", "الجواب…", T(30.21), T(31.0), 96, WHITE, 120)
    top(cv, "kar", "كريم!", T(31.14), T(31.95), 120, RED, 185, True)
    top(cv, "ls", "ليلى وسامر…", T(32.04), T(33.7), 90, WHITE, 135)
    top(cv, "opp", "كلامهما عكس بعضه!", T(33.83), T(35.5), 90, YEL, 135, True)
    top(cv, "if1", "إذا صدقت ليلى…", T(35.65), T(36.95), 90, WHITE, 135)
    top(cv, "if1b", "…كذب سامر", T(37.02), T(37.98), 90, WHITE, 135)
    top(cv, "if2", "وإذا كذبت ليلى…", T(38.08), T(39.48), 90, WHITE, 135)
    top(cv, "if2b", "…صدق سامر", T(39.57), T(40.7), 90, WHITE, 135)
    top(cv, "one2", "واحدٌ منهما صادق!", T(40.80), T(43.9), 90, GRN, 135, True)
    top(cv, "so", "إذن كريم…", T(44.06), T(45.85), 96)
    top(cv, "lies", "يكذب!", T(45.95), T(46.7), 120, RED, 185, True)
    top(cv, "said", "قال: أنا لم أكسرها…", T(46.80), T(48.95), 90)
    top(cv, "did", "إذن هو الذي كسرها!", T(49.10), T(50.8), 84, RED, 190, True)
    top(cv, "true", "والصادق الوحيد…", T(50.95), T(52.2), 90)
    top(cv, "sam", "سامر!", T(52.31), T(53.05), 120, GRN, 185, True)
    top(cv, "if", "إذا أجبت صحيحًا…", T(53.18), T(54.45), 84)
    top(cv, "pt", "خذ نقطة!", T(54.57), T(55.5), 110, GRN, 185, True)
    if T(54.57) <= t < T(55.5):
        m = io((t - T(54.9)) / 0.5)
        put(cv, ("star",), star(), lerp(CX, 175, m), lerp(560, 70, m), ob((t - T(54.57)) / 0.3) * lerp(1, 0.4, m))
    top(cv, "n6", "واللغز السادس أصعب…", T(55.60), T(57.45), 90)
    top(cv, "beach", "صورة على الشاطئ…", T(57.60), T(58.95), 90)
    top(cv, "expose", "تفضح صاحبها!", T(59.06), T(60.2), 100, YEL, 185, True)
    if t >= T(60.40):
        put(cv, ("T", "ready"), txt("استعد!", 120, RED), CX, 190, ob((t - T(60.40)) / 0.35))
        put(cv, ("lvl6",), card(6, RED, 380), CX, 590, ob((t - T(60.45)) / 0.4),
            rot=8 * math.sin(t * 9) * cl(1 - (t - T(60.8)) / 0.8) if t > T(60.7) else 0)

    tops(cv, t)
    return cv

def render(path, t0=0.0, t1=END):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-color_primaries", "bt709",
           "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(round(t0 * FPS)), int(round(t1 * FPS))):
        p.stdin.write(frame(i / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sfx
SR = sfx.SR
def tick():
    n = int(SR * 0.08); tt = np.arange(n) / SR
    return 0.5 * np.sin(2 * np.pi * 1800 * tt) * np.exp(-tt / 0.012) + 0.25 * np.sin(2 * np.pi * 900 * tt) * np.exp(-tt / 0.02)
def glass():
    r = np.random.default_rng(11); n = int(SR * 1.1); tt = np.arange(n) / SR
    x = r.normal(0, 1, n); x = (x - sfx.lowpass(x, 2500)) * np.exp(-tt / 0.09) * 0.8
    for i in range(9):
        d = sfx.ding(r.uniform(2600, 5200), r.uniform(0.06, 0.16), 0.18); j = int(SR * r.uniform(0.0, 0.5))
        x[j:j + len(d)] += d[:n - j]
    return x + np.pad(0.9 * sfx.thud(), (0, n - len(sfx.thud())))
def stampfx(): return 1.2 * sfx.thud()
sfx.FX.update(tick=tick, glass=glass, stamp=stampfx)

EVENTS = [(0.05, "popB", .8), (1.5, "whooshS", .6), (2.95, "whooshD", .5), (T(4.42), "glass", .9),
          (T(6.45), "whooshS", .4), (T(6.63), "popB", .6), (T(8.81), "pop", .55), (T(9.15), "pop", .55), (T(9.50), "pop", .55),
          (T(10.64), "drum", .4), (T(14.21), "popB", .6), (T(17.07), "popB", .6), (T(19.55), "popB", .6),
          (T(20.97), "boing", .6), (T(21.83), "ding", .4), (T(24.52), "drum", .5), (T(26.01), "boing", .5), (T(27.79), "popS", .6)] + [
    (CD + i, "tick", .9) for i in range(5)] + [
    (T(30.21), "rattle", .5), (T(31.14), "drum", .9), (T(31.14), "right", .7), (T(32.3), "whooshS", .6),
    (T(35.65), "popS", .6), (T(37.02), "popS", .6), (T(38.08), "popS", .6), (T(39.57), "popS", .6), (T(40.80), "ding", .45),
    (T(44.06), "whooshS", .5), (T(45.95), "stamp", .9), (T(45.95), "wrong", .5), (T(49.10), "whoosh", .6), (T(49.8), "boing", .6),
    (T(52.31), "right", .7), (T(52.31), "popB", .5),
    (T(54.57), "right", .8), (T(54.57), "popB", .6), (T(55.2), "coin", .9),
    (T(55.60), "whooshS", .5), (T(60.05), "whooshS", .4), (T(60.40), "drum", .9), (T(60.45), "popB", .8)]

if __name__ == "__main__":
    if len(sys.argv) == 3:
        a, b = float(sys.argv[1]), float(sys.argv[2])
        for tt in np.arange(a, b, 0.5): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    if len(sys.argv) == 2:   # list of times
        for tt in map(float, sys.argv[1].split(",")): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    render("out/long5_raw.mp4")
    sfx.build(EVENTS, END, "out/Riddle5_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/long5_raw.mp4", "-i", "audio/voice_edit.mp3",
                    "-i", "out/Riddle5_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Riddle5_School_preview.mp4"])
