"""Long-format riddle 10, 1920x1080: «كذّابان!» — two liars out of four, in the palace, + the detective-rank finale.
Guard: «I am not the thief», Chef: «the vizier is», Vizier: «the guard is not», Maid: «the chef is». Exactly two lie -> the maid
(checked by brute force: the only consistent thief). Guard & vizier said the same thing, so both true or both false; if false, 4 liars.
Bubbles, the 4-lamp liars meter, marks and the rank badges (0-3 / 4-6 / 7-9 / 10 Sherlock) are drawn in code. Names: medium navy stroke.
Synced to r10/audio/voice_edit.mp3 (one 5 s pause after «معك خمس ثوانٍ!»).
Run from r10/:  python3 ../tools/long10.py [t0 t1] | [t1,t2,...]  (stills)"""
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
END = 97.6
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

# ================================================================ riddle 10: «كذّابان!» (two liars out of four) + the detective-rank finale
@functools.lru_cache(None)
def hall(): return Image.open(f"{CUT}/B23.jpg").convert("RGBA").resize((1920, 1080), Image.LANCZOS)

# ---------------------------------------------------------------- audio timeline
GAPS = [(33.10, 5.0)]                       # think countdown, right after «معك خمس ثوانٍ!» (ends 33.00)
def T(x): return x + sum(d for g, d in GAPS if x >= g)
CD = T(33.10) - 5.0
FIN = T(70.34)                              # finale starts («والآن…»)

# ---------------------------------------------------------------- people + bubbles
ORDER = ["guard", "chef", "vizier", "maid"]
SUS = {"guard": ("E125_guard", 670, 1040, 330, T(8.33)), "chef": ("E125_chef", 975, 1040, 330, T(9.21)),
       "vizier": ("E125_vizier", 1280, 1040, 315, T(10.06)), "maid": ("E125_maid", 1585, 1040, 305, T(10.95))}
NAMES = {"guard": ("الحارس", (255, 120, 110)), "chef": ("الطاهي", (255, 160, 50)),
         "vizier": ("الوزير", (190, 140, 255)), "maid": ("الخادمة", (80, 175, 255))}
SAYS = {"guard": "أنا لستُ اللص", "chef": "الوزير هو اللص", "vizier": "الحارس ليس اللص", "maid": "الطاهي هو اللص"}
SAY_T = {"guard": (T(17.14), T(18.35)), "chef": (T(19.83), T(20.94)), "vizier": (T(22.53), T(23.69)), "maid": (T(25.46), T(26.86))}
BUB_Y = 520; BW = 292
RING_AT = (1604, 694, 86)                   # on the cushion of the pedestal
OUT = FIN - 0.35
@functools.lru_cache(None)
def bubble(k, show_line):
    nm, col = NAMES[k]; w, h, tail = BW, 136, 34
    im = Image.new("RGBA", (w, h + tail), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(w / 2 - 24, h - 10), (w / 2 + 24, h - 10), (w / 2 + 2, h + tail - 4)], fill=WHITE, outline=NAVY)
    d.line([(w / 2 - 24, h - 7), (w / 2 + 1, h + tail - 6), (w / 2 + 24, h - 7)], fill=NAVY, width=7, joint="curve")
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=32, fill=WHITE, outline=NAVY, width=7)
    d.polygon([(w / 2 - 19, h - 12), (w / 2 + 19, h - 12), (w / 2 + 2, h + tail - 14)], fill=WHITE)
    d.text((w / 2, 40), nm, font=font(42), fill=col, anchor="mm", stroke_width=5, stroke_fill=NAVY)   # medium stroke
    if show_line: d.text((w / 2, 96), SAYS[k], font=font(33), fill=NAVY, anchor="mm")
    return with_shadow(im, 9, 9, 0.22, 28)

# ---------------------------------------------------------------- the liars meter (4 lamps)
METER = (1135, 318)
@functools.lru_cache(None)
def meter_img(state):
    """state: tuple of 4 chars: '.' off, 'r' red, 'g' green"""
    w, h = 540, 112; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=30, fill=NAVY, outline=WHITE, width=7)
    d.text((w - 118, h / 2), "الكذّابون", font=font(36), fill=YEL, anchor="mm")
    for i, s in enumerate(state):
        cx = 64 + i * 88; col = {".": (70, 82, 120), "r": RED, "g": GRN}[s]
        d.ellipse((cx - 30, h / 2 - 30, cx + 30, h / 2 + 30), fill=col, outline=WHITE, width=5)
        if s != ".": d.ellipse((cx - 16, h / 2 - 20, cx - 4, h / 2 - 8), fill=(255, 255, 255, 150))
    return with_shadow(im, 9, 9, 0.25, 28)
