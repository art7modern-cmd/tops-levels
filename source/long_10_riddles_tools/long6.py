"""Long-format riddle 6, 1920x1080: «الصورة تفضحه» — spot the slip in the proof photos, on the beach.
Planted clue: only Uncle Mazen's kiosk sells the rainbow ice cream. The cash box vanishes at noon; three people say they
never went near the kiosk and each shows a «12:00» photo. Abu Khaled's photo has a rainbow cone beside him -> he lied.
Walid's rainbow surfboard is the decoy. Polaroids are composited in code (beach crop + cut-out + prop + date stamp).
Synced to r6/audio/voice_edit.mp3 (original voice + one inserted 5 s silence after «معك خمس ثوانٍ!»).
Run from r6/:  python3 ../tools/long6.py [t0 t1] | [t1,t2,...]  (stills)"""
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
END = 75.9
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

# ================================================================ riddle 6: «الصورة تفضحه» (spot the slip in the proof photos)
@functools.lru_cache(None)
def beach(): return Image.open(f"{CUT}/B19.jpg").convert("RGBA").resize((1920, 1080), Image.LANCZOS)

# ---------------------------------------------------------------- audio timeline
GAPS = [(42.80, 5.0)]                       # think countdown, right after «معك خمس ثوانٍ!» (ends 42.67)
def T(x): return x + sum(d for g, d in GAPS if x >= g)
CD = T(42.80) - 5.0

CAM = (0, 0, 1.0)
def wpt(c, x, y): return x, y

# ---------------------------------------------------------------- people / props (world = screen, no camera moves)
MAZEN = ("E120_mazen", 1150, 1010, 440)
SUS = {"salma": ("E120_salma", 790, 1030, 440, T(15.68)),
       "walid": ("E120_walid", 1160, 1030, 440, T(16.00)),
       "abu": ("E120_abukhaled", 1530, 1030, 440, T(16.32))}
NAMES = {"salma": ("سلمى", (245, 110, 170)), "walid": ("وليد", (255, 160, 50)), "abu": ("أبو خالد", (80, 175, 255))}
BOX = (1490, 610, 80)                       # cash box on the kiosk counter (bottom-centre, height)
SUS_OUT = T(22.6)

# ---------------------------------------------------------------- the proof photos (composited in code, 2x)
PW, PH = 648, 540
def _photo(crop, items):
    bg = beach().crop(crop).resize((PW, PH), Image.LANCZOS)
    for nm, x, y, h, rot in items:
        im = img(nm); s = h / im.height; e = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        if rot: e = e.rotate(rot, Image.BICUBIC, expand=True)
        bg.alpha_composite(with_shadow(e, 8, 8, 0.2, 24), (int(x - e.width / 2 - 24), int(y - e.height - 24 + 8)))
    d = ImageDraw.Draw(bg)                   # camera date-stamp
    d.text((PW - 26, PH - 22), "12:00", font=font(46), fill=(255, 150, 40), anchor="rb", stroke_width=4, stroke_fill=(90, 40, 10))
    return bg
ICE_IN_PHOTO = (150, 300)                   # where the cone sits in Abu Khaled's photo (photo px, 2x)
BOARD_IN_PHOTO = (450, 360)
@functools.lru_cache(None)
def photo(k):
    if k == "salma": return _photo((560, 563, 1180, 1080), [("E121_castle", 470, 520, 190, 0), ("E120_salma", 230, 528, 420, 0)])
    if k == "walid": return _photo((480, 300, 1100, 817), [("E120_walid", 360, 528, 430, 0)])
    return _photo((0, 440, 620, 957), [("E121_icecream", ICE_IN_PHOTO[0], ICE_IN_PHOTO[1] + 60, 125, 22), ("E120_abukhaled", 420, 528, 420, 0)])
