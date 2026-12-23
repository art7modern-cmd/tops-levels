"""Long-format riddle 4, 1920x1080: «آثار الأقدام» — follow-the-trail riddle on Grandpa Salem's farm.
Eggs stolen after a rainy night; the thief left a star-sole print at the coop door. Three trails (stars / stripes / dots)
cross the muddy yard; follow the stars -> the shepherd (chicken feather on his shoulder). Prints are drawn in code.
Synced to r4/audio/voice_edit.mp3 (original voice + one inserted 5 s silence after «معك خمس ثوانٍ!»).
Run from r4/:  python3 ../tools/long4.py [t0 t1] | [t1,t2,...]  (stills)"""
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
END = 79.5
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

# ================================================================ riddle 4: «آثار الأقدام» (follow the trail)
@functools.lru_cache(None)
def farm(): return Image.open(f"{CUT}/B17.jpg").convert("RGBA").resize((1920, 1080), Image.LANCZOS)

# ---------------------------------------------------------------- audio timeline
GAPS = [(45.30, 5.0)]                       # think countdown, right after «معك خمس ثوانٍ!» (ends 45.25)
def T(x): return x + sum(d for g, d in GAPS if x >= g)
CD = T(45.30) - 5.0

# ---------------------------------------------------------------- camera (world = farm map at 1920x1080)
FULL_CAM = (960, 540, 1.0, 960, 540)
COOP_CAM = (700, 470, 1.6, 1190, 600)
DOOR_CAM = (665, 560, 2.2, 1190, 640)
SHEP_CAM = (1590, 350, 2.4, 1190, 560)
def cam_at(t):
    keys = [(0, FULL_CAM), (T(7.19), FULL_CAM), (T(7.19) + 0.9, COOP_CAM), (T(14.23), COOP_CAM),
            (T(14.23) + 0.9, DOOR_CAM), (T(22.10), DOOR_CAM), (T(22.10) + 0.9, FULL_CAM),
            (T(62.67), FULL_CAM), (T(62.67) + 0.8, SHEP_CAM), (T(65.81), SHEP_CAM), (T(65.81) + 0.8, FULL_CAM)]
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

# ---------------------------------------------------------------- people (world feet x, y, height)
SALEM = (840, 610, 250); HEN = (690, 600, 110)
WORK = {"shep": ("E118_shepherd", 1590, 450, 215, "الراعي", T(27.31)),
        "wom": ("E118_woman", 1050, 462, 215, "المزارعة", T(29.61)),
        "drv": ("E118_driver", 1420, 902, 215, "سائق الجرّار", T(31.59))}
FEATHER = (195, 255)       # on the shepherd cut-out (px)