def meter_state(t):
    if t < T(13.04): return "...."
    if t < T(45.12): return "rrgg"
    if t < T(47.91): return "rrgg"
    if t < T(53.07): return "rrrr" if t >= T(48.6) else "rrgg"
    return "rrgg"

# per-person truth marks during the explanation: (kind, start)
def tmark(k, t):
    if T(45.12) <= t < T(53.07):                       # the "what if they lied" scenario
        if k in ("guard", "vizier"): return "x", T(45.12)
        if k in ("chef", "maid") and t >= T(48.6): return "x", T(48.6)
        return None, 0
    if t >= T(53.07):
        if k in ("guard", "vizier"): return "ok", T(53.07)
        if k in ("chef", "maid") and t >= T(55.70): return "x", T(55.70)
    return None, 0
INNOCENT = {"guard": T(55.0), "vizier": T(60.00), "chef": T(63.59)}

# ---------------------------------------------------------------- finale: rank badges
RANKS = [("محقق مبتدئ", "من 0 إلى 3", (170, 190, 225), "lens", T(73.39)),
         ("محقق ذكي", "من 4 إلى 6", (120, 205, 150), "bulb", T(76.70)),
         ("محقق خبير", "من 7 إلى 9", (255, 170, 80), "star", T(79.76)),
         ("شارلوك", "10", YEL, "crown", T(83.33))]
@functools.lru_cache(None)
def icon(kind, D=140):
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = D / 2
    if kind == "lens":
        d.line([(D * .62, D * .62), (D * .9, D * .9)], fill=NAVY, width=22); d.line([(D * .64, D * .64), (D * .88, D * .88)], fill=(150, 90, 50), width=12)
        d.ellipse((D * .1, D * .1, D * .7, D * .7), fill=(210, 235, 255), outline=NAVY, width=10)
    elif kind == "bulb":
        d.ellipse((D * .22, D * .08, D * .78, D * .64), fill=(255, 230, 120), outline=NAVY, width=9)
        d.rounded_rectangle((D * .36, D * .6, D * .64, D * .86), radius=8, fill=(180, 190, 210), outline=NAVY, width=8)
        for i, a in enumerate((-150, -90, -30)):
            r0, r1 = D * .36, D * .48; aa = math.radians(a)
            d.line([(c + r0 * math.cos(aa), D * .36 + r0 * math.sin(aa)), (c + r1 * math.cos(aa), D * .36 + r1 * math.sin(aa))], fill=YEL, width=7)
    elif kind == "star":
        pts = [(c + (D * .44 if i % 2 == 0 else D * .2) * math.cos(-math.pi / 2 + i * math.pi / 5),
                c + 4 + (D * .44 if i % 2 == 0 else D * .2) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]
        d.polygon(pts, fill=(255, 170, 80)); d.line(pts + [pts[0]], fill=NAVY, width=8, joint="curve")
    else:
        pts = [(D * .1, D * .78), (D * .1, D * .3), (D * .3, D * .52), (c, D * .16), (D * .7, D * .52), (D * .9, D * .3), (D * .9, D * .78)]
        d.polygon(pts, fill=YEL); d.line(pts + [pts[0]], fill=NAVY, width=8, joint="curve")
        for x in (D * .1, c, D * .9):
            yy = D * .3 if x != c else D * .16
            d.ellipse((x - 11, yy - 11, x + 11, yy + 11), fill=RED, outline=NAVY, width=4)
    return im
@functools.lru_cache(None)
def rank_badge(i):
    name, rng, col, ic_, _ = RANKS[i]
    w, h = 320, 380; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=40, fill=col, outline=NAVY, width=9)
    ico = icon(ic_); im.alpha_composite(ico, (int(w / 2 - ico.width / 2), 26))
    d.text((w / 2, 212), name, font=font(48), fill=WHITE, anchor="mm", stroke_width=6, stroke_fill=NAVY)
    d.rounded_rectangle((w / 2 - 132, 262, w / 2 + 132, 340), radius=36, fill=WHITE, outline=NAVY, width=6)
    d.text((w / 2, 302), rng if rng != "10" else "10 من 10", font=font(40), fill=NAVY, anchor="mm")
    return with_shadow(im, 12, 12, 0.25, 34)