FW, FH = 720, 760
@functools.lru_cache(None)
def polaroid(k, stamped=False):
    im = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((2, 2, FW - 3, FH - 3), radius=14, fill=(252, 250, 244), outline=NAVY, width=6)
    im.alpha_composite(photo(k), (36, 36)); d.rectangle((36, 36, 36 + PW, 36 + PH), outline=(60, 60, 70), width=3)
    nm, col = NAMES[k]
    d.text((FW / 2, 36 + PH + (FH - 36 - PH) / 2), nm, font=font(84), fill=col, anchor="mm", stroke_width=16, stroke_fill=NAVY)   # coloured name, navy stroke
    if stamped:
        st = stamp("كذب!").rotate(14, Image.BICUBIC, expand=True); st = st.resize((int(st.width * 1.6), int(st.height * 1.6)), Image.LANCZOS)
        im.alpha_composite(st, (int(FW / 2 - st.width / 2), int(300 - st.height / 2)))
    return with_shadow(im, 12, 12, 0.25, 34)
SLOT = {"salma": (800, 612, -3), "walid": (1190, 604, 2), "abu": (1580, 612, -2)}
PS = 0.5                                     # slot scale (frame 360 x 380 on screen)
POP = {"salma": T(25.18), "walid": T(28.05), "abu": T(30.50)}
BIG = (980, 600, 0, 0.88)                    # enlarged photo (x, y, rot, scale)
def pol_state(k, t):
    """position x, y, rotation, scale, opacity of each photo"""
    x, y, r = SLOT[k]; s = PS; o = 1.0
    big_win = {"abu": (T(45.98), T(56.44)), "walid": (T(56.44), T(62.21))}.get(k)
    if big_win and big_win[0] <= t < big_win[1] + 0.6:
        m = io((t - big_win[0]) / 0.6) * (1 - io((t - big_win[1]) / 0.6))
        x, y, r, s = lerp(x, BIG[0], m), lerp(y, BIG[1], m), lerp(r, BIG[2], m), lerp(s, BIG[3], m)
    # the others step aside while one is enlarged
    for kk, (a, b) in {"abu": (T(45.98), T(56.44)), "walid": (T(56.44), T(62.21))}.items():
        if kk != k and a <= t < b + 0.6:
            o = min(o, 1 - 0.9 * io((t - a) / 0.4) * (1 - io((t - b) / 0.4)))
    if T(44.01) <= t < T(45.98) and k != "abu": o = min(o, lerp(1, 0.45, cl((t - T(44.93)) / 0.3)))
    return x, y, r, s, o
def pol_point(k, t, px, py):
    """screen position of a point (frame px, 2x) on photo k"""
    x, y, r, s, _ = pol_state(k, t)
    vx, vy = (px - FW / 2) * s, (py - FH / 2) * s; a = math.radians(r)
    return x + vx * math.cos(a) + vy * math.sin(a), y - vx * math.sin(a) + vy * math.cos(a)

# ---------------------------------------------------------------- Tops host
POSES = [(0, "T02"), (T(3.11), "T18"), (T(5.73), "T12"), (T(7.30), "T10"), (T(9.37), "T20"), (T(13.84), "T34"),
         (T(15.68), "T12"), (T(17.42), "T29"), (T(20.80), "T20"), (T(25.18), "T08"), (T(33.45), "T22"), (T(37.82), "T29"),
         (CD, "T31"), (T(44.01), "T22"), (T(44.93), "T13"), (T(45.98), "T08"), (T(49.77), "T20"), (T(55.36), "T13"),
         (T(56.44), "T29"), (T(59.85), "T46"), (T(63.60), "T10"), (T(64.65), "T14"), (T(69.50), "T55")]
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

def mazen_x(t):
    x = MAZEN[1]
    if T(10.40) <= t < T(12.70): x = lerp(x, 2150, ic((t - T(10.40)) / 1.1))
    elif T(12.70) <= t: x = lerp(2150, x, oc((t - T(12.70)) / 0.8))
    return x

