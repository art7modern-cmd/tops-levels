"""Long-format riddle 2, 1920x1080: «ظلّ اللص» (Shadow Thief) — park at sunset, a boy's bike
vanishes, a guard saw only a shadow on the wall. Compare the shadow to 4 suspects, find the thief.
Distinct mechanic from riddle 1 (no lineup/no house-map): a mystery shadow projected on a photo
wall, sliding past 4 full-colour suspects with a red/green scan, then a clue-by-clue shadow match.
Synced to audio/voice_edit.mp3 (original voice + an inserted 5 s silence at 41.86 s for the pause).
Run from /home/claude/long1:  python3 tools/long2.py [t0 t1]  (stills for a range)"""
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
END = 70.45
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

@functools.lru_cache(None)
def park():
    return Image.open(f"{CUT}/I15.jpg").convert("RGBA")

# ---- the mystery shadow, cast from the culprit's own silhouette (built once, reused) ----
@functools.lru_cache(None)
def shadow_cast(name="E109", stretch=1.22, skew=0.17, op=235):
    """A navy, slightly stretched & sheared silhouette — reads as a shadow thrown on a flat wall."""
    s = sil(name, (22, 30, 52, op))
    s = s.resize((s.width, int(s.height * stretch)), Image.BICUBIC)
    # simple vertical shear via affine
    sh_px = int(s.height * skew)
    canvas = Image.new("RGBA", (s.width + sh_px, s.height), (0, 0, 0, 0))
    for row in range(0, s.height, 4):
        dx = int(sh_px * (1 - row / s.height))
        strip = s.crop((0, row, s.width, min(row + 4, s.height)))
        canvas.alpha_composite(strip, (dx, row))
    return canvas

SUSPECTS = ["E108", "E109", "E110", "E111"]  # fisherman, gardener (culprit), balloon seller, woman
CULPRIT = "E109"
SNAME = {"E108": "الصيّاد", "E109": "البستاني", "E110": "بائع البالونات", "E111": "المتنزّهة"}
SX = {"E108": 720, "E109": 1020, "E110": 1320, "E111": 1600}   # spaced so nobody overlaps
BASE_Y, S0 = 950, 0.66

# ---------------------------------------------------------------- audio timeline (t_orig -> on-screen t)
GAP_AT, GAP_LEN = 36.65, 5.0   # the countdown sits in the narrator's own long pause after «معك خمس ثوانٍ!»
# script beats (first numbers) -> where the voice really says them (second numbers)
_MAP = [(0, 0), (32.12, 32.12), (35.0, 33.3), (37.73, 33.49), (39.4, 34.89), (39.55, 35.23), (41.86, 36.65),
        (42.01, 37.73), (43.85, 38.36), (44.0, 38.59), (44.95, 39.28), (44.96, 39.55), (46.1, 40.72),
        (46.17, 40.88), (47.0, 41.86), (47.08, 42.01), (48.85, 43.78), (48.90, 44.0), (49.85, 44.96),
        (49.88, 45.35), (51.7, 47.82), (51.76, 48.03), (52.95, 49.37), (52.99, 49.6), (55.6, 52.21),
        (55.67, 52.42), (56.8, 54.48), (56.82, 54.77), (58.7, 56.98), (58.76, 57.14), (60.6, 58.84),
        (60.65, 59.10), (61.75, 60.33), (61.81, 60.49), (62.39, 61.49), (64.55, 64.41), (64.63, 64.64), (66.0, 66.01)]
def _remap(x):
    for (a0, b0), (a1, b1) in zip(_MAP, _MAP[1:]):
        if x <= a1: return b0 + (b1 - b0) * (x - a0) / (a1 - a0)
    return x
def T(t_orig):
    r = _remap(t_orig)
    return r + (GAP_LEN if t_orig >= 41.86 else 0)

ENTER = {"E108": T(17.38), "E109": T(19.86), "E110": T(22.73), "E111": T(26.61)}
ALIBI = {"E108": "الصيّاد… عائد من البحيرة", "E109": "البستاني… انتهى من عمله",
         "E110": "بائع البالونات… يعود للبيت", "E111": "المتنزّهة… تمشي مع عصاها"}