RANK_X = [700, 1040, 1380, 1720]; RANK_Y = 600

# ---------------------------------------------------------------- Tops host
POSES = [(0, "T02"), (T(3.48), "T18"), (T(6.90), "T22"), (T(11.91), "T34"), (T(14.85), "T29"), (T(17.14), "T08"),
         (T(19.83), "T20"), (T(22.53), "T08"), (T(25.46), "T20"), (T(28.59), "T29"), (CD, "T31"), (T(34.21), "T22"),
         (T(35.12), "T13"), (T(36.11), "T08"), (T(41.22), "T20"), (T(45.12), "T28"), (T(50.38), "T34"), (T(53.07), "T10"),
         (T(58.80), "T20"), (T(65.10), "T08"), (T(66.38), "T13"), (T(67.33), "T10"), (T(69.61), "T14"),
         (FIN, "T22"), (T(71.76), "T29"), (T(73.39), "T20"), (T(84.80), "T55"), (T(87.50), "T46"), (T(90.64), "T55")]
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
def glow_ring(D=260, col=YEL):
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((10, 10, D - 10, D - 10), outline=col, width=16); d.ellipse((10, 10, D - 10, D - 10), outline=NAVY, width=5)
    return im
@functools.lru_cache(None)
def link_arc(x0, x1):
    w = x1 - x0 + 80; h = 130
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(40 + (w - 80) * s, h - 14 - 92 * math.sin(math.pi * s)) for s in np.linspace(0, 1, 50)]
    d.line(pts, fill=NAVY, width=22, joint="curve"); d.line(pts, fill=GRN, width=12, joint="curve")
    d.ellipse((w / 2 - 34, 4, w / 2 + 34, 72), fill=WHITE, outline=NAVY, width=6)
    d.text((w / 2, 40), "=", font=font(56), fill=GRN, anchor="mm")
    return im
@functools.lru_cache(None)
def gray(name):
    im = sh(name); g = im.convert("LA").convert("RGBA"); g.putalpha(im.getchannel("A").point(lambda v: int(v * 0.55))); return g