def frame(t):
    t_now[0] = t
    cv = Image.new("RGBA", (W, H), WHITE + (255,))
    lenses = []
    ko = cl((t - 2.8) / 0.45)
    if ko > 0: put(cv, ("bg",), beach(), 960, 540, 1, ko)
    # ---- cash box on the counter, vanishes while Mazen is away
    bx, by, bh = BOX
    if ko > 0 and t < T(12.1):
        put(cv, ("box",), sh("E121_cashbox"), bx, by, bh / img("E121_cashbox").height, ko * (1 - cl((t - T(11.9)) / 0.2)), anchor="b")
    if T(11.9) <= t < T(12.6):
        k = (t - T(11.9)) / 0.7
        for i in range(6):
            a = i * math.pi / 3; put(cv, ("pf", i), puff(), bx + 70 * k * math.cos(a), by - 40 + 50 * k * math.sin(a), 0.6 * (1 - k), 1 - k)
    if T(13.84) <= t < T(15.5):
        put(cv, ("gbox",), glow_ring(), bx, by - 40, 0.75 * ob((t - T(13.84)) / 0.35) * (1 - ic((t - T(15.2)) / 0.3)))
        put(cv, ("qbox",), txt("؟", 90, RED), bx, by - 44, ob((t - T(14.0)) / 0.3) * (1 - ic((t - T(15.2)) / 0.3)))
    # ---- Uncle Mazen
    if T(4.21) <= t < T(15.9):
        nm, _, y, h = MAZEN; im = img(nm); x = mazen_x(t)
        s = h / im.height * ob((t - T(4.21)) / 0.4) * (1 - ic((t - T(15.55)) / 0.3)) * bump(t, T(13.84), 0.4, 0.1)
        flip = T(10.40) <= t < T(11.6)
        put(cv, ("mz", flip), mirrored(nm) if flip else sh(nm), x, y - 8 * abs(math.sin(t * 9)) * (1 if T(10.4) <= t < T(13.5) else 0), s, 1, anchor="b")
    # ---- the rainbow ice cream (the planted clue)
    if T(7.30) <= t < T(9.4):
        o = 1 - ic((t - T(9.1)) / 0.3)
        put(cv, ("bigice",), sh("E121_icecream"), 800, 640, 0.78 * ob((t - T(7.30)) / 0.4) * bump(t, T(8.35), 0.4, 0.1), o)
        for i, (dx, dy) in enumerate(((-150, -170), (150, -120), (-140, 140), (140, 170))):
            put(cv, ("sp", i), sparkle(), 800 + dx, 640 + dy, ob((t - T(7.4) - 0.08 * i) / 0.3) * o)
    # ---- the three on the beach
    for k, (nm, x, y, h, a) in SUS.items():
        if t < a or t >= SUS_OUT + 0.3: continue
        im = img(nm); s = h / im.height * ob((t - a) / 0.4) * bump(t, T(18.70), 0.4, 0.06) * (1 - ic((t - SUS_OUT) / 0.3))
        put(cv, ("s", nm), sh(nm), x, y, s, 1, anchor="b")
        nmT, col = NAMES[k]
        put(cv, ("lab", k), txt(nmT, 44, WHITE, col, 22, 6, WHITE), x, y - h - 34, ob((t - a - 0.15) / 0.3) * (1 - ic((t - SUS_OUT) / 0.3)))
    if T(22.4) <= t < T(22.9):                # camera flash
        cv.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - cl((t - T(22.4)) / 0.5))))))
    # ---- the proof photos
    order = ["salma", "walid", "abu"]
    if t >= T(56.0) and t < T(62.8): order = ["salma", "abu", "walid"]
    for k in order:
        a = POP[k]
        if t < a or t >= T(69.25): continue
        x, y, r, s, o = pol_state(k, t)
        sc = s * ob((t - a) / 0.4, 2.2) * bump(t, T(44.93), 0.45, 0.12 if k == "abu" else 0) * (1 - ic((t - T(68.95)) / 0.3))
        stamped = k == "abu" and t >= T(55.36)
        if stamped and t < T(55.7): sc *= bump(t, T(55.36), 0.3, 0.06)
        put(cv, ("pol", k, stamped), polaroid(k, stamped), x, y, sc, o * (1 if t >= a + 0.05 else 0), rot=r)
    if T(44.93) <= t < T(45.98):
        x, y, r, s, _ = pol_state("abu", t)
        put(cv, ("gabu",), glow_ring(), x, y, 1.65 * ob((t - T(44.93)) / 0.35) * (1 - ic((t - T(45.7)) / 0.28)))
    # ---- answer: lens on the cone, the cone flies to the kiosk; lens on Walid's board
    if T(47.39) <= t < T(49.75):
        lx, ly = pol_point("abu", t, 36 + ICE_IN_PHOTO[0], 36 + ICE_IN_PHOTO[1])
        lenses.append((lx, ly, 135, 2.0, ob((t - T(47.39)) / 0.3) * (1 - ic((t - T(49.5)) / 0.25))))
    if T(49.77) <= t < T(52.8):
        sx, sy = pol_point("abu", t, 36 + ICE_IN_PHOTO[0], 36 + ICE_IN_PHOTO[1]); k = io((t - T(50.0)) / 0.9)
        ex, ey = bx, by - 70
        fx_, fy_ = lerp(sx, ex, k), lerp(sy, ey, k) - 200 * math.sin(math.pi * k)
        o = 1 - ic((t - T(52.5)) / 0.3)
        put(cv, ("kring",), glow_ring(), ex, ey + 10, 0.85 * ob((t - T(50.6)) / 0.35) * bump(t, T(51.2), 0.4, 0.1), o if t >= T(50.6) else 0)
        put(cv, ("flyice",), sh("E121_icecream"), fx_, fy_, lerp(0.3, 0.32, k) * ob((t - T(49.77)) / 0.3), o, rot=lerp(22, 0, k))
    if T(57.67) <= t < T(59.75):
        lx, ly = pol_point("walid", t, 36 + BOARD_IN_PHOTO[0], 36 + BOARD_IN_PHOTO[1])
        lenses.append((lx, ly, 135, 1.8, ob((t - T(57.67)) / 0.3) * (1 - ic((t - T(59.5)) / 0.25))))
    if T(59.85) <= t < T(62.0):
        x, y, r, s, _ = pol_state("walid", t)
        put(cv, ("okW",), mark("ok", 140), x + 270, y - 280, ob((t - T(60.1)) / 0.35) * (1 - ic((t - T(61.7)) / 0.3)))

    # ---- title (white, like riddles 1-5)
    if t < T(3.0):
        put(cv, ("lvl6",), card(6, NAVY, 380), CX, 560, life(t, 0.0, T(3.0), 0.35, 0.35), rot=6 * math.sin(math.pi * cl(t / 0.5)))
    top(cv, "l6", "اللغز السادس", 0.0, 1.4, 110)
    top(cv, "tt", "الصورة تفضحه!", 1.5, T(3.0), 120, YEL, 200)
    # ---- HUD (same layout as riddles 1-5)
    if t >= 0.3:
        n = 6 if t >= T(64.2) else 5
        put(cv, ("hud", n), hud_score(n), 175, 70, ob((t - 0.3) / 0.3) * bump(t, T(64.2), 0.35, 0.25))
        nxt = t >= T(69.50)
        put(cv, ("T", "lvl", nxt), txt("لغز 7 من 10" if nxt else "لغز 6 من 10", 54, WHITE, NAVY, 32, 8, WHITE),
            1730, 72, ob((t - 0.3) / 0.35) * bump(t, T(69.50), 0.35, 0.2))
    # ---- story text
    top(cv, "beach", "على الشاطئ…", T(3.11), T(4.1), 90)
    top(cv, "mz", "كشك العمّ مازن", T(4.21), T(5.6), 90)
    top(cv, "only", "الوحيد الذي يبيع بوظة قوس قزح!", T(5.73), T(9.2), 76, YEL, 185, True)
    top(cv, "noon", "عند الظهر…", T(9.37), T(10.15), 90)
    top(cv, "ice", "ذهب ليُحضر الثلج…", T(10.25), T(12.5), 90)
    top(cv, "back", "وعندما عاد…", T(12.70), T(13.75), 90)
    top(cv, "gone", "اختفى صندوق النقود!", T(13.84), T(15.5), 96, RED, 185, True)
    top(cv, "three", "كان على الشاطئ ثلاثة…", T(15.68), T(17.3), 86)
    top(cv, "never", "لم نقترب من الكشك أبدًا!", T(18.70), T(20.6), 86)
    top(cv, "photo", "وكلّ واحد أرانا صورة…", T(20.80), T(23.0), 86)
    top(cv, "at12", "عند الظهر بالضبط!", T(23.1), T(25.0), 90, YEL, 185, True)
    top(cv, "p1", "سلمى: كنت أبني قلعة رمل", T(25.18), T(27.9), 76)
    top(cv, "p2", "وليد: كنت أركب الأمواج", T(28.05), T(30.4), 76)
    top(cv, "p3", "أبو خالد: كنت أقرأ على الصخور", T(30.50), T(33.3), 72)
    top(cv, "look", "انظر إلى الصور جيّدًا…", T(33.45), T(35.1), 84)
    top(cv, "one", "صورة واحدة تفضح صاحبها!", T(35.24), T(37.7), 86, YEL, 185, True)
    top(cv, "who", "من أخذ صندوق النقود؟", T(37.82), T(39.55), 90, RED, 185, True)
    top(cv, "pause", "أوقف الفيديو وفكّر!", T(39.67), T(41.2), 84, WHITE, 120)
    top(cv, "5s", "معك 5 ثوانٍ!", T(41.33), CD, 100, YEL, 120)
    if CD <= t < CD + 5:
        k = t - CD; n = 5 - int(k); fr = 1 - (k - int(k))
        put(cv, ("ring", n, round(fr, 2)), ring_timer(max(1, n), fr), CX, 128,
            0.86 * ob(k / 0.3) * bump(t, CD + int(k), 0.25, 0.12) * (1 - ic((t - (CD + 4.75)) / 0.25)))
    top(cv, "ans", "الجواب…", T(44.01), T(44.8), 96, WHITE, 120)
    top(cv, "abu", "أبو خالد!", T(44.93), T(45.85), 110, RED, 185, True)
    top(cv, "his", "انظر إلى صورته…", T(45.98), T(47.3), 84, WHITE, 168)
    top(cv, "cone", "بجانبه بوظة قوس قزح!", T(47.39), T(49.7), 84, YEL, 168, True)
    top(cv, "sold", "لا تُباع إلا عند العمّ مازن!", T(49.77), T(52.75), 74, WHITE, 168)
    top(cv, "was", "إذن كان عند الكشك…", T(52.88), T(55.25), 84, WHITE, 168)
    top(cv, "lied", "وقد كذب!", T(55.36), T(56.3), 110, RED, 168, True)
    top(cv, "board", "ولوح وليد؟", T(56.44), T(57.55), 90, WHITE, 168)
    top(cv, "like", "ألوانه تشبه قوس قزح…", T(57.67), T(59.75), 84, WHITE, 168)
    top(cv, "notice", "لكنّه لوح… وليس بوظة!", T(59.85), T(62.05), 84, GRN, 168, True)
    top(cv, "if", "إذا أجبت صحيحًا…", T(62.21), T(63.5), 84)
    top(cv, "pt", "خذ نقطة!", T(63.60), T(64.55), 110, GRN, 185, True)
    if T(63.60) <= t < T(64.5):
        m = io((t - T(63.9)) / 0.5)
        put(cv, ("star",), star(), lerp(CX, 175, m), lerp(560, 70, m), ob((t - T(63.60)) / 0.3) * lerp(1, 0.4, m))
    top(cv, "n7", "واللغز السابع…", T(64.65), T(65.9), 90)
    top(cv, "safe", "خزنة في المتحف…", T(66.00), T(67.45), 90)
    top(cv, "code", "ورقمها السري مخفي!", T(67.55), T(69.3), 96, YEL, 185, True)
    if t >= T(69.50):
        put(cv, ("T", "ready"), txt("استعد!", 120, RED), CX, 190, ob((t - T(69.50)) / 0.35))
        put(cv, ("lvl7",), card(7, RED, 380), CX, 590, ob((t - T(69.55)) / 0.4),
            rot=8 * math.sin(t * 9) * cl(1 - (t - T(69.9)) / 0.8) if t > T(69.8) else 0)

    tops(cv, t)
    for L_ in lenses:
        if L_[4] > 0.02: lens_at(cv, *L_)
    return cv

