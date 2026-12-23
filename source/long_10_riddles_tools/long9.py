"""Long-format riddle 9, 1920x1080: «ثلج الجبل» — the impossible statement, in a mountain cabin.
Snow stopped at 8:00; the ski trophy vanished at 9:00. Salim: «in the woodshed 8:30-9:15 (here is the wood)», Mona: «asleep upstairs»,
Jad: «outside building the snowman». Through the window: Jad's tracks to the snowman and back, untouched snow around the shed -> Salim.
Snowman + tracks are clipped to the big middle window pane; snowfall, cards, lens and arrows drawn in code. Names: medium navy stroke.
Synced to r9/audio/voice_edit.mp3 (one 5 s pause after «معك خمس ثوانٍ!»).
Run from r9/:  python3 ../tools/long9.py [t0 t1] | [t1,t2,...]  (stills)"""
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
END = 82.0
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

# ================================================================ riddle 9: «ثلج الجبل» (the impossible statement: snow stopped at 8, no tracks to the shed)
@functools.lru_cache(None)
def cabin(): return Image.open(f"{CUT}/B22.jpg").convert("RGBA").resize((1920, 1080), Image.LANCZOS)

# ---------------------------------------------------------------- audio timeline
GAPS = [(40.10, 5.0)]                       # think countdown, right after «معك خمس ثوانٍ!» (ends 40.03)
def T(x): return x + sum(d for g, d in GAPS if x >= g)
CD = T(40.10) - 5.0

# ---------------------------------------------------------------- camera (world = cabin picture at 1x)
FULL_CAM = (960, 540, 1.0, 960, 540)
WIN_CAM = (1290, 560, 2.0, 1190, 600)
def cam_at(t):
    keys = [(0, FULL_CAM), (T(4.47), FULL_CAM), (T(4.47) + 0.8, WIN_CAM), (T(9.0), WIN_CAM), (T(9.62), FULL_CAM),
            (T(31.06), FULL_CAM), (T(31.06) + 0.8, WIN_CAM), (T(33.04), WIN_CAM), (T(33.04) + 0.7, FULL_CAM),
            (T(44.80), FULL_CAM), (T(44.80) + 0.8, WIN_CAM), (T(57.61), WIN_CAM), (T(57.61) + 0.8, FULL_CAM)]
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

# ---------------------------------------------------------------- the yard behind the glass (world coords)
PANE = (1150, 397, 1496, 707)               # the big middle pane: snowman + tracks are clipped to it
GLASS = (975, 270, 1705, 705)               # whole window, for the falling snow
SNOWMAN = (1420, 640, 104)
SHED = (1075, 600)
TROPHY = (612, 508, 128)                    # on the mantel
WOODPILE = (745, 760)
def _trail(p0, p1, n, side_shift):
    out = []
    for i in range(n):
        k = (i + 0.5) / n; x, y = lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k)
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy); dx, dy = dx / L, dy / L
        s = -1 if i % 2 == 0 else 1
        out.append((x + s * 5 * -dy + side_shift * -dy, y + s * 5 * dx + side_shift * dx, -math.degrees(math.atan2(dx, -dy)), s))
    return out
