"""Long-format riddle 8, 1920x1080: «الوقت لا يكذب» — tickets vs the arrivals board, at the train station.
Suitcase on the bench at 3:00, gone at 3:15; at 3:30 three travellers all say they arrived after the theft.
Tickets: Nour 12, Fares 7, Abu Sami 21. Board: 7 arrived 3:00, 12 arrived 3:30, 21 due 2:30 but an hour late (decoy) -> Fares.
Clock, tickets, board and the 2:30-3:30 timeline are drawn in code; the station background is mirrored (bench on the right).
Names: light colour + medium navy stroke (about size/9). Synced to r8/audio/voice_edit.mp3 (one 5 s pause).
Run from r8/:  python3 ../tools/long8.py [t0 t1] | [t1,t2,...]  (stills)"""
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
END = 88.1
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

# ================================================================ riddle 8: «الوقت لا يكذب» (tickets vs the arrivals board, with a delayed-train decoy)
@functools.lru_cache(None)
def station():   # mirrored so the bench sits on the right, away from Tops
    return Image.open(f"{CUT}/B21.jpg").convert("RGBA").resize((1920, 1080), Image.LANCZOS).transpose(Image.FLIP_LEFT_RIGHT)

# ---------------------------------------------------------------- audio timeline
GAPS = [(50.05, 5.0)]                       # think countdown, right after «معك خمس ثوانٍ!» (ends 49.91)
def T(x): return x + sum(d for g, d in GAPS if x >= g)
CD = T(50.05) - 5.0

# ---------------------------------------------------------------- people / props
SUIT = (1640, 770, 200)                     # on the bench (bottom-centre, height)
SUS = {"nour": ("E123_nour", 760, 1040, 360, T(14.65)),
       "fares": ("E123_fares", 1100, 1040, 360, T(15.15)),
       "abu": ("E123_abusami", 1440, 1040, 360, T(15.65))}
NAMES = {"nour": ("نور", (245, 110, 170)), "fares": ("فارس", (255, 160, 50)), "abu": ("أبو سامي", (80, 175, 255))}
TRAIN = {"nour": "12", "fares": "7", "abu": "21"}
TK_IN = {"nour": (T(20.39), T(21.98)), "fares": (T(23.70), T(25.39)), "abu": (T(26.96), T(28.94))}
TK_Y = 590; TK_S = 0.85
OUT = T(81.35)                              # everyone leaves before «استعد!»

# ---------------------------------------------------------------- the station clock (drawn in code)
CLOCK = (1730, 430)
def clock_mins(t):
    m = 180.0
    if t >= T(9.19): m = lerp(180, 195, io((t - T(9.19)) / 0.9))
    if t >= T(12.95): m = lerp(195, 210, io((t - T(12.95)) / 0.9))
    return m
@functools.lru_cache(None)
def clock_img(mq, D=190):
    m = mq / 4
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = D / 2
    d.ellipse((4, 4, D - 4, D - 4), fill=WHITE, outline=NAVY, width=11)
    for i in range(12):
        a = math.radians(i * 30); r0, r1 = D * 0.36, D * (0.42 if i % 3 else 0.40)
        d.line([(c + r0 * math.sin(a), c - r0 * math.cos(a)), (c + r1 * math.sin(a), c - r1 * math.cos(a))], fill=NAVY, width=5 if i % 3 else 8)
    ah = math.radians((m / 60 % 12) * 30); am = math.radians((m % 60) * 6)
    d.line([(c, c), (c + D * 0.22 * math.sin(ah), c - D * 0.22 * math.cos(ah))], fill=NAVY, width=11)
    d.line([(c, c), (c + D * 0.33 * math.sin(am), c - D * 0.33 * math.cos(am))], fill=RED, width=7)
    d.ellipse((c - 9, c - 9, c + 9, c + 9), fill=NAVY)
    return with_shadow(im, 8, 8, 0.25, 24)