def frame(t):
    t_now[0] = t
    cv = Image.new("RGBA", (W, H), WHITE + (255,))
    ko = cl((t - T(3.3)) / 0.45) * (1 - cl((t - FIN) / 0.6))
    if ko > 0: put(cv, ("bg",), hall(), 960, 540, 1, ko)
    gone = ic((t - OUT) / 0.3)
    # ---- the ring on its cushion, vanishes; comes back next to the maid at the end
    rx, ry, rh = RING_AT
    if ko > 0 and T(3.48) <= t < T(5.4):
        put(cv, ("ring",), sh("E125_ring"), rx, ry, rh / img("E125_ring").height * bump(t, T(3.48), 0.4, 0.15) * (1 - cl((t - T(5.0)) / 0.2)), ko, anchor="b")
    if T(5.0) <= t < T(5.8):
        k = (t - T(5.0)) / 0.8
        for i in range(6):
            a = i * math.pi / 3; put(cv, ("pf", i), puff(), rx + 60 * k * math.cos(a), ry - 50 + 45 * k * math.sin(a), 0.55 * (1 - k), 1 - k)
    if T(5.6) <= t < T(6.85):
        put(cv, ("qr",), txt("؟", 100, RED), rx, ry - 50, ob((t - T(5.6)) / 0.3) * (1 - ic((t - T(6.55)) / 0.3)))
    # ---- suspects
    for k in ORDER:
        nm, x, y, h, a = SUS[k]
        if t < a or t >= OUT + 0.3: continue
        im = img(nm); s = h / im.height * ob((t - a) / 0.4) * bump(t, a, 0.35, 0.08) * bump(t, SAY_T[k][0], 0.35, 0.06) * (1 - gone)
        if k == "maid": s *= bump(t, T(35.12), 0.45, 0.12) * bump(t, T(66.38), 0.45, 0.14)
        inn = INNOCENT.get(k)
        if inn and t >= inn + 0.3:
            put(cv, ("g", nm), gray(nm), x, y, s, 1, anchor="b")
        else:
            put(cv, ("s", nm), sh(nm), x, y, s, 1, anchor="b")
        if inn and t >= inn:
            put(cv, ("inn", k), txt("بريء", 40, WHITE, GRN, 22, 6, WHITE), x, y - h * 0.45, ob((t - inn) / 0.3) * (1 - gone))
    # ---- glow on the maid
    for a, b in ((T(35.12), T(35.9)), (T(65.10), T(67.2))):
        if a <= t < b:
            nm, x, y, h, _ = SUS["maid"]
            put(cv, ("gm", a), glow_ring(300), x, y - h / 2, 1.25 * ob((t - a) / 0.3) * (1 - ic((t - (b - 0.3)) / 0.3)))
    if T(66.38) <= t < OUT + 0.3:
        nm, x, y, h, _ = SUS["maid"]; k = io((t - T(66.38)) / 0.7)
        bx, by = lerp(rx, x + 115, k), lerp(ry - 60, y - h * 0.42, k) - 160 * math.sin(math.pi * k)
        put(cv, ("ringfly",), sh("E125_ring"), bx, by, 0.5 * (1 - gone), 1)
        if t > T(66.38) + 0.7:
            for i, (dx, dy) in enumerate(((-60, -70), (60, -60), (-50, 60), (65, 55))):
                put(cv, ("rsp", i), sparkle(), bx + dx, by + dy, 0.6 * ob((t - T(67.1) - 0.08 * i) / 0.3) * (0.8 + 0.2 * math.sin(t * 10 + i)) * (1 - gone))
    # ---- bubbles
    for k in ORDER:
        a, l = SAY_T[k]
        if t < a or t >= OUT + 0.3: continue
        x = SUS[k][1]; o = 1.0
        if T(36.11) <= t < T(41.0) and k in ("chef", "maid"): o = 0.4
        pulse = bump(t, l, 0.35, 0.05)
        if k in ("guard", "vizier"): pulse *= bump(t, T(36.11) + (0.35 if k == "vizier" else 0), 0.4, 0.1) * bump(t, T(37.98), 0.4, 0.08)
        put(cv, ("bub", k, t >= l), bubble(k, t >= l), x, BUB_Y, ob((t - a) / 0.35) * pulse * (1 - gone), o)
        mk, ma = tmark(k, t)
        if mk:
            put(cv, ("tm", k, mk), mark(mk, 92), x + BW / 2 - 16, BUB_Y - 70, ob((t - ma) / 0.3) * (1 - gone))
    # ---- "they said the same thing" link
    if T(37.98) <= t < T(45.0):
        x0, x1 = SUS["guard"][1], SUS["vizier"][1]; im = link_arc(x0, x1)
        o = cl((t - T(37.98)) / 0.35) * (1 - cl((t - T(44.7)) / 0.3))
        put(cv, ("link",), im, (x0 + x1) / 2, BUB_Y - 112, bump(t, T(41.81), 0.45, 0.06), o)
    # ---- red ring on the guard in the "if they lied" scenario
    if T(46.05) <= t < T(52.9):
        nm, x, y, h, _ = SUS["guard"]
        put(cv, ("gg",), glow_ring(300, RED), x, y - h / 2, 0.95 * ob((t - T(46.05)) / 0.3) * (1 - ic((t - T(52.6)) / 0.3)))
    # ---- the liars meter
    if T(13.04) <= t < OUT + 0.3:
        st = meter_state(t); s = ob((t - T(13.04)) / 0.4) * bump(t, T(48.6), 0.4, 0.1) * bump(t, T(50.38), 0.4, 0.1) * (1 - gone)
        if st == "rrrr" and t >= T(50.38): s *= 1 + 0.04 * math.sin(t * 30)
        put(cv, ("meter", st), meter_img(st), *METER, s)
        if T(52.01) <= t < T(53.3):
            put(cv, ("imp",), stamp("مستحيل!"), METER[0], METER[1], ob((t - T(52.01)) / 0.25, 2.6) * (1.5 - 0.5 * cl((t - T(52.01)) / 0.2)) * (1 - ic((t - T(53.0)) / 0.3)), rot=10)

    # ---- title (white, like riddles 1-9)
    if t < T(3.3):
        put(cv, ("lvl10",), card(10, NAVY, 380), CX, 560, life(t, 0.0, T(3.3), 0.35, 0.35), rot=6 * math.sin(math.pi * cl(t / 0.5)))
    top(cv, "l10", "اللغز العاشر والأخير", 0.0, 2.0, 100)
    top(cv, "tt", "كذّابان!", 2.14, T(3.3), 130, RED, 200, True)
    # ---- HUD (same layout as riddles 1-9)
    if t >= 0.3:
        n = 10 if t >= T(70.0) else 9
        put(cv, ("hud", n), hud_score(n), 175, 70, ob((t - 0.3) / 0.3) * bump(t, T(70.0), 0.35, 0.25))
        put(cv, ("T", "lvl", False), txt("لغز 10 من 10", 54, WHITE, NAVY, 32, 8, WHITE), 1730, 72, ob((t - 0.3) / 0.35))
    # ---- story text
    top(cv, "ring", "اختفى خاتم الملك الماسي!", T(3.48), T(6.5), 86, RED, 185)
    top(cv, "four", "في القاعة أربعة…", T(6.90), T(11.7), 90)
    top(cv, "att", "لكن انتبه…", T(11.91), T(12.9), 90)
    top(cv, "two", "اثنان يكذبان… واثنان صادقان!", T(13.04), T(16.7), 84, YEL, 185, True)
    top(cv, "who", "فمن أخذ الخاتم؟", T(28.59), T(29.85), 100, RED, 185, True)
    top(cv, "pause", "أوقف الفيديو وفكّر!", T(30.02), T(31.35), 84, WHITE, 180)
    top(cv, "5s", "معك 5 ثوانٍ!", T(31.66), CD, 100, YEL, 180)
    if CD <= t < CD + 5:
        k = t - CD; n = 5 - int(k); fr = 1 - (k - int(k))
        put(cv, ("ring", n, round(fr, 2)), ring_timer(max(1, n), fr), CX, 128,
            0.86 * ob(k / 0.3) * bump(t, CD + int(k), 0.25, 0.12) * (1 - ic((t - (CD + 4.75)) / 0.25)))
    top(cv, "ans", "الجواب…", T(34.21), T(34.8), 96, WHITE, 180)
    top(cv, "maid", "الخادمة!", T(35.12), T(35.95), 120, RED, 185, True)
    top(cv, "gv", "الحارس والوزير…", T(36.11), T(37.85), 90)
    top(cv, "same", "قالا الشيء نفسه!", T(37.98), T(40.95), 96, GRN, 185, True)
    top(cv, "both", "صادقان معًا… أو كاذبان معًا", T(41.22), T(44.7), 84)
    top(cv, "if", "لو كذبا…", T(45.12), T(45.95), 96)
    top(cv, "gthief", "لكان الحارس هو اللص!", T(46.05), T(47.75), 90, RED, 185)
    top(cv, "also", "ولكذب الطاهي والخادمة أيضًا…", T(47.91), T(50.2), 80)
    top(cv, "4l", "أربعة كذّابين!", T(50.38), T(51.85), 100, RED, 185, True)
    top(cv, "imp", "مستحيل!", T(52.01), T(52.9), 110, RED, 185, True)
    top(cv, "truth", "إذن الحارس والوزير صادقان", T(53.07), T(55.5), 84, GRN, 185)
    top(cv, "liars", "والكذّابان: الطاهي والخادمة", T(55.70), T(58.6), 84, RED, 185)
    top(cv, "c1", "الطاهي كذب… فالوزير بريء", T(58.80), T(61.65), 84)
    top(cv, "c2", "والخادمة كذبت… فالطاهي بريء", T(61.82), T(64.95), 80)
    top(cv, "left", "لم يبقَ إلّا…", T(65.10), T(66.25), 96)
    top(cv, "maid2", "الخادمة!", T(66.38), T(67.2), 120, RED, 185, True)
    top(cv, "ifr", "إذا أجبت صحيحًا…", T(67.33), T(69.45), 84)
    top(cv, "pt", "خذ نقطة!", T(69.61), T(70.3), 110, GRN, 185, True)
    if T(69.61) <= t < T(70.4):
        m = io((t - T(69.8)) / 0.45)
        put(cv, ("star",), star(), lerp(CX, 175, m), lerp(560, 70, m), ob((t - T(69.61)) / 0.3) * lerp(1, 0.4, m))
    # ---- finale: ranks
    top(cv, "now", "والآن…", T(70.34), T(71.6), 100)
    top(cv, "how", "كم نقطة جمعت؟", T(71.76), T(73.25), 110, YEL, 200, True)
    for i, (name, rng, col, ic_, a) in enumerate(RANKS):
        if t < a: continue
        s = ob((t - a) / 0.45) * bump(t, a + 1.8, 0.4, 0.06)
        if i == 3: s *= bump(t, T(84.80), 0.5, 0.15)
        put(cv, ("rank", i), rank_badge(i), RANK_X[i], RANK_Y, 0.92 * s, 1, rot=-4 * math.sin(math.pi * cl((t - a) / 0.6)))
    if t >= T(84.80):
        for i, (dx, dy) in enumerate(((-150, -210), (150, -200), (-170, 160), (165, 180), (0, -260))):
            put(cv, ("fsp", i), sparkle(), RANK_X[3] + dx, RANK_Y + dy, ob((t - T(84.80) - 0.07 * i) / 0.3) * (0.8 + 0.2 * math.sin(t * 9 + i)))
        put(cv, ("cr",), glow_ring(400), RANK_X[3], RANK_Y, 1.0 * ob((t - T(84.80)) / 0.35), 1 - cl((t - T(86.6)) / 0.5))
    top(cv, "sher", "أنت شارلوك!", T(84.80), T(85.95), 120, YEL, 200, True)
    top(cv, "cmt", "اكتب نقاطك في التعليقات!", T(85.95), T(89.2), 90, WHITE, 200, True)
    top(cv, "hard", "أيّ لغز كان الأصعب؟", T(89.26), T(90.7), 100, YEL, 200)
    if t >= T(90.64):
        put(cv, ("T", "bye"), txt("أراكم في فيديو جديد!", 96, WHITE), CX, 200, ob((t - T(90.64)) / 0.35))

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
def fanfare():
    out = np.zeros(int(SR * 2.2))
    for i, f in enumerate((523, 659, 784, 1047)):
        x = sfx.ding(f, 0.5 if i < 3 else 0.9, 0.32); j = int(SR * 0.16 * i); out[j:j + len(x)] += x[:len(out) - j]
    return out