FOCUS = {"E108": (T(49.88), T(52.99)), "E111": (T(52.99), T(56.82)), "E110": (T(56.82), T(60.65))}
# lens targets in each cut image's own pixels
LENS_PT = {"E108": (200, 400), "E111": (160, 115), "E110": (330, 100)}
CLUES = [(T(44.96), (216, 95)), (T(46.17), (400, 330)), (T(47.08), (62, 560))]   # hat, backpack, shovel
SCAN = ["E111", "E110", "E109", "E108"]   # right -> left
SCAN_A, SCAN_D = T(30.53), 1.09
WALL_CX, WALL_BASE = 945, 800
FRAME_C = (1740, 335)

def sus_state(k, t):
    a = ENTER[k]
    if t < a - 0.02: return None
    s = S0 * ob((t - a) / 0.45)
    x = SX[k] + lerp(160, 0, oc((t - a) / 0.5)); y = BASE_Y; o = 1.0
    if t >= T(44.96):
        if k == CULPRIT:
            m = io((t - T(44.96)) / 0.5); s *= lerp(1, 1.06, m); y -= 14 * m
            if T(49.88) <= t: o = 0.6
        else:
            f0, f1 = FOCUS[k]
            if t < f0: o = 0.55
            elif t >= f1: o = max(0.0, 1 - (t - f1) / 0.5)
    o *= 1 - cl((t - T(61.9)) / 0.5)
    return x, y, s, o

def spt(k, t, px, py):
    x, y, s, _ = sus_state(k, t); im = img(k)
    return x + (px - im.width / 2) * s, y - 40 * s - (im.height - py) * s

def head_y(k, t):
    x, y, s, _ = sus_state(k, t); return y - (img(k).height + 40) * s

def overlay(cv, k, t, o):
    """the culprit's shadow laid over suspect k, feet aligned — does it fit?"""
    st = sus_state(k, t)
    if not st or o <= 0.01: return
    x, y, s, _ = st
    put(cv, ("ov",), shadow_tpl(), x, y - 40 * s + 8 * s, s, o, anchor="b")

@functools.lru_cache(None)
def shadow_tpl():
    """gardener's shadow as a see-through template: soft navy fill + bright outline"""
    a = img("E109").getchannel("A").point(lambda v: 255 if v > 110 else 0)
    pad = 8
    A = Image.new("L", (a.width + 2 * pad, a.height + 2 * pad), 0); A.paste(a, (pad, pad))
    edge = ImageChops.subtract(A.filter(ImageFilter.MaxFilter(13)), A)
    im = Image.new("RGBA", A.size, (22, 30, 52, 0))
    im.putalpha(A.point(lambda v: int(v * 0.62)))
    ring = Image.new("RGBA", A.size, YEL + (255,)); ring.putalpha(edge)
    im.alpha_composite(ring)
    return im