OUT_TR = _trail((1180, 716), (1385, 644), 8, -11)        # Jad going out
BACK_TR = _trail((1395, 652), (1205, 728), 8, -11)       # and coming back (offset trail)
@functools.lru_cache(None)
def snow_print(rot, side, L=22):
    k = 6; L2 = L * k; W_ = int(L2 * 0.45); pad = 4 * k
    im = Image.new("RGBA", (W_ + 2 * pad, L2 + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    col = (80, 100, 150, 245)
    d.ellipse((pad, pad, pad + W_, pad + int(L2 * 0.6)), fill=col)
    d.ellipse((pad + int(W_ * .12), pad + int(L2 * .66), pad + int(W_ * .88), pad + L2), fill=col)
    im = im.resize((im.width // k, im.height // k), Image.LANCZOS)
    if side < 0: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return im.rotate(rot, Image.BICUBIC, expand=True)
YARD_ON = T(12.0)
_flakes = np.random.default_rng(6).random((90, 3))

def yard_layer(t, c):
    """everything outside, drawn in screen space and clipped to the glass"""
    ox, oy, z = c
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # falling snow (stops at 8:00)
    fo = cl((t - T(4.2)) / 0.4) * (1 - cl((t - T(7.0)) / 0.8))
    if fo > 0:
        d = ImageDraw.Draw(lay); x0, y0, x1, y1 = GLASS
        for fx, fy, sp in _flakes:
            y = y0 + ((fy * (y1 - y0) + t * (60 + 50 * sp)) % (y1 - y0)); x = x0 + fx * (x1 - x0) + 6 * math.sin(t * 2 + fy * 9)
            sx, sy = wpt(c, x, y); r = (1.6 + 1.6 * sp) * z
            d.ellipse((sx - r, sy - r, sx + r, sy + r), fill=(255, 255, 255, int(235 * fo)))
        m = Image.new("L", (W, H), 0); a = wpt(c, x0, y0); b = wpt(c, x1, y1)
        ImageDraw.Draw(m).rectangle((a[0], a[1], b[0], b[1]), fill=255)
        snow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); snow.paste(lay, (0, 0), m); lay = snow
    if t < YARD_ON: return lay
    pane = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for tr in (OUT_TR, BACK_TR):
        for x, y, rot, s in tr:
            sx, sy = wpt(c, x, y); im = snow_print(round(rot), s)
            put(pane, ("sp", round(rot), s, round(z, 3)), im, sx, sy, z)
    # yellow trace over Jad's tracks (answer)
    p = cl((t - T(48.91)) / 2.6)
    if p > 0 and t < T(57.4):
        pts = [wpt(c, *q) for q in ((1180, 710), (1285, 672), (1380, 640), (1395, 650), (1300, 690), (1205, 722))]
        n = max(2, int(p * len(pts) * 10)); path = []
        for i in range(len(pts) - 1):
            for k in np.linspace(0, 1, 10, endpoint=False):
                path.append((lerp(pts[i][0], pts[i + 1][0], k), lerp(pts[i][1], pts[i + 1][1], k)))
        path = path[:n]; d = ImageDraw.Draw(pane); o = 1 - cl((t - T(57.0)) / 0.4)
        d.line(path, fill=NAVY + (int(140 * o),), width=int(16 * z), joint="curve")
        d.line(path, fill=YEL + (int(190 * o),), width=int(11 * z), joint="curve")
    x, y, h = SNOWMAN; sx, sy = wpt(c, x, y); im = img("E124_snowman")
    put(pane, ("snowman", round(z, 3)), im, sx, sy, h / im.height * z, 1, anchor="b")
    m = Image.new("L", (W, H), 0); a = wpt(c, PANE[0], PANE[1]); b = wpt(c, PANE[2], PANE[3])
    ImageDraw.Draw(m).rectangle((a[0], a[1], b[0], b[1]), fill=255)
    lay.paste(pane, (0, 0), Image.composite(pane.getchannel("A"), Image.new("L", (W, H), 0), m))
    return lay

# ---------------------------------------------------------------- people + statement cards (screen space, full camera only)
SUS = {"salim": ("E124_salim", 960, 1052, 340, T(14.34)),
       "mona": ("E124_mona", 1290, 1052, 330, T(14.84)),
       "jad": ("E124_jad", 1620, 1052, 350, T(15.34))}
NAMES = {"salim": ("سليم", (255, 160, 50)), "mona": ("منى", (245, 110, 170)), "jad": ("جاد", (80, 175, 255))}
LINES = {"salim": ("كنت في مخزن الحطب", "من 8:30 حتى 9:15"), "mona": ("كنت نائمة", "في الطابق العلوي"), "jad": ("كنت في الخارج", "أبني رجل الثلج")}
CARD_T = {"salim": (T(16.45), T(17.58), T(19.11)), "mona": (T(23.91), T(25.01), T(25.6)), "jad": (T(27.28), T(28.46), T(29.4))}
CARD_Y = 362; OUT = T(75.55)
@functools.lru_cache(None)
def say_card(k, nlines, stamped=False):
    w, h = 304, 176; nm, col = NAMES[k]
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 3, w - 4, h - 4), radius=26, fill=WHITE, outline=NAVY, width=7)
    d.text((w / 2, 38), nm, font=font(44), fill=col, anchor="mm", stroke_width=5, stroke_fill=NAVY)   # medium stroke
    for i, ln in enumerate(LINES[k][:nlines]):
        d.text((w / 2, 92 + 46 * i), ln, font=font(33), fill=NAVY, anchor="mm")
    if stamped:
        st = stamp("مستحيل!").rotate(12, Image.BICUBIC, expand=True); st = st.resize((int(st.width * .62), int(st.height * .62)), Image.LANCZOS)
        im.alpha_composite(st, (int(w / 2 - st.width / 2), int(h / 2 - st.height / 2 + 14)))
    return with_shadow(im, 9, 9, 0.25, 26)

# ---------------------------------------------------------------- Tops host
POSES = [(0, "T02"), (T(2.80), "T18"), (T(4.47), "T12"), (T(6.68), "T20"), (T(9.67), "T28"), (T(10.86), "T34"),
         (T(14.34), "T22"), (T(16.45), "T08"), (T(23.91), "T20"), (T(27.28), "T08"), (T(31.06), "T12"), (T(33.04), "T29"),
         (CD, "T31"), (T(40.93), "T22"), (T(41.83), "T13"), (T(42.74), "T20"), (T(48.26), "T08"), (T(52.39), "T27"),
         (T(56.01), "T34"), (T(57.61), "T13"), (T(60.20), "T20"), (T(62.96), "T29"), (T(64.59), "T46"), (T(66.62), "T10"),
         (T(68.02), "T14"), (T(69.04), "T22"), (T(75.90), "T55")]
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

def dashed(d, p0, p1, col, w, dash=18):
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); n = max(1, int(L / dash))
    for i in range(0, n, 2):
        a, b = i / n, min(1, (i + 1) / n)
        d.line([(lerp(p0[0], p1[0], a), lerp(p0[1], p1[1], a)), (lerp(p0[0], p1[0], b), lerp(p0[1], p1[1], b))], fill=col, width=w)