# ---------------------------------------------------------------- tickets (drawn in code; names: colour + medium navy stroke)
@functools.lru_cache(None)
def ticket(k, shown_num, stamped=False):
    w, h = 300, 168; nm, col = NAMES[k]
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 3, w - 4, h - 4), radius=20, fill=(255, 250, 232), outline=NAVY, width=6)
    d.rounded_rectangle((w - 66, 3, w - 4, h - 4), radius=20, fill=col, outline=NAVY, width=6)
    d.rectangle((w - 66, 9, w - 46, h - 10), fill=col)
    for y in range(20, h - 14, 18): d.ellipse((w - 72, y, w - 64, y + 8), fill=(255, 250, 232))
    d.text((w - 35, h / 2), "🎫" if False else "", font=font(30), fill=WHITE, anchor="mm")
    cx = (w - 66) / 2 + 4
    d.text((cx, 48), nm, font=font(44), fill=col, anchor="mm", stroke_width=5, stroke_fill=NAVY)
    d.text((cx, 118), "قطار " + (TRAIN[k] if shown_num else "؟"), font=font(52), fill=NAVY, anchor="mm")
    if stamped:
        st = stamp("كذب!").rotate(14, Image.BICUBIC, expand=True); st = st.resize((int(st.width * .8), int(st.height * .8)), Image.LANCZOS)
        im.alpha_composite(st, (int(w / 2 - st.width / 2 - 20), int(h / 2 - st.height / 2)))
    return with_shadow(im, 9, 9, 0.25, 26)

# ---------------------------------------------------------------- arrivals board
BOARD = (1010, 382); BW, BH = 800, 250
ROWS = [("7", "3:00", None, T(33.92)), ("12", "3:30", None, T(36.56)), ("21", "2:30", T(43.15), T(39.56))]
@functools.lru_cache(None)
def board_img(n_rows, delay_on, hl):
    im = Image.new("RGBA", (BW, BH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 3, BW - 4, BH - 4), radius=24, fill=(26, 34, 60), outline=WHITE, width=7)
    d.text((BW - 150, 36), "القطار", font=font(36), fill=YEL, anchor="mm")
    d.text((380, 36), "الوصول", font=font(36), fill=YEL, anchor="mm")
    d.line([(24, 62), (BW - 24, 62)], fill=(80, 95, 140), width=3)
    for i, (num, tm, dl, a) in enumerate(ROWS[:n_rows]):
        y = 100 + i * 60
        if hl == i: d.rounded_rectangle((16, y - 28, BW - 16, y + 28), radius=14, outline=YEL, width=6)
        d.text((BW - 150, y), num, font=font(50), fill=WHITE, anchor="mm")
        d.text((380, y), tm, font=font(50), fill=(255, 190, 60), anchor="mm")
        if dl and delay_on:
            d.rounded_rectangle((24, y - 27, 262, y + 27), radius=26, fill=RED, outline=WHITE, width=4)
            d.text((143, y + 1), "متأخر ساعة", font=font(38), fill=WHITE, anchor="mm")
    return with_shadow(im, 12, 12, 0.28, 34)
BOARD_OUT = T(54.40)

# ---------------------------------------------------------------- answer timeline 2:30 -> 3:30
TL_Y = 445; TL0, TL1 = 720, 1480; PANEL = (620, 250, 1580, 512)
def tx(m): return TL0 + (m - 150) / 60 * (TL1 - TL0)
@functools.lru_cache(None)
def tl_base():
    x0, y0, x1, y1 = PANEL
    im = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ly = TL_Y - y0
    d.rounded_rectangle((3, 3, x1 - x0 - 4, y1 - y0 - 4), radius=28, fill=(255, 255, 255, 240), outline=NAVY, width=7)
    d.line([(TL0 - x0, ly), (TL1 - x0, ly)], fill=NAVY, width=10)
    for m, lab in ((150, "2:30"), (180, "3:00"), (195, "3:15"), (210, "3:30")):
        d.line([(tx(m) - x0, ly - 14), (tx(m) - x0, ly + 14)], fill=NAVY, width=6)
        d.text((tx(m) - x0, ly + 38), lab, font=font(36), fill=NAVY, anchor="mm")
    return with_shadow(im, 10, 10, 0.25, 30)
@functools.lru_cache(None)
def tl_zone():
    im = Image.new("RGBA", (int(tx(195) - tx(180)), 34), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, 33), radius=10, fill=(232, 62, 62, 200)); return im