@functools.lru_cache(None)
def clue_frame():
    w, h = 250, 300
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=28, fill=(240, 232, 214), outline=NAVY, width=7)
    s = sil("E109", (22, 30, 52, 255)); s = s.resize((int(s.width * 210 / s.height), 210), Image.LANCZOS)
    im.alpha_composite(s, (w // 2 - s.width // 2, 22))
    lab = txt("الظل", 40, WHITE, NAVY, 20, 4, shadow=False)
    im.alpha_composite(lab, (w // 2 - lab.width // 2, h - lab.height - 2))
    return with_shadow(im)

# ---------------------------------------------------------------- Tops host
POSES = [(0, "T02"), (T(1.44), "T18"), (T(4.32), "T29"), (T(12.70), "T55"), (T(15.44), "T10"),
         (T(30.53), "T31"), (T(37.73), "T08"), (T(42.01), "T22"), (T(44.0), "T46"), (T(44.96), "T28"),
         (T(49.88), "T27"), (T(52.99), "T20"), (T(56.82), "T34"), (T(61.81), "T46"), (T(64.63), "T55")]
def tops(cv, t):
    pose, a = POSES[0][1], 0
    for tt, p in POSES:
        if t >= tt: pose, a = p, tt
    im = img(pose); h = 760 * bump(t, a, 0.25, 0.06)
    if t < 0.5: h *= ob(t / 0.45)
    s = h / im.height
    put(cv, ("tops", pose), sh(pose), 290, 1075 + 40 * s + 3 * math.sin(t * 2.5), s, 1, anchor="b")

# ---------------------------------------------------------------- frame
CX = 1190
def top(cv, key, text, a, b, size=84, col=WHITE, y=180, pulse=False):
    if a <= t_now[0] < b:
        o = life(t_now[0], a, b, 0.3, 0.25) * (bump(t_now[0], a, 0.4, 0.1) if pulse else 1)
        put(cv, ("T", key), txt(text, size, col), CX, y, o)
t_now = [0.0]

def frame(t):
    t_now[0] = t
    cv = Image.new("RGBA", (W, H), WHITE + (255,))
    lens = None
    # ---- park background, full frame, never cropped
    ko = cl((t - T(1.3)) / 0.45)
    if ko > 0: put(cv, ("bg",), park(), 960, 540, 1.0, ko)

    # ---- riddle 2 title card (white, same as riddle 1)
    if t < T(1.75):
        put(cv, ("lvl2",), card(2, NAVY, 380), CX, 560, life(t, 0.0, T(1.75), 0.35, 0.35), rot=6 * math.sin(math.pi * cl(t / 0.5)))
    top(cv, "l2", "اللغز الثاني", 0.0, 0.62, 110)
    top(cv, "tt", "ظلّ اللص!", 0.6, T(1.42), 120, YEL, 200)

    # ---- HUD: score (top-left) + level pill (top-right), exactly like riddle 1
    if t >= 0.3:
        n = 2 if t >= T(62.7) else 1
        put(cv, ("hud", n), hud_score(n), 175, 70, ob((t - 0.3) / 0.3) * bump(t, T(62.7), 0.35, 0.25))
        put(cv, ("T", "lvl", t >= T(64.63)), txt("لغز 3 من 10" if t >= T(64.63) else "لغز 2 من 10", 54, WHITE, NAVY, 32, 8, WHITE),
            1730, 72, ob((t - 0.3) / 0.35) * bump(t, T(64.63), 0.35, 0.2))

    # ---- the story: bike at the rack vanishes, Sami cries
    top(cv, "park", "في الحديقة العامة", T(1.44), T(2.9), 84)
    top(cv, "sun", "عند غروب الشمس…", T(2.97), T(4.2), 84)
    top(cv, "gone", "اختفت دراجة سامي!", T(4.32), T(7.75), 100, RED, 185, True)
    if ko > 0 and t < T(4.7):
        bo = ko * (1 - cl((t - T(4.32)) / 0.25))
        put(cv, ("bike",), sh("E112"), 1585, 840, 0.42, bo, anchor="b")
    if T(4.32) <= t < T(5.0):
        k = (t - T(4.32)) / 0.65
        for i in range(6):
            ang = i * math.pi / 3
            put(cv, ("pf",), puff(), 1585 + 120 * oc(k) * math.cos(ang), 730 + 80 * oc(k) * math.sin(ang), 0.9 * (1 - k), 1 - k)
    so = life(t, T(5.0), T(15.6), 0.4, 0.4)
    if so > 0:
        put(cv, ("sami",), sh("E113"), 1585, 990, 0.62 * bump(t, T(5.0), 0.4, 0.06), so, anchor="b")
    top(cv, "guard", "الحارس لم يرَ وجه السارق…", T(8.03), T(10.3), 80)
    top(cv, "only", "رأى ظلّه فقط على الجدار!", T(10.42), T(12.5), 84)

    # ---- the mystery shadow: big on the wall, then parked in a clue frame (top-right)
    if T(12.70) <= t < T(15.85):
        m = io((t - T(15.2)) / 0.6)
        x = lerp(WALL_CX, FRAME_C[0], m); yb = lerp(WALL_BASE, 417, m); s = lerp(0.75, 0.3226, m)
        o = cl((t - T(12.70)) / 0.5) * 0.92
        put(cv, ("bigsh",), sil("E109", (22, 30, 52, 255)), x, yb, s * (0.85 + 0.15 * ob((t - T(12.70)) / 0.5)), o, anchor="b")
    top(cv, "this", "هذا هو الظل…", T(12.70), T(13.9), 84)
    top(cv, "keep", "احفظه جيّدًا!", T(14.05), T(15.3), 100, RED, 185, True)
    if T(15.6) <= t < T(50.3):
        put(cv, ("cfr",), clue_frame(), *FRAME_C, ob((t - T(15.6)) / 0.35) * (1 - ic((t - T(49.9)) / 0.35)) * bump(t, T(30.53), 0.6, 0.22) * bump(t, T(32.12), 0.6, 0.15))

    # ---- four suspects enter (spaced, no overlap) + name tags at their feet
    top(cv, "four", "وكان في الحديقة أربعة…", T(15.44), T(17.2), 84)
    for k in SUSPECTS:
        top(cv, "al" + k, ALIBI[k], ENTER[k], ENTER[k] + {"E108": 2.15, "E109": 2.55, "E110": 3.7, "E111": 3.55}[k], 72)
    order = [k for k in SUSPECTS if k != CULPRIT] + [CULPRIT]   # culprit drawn last (on top)
    for k in order:
        st = sus_state(k, t)
        if not st or st[3] <= 0.01: continue
        x, y, s, o = st
        put(cv, ("sus", k), sh(k), x, y, s, o, anchor="b")
        put(cv, ("tag", k), txt(SNAME[k], 34, WHITE, NAVY, 20, 6), x, y + 22, ob((t - ENTER[k] - 0.2) / 0.35), o)

    # ---- compare: the shadow visits each of the four (right -> left), no verdict yet
    top(cv, "cmp", "قارن الظل بالأربعة…", T(30.53), T(31.9), 84)
    top(cv, "who", "من منهم السارق؟", T(32.12), T(35.0), 100, RED, 185, True)

    # ---- pause + 5 s countdown (riddle-1 style)
    top(cv, "pause", "أوقف الفيديو وفكّر!", T(37.73), T(39.4), 90, WHITE, 120)
    top(cv, "5s", "معك 5 ثوانٍ!", T(39.55), GAP_AT, 100, YEL, 120)
    if T(37.73) <= t < T(39.4):
        put(cv, ("pz",), mark("pause", 300), CX, 560, life(t, T(37.73), T(39.4)) * bump(t, T(38.4), 0.3, 0.08))
    if GAP_AT <= t < GAP_AT + GAP_LEN:
        k = t - GAP_AT; n = 5 - int(k); fr = 1 - (k - int(k))
        put(cv, ("ring", n, round(fr, 2)), ring_timer(max(1, n), fr), CX, 128,
            0.86 * ob(k / 0.3) * bump(t, GAP_AT + int(k), 0.25, 0.12) * (1 - ic((t - (GAP_AT + GAP_LEN - 0.25)) / 0.25)))

    # ---- answer: the shadow fits the gardener exactly
    top(cv, "ans", "الجواب…", T(42.01), T(43.85), 96, WHITE, 120)
    top(cv, "gard", "البستاني!", T(44.0), T(44.95), 110, RED, 185, True)
    if T(44.0) <= t < T(45.4):
        overlay(cv, CULPRIT, t, 0.95 * cl((t - T(44.0)) / 0.25) * (1 - cl((t - T(45.1)) / 0.3)))
    if T(44.3) <= t < T(49.88) and sus_state(CULPRIT, t):
        x = sus_state(CULPRIT, t)[0]; hy = head_y(CULPRIT, t)
        put(cv, ("mk", "ok"), mark("ok", 150), x, hy - 20, ob((t - T(44.3)) / 0.35) * (1 - ic((t - T(49.6)) / 0.28)))
        put(cv, ("stmp",), stamp("اللص!"), x + 230, hy + 60, ob((t - T(44.3)) / 0.3) * (1 - ic((t - T(44.85)) / 0.25)), rot=-8)
    for i, k in enumerate(["E108", "E110", "E111"]):
        st = sus_state(k, t)
        if st and T(45.1) <= t and st[3] > 0.02:
            f1 = FOCUS[k][1]
            put(cv, ("mk", "x"), mark("x", 120), st[0], head_y(k, t) - 10,
                ob((t - T(45.1) - 0.15 * i) / 0.3) * bump(t, f1 - 0.4, 0.35, 0.25) * min(1.0, st[3] + 0.3))

    # ---- why the gardener: hat, backpack, shovel… all in the shadow
    top(cv, "c1", "القبعة العريضة…", T(44.96), T(46.1), 84)
    top(cv, "c2", "حقيبة الظهر…", T(46.17), T(47.0), 84)
    top(cv, "c3", "والمجرفة الطويلة!", T(47.08), T(48.85), 84)
    top(cv, "c4", "كلّها في الظل!", T(48.90), T(49.85), 100, GRN, 185, True)
    for a, (px, py) in CLUES:
        if a <= t < a + 1.15 and sus_state(CULPRIT, t):
            lx, ly = spt(CULPRIT, t, px, py)
            lens = (lx, ly, 120, 2.0, ob((t - a) / 0.3) * (1 - ic((t - (a + 0.9)) / 0.25)))
    if T(48.90) <= t < T(49.9):
        overlay(cv, CULPRIT, t, 0.95 * cl((t - T(48.9)) / 0.2) * (1 - cl((t - T(49.6)) / 0.3)))

    # ---- why not the others: lens on their giveaway, then the shadow over them (doesn't fit)
    top(cv, "e1", "الصيّاد: قبعة وصنّارة…", T(49.88), T(51.7), 80)
    top(cv, "e1b", "لكن بلا حقيبة!", T(51.76), T(52.95), 96, RED, 185, True)
    top(cv, "e2", "المتنزّهة: حقيبة وعصا…", T(52.99), T(55.6), 80)
    top(cv, "e2b", "لكن الحجاب مختلف!", T(55.67), T(56.8), 96, RED, 185, True)
    top(cv, "e3", "وبائع البالونات؟", T(56.82), T(58.7), 84)
    top(cv, "e3b", "البالونات ليست في الظل!", T(58.76), T(60.6), 90, RED, 185, True)
    for k, (f0, f1) in FOCUS.items():
        if f0 + 0.15 <= t < f0 + 1.65 and sus_state(k, t):
            lx, ly = spt(k, t, *LENS_PT[k])
            lens = (lx, ly, 120, 2.0, ob((t - f0 - 0.15) / 0.3) * (1 - ic((t - (f0 + 1.4)) / 0.25)))
        if f0 + 1.7 <= t < f1:
            overlay(cv, k, t, 0.95 * cl((t - f0 - 1.7) / 0.25) * (1 - cl((t - (f1 - 0.25)) / 0.25)))

    # ---- point + outro
    top(cv, "if", "إذا أجبت صحيحًا…", T(60.65), T(61.75), 84)
    top(cv, "pt", "خذ نقطة!", T(61.81), T(62.5), 110, GRN, 185, True)
    if T(61.81) <= t < T(62.75):
        m = io((t - T(62.2)) / 0.5)
        put(cv, ("star",), star(), lerp(CX, 175, m), lerp(560, 70, m), ob((t - T(61.81)) / 0.3) * lerp(1, 0.4, m))
    top(cv, "n3", "اللغز الثالث يحتاج ذاكرة قوية…", T(62.39), T(64.55), 80)
    if t >= T(64.63):
        put(cv, ("T", "ready"), txt("استعد!", 120, RED), CX, 190, ob((t - T(64.63)) / 0.35))
        put(cv, ("lvl3",), card(3, RED, 380), CX, 590, ob((t - T(64.68)) / 0.4),
            rot=8 * math.sin(t * 9) * cl(1 - (t - T(65.0)) / 0.8) if t > T(64.9) else 0)

    tops(cv, t)

    # ---- magnifying lens (real zoom of the frame underneath)
    if lens and lens[4] > 0.02:
        lx, ly, r, z, o = lens; r *= o
        if r > 14:
            src_r = r / z
            box = (int(lx - src_r), int(ly - src_r), int(lx + src_r), int(ly + src_r))
            crop = cv.crop(box).resize((int(2 * r), int(2 * r)), Image.BICUBIC)
            m = Image.new("L", crop.size, 0); ImageDraw.Draw(m).ellipse((0, 0, crop.width - 1, crop.height - 1), fill=255)
            disc = Image.new("RGBA", crop.size, WHITE + (255,)); disc.alpha_composite(crop); disc.putalpha(m)
            cv.alpha_composite(disc, (int(lx - r), int(ly - r)))
            d = ImageDraw.Draw(cv)
            ang = math.radians(45); hx0, hy0 = lx + r * math.cos(ang), ly + r * math.sin(ang)
            hx1, hy1 = lx + (r + 0.9 * r) * math.cos(ang), ly + (r + 0.9 * r) * math.sin(ang)
            d.line([(hx0, hy0), (hx1, hy1)], fill=NAVY, width=int(r * 0.32))
            d.line([(hx0 + 6, hy0 + 6), (hx1 - 6, hy1 - 6)], fill=(150, 90, 50), width=int(r * 0.2))
            d.ellipse((lx - r, ly - r, lx + r, ly + r), outline=NAVY, width=max(8, int(r * 0.1)))
            d.ellipse((lx - r + 10, ly - r + 10, lx + r - 10, ly + r - 10), outline=(200, 225, 250), width=5)
    return cv


# ---------------------------------------------------------------- render
def render(path, t0=0.0, t1=END):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-color_primaries", "bt709",
           "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(round(t0 * FPS)), int(round(t1 * FPS))):
        p.stdin.write(frame(i / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()

# ---------------------------------------------------------------- SFX
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sfx
SR = sfx.SR
rng = np.random.default_rng(7)
def tick():
    n = int(SR * 0.08); t = np.arange(n) / SR
    return 0.5 * np.sin(2 * np.pi * 1800 * t) * np.exp(-t / 0.012) + 0.25 * np.sin(2 * np.pi * 900 * t) * np.exp(-t / 0.02)
def swish(): return 0.8 * sfx.whoosh(0.3)
def stampfx(): return 1.2 * sfx.thud()
def roll(dur=0.9):
    n = int(SR * dur); t = np.arange(n) / SR
    x = ss.lfilter(*ss.butter(2, 300, fs=SR), rng.normal(0, 1, n)) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 24 * t)))
    return 0.9 * x / np.abs(x).max() * (t / dur) ** 1.2
sfx.FX.update(tick=tick, swish=swish, stamp=stampfx, roll=roll)

EVENTS = [
    (0.05, "popB", .8), (0.6, "whooshS", .6), (T(1.3), "whooshD", .5), (T(1.5), "popS", .5),
    (T(4.32), "whoosh", .7), (T(4.35), "popB", .7), (T(5.0), "wrong", .6),
    (T(8.03), "ding", .4), (T(10.42), "rattle", .4), (T(12.70), "whooshD", .7), (T(12.9), "rumble", .5),
    (T(14.05), "popS", .6), (T(15.2), "swish", .6), (T(15.75), "popB", .6),
] + [(ENTER[k], "whooshS", .5) for k in SUSPECTS] + [(ENTER[k] + 0.05, "pop", .7) for k in SUSPECTS] + [
    (T(30.53), "swish", .5)] + [
    (T(32.12), "drum", .6), (T(37.73), "boing", .7), (T(39.55), "popS", .6),
] + [(GAP_AT + i, "tick", .9) for i in range(5)] + [
    (T(42.01), "roll", .8), (T(44.0), "drum", .9), (T(44.3), "right", .7), (T(44.3), "stamp", .9),
] + [(T(45.1) + 0.15 * i, "popS", .5) for i in range(3)] + [
    (a, "swish", .5) for a, _ in CLUES] + [(T(48.9), "ding", .5)] + [
    (f0 + 0.15, "swish", .5) for f0, f1 in FOCUS.values()] + [
    (f0 + 1.7, "whooshS", .5) for f0, f1 in FOCUS.values()] + [
    (f1 - 0.4, "wrong", .6) for f0, f1 in FOCUS.values()] + [
    (T(61.81), "right", .8), (T(61.81), "popB", .7), (T(62.7), "coin", .9),
    (T(62.39), "whooshS", .5), (T(64.63), "drum", .9), (T(64.68), "popB", .8),
]


if __name__ == "__main__":
    if len(sys.argv) == 3:
        a, b = float(sys.argv[1]), float(sys.argv[2])
        for tt in np.arange(a, b, 0.5): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    render("out/long2_raw.mp4")
    sfx.build(EVENTS, END, "out/Riddle2_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/long2_raw.mp4", "-i", "audio/voice_edit.mp3",
                    "-i", "out/Riddle2_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Riddle2_Shadow_preview.mp4"])