def frame(t):
    t_now[0] = t
    cv = Image.new("RGBA", (W, H), WHITE + (255,))
    lenses = []
    c = cam(t); ox, oy, z = c
    ko = cl((t - T(2.7)) / 0.45)
    if ko > 0:
        put(cv, ("bg", round(z, 3)), cabin(), ox + 960 * z, oy + 540 * z, z, ko)
        cv.alpha_composite(yard_layer(t, c))
    # ---- trophy on the mantel
    if ko > 0 and t < T(11.2):
        x, y, h = TROPHY; sx, sy = wpt(c, x, y); im = img("E124_trophy")
        put(cv, ("tro", round(z, 3)), sh("E124_trophy"), sx, sy, h / im.height * z * (1 - cl((t - T(10.95)) / 0.2)) * bump(t, T(9.67), 0.4, 0.1), ko, anchor="b")
    if T(10.95) <= t < T(11.7):
        k = (t - T(10.95)) / 0.75; sx, sy = wpt(c, TROPHY[0], TROPHY[1] - 50)
        for i in range(6):
            a = i * math.pi / 3; put(cv, ("pf", i), puff(), sx + 70 * k * math.cos(a), sy + 50 * k * math.sin(a), 0.6 * (1 - k), 1 - k)
    if T(11.5) <= t < T(13.9):
        sx, sy = wpt(c, TROPHY[0], TROPHY[1] - 50)
        put(cv, ("qt",), txt("؟", 110, RED), sx, sy, ob((t - T(11.5)) / 0.3) * (1 - ic((t - T(13.6)) / 0.3)))
    # ---- answer marks in the yard (world coords, over the glass)
    if T(52.39) <= t < T(57.5):
        sx, sy = wpt(c, *SHED); o = 1 - ic((t - T(57.2)) / 0.3)
        put(cv, ("shedring", round(z, 3)), glow_ring(260, RED), sx, sy, 1.45 * z / 2 * ob((t - T(52.39)) / 0.35) * bump(t, T(54.20), 0.4, 0.08), o)
    if T(56.01) <= t < T(57.5):
        o = 1 - ic((t - T(57.2)) / 0.3); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        a = wpt(c, 1196, 704); b = wpt(c, 1118, 640); k = cl((t - T(56.01)) / 0.4); e = (lerp(a[0], b[0], k), lerp(a[1], b[1], k))
        dashed(d, a, e, WHITE + (int(255 * o),), int(11 * z)); dashed(d, a, e, RED + (int(255 * o),), int(6 * z))
        cv.alpha_composite(lay)
        mx, my = wpt(c, 1157, 670)
        put(cv, ("xs",), mark("x", 120), mx, my, ob((t - T(56.3)) / 0.3) * o)
    # ---- people + cards (only in the full view)
    po = 1 - cl((z - 1.0) / 0.25)
    gone = ic((t - OUT) / 0.3)
    if po > 0.01 and t < OUT + 0.3:
        for k, (nm, x, y, h, a) in SUS.items():
            if t < a: continue
            im = img(nm); b = bump(t, a, 0.35, 0.08) * bump(t, CARD_T[k][0], 0.35, 0.06)
            if k == "salim": b *= bump(t, T(22.20), 0.45, 0.1) * bump(t, T(41.83), 0.45, 0.12)
            put(cv, ("s", nm), sh(nm), x, y, h / im.height * ob((t - a) / 0.4) * b * (1 - gone), po, anchor="b")
        for k, (a, l1, l2) in CARD_T.items():
            if t < a: continue
            nl = 2 if t >= l2 else (1 if t >= l1 else 0); st = k == "salim" and t >= T(58.9)
            s = ob((t - a) / 0.4) * bump(t, l1, 0.3, 0.05) * (1 - gone)
            if st: s *= bump(t, T(58.9), 0.3, 0.08)
            put(cv, ("card", k, nl, st), say_card(k, nl, st), SUS[k][1], CARD_Y, s, po)
            okt = {"jad": T(58.4), "mona": T(64.59)}.get(k)
            if okt and t >= okt:
                put(cv, ("ok", k), mark("ok", 104), SUS[k][1] + 140, CARD_Y - 74, ob((t - okt) / 0.35) * (1 - gone), po)
        if T(41.83) <= t < T(42.7):
            put(cv, ("gs",), glow_ring(), SUS["salim"][1], CARD_Y, 1.4 * ob((t - T(41.83)) / 0.3) * (1 - ic((t - T(42.4)) / 0.3)), po)
        # lens on Salim's logs, arrow to the woodpile by the fire
        sx_, sy_ = SUS["salim"][1] + 14, SUS["salim"][2] - SUS["salim"][3] * 0.5      # the logs in his arms
        if T(60.20) <= t < T(62.8):
            lenses.append((sx_, sy_, 105, 1.8, ob((t - T(60.20)) / 0.3) * (1 - ic((t - T(62.5)) / 0.25))))
        if T(60.98) <= t < T(62.8):
            o = 1 - ic((t - T(62.5)) / 0.3); k = io((t - T(60.98)) / 0.6)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            p0 = (sx_ - 60, sy_ - 120); p1 = (WOODPILE[0] + 60, WOODPILE[1] - 80)
            pts = [(lerp(p0[0], p1[0], s_), lerp(p0[1], p1[1], s_) - 90 * math.sin(math.pi * s_)) for s_ in np.linspace(0, k, 20)]
            if len(pts) > 1:
                d.line(pts, fill=NAVY + (int(255 * o),), width=20, joint="curve"); d.line(pts, fill=YEL + (int(255 * o),), width=12, joint="curve")
            cv.alpha_composite(lay)
            put(cv, ("gw",), glow_ring(300), *WOODPILE, 0.85 * ob((t - T(61.4)) / 0.35), o if t >= T(61.4) else 0)

    # ---- title (white, like riddles 1-8)
    if t < T(2.7):
        put(cv, ("lvl9",), card(9, NAVY, 380), CX, 560, life(t, 0.0, T(2.7), 0.35, 0.35), rot=6 * math.sin(math.pi * cl(t / 0.5)))
    top(cv, "l9", "اللغز التاسع", 0.0, 1.3, 110)
    top(cv, "tt", "ثلج الجبل!", 1.45, T(2.7), 120, YEL, 200)
    # ---- HUD (same layout as riddles 1-8)
    if t >= 0.3:
        n = 9 if t >= T(68.6) else 8
        put(cv, ("hud", n), hud_score(n), 175, 70, ob((t - 0.3) / 0.3) * bump(t, T(68.6), 0.35, 0.25))
        nxt = t >= T(75.90)
        put(cv, ("T", "lvl", nxt), txt("لغز 10 من 10" if nxt else "لغز 9 من 10", 54, WHITE, NAVY, 32, 8, WHITE),
            1730, 72, ob((t - 0.3) / 0.35) * bump(t, T(75.90), 0.35, 0.2))
    # ---- story text
    top(cv, "hut", "كوخ على الجبل…", T(2.80), T(4.05), 90)
    top(cv, "fall", "تساقط الثلج طوال المساء…", T(4.47), T(6.4), 84)
    top(cv, "stop", "وتوقّف الساعة 8:00 تمامًا!", T(6.68), T(9.2), 90, YEL, 185, True)
    top(cv, "t9", "الساعة 9:00…", T(9.67), T(10.6), 96, YEL, 185)
    top(cv, "gone", "اختفى كأس التزلّج الذهبي!", T(10.86), T(13.9), 84, RED, 185, True)
    top(cv, "three", "في الكوخ ثلاثة ضيوف", T(14.34), T(16.1), 86)
    top(cv, "s1", "سليم قال…", T(16.45), T(17.3), 90)
    top(cv, "wood", "وهذا هو الحطب!", T(22.20), T(23.55), 96, YEL, 185, True)
    top(cv, "s2", "منى قالت…", T(23.91), T(24.8), 90)
    top(cv, "s3", "وجاد قال…", T(27.28), T(28.2), 90)
    top(cv, "win", "انظر من النافذة جيّدًا…", T(31.06), T(32.7), 84)
    top(cv, "imp", "أحدهم يقول شيئًا مستحيلًا!", T(33.04), T(35.25), 84, YEL, 185, True)
    top(cv, "who", "من أخذ الكأس؟", T(35.59), T(36.6), 100, RED, 185, True)
    top(cv, "pause", "أوقف الفيديو وفكّر!", T(36.91), T(38.35), 84, WHITE, 120)
    top(cv, "5s", "معك 5 ثوانٍ!", T(38.67), CD, 100, YEL, 120)
    if CD <= t < CD + 5:
        k = t - CD; n = 5 - int(k); fr = 1 - (k - int(k))
        put(cv, ("ring", n, round(fr, 2)), ring_timer(max(1, n), fr), CX, 128,
            0.86 * ob(k / 0.3) * bump(t, CD + int(k), 0.25, 0.12) * (1 - ic((t - (CD + 4.75)) / 0.25)))
    top(cv, "ans", "الجواب…", T(40.93), T(41.55), 96, WHITE, 120)
    top(cv, "sal", "سليم!", T(41.83), T(42.6), 120, RED, 185, True)
    top(cv, "e1", "الثلج توقّف الساعة 8:00…", T(42.74), T(44.5), 86)
    top(cv, "e2", "من خرج بعدها ترك آثارًا!", T(44.80), T(47.95), 86, YEL, 185, True)
    top(cv, "e3", "آثار جاد: ذهاب وعودة", T(48.91), T(52.1), 86, GRN, 185)
    top(cv, "e4", "لكن حول المخزن…", T(52.39), T(53.85), 90)
    top(cv, "e5", "الثلج نظيف تمامًا!", T(54.20), T(55.65), 96)
    top(cv, "e6", "لا أثر واحد!", T(56.01), T(57.35), 110, RED, 185, True)
    top(cv, "e7", "إذن سليم لم يخرج أبدًا!", T(57.61), T(59.9), 90, RED, 185)
    top(cv, "e8", "والحطب؟", T(60.20), T(60.75), 96)
    top(cv, "e9", "من بجانب المدفأة!", T(60.98), T(62.7), 96, YEL, 185, True)
    top(cv, "m1", "ومنى؟ لم تخرج…", T(62.96), T(64.4), 90)
    top(cv, "m2", "ولم تقل شيئًا مستحيلًا", T(64.59), T(66.3), 86, GRN, 185)
    top(cv, "if", "إذا أجبت صحيحًا…", T(66.62), T(67.8), 84)
    top(cv, "pt", "خذ نقطة!", T(68.02), T(68.9), 110, GRN, 185, True)
    if T(68.02) <= t < T(68.95):
        m = io((t - T(68.3)) / 0.5)
        put(cv, ("star",), star(), lerp(CX, 175, m), lerp(560, 70, m), ob((t - T(68.02)) / 0.3) * lerp(1, 0.4, m))
    top(cv, "n10", "اللغز العاشر والأخير…", T(69.04), T(71.4), 90)
    top(cv, "hard", "الأصعب على الإطلاق!", T(71.65), T(73.3), 96, RED, 185, True)
    top(cv, "pal", "في القصر… اثنان يكذبان!", T(73.62), T(75.5), 90, YEL, 185)
    if t >= T(75.90):
        put(cv, ("T", "ready"), txt("استعد!", 120, RED), CX, 190, ob((t - T(75.90)) / 0.35))
        put(cv, ("lvl10",), card(10, RED, 380), CX, 590, ob((t - T(75.95)) / 0.4),
            rot=8 * math.sin(t * 9) * cl(1 - (t - T(76.3)) / 0.8) if t > T(76.2) else 0)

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
def wind(dur=2.6):
    n = int(SR * dur); tt = np.arange(n) / SR; x = np.random.default_rng(8).normal(0, 1, n)
    x = sfx.lowpass(x, 500 + 300 * np.sin(2 * np.pi * 0.7 * tt) ** 2)
    return 0.5 * x / (np.abs(x).max() + 1e-9) * np.minimum(1, tt / 0.5) * np.minimum(1, (dur - tt) / 0.8)