@functools.lru_cache(None)
def mirrored(name): return sh(name).transpose(Image.FLIP_LEFT_RIGHT)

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
def shutter():
    a = sfx.click(); out = np.zeros(int(SR * 0.16)); out[:len(a)] += 1.4 * a; j = int(SR * 0.07); out[j:j + len(a)] += a
    return out
def stampfx(): return 1.2 * sfx.thud()
sfx.FX.update(tick=tick, shutter=shutter, stamp=stampfx)

EVENTS = [(0.05, "popB", .8), (1.5, "whooshS", .6), (2.8, "whooshD", .5), (T(4.21), "popB", .6),
          (T(7.30), "popB", .7), (T(7.4), "ding", .4), (T(10.40), "whoosh", .4), (T(11.9), "whooshD", .5), (T(12.0), "popS", .5),
          (T(12.70), "whoosh", .4), (T(13.84), "boing", .7), (T(15.55), "whooshS", .4),
          (T(15.68), "pop", .55), (T(16.00), "pop", .55), (T(16.32), "pop", .55), (T(18.70), "drum", .4),
          (T(22.4), "shutter", .9), (T(22.6), "whooshS", .4), (T(25.18), "shutter", .8), (T(28.05), "shutter", .8), (T(30.50), "shutter", .8),
          (T(35.24), "ding", .4), (T(37.82), "drum", .5), (T(39.67), "boing", .5), (T(41.33), "popS", .6)] + [
    (CD + i, "tick", .9) for i in range(5)] + [
    (T(44.01), "rattle", .5), (T(44.93), "drum", .9), (T(44.93), "right", .7), (T(45.98), "whoosh", .5),
    (T(47.39), "popS", .6), (T(50.0), "whooshS", .6), (T(50.6), "ding", .5), (T(55.36), "stamp", .9), (T(55.36), "wrong", .5),
    (T(56.44), "whoosh", .5), (T(57.67), "popS", .6), (T(60.1), "popB", .5), (T(62.21), "whooshS", .4),
    (T(63.60), "right", .8), (T(63.60), "popB", .6), (T(64.2), "coin", .9),
    (T(64.65), "whooshS", .5), (T(68.95), "whooshS", .4), (T(69.50), "drum", .9), (T(69.55), "popB", .8)]

if __name__ == "__main__":
    if len(sys.argv) == 3:
        a, b = float(sys.argv[1]), float(sys.argv[2])
        for tt in np.arange(a, b, 0.5): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    if len(sys.argv) == 2:   # list of times
        for tt in map(float, sys.argv[1].split(",")): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    render("out/long6_raw.mp4")
    sfx.build(EVENTS, END, "out/Riddle6_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/long6_raw.mp4", "-i", "audio/voice_edit.mp3",
                    "-i", "out/Riddle6_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Riddle6_Beach_preview.mp4"])