@functools.lru_cache(None)
def pin(num, col):
    t = f"قطار {num}"; f = font(32)
    tw = ImageDraw.Draw(Image.new("RGBA", (5, 5))).textbbox((0, 0), t, font=f)[2] + 36
    im = Image.new("RGBA", (tw, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(tw / 2, 44), (tw / 2, 118)], fill=NAVY, width=6)
    d.rounded_rectangle((3, 3, tw - 4, 50), radius=23, fill=col, outline=NAVY, width=5)
    d.text((tw / 2, 27), t, font=f, fill=WHITE, anchor="mm", stroke_width=4, stroke_fill=NAVY)
    return im
PINS = {"fares": (180, 0, T(55.30)), "nour": (210, 0, T(62.56)), "abu": (150, 1, T(66.91))}   # minute, level, drop time
ABU_SLIDE = T(68.79)

# ---------------------------------------------------------------- Tops host
POSES = [(0, "T02"), (T(3.50), "T18"), (T(4.92), "T20"), (T(9.19), "T28"), (T(10.90), "T34"), (T(12.95), "T12"),
         (T(17.05), "T20"), (T(20.39), "T08"), (T(31.17), "T22"), (T(33.92), "T20"), (T(43.15), "T34"), (T(45.90), "T29"),
         (CD, "T31"), (T(50.58), "T22"), (T(51.45), "T13"), (T(52.31), "T08"), (T(58.18), "T20"), (T(60.78), "T13"),
         (T(61.89), "T29"), (T(65.90), "T27"), (T(68.79), "T34"), (T(70.52), "T46"), (T(72.85), "T10"), (T(74.26), "T14"),
         (T(81.73), "T55")]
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