def crunch():
    n = int(SR * 0.12); tt = np.arange(n) / SR; x = np.random.default_rng(4).normal(0, 1, n)
    return 0.6 * (x - sfx.lowpass(x, 1200)) * np.exp(-tt / 0.03)
sfx.FX.update(tick=tick, wind=wind, crunch=crunch, stamp=lambda: 1.2 * sfx.thud())

EVENTS = [(0.05, "popB", .8), (1.45, "whooshS", .6), (T(2.7), "whooshD", .5), (T(4.47), "whoosh", .4), (T(4.5), "wind", 1.0),
          (T(6.68), "ding", .4), (T(9.0), "whooshS", .4), (T(9.67), "ding", .35), (T(10.95), "whooshD", .5), (T(11.5), "boing", .6),
          (T(14.34), "pop", .55), (T(14.84), "pop", .55), (T(15.34), "pop", .55)]
EVENTS += [(a, "popB", .55) for a, _, _ in CARD_T.values()] + [(l, "popS", .45) for _, l, _ in CARD_T.values()]
EVENTS += [(T(22.20), "thud", .5), (T(31.06), "whoosh", .5), (T(33.04), "whooshS", .4), (T(33.04), "drum", .4),
           (T(35.59), "drum", .5), (T(36.91), "boing", .5), (T(38.67), "popS", .6)] + [(CD + i, "tick", .9) for i in range(5)]