def alarm():
    n = int(SR * 0.9); tt = np.arange(n) / SR
    return 0.18 * np.sign(np.sin(2 * np.pi * np.where((tt * 6).astype(int) % 2 == 0, 880, 660) * tt)) * np.minimum(1, (0.9 - tt) / 0.1)
sfx.FX.update(tick=tick, fanfare=fanfare, alarm=alarm, stamp=lambda: 1.2 * sfx.thud(), thud=sfx.thud)

EVENTS = [(0.05, "popB", .8), (2.14, "drum", .6), (T(3.3), "whooshD", .5), (T(3.48), "ding", .4), (T(5.0), "whooshD", .5),
          (T(5.6), "boing", .6)] + [(SUS[k][4], "pop", .55) for k in ORDER] + [
          (T(13.04), "lock", .7), (T(13.3), "popS", .5)] + [(a, "popB", .55) for a, _ in SAY_T.values()] + [
          (T(28.59), "drum", .5), (T(30.02), "boing", .5), (T(31.66), "popS", .6)] + [(CD + i, "tick", .9) for i in range(5)] + [
          (T(34.21), "rattle", .5), (T(35.12), "drum", .9), (T(35.12), "right", .7), (T(36.11), "whooshS", .5),
          (T(37.98), "ding", .45), (T(45.12), "popS", .5), (T(46.05), "wrong", .4), (T(48.6), "popS", .5), (T(50.38), "alarm", .9),
          (T(52.01), "stamp", .9), (T(53.07), "right", .6), (T(55.70), "wrong", .45),
          (INNOCENT["guard"], "popS", .5), (INNOCENT["vizier"], "popS", .5), (INNOCENT["chef"], "popS", .5),
          (T(65.10), "rise", .5), (T(66.38), "whoosh", .6), (T(67.1), "ding", .5),
          (T(69.61), "right", .8), (T(69.61), "popB", .6), (T(70.0), "coin", .9),
          (OUT, "whooshS", .5), (FIN, "whooshD", .5), (T(71.76), "drum", .6)] + [
          (r[4], "popB", .8) for r in RANKS] + [(T(84.80), "fanfare", 1.0), (T(85.95), "whooshS", .4), (T(90.64), "popB", .6)]

if __name__ == "__main__":
    if len(sys.argv) == 3:
        a, b = float(sys.argv[1]), float(sys.argv[2])
        for tt in np.arange(a, b, 0.5): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    if len(sys.argv) == 2:   # list of times
        for tt in map(float, sys.argv[1].split(",")): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    render("out/long10_raw.mp4")
    sfx.build(EVENTS, END, "out/Riddle10_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/long10_raw.mp4", "-i", "audio/voice_edit.mp3",
                    "-i", "out/Riddle10_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Riddle10_Palace_preview.mp4"])