def frame(t):
    t_now[0] = t
    cv = Image.new("RGBA", (W, H), WHITE + (255,))
    ko = cl((t - T(3.3)) / 0.45)
    if ko > 0: put(cv, ("bg",), station(), 960, 540, 1, ko)
    gone = ic((t - OUT) / 0.3)
    # ---- clock
    if ko > 0 and t < OUT + 0.3:
        m = clock_mins(t); pul = bump(t, T(7.61), 0.45, 0.25) * bump(t, T(9.19), 0.45, 0.2) * bump(t, T(12.95), 0.45, 0.2) * bump(t, T(52.31), 0.45, 0.15)
        put(cv, ("clk", round(m * 4)), clock_img(round(m * 4)), *CLOCK, pul * (1 - gone), ko)
    # ---- suitcase on the bench, vanishes at 3:15
    sx, sy, sh_ = SUIT
    if T(4.92) <= t < T(11.2):
        im = img("E123_suitcase")
        put(cv, ("suit",), sh("E123_suitcase"), sx, sy, sh_ / im.height * ob((t - T(4.92)) / 0.4) * (1 - cl((t - T(10.95)) / 0.2)), 1, anchor="b")
    if T(5.2) <= t < T(7.5):
        put(cv, ("gs",), glow_ring(), sx, sy - sh_ / 2, 1.05 * ob((t - T(5.2)) / 0.35) * (1 - ic((t - T(7.2)) / 0.3)))
    if T(10.95) <= t < T(11.7):
        k = (t - T(10.95)) / 0.75
        for i in range(6):
            a = i * math.pi / 3; put(cv, ("pf", i), puff(), sx + 80 * k * math.cos(a), sy - 110 + 60 * k * math.sin(a), 0.7 * (1 - k), 1 - k)
    if T(11.5) <= t < T(12.8):
        put(cv, ("qs",), txt("؟", 110, RED), sx, sy - 110, ob((t - T(11.5)) / 0.3) * (1 - ic((t - T(12.5)) / 0.3)))
    # ---- suspects
    for k, (nm, x, y, h, a) in SUS.items():
        if t < a or t >= OUT + 0.3: continue
        im = img(nm); b = bump(t, a, 0.35, 0.08) * bump(t, TK_IN[k][0], 0.35, 0.06)
        if k == "fares": b *= bump(t, T(51.45), 0.45, 0.12)
        put(cv, ("s", nm), sh(nm), x, y, h / im.height * ob((t - a) / 0.4) * b * (1 - gone), 1, anchor="b")
    # ---- board
    if T(31.17) <= t < BOARD_OUT + 0.35:
        n = sum(1 for r in ROWS if t >= r[3])
        hl = 0 if T(52.31) <= t < BOARD_OUT else (2 if T(43.15) <= t < T(45.7) else None)
        s = ob((t - T(31.17)) / 0.45) * bump(t, T(43.15), 0.4, 0.05)
        put(cv, ("board", n, t >= T(43.15), hl), board_img(n, t >= T(43.15), hl), *BOARD, s, 1 - ic((t - BOARD_OUT) / 0.35))
    # ---- timeline
    if T(54.54) <= t < OUT + 0.3:
        o = cl((t - T(54.54)) / 0.35) * (1 - gone)
        base = tl_base(); put(cv, ("tl",), base, (PANEL[0] + PANEL[2]) / 2, (PANEL[1] + PANEL[3]) / 2, ob((t - T(54.54)) / 0.4), o)
        z = tl_zone(); zo = ob((t - T(55.0)) / 0.3)
        put(cv, ("zone",), z, (tx(180) + tx(195)) / 2, TL_Y, zo * bump(t, T(58.18), 0.45, 0.1), o)
        for k, (m, lev, a) in sorted(PINS.items(), key=lambda kv: -kv[1][1]):   # upper pins first, so stems pass behind lower tags
            if t < a: continue
            if k == "abu": m = lerp(150, 210, io((t - ABU_SLIDE) / 1.1)) if t >= ABU_SLIDE else 150
            p = pin(TRAIN[k], NAMES[k][1]); py = TL_Y - 64 - lev * 54
            drop = 1 - ob((t - a) / 0.45)
            put(cv, ("pin", k), p, tx(m), py - 120 * drop, bump(t, T(58.18), 0.45, 0.12 if k == "fares" else 0), o * cl((t - a) / 0.15))
            if k == "abu" and ABU_SLIDE <= t < T(70.4):
                put(cv, ("dl",), txt("+ ساعة", 44, RED, None, 8, 2, shadow=False), tx(m) + 150, py - 32,
                    ob((t - ABU_SLIDE) / 0.3) * (1 - ic((t - T(70.1)) / 0.3)) * o)
    # ---- tickets
    for k, (a, na) in TK_IN.items():
        if t < a or t >= OUT + 0.3: continue
        x = SUS[k][1]; stamped = k == "fares" and t >= T(60.78)
        s = TK_S * ob((t - a) / 0.4) * bump(t, na, 0.4, 0.12) * (1 - gone)
        if stamped: s *= bump(t, T(60.78), 0.3, 0.08)
        if k == "fares": s *= bump(t, T(51.45), 0.45, 0.12) * bump(t, T(52.31), 0.45, 0.1)
        put(cv, ("tk", k, t >= na, stamped), ticket(k, t >= na, stamped), x, TK_Y, s, 1)
        okt = {"nour": T(63.4), "abu": T(70.52)}.get(k)
        if okt and t >= okt:
            put(cv, ("ok", k), mark("ok", 110), x + 120, TK_Y - 70, ob((t - okt) / 0.35) * (1 - gone))
    if T(51.45) <= t < T(52.3):
        put(cv, ("gf",), glow_ring(), SUS["fares"][1], TK_Y, 1.35 * ob((t - T(51.45)) / 0.3) * (1 - ic((t - T(52.0)) / 0.3)))

    # ---- title (white, like riddles 1-7)
    if t < T(3.3):
        put(cv, ("lvl8",), card(8, NAVY, 380), CX, 560, life(t, 0.0, T(3.3), 0.35, 0.35), rot=6 * math.sin(math.pi * cl(t / 0.5)))
    top(cv, "l8", "اللغز الثامن", 0.0, 1.3, 110)
    top(cv, "tt", "الوقت لا يكذب!", 1.44, T(3.3), 120, YEL, 200)
    # ---- HUD (same layout as riddles 1-7)
    if t >= 0.3:
        n = 8 if t >= T(74.86) else 7
        put(cv, ("hud", n), hud_score(n), 175, 70, ob((t - 0.3) / 0.3) * bump(t, T(74.86), 0.35, 0.25))
        nxt = t >= T(81.73)
        put(cv, ("T", "lvl", nxt), txt("لغز 9 من 10" if nxt else "لغز 8 من 10", 54, WHITE, NAVY, 32, 8, WHITE),
            1730, 72, ob((t - 0.3) / 0.35) * bump(t, T(81.73), 0.35, 0.2))
    # ---- story text
    top(cv, "st", "في محطة القطار…", T(3.50), T(4.6), 90)
    top(cv, "bag", "حقيبة على المقعد…", T(4.92), T(7.45), 90)
    top(cv, "t300", "الساعة 3:00", T(7.61), T(8.85), 100, YEL, 185, True)
    top(cv, "t315", "الساعة 3:15…", T(9.19), T(10.7), 100, YEL, 185)
    top(cv, "gone", "اختفت الحقيبة!", T(10.90), T(12.6), 100, RED, 185, True)
    top(cv, "t330", "الساعة 3:30", T(12.95), T(14.4), 100, YEL, 185, True)
    top(cv, "guard", "الحارس جمع ثلاثة مسافرين", T(14.65), T(16.6), 80)
    top(cv, "said", "وكلّهم قالوا…", T(17.05), T(18.0), 90)
    top(cv, "after", "وصلنا بعد السرقة!", T(18.29), T(20.0), 96, YEL, 185, True)
    top(cv, "tn", "نور: قطار 12", T(20.39), T(23.45), 90)
    top(cv, "tf", "فارس: قطار 7", T(23.70), T(26.7), 90)
    top(cv, "ta", "أبو سامي: قطار 21", T(26.96), T(30.75), 90)
    top(cv, "brd", "انظر إلى لوحة القطارات…", T(31.17), T(33.6), 84)
    top(cv, "r7", "قطار 7: وصل 3:00", T(33.92), T(36.25), 90)
    top(cv, "r12", "قطار 12: وصل 3:30", T(36.56), T(39.25), 90)
    top(cv, "r21", "قطار 21: موعده 2:30…", T(39.56), T(42.9), 90)
    top(cv, "late", "لكنّه تأخّر ساعة!", T(43.15), T(45.55), 96, RED, 185, True)
    top(cv, "liar", "من الكاذب؟", T(45.90), T(46.7), 100, RED, 185, True)
    top(cv, "pause", "أوقف الفيديو وفكّر!", T(46.97), T(48.3), 84, WHITE, 120)
    top(cv, "5s", "معك 5 ثوانٍ!", T(48.57), CD, 100, YEL, 120)
    if CD <= t < CD + 5:
        k = t - CD; n = 5 - int(k); fr = 1 - (k - int(k))
        put(cv, ("ring", n, round(fr, 2)), ring_timer(max(1, n), fr), CX, 128,
            0.86 * ob(k / 0.3) * bump(t, CD + int(k), 0.25, 0.12) * (1 - ic((t - (CD + 4.75)) / 0.25)))
    top(cv, "ans", "الجواب…", T(50.58), T(51.2), 96, WHITE, 120)
    top(cv, "fa", "فارس!", T(51.45), T(52.2), 120, RED, 185, True)
    top(cv, "his", "قطاره وصل 3:00…", T(52.31), T(54.25), 90)
    top(cv, "win", "والسرقة بين 3:00 و 3:15", T(54.54), T(57.9), 86, RED, 185)
    top(cv, "was", "إذن كان في المحطة وقت السرقة…", T(58.18), T(60.5), 74)
    top(cv, "lied", "وقد كذب!", T(60.78), T(61.7), 110, RED, 185, True)
    top(cv, "n1", "ونور؟", T(61.89), T(62.45), 96)
    top(cv, "n2", "وصلت 3:30… بعد السرقة", T(62.56), T(65.6), 86, GRN, 185)
    top(cv, "a1", "وأبو سامي؟ موعده 2:30…", T(65.90), T(68.5), 84)
    top(cv, "a2", "لكنّه تأخّر ساعة…", T(68.79), T(70.25), 90, RED, 185)
    top(cv, "a3", "فوصل 3:30 أيضًا!", T(70.52), T(72.45), 96, GRN, 185, True)
    top(cv, "if", "إذا أجبت صحيحًا…", T(72.85), T(74.1), 84)
    top(cv, "pt", "خذ نقطة!", T(74.26), T(75.2), 110, GRN, 185, True)
    if T(74.26) <= t < T(75.2):
        m = io((t - T(74.6)) / 0.5)
        put(cv, ("star",), star(), lerp(CX, 175, m), lerp(560, 70, m), ob((t - T(74.26)) / 0.3) * lerp(1, 0.4, m))
    top(cv, "n9", "واللغز التاسع صعبٌ جدًا…", T(75.30), T(77.6), 84)
    top(cv, "hut", "كوخ على الجبل…", T(77.80), T(79.3), 90)
    top(cv, "snow", "والثلج يخفي سرًّا!", T(79.74), T(81.5), 96, YEL, 185, True)
    if t >= T(81.73):
        put(cv, ("T", "ready"), txt("استعد!", 120, RED), CX, 190, ob((t - T(81.73)) / 0.35))
        put(cv, ("lvl9",), card(9, RED, 380), CX, 590, ob((t - T(81.78)) / 0.4),
            rot=8 * math.sin(t * 9) * cl(1 - (t - T(82.1)) / 0.8) if t > T(82.0) else 0)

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
def chime():
    out = np.zeros(int(SR * 1.4))
    for i, f in enumerate((784, 988, 1175)):
        x = sfx.ding(f, 0.45, 0.28); j = int(SR * 0.22 * i); out[j:j + len(x)] += x[:len(out) - j]
    return out