# ---------------------------------------------------------------- shoe soles + trails (all drawn in code)
INK = (72, 44, 26); MUDL = (196, 156, 112)
@functools.lru_cache(None)
def sole(kind, L=66, frame=False):
    """toe up. kind: star (thief) / line (farm woman) / dot (tractor driver)"""
    k = 4; L2 = L * k; W_ = int(L2 * 0.42); pad = 6 * k
    im = Image.new("RGBA", (W_ + 2 * pad, L2 + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    col = INK + (235,)
    d.ellipse((pad, pad, pad + W_, pad + int(L2 * 0.62)), fill=col)
    d.ellipse((pad + int(W_ * .12), pad + int(L2 * .66), pad + int(W_ * .88), pad + L2), fill=col)
    cx = pad + W_ / 2
    if kind == "star":
        def st(cy, r):
            p = [(cx + (r if i % 2 == 0 else r * .45) * math.cos(-math.pi / 2 + i * math.pi / 5),
                  pad + cy + (r if i % 2 == 0 else r * .45) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]
            d.polygon(p, fill=MUDL)
        st(L2 * .2, W_ * .31); st(L2 * .45, W_ * .27); st(L2 * .83, W_ * .27)
    elif kind == "line":
        for y in (.11, .23, .35, .47, .73, .86):
            d.rounded_rectangle((pad + W_ * .18, pad + L2 * y, pad + W_ * .82, pad + L2 * y + L2 * .055), radius=3 * k, fill=MUDL)
    else:
        for x, y in ((.3, .15), (.7, .15), (.3, .32), (.7, .32), (.5, .48), (.5, .78), (.3, .9), (.7, .9)):
            r = W_ * .11; d.ellipse((pad + W_ * x - r, pad + L2 * y - r, pad + W_ * x + r, pad + L2 * y + r), fill=MUDL)
    im = im.resize((im.width // k, im.height // k), Image.LANCZOS)
    if frame: return im
    a = im.getchannel("A")                       # soft wet rim so prints read on the mud
    rim = Image.new("RGBA", im.size, (110, 75, 48, 0)); rim.putalpha(a.filter(ImageFilter.MaxFilter(5)).point(lambda v: int(v * .45)))
    rim.alpha_composite(im); return rim

def spline(pts, n=400):
    P = [pts[0]] + pts + [pts[-1]]; out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for s in np.linspace(0, 1, n // (len(pts) - 1), endpoint=False):
            out.append(tuple(.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * s + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * s * s
                                   + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * s ** 3) for j in (0, 1)))
    out.append(pts[-1]); return np.array(out)

TRAIL_PTS = {"star": [(668, 565), (740, 640), (860, 652), (960, 588), (1050, 550), (1150, 590), (1262, 652),
                      (1352, 622), (1425, 545), (1528, 482)],
             "line": [(930, 1110), (945, 960), (985, 820), (1010, 700), (1025, 590), (1045, 482)],
             "dot": [(1405, 288), (1372, 382), (1302, 470), (1270, 562), (1298, 680), (1350, 792), (1394, 880)]}
STRIDE = 58
def build_trail(kind):
    P = spline(TRAIL_PTS[kind]); seg = np.hypot(*np.diff(P, axis=0).T); s = np.r_[0, np.cumsum(seg)]
    prints = []
    for i, d in enumerate(np.arange(10, s[-1] - 8, STRIDE)):
        j = min(np.searchsorted(s, d), len(P) - 2)
        dx, dy = P[j + 1] - P[j]; nrm = math.hypot(dx, dy) or 1; dx, dy = dx / nrm, dy / nrm
        side = -1 if i % 2 == 0 else 1
        x, y = P[j][0] + side * 13 * -dy, P[j][1] + side * 13 * dx
        rot = -math.degrees(math.atan2(dx, -dy)) - side * 7
        prints.append((x, y, rot, side, d / s[-1]))
    return P, s, prints
TRAILS = {k: build_trail(k) for k in TRAIL_PTS}
@functools.lru_cache(None)
def print_img(kind, rot, side):
    im = sole(kind); im = im.transpose(Image.FLIP_LEFT_RIGHT) if side < 0 else im
    return im.rotate(rot, Image.BICUBIC, expand=True)

STAMP0, STAMP1 = T(34.60), T(37.0)
FIRST = T(17.60)                              # the thief's first print at the coop door
def print_on(kind, i, n, t):
    if kind == "star" and i == 0: return t - FIRST
    return t - (STAMP0 + (STAMP1 - STAMP0) * i / max(1, n - 1))

# answer trace progress (fraction of the star trail)
def _frac_at(x):
    P, s, _ = TRAILS["star"]; j = int(np.argmin(np.abs(P[:, 0] - x))); return s[j] / s[-1]
TRACE = [(T(48.80), 0.0), (T(51.40), _frac_at(1050)), (T(53.60), _frac_at(1270)), (T(56.30), 1.0)]
def trace_p(t):
    if t < TRACE[0][0]: return -1
    for (a, pa), (b, pb) in zip(TRACE, TRACE[1:]):
        if t < b: return lerp(pa, pb, io((t - a) / (b - a)))
    return 1.0
def crossing(ka, kb):
    A, B = TRAILS[ka][0], TRAILS[kb][0]
    d = np.hypot(A[:, None, 0] - B[None, :, 0], A[:, None, 1] - B[None, :, 1]); i, j = np.unravel_index(np.argmin(d), d.shape)
    return tuple((A[i] + B[j]) / 2)
X_WOM, X_DRV = crossing("star", "line"), crossing("star", "dot")

# ---------------------------------------------------------------- framed reference print
@functools.lru_cache(None)
def print_card(D=190):
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, D - 5, D - 5), radius=34, fill=(236, 214, 182), outline=NAVY, width=8)
    s = sole("star", int(D * .74), True); im.alpha_composite(s, (int(D / 2 - s.width / 2), int(D / 2 - s.height / 2)))
    return with_shadow(im, 10, 10, 0.25, 30)
FRAME_C = (1760, 272)
CARD_IN, CARD_FLY = T(19.28), T(22.0)

# ---------------------------------------------------------------- rain
_rain = np.random.default_rng(4).random((150, 3))
def rain(cv, t, o):
    cv.alpha_composite(Image.new("RGBA", (W, H), (20, 30, 60, int(80 * o))))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x0, y0, sp in _rain:
        y = (y0 * 1300 + t * (1500 + 600 * sp)) % 1300 - 110; x = (x0 * 2300 - (y + 110) * 0.32) % 2300 - 200
        d.line([(x, y), (x - 14, y + 44)], fill=(210, 225, 255, int(170 * o)), width=4)
    cv.alpha_composite(lay)

# ---------------------------------------------------------------- Tops host
POSES = [(0, "T02"), (T(3.17), "T18"), (T(4.96), "T27"), (T(7.19), "T12"), (T(10.20), "T34"), (T(14.23), "T28"),
         (T(17.23), "T22"), (T(22.39), "T12"), (T(27.31), "T08"), (T(29.61), "T20"), (T(31.59), "T08"),
         (T(34.54), "T27"), (T(37.20), "T22"), (T(41.03), "T29"), (CD, "T31"), (T(46.34), "T22"), (T(47.23), "T13"),
         (T(48.14), "T08"), (T(58.05), "T20"), (T(62.67), "T22"), (T(64.50), "T55"), (T(65.81), "T46"),
         (T(68.26), "T10"), (T(69.78), "T14"), (T(73.18), "T55")]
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

def lens_at(cv, lx, ly, r, zz, o):
    r *= o
    if r <= 14: return
    src_r = r / zz
    box = (int(lx - src_r), int(ly - src_r), int(lx + src_r), int(ly + src_r))
    crop = cv.crop(box).resize((int(2 * r), int(2 * r)), Image.BICUBIC)
    m = Image.new("L", crop.size, 0); ImageDraw.Draw(m).ellipse((0, 0, crop.width - 1, crop.height - 1), fill=255)
    disc = Image.new("RGBA", crop.size, WHITE + (255,)); disc.alpha_composite(crop); disc.putalpha(m)
    cv.alpha_composite(disc, (int(lx - r), int(ly - r)))
    d = ImageDraw.Draw(cv)
    ang = math.radians(45); hx0, hy0 = lx + r * math.cos(ang), ly + r * math.sin(ang)
    hx1, hy1 = lx + 1.9 * r * math.cos(ang), ly + 1.9 * r * math.sin(ang)
    d.line([(hx0, hy0), (hx1, hy1)], fill=NAVY, width=int(r * 0.32))
    d.line([(hx0 + 6, hy0 + 6), (hx1 - 6, hy1 - 6)], fill=(150, 90, 50), width=int(r * 0.2))
    d.ellipse((lx - r, ly - r, lx + r, ly + r), outline=NAVY, width=max(8, int(r * 0.1)))
    d.ellipse((lx - r + 10, ly - r + 10, lx + r - 10, ly + r - 10), outline=(200, 225, 250), width=5)

LENS_LINE = TRAILS["line"][2][4]; LENS_DOT = TRAILS["dot"][2][2]

def frame(t):
    t_now[0] = t
    cv = Image.new("RGBA", (W, H), WHITE + (255,))
    lenses = []
    c = cam(t); ox, oy, z = c
    ko = cl((t - T(2.6)) / 0.45)
    # ---- farm map (full frame, never shows past its edges)
    if ko > 0: put(cv, ("bg", round(z, 3)), farm(), ox + 960 * z, oy + 540 * z, z, ko)
    # ---- answer: yellow trace along the star prints (under the prints)
    p = trace_p(t)
    if p >= 0 and t < T(65.81):
        P, s, _ = TRAILS["star"]; n = max(2, int(np.searchsorted(s, p * s[-1])))
        pts = [wpt(c, x, y) for x, y in P[:n]]
        o = 1 - cl((t - T(65.3)) / 0.5)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.line(pts, fill=NAVY + (int(120 * o),), width=int(54 * z), joint="curve")
        d.line(pts, fill=YEL + (int(170 * o),), width=int(44 * z), joint="curve")
        cv.alpha_composite(lay)
    # ---- footprints
    if ko > 0:
        for kind in ("line", "dot", "star"):
            P, s, prs = TRAILS[kind]
            for i, (x, y, rot, side, fr) in enumerate(prs):
                k = print_on(kind, i, len(prs), t)
                if k < 0: continue
                sc = ob(k / 0.22, 2.4) * (1.3 - 0.3 * cl(k / 0.22))
                if kind == "star" and p >= fr: sc *= 1 + 0.28 * math.sin(math.pi * cl((p - fr) / 0.06))
                sx, sy = wpt(c, x, y)
                put(cv, ("pr", kind, i), print_img(kind, round(rot, 1), side), sx, sy, z * sc, ko * cl(k / 0.12))
    # ---- grandpa + hen (intro only)
    if T(8.15) <= t < T(14.6):
        x, y, h = SALEM; sx, sy = wpt(c, x, y); im = img("E117_salem")
        s = h / im.height * z * ob((t - T(8.15)) / 0.4) * (1 - ic((t - T(14.25)) / 0.3)) * bump(t, T(10.2), 0.35, 0.06)
        put(cv, ("salem",), sh("E117_salem"), sx, sy, s, 1, anchor="b")
    if T(10.2) <= t < T(14.6):
        x, y, h = HEN; sx, sy = wpt(c, x, y); im = img("E117_hen")
        s = h / im.height * z * ob((t - T(10.2)) / 0.35) * (1 - ic((t - T(14.25)) / 0.3))
        put(cv, ("hen",), sh("E117_hen"), sx, sy - 10 * abs(math.sin((t - T(10.2)) * 7)) * z, s, 1,
            rot=5 * math.sin((t - T(10.2)) * 9), anchor="b")
    # ---- the three workers
    for key, (nm, x, y, h, label, a) in WORK.items():
        if t < a: continue
        sx, sy = wpt(c, x, y); im = img(nm)
        b = bump(t, a, 0.35, 0.08) * (bump(t, T(41.03), 0.4, 0.08))
        if key == "shep": b *= bump(t, T(47.23), 0.45, 0.14)
        if t >= T(73.4): continue                                   # leave before the «استعد!» card
        b *= 1 - ic((t - T(73.05)) / 0.3)
        put(cv, ("w", nm), sh(nm), sx, sy, h / im.height * z * ob((t - a) / 0.4) * b, 1, anchor="b")
        if t < T(34.5):
            put(cv, ("lab", key), txt(label, 40, WHITE, NAVY, 20, 6, WHITE), sx, sy + 34 * z,
                ob((t - a - 0.1) / 0.3) * (1 - ic((t - T(34.2)) / 0.3)))
        if key == "shep" and T(64.5) <= t < T(66.4):
            s_ = h / im.height * z
            lenses.append((sx + (FEATHER[0] - im.width / 2) * s_, sy - (im.height - FEATHER[1]) * s_, 125, 2.3,
                           ob((t - T(64.5)) / 0.3) * (1 - ic((t - T(66.1)) / 0.25))))
    # ---- marks on the answer
    if T(47.23) <= t < T(58.0):
        sx, sy = wpt(c, 1470, 300)
        put(cv, ("okS",), mark("ok", 130), sx, sy, z * ob((t - T(47.23)) / 0.35) * (1 - ic((t - T(57.7)) / 0.3)))
    if T(58.05) <= t < T(62.6):
        sx, sy = wpt(c, 1168, 300)
        put(cv, ("xW",), mark("x", 120), sx, sy, z * ob((t - T(58.4)) / 0.35) * (1 - ic((t - T(62.3)) / 0.3)))
    if T(60.3) <= t < T(62.6):
        sx, sy = wpt(c, 1560, 700)
        put(cv, ("xD",), mark("x", 120), sx, sy, z * ob((t - T(60.6)) / 0.35) * (1 - ic((t - T(62.3)) / 0.3)))
    if T(52.6) <= t < T(54.8):
        for i, (x, y) in enumerate((X_WOM, X_DRV)):
            a = T(52.8) + 0.5 * i; sx, sy = wpt(c, x, y)
            put(cv, ("xr", i), glow_ring(), sx, sy, 0.62 * z * ob((t - a) / 0.35) * (1 - ic((t - T(54.5)) / 0.3)), 1 if t >= a else 0)
    if T(58.05) <= t < T(60.2):
        x, y = LENS_LINE[:2]; sx, sy = wpt(c, x, y)
        lenses.append((sx, sy, 115, 2.3, ob((t - T(58.05)) / 0.3) * (1 - ic((t - T(59.95)) / 0.25))))
    if T(60.3) <= t < T(62.5):
        x, y = LENS_DOT[:2]; sx, sy = wpt(c, x, y)
        lenses.append((sx, sy, 115, 2.3, ob((t - T(60.3)) / 0.3) * (1 - ic((t - T(62.25)) / 0.25))))
    # ---- glow on the first star print ("من باب القنّ")
    if T(17.6) <= t < T(19.2) or T(38.3) <= t < T(39.6):
        a = T(17.6) if t < T(19.2) else T(38.3); b_ = T(19.2) if t < T(19.2) else T(39.6)
        x, y = TRAILS["star"][2][0][:2]; sx, sy = wpt(c, x, y)
        put(cv, ("g1", a), glow_ring(), sx, sy, 0.5 * z * ob((t - a - 0.15) / 0.35) * (1 - ic((t - (b_ - 0.3)) / 0.3)), 1 if t > a + 0.15 else 0)
    # ---- rain
    rn = cl((t - T(4.96)) / 0.4) * (1 - cl((t - T(6.95)) / 0.4))
    if rn > 0: rain(cv, t, rn)

    # ---- title (white, like riddles 1-3)
    if t < T(2.9):
        put(cv, ("lvl4",), card(4, NAVY, 380), CX, 560, life(t, 0.0, T(2.9), 0.35, 0.35), rot=6 * math.sin(math.pi * cl(t / 0.5)))
    top(cv, "l4", "اللغز الرابع", 0.0, 1.3, 110)
    top(cv, "tt", "آثار الأقدام!", 1.42, T(2.9), 120, YEL, 200)
    # ---- HUD (same layout as riddles 1-3)
    if t >= 0.3:
        n = 4 if t >= T(68.9) else 3
        put(cv, ("hud", n), hud_score(n), 175, 70, ob((t - 0.3) / 0.3) * bump(t, T(68.9), 0.35, 0.25))
        nxt = t >= T(73.18)
        put(cv, ("T", "lvl", nxt), txt("لغز 5 من 10" if nxt else "لغز 4 من 10", 54, WHITE, NAVY, 32, 8, WHITE),
            1730, 72, ob((t - 0.3) / 0.35) * bump(t, T(73.18), 0.35, 0.2))
    # ---- the reference print: big card, then parked in a frame top-right until the answer is explained
    if CARD_IN <= t < T(58.0):
        k = io((t - CARD_FLY) / 0.6)
        big = ob((t - CARD_IN) / 0.4) * bump(t, T(21.03), 0.4, 0.12)
        put(cv, ("pcard",), print_card(), lerp(CX, FRAME_C[0], k), lerp(600, FRAME_C[1], k),
            lerp(2.0 * big, 0.92, k) * bump(t, T(37.2), 0.4, 0.15), 1 - ic((t - T(57.7)) / 0.3))
        if T(21.03) <= t < CARD_FLY:
            for i, (dx, dy) in enumerate(((-210, -150), (215, -60), (-190, 120), (200, 170))):
                put(cv, ("sp", i), sparkle(), CX + dx, 600 + dy, ob((t - T(21.03) - 0.08 * i) / 0.3) * (0.8 + 0.2 * math.sin(t * 12 + i)))
    # ---- story text
    top(cv, "farm", "مزرعة الجدّ سالم", T(3.17), T(4.8), 90)
    top(cv, "rain", "أمطرت طوال الليل…", T(4.96), T(6.95), 90)
    top(cv, "morn", "وفي الصباح…", T(7.19), T(8.05), 90)
    top(cv, "egg", "ذهب الجدّ ليجمع البيض", T(8.15), T(9.95), 84)
    top(cv, "empty", "السلّة فارغة!", T(10.2), T(11.9), 110, RED, 185, True)
    top(cv, "stole", "أحدهم سرق كل البيض!", T(12.0), T(14.0), 90)
    top(cv, "mud", "لكنّ الطين لا يكذب…", T(14.23), T(15.9), 96, YEL, 185, True)
    top(cv, "door", "عند باب القُنّ…", T(16.06), T(17.1), 90)
    top(cv, "left", "اللصّ ترك أثر حذائه!", T(17.23), T(19.1), 90)
    top(cv, "look", "انظر إلى النعل جيّدًا…", T(19.28), T(20.9), 84)
    top(cv, "stars", "عليه نجوم!", T(21.03), T(22.2), 110, YEL, 185, True)
    top(cv, "three", "ثلاثة عمّال في المزرعة", T(22.39), T(24.35), 84)
    top(cv, "walk", "وكلّهم مشوا في الطين!", T(24.54), T(27.1), 90)
    top(cv, "w1", "الراعي… عند الحظيرة", T(27.31), T(29.45), 84)
    top(cv, "w2", "المزارعة… عند البئر", T(29.61), T(31.45), 84)
    top(cv, "w3", "سائق الجرّار… عند مخزن القش", T(31.59), T(34.35), 76)
    top(cv, "cross", "الآثار تتقاطع…", T(34.54), T(35.98), 90)
    top(cv, "alike", "…وتتشابه!", T(36.06), T(37.05), 100, YEL, 185, True)
    top(cv, "follow", "تتبّع آثار النجوم من باب القُنّ", T(37.2), T(39.5), 76)
    top(cv, "where", "إلى أين تذهب؟", T(39.72), T(40.9), 96)
    top(cv, "who", "من هو اللصّ؟", T(41.03), T(42.2), 100, RED, 185, True)
    top(cv, "pause", "أوقف الفيديو وفكّر!", T(42.31), T(43.8), 90, WHITE, 120)
    top(cv, "5s", "معك 5 ثوانٍ!", T(43.92), CD, 100, YEL, 120)
    if T(42.31) <= t < T(43.8):
        put(cv, ("pz",), mark("pause", 300), CX, 640, life(t, T(42.31), T(43.8)) * bump(t, T(42.9), 0.3, 0.08))
    if CD <= t < CD + 5:
        k = t - CD; n = 5 - int(k); fr = 1 - (k - int(k))
        put(cv, ("ring", n, round(fr, 2)), ring_timer(max(1, n), fr), CX, 128,
            0.86 * ob(k / 0.3) * bump(t, CD + int(k), 0.25, 0.12) * (1 - ic((t - (CD + 4.75)) / 0.25)))
    top(cv, "ans", "الجواب…", T(46.34), T(47.1), 96, WHITE, 120)
    top(cv, "shep", "الراعي!", T(47.23), T(48.05), 110, RED, 185, True)
    top(cv, "lk", "انظر…", T(48.14), T(48.7), 90)
    top(cv, "out", "النجوم تخرج من القُنّ…", T(48.8), T(50.9), 84)
    top(cv, "well", "وتمرّ بجانب البئر…", T(50.98), T(52.45), 84)
    top(cv, "xx", "ثمّ تتقاطع مع آثار أخرى…", T(52.6), T(54.85), 80)
    top(cv, "pen", "لكنّها تستمرّ حتى الحظيرة!", T(54.99), T(57.9), 84, GRN, 185, True)
    top(cv, "lines", "الخطوط: حذاء المزارعة", T(58.05), T(60.2), 84)
    top(cv, "dots", "الدوائر: حذاء السائق", T(60.3), T(62.55), 84)
    top(cv, "sh", "انظر إلى كتف الراعي…", T(62.67), T(64.4), 84)
    top(cv, "fth", "ريشة دجاجة!", T(64.5), T(65.7), 110, YEL, 185, True)
    top(cv, "if", "إذا أجبت صحيحًا…", T(65.81), T(68.1), 84)
    top(cv, "pt", "خذ نقطة!", T(68.26), T(69.6), 110, GRN, 185, True)
    if T(68.26) <= t < T(69.2):
        m = io((t - T(68.6)) / 0.5)
        put(cv, ("star",), star(), lerp(CX, 175, m), lerp(560, 70, m), ob((t - T(68.26)) / 0.3) * lerp(1, 0.4, m))
    top(cv, "n5", "واللغز الخامس…", T(69.78), T(70.65), 90)
    top(cv, "sch", "في المدرسة!", T(70.74), T(71.8), 96)
    top(cv, "true", "واحدٌ فقط يقول الحقيقة!", T(71.85), T(73.05), 84, YEL, 185)
    if t >= T(73.18):
        put(cv, ("T", "ready"), txt("استعد!", 120, RED), CX, 190, ob((t - T(73.18)) / 0.35))
        put(cv, ("lvl5",), card(5, RED, 380), CX, 590, ob((t - T(73.23)) / 0.4),
            rot=8 * math.sin(t * 9) * cl(1 - (t - T(73.6)) / 0.8) if t > T(73.5) else 0)

    tops(cv, t)
    for L_ in lenses:
        if L_[4] > 0.02: lens_at(cv, *L_)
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
def squelch():
    n = int(SR * 0.12); tt = np.arange(n) / SR
    x = sfx.lowpass(np.random.default_rng(3).normal(0, 1, n), 700) * np.exp(-tt / 0.03)
    return 0.9 * x / (np.abs(x).max() + 1e-9) + 0.5 * sfx.tone(260, 110, 0.12, d=0.04)
def rainfx(dur=2.2):
    n = int(SR * dur); tt = np.arange(n) / SR
    x = np.random.default_rng(5).normal(0, 1, n); x = x - sfx.lowpass(x, 900)
    return 0.22 * x / (np.abs(x).max() + 1e-9) * np.minimum(1, tt / 0.3) * np.minimum(1, (dur - tt) / 0.4)
sfx.FX.update(tick=tick, squelch=squelch, rain=rainfx)

_stamps = sorted([print_on(k, i, len(TRAILS[k][2]), 0) * -1 for k in TRAILS for i in range(len(TRAILS[k][2]))
                  if not (k == "star" and i == 0)])
EVENTS = [(0.05, "popB", .8), (1.42, "whooshS", .6), (T(2.6), "whooshD", .5),
          (T(4.96), "rain", 1.0), (T(5.0), "rumble", .6), (T(7.19), "whoosh", .5), (T(8.15), "popB", .6),
          (T(10.2), "boing", .7), (T(10.25), "popS", .6), (T(12.0), "wrong", .5), (T(14.23), "whoosh", .5),
          (T(17.6), "squelch", .9), (T(17.65), "ding", .3), (T(19.28), "popB", .7), (T(21.03), "ding", .4),
          (CARD_FLY, "whooshS", .6), (T(22.39), "whoosh", .4), (T(27.31), "popB", .6), (T(29.61), "popB", .6),
          (T(31.59), "popB", .6)] + [
    (a, "squelch", .45) for a in _stamps[::3]] + [
    (T(37.2), "drum", .4), (T(38.3), "popS", .5), (T(41.03), "drum", .5), (T(42.31), "boing", .6), (T(43.92), "popS", .6)] + [
    (CD + i, "tick", .9) for i in range(5)] + [
    (T(46.34), "rattle", .5), (T(47.23), "drum", .9), (T(47.23), "right", .7), (T(48.8), "rise", .5),
    (T(51.4), "popS", .5), (T(52.8), "popS", .5), (T(53.3), "popS", .5), (T(56.3), "ding", .5),
    (T(58.05), "whooshS", .5), (T(58.4), "wrong", .45), (T(60.3), "whooshS", .5), (T(60.6), "wrong", .45),
    (T(62.67), "whoosh", .5), (T(64.5), "boing", .7), (T(65.81), "whoosh", .4),
    (T(68.26), "right", .8), (T(68.26), "popB", .6), (T(68.9), "coin", .9),
    (T(69.78), "whooshS", .5), (T(73.18), "drum", .9), (T(73.23), "popB", .8)]

if __name__ == "__main__":
    if len(sys.argv) == 3:
        a, b = float(sys.argv[1]), float(sys.argv[2])
        for tt in np.arange(a, b, 0.5): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    if len(sys.argv) == 2:   # list of times
        for tt in map(float, sys.argv[1].split(",")): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    render("out/long4_raw.mp4")
    sfx.build(EVENTS, END, "out/Riddle4_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/long4_raw.mp4", "-i", "audio/voice_edit.mp3",
                    "-i", "out/Riddle4_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Riddle4_Farm_preview.mp4"])