EVENTS += [(T(40.93), "rattle", .5), (T(41.83), "drum", .9), (T(41.83), "right", .7), (T(44.80), "whoosh", .5)]
EVENTS += [(T(48.91) + 0.3 * i, "crunch", .6) for i in range(8)]
EVENTS += [(T(52.39), "popB", .6), (T(56.01), "whooshS", .5), (T(56.3), "wrong", .5), (T(57.61), "whoosh", .4),
           (T(58.4), "popB", .5), (T(58.9), "stamp", .9), (T(58.9), "wrong", .5), (T(60.20), "popS", .6), (T(60.98), "whooshS", .6),
           (T(61.4), "popB", .5), (T(64.59), "popB", .5),
           (T(68.02), "right", .8), (T(68.02), "popB", .6), (T(68.6), "coin", .9),
           (T(69.04), "whooshS", .5), (T(71.65), "drum", .6), (OUT, "whooshS", .4), (T(75.90), "drum", .9), (T(75.95), "popB", .8)]
sfx.FX["thud"] = sfx.thud

if __name__ == "__main__":
    if len(sys.argv) == 3:
        a, b = float(sys.argv[1]), float(sys.argv[2])
        for tt in np.arange(a, b, 0.5): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    if len(sys.argv) == 2:   # list of times
        for tt in map(float, sys.argv[1].split(",")): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    render("out/long9_raw.mp4")
    sfx.build(EVENTS, END, "out/Riddle9_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/long9_raw.mp4", "-i", "audio/voice_edit.mp3",
                    "-i", "out/Riddle9_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Riddle9_Cabin_preview.mp4"])