def clockspin():
    out = np.zeros(int(SR * 0.9))
    for i in range(9):
        c = sfx.click(); j = int(SR * 0.1 * i); out[j:j + len(c)] += 0.7 * c[:len(out) - j]
    return out
sfx.FX.update(tick=tick, chime=chime, spin=clockspin, stamp=lambda: 1.2 * sfx.thud())

EVENTS = [(0.05, "popB", .8), (1.44, "whooshS", .6), (T(3.3), "whooshD", .5), (T(3.5), "chime", .5),
          (T(4.92), "popB", .6), (T(7.61), "ding", .4), (T(9.19), "spin", .6), (T(10.95), "whooshD", .5), (T(11.5), "boing", .6),
          (T(12.95), "spin", .6), (T(14.65), "pop", .55), (T(15.15), "pop", .55), (T(15.65), "pop", .55), (T(18.29), "drum", .4)]
EVENTS += [(a, "popB", .55) for a, _ in TK_IN.values()] + [(na, "click", .6) for _, na in TK_IN.values()]
EVENTS += [(T(31.17), "whoosh", .5)] + [(r[3], "lock", .6) for r in ROWS] + [(T(43.15), "wrong", .5)]
EVENTS += [(T(45.90), "drum", .5), (T(46.97), "boing", .5), (T(48.57), "popS", .6)] + [(CD + i, "tick", .9) for i in range(5)]
EVENTS += [(T(50.58), "rattle", .5), (T(51.45), "drum", .9), (T(51.45), "right", .7), (T(52.31), "popS", .5),
           (BOARD_OUT, "whooshS", .5), (T(54.54), "popB", .5), (T(55.0), "wrong", .35)]
EVENTS += [(a, "popB", .6) for _, _, a in PINS.values()]
EVENTS += [(T(58.18), "popS", .5), (T(60.78), "stamp", .9), (T(60.78), "wrong", .5), (T(63.4), "popB", .5),
           (ABU_SLIDE, "whooshS", .6), (T(70.52), "popB", .5),
           (T(74.26), "right", .8), (T(74.26), "popB", .6), (T(74.86), "coin", .9),
           (T(75.30), "whooshS", .5), (OUT, "whooshS", .4), (T(81.73), "drum", .9), (T(81.78), "popB", .8)]

if __name__ == "__main__":
    if len(sys.argv) == 3:
        a, b = float(sys.argv[1]), float(sys.argv[2])
        for tt in np.arange(a, b, 0.5): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    if len(sys.argv) == 2:   # list of times
        for tt in map(float, sys.argv[1].split(",")): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    render("out/long8_raw.mp4")
    sfx.build(EVENTS, END, "out/Riddle8_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/long8_raw.mp4", "-i", "audio/voice_edit.mp3",
                    "-i", "out/Riddle8_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Riddle8_Station_preview.mp4"])
