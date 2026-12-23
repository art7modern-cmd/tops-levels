"""Long-format riddle 7, 1920x1080: «الخزنة» — find the 3-digit lock code from four clue notes, in the museum.
Notes: 095 nothing right / 518 two right, wrong places / 307 one right, right place / 126 one right, wrong place -> 381
(checked by brute force: the only code with three different digits). Notes, tiles, strikes, rings and the lock are drawn
in code; the safe swaps from closed to open at the end.
Synced to r7/audio/voice_edit.mp3 (original voice + one inserted 5 s silence after «معك خمس ثوانٍ!»).
Run from r7/:  python3 ../tools/long7.py [t0 t1] | [t1,t2,...]  (stills)"""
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
END = 83.8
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

# ================================================================ riddle 7: «الخزنة» (lock code from four clue notes) — answer 381
@functools.lru_cache(None)
def museum(): return Image.open(f"{CUT}/B20.jpg").convert("RGBA").resize((1920, 1080), Image.LANCZOS)

# ---------------------------------------------------------------- audio timeline
GAPS = [(39.90, 5.0)]                       # think countdown, right after «معك خمس ثوانٍ!» (ends 39.77)
def T(x): return x + sum(d for g, d in GAPS if x >= g)
CD = T(39.90) - 5.0

# ---------------------------------------------------------------- people / props
DIRECTOR = ("E122_director", 850, 1000, 430)
SAFE_X, SAFE_Y, SAFE_H = 1250, 1000, 420
OUT1, BACK = T(9.91), T(68.82)              # director + safe step out for the notes, the safe comes back open
DIM0, DIM1 = T(9.91), T(68.82)

# ---------------------------------------------------------------- the four notes (RTL: 1 top-right, 2 top-left, 3 bottom-right, 4 bottom-left)
CARDS = [("095", "لا رقم صحيح", (1500, 430), T(13.30), (T(14.57), T(15.26), T(15.84)), T(16.60)),
         ("518", "رقمان صحيحان، مكانهما خطأ", (930, 430), T(17.87), (T(18.71), T(19.31), T(19.91)), T(20.80)),
         ("307", "رقم صحيح، في مكانه", (1500, 690), T(23.82), (T(24.72), T(25.29), T(25.86)), T(26.71)),
         ("126", "رقم صحيح، مكانه خطأ", (930, 690), T(29.31), (T(30.14), T(30.74), T(31.34)), T(32.21))]
CW, CH = 520, 240; TILE = 108; TDX = 126
def tile_pos(ci, j):
    cx, cy = CARDS[ci][2]; return cx + (j - 1) * TDX, cy - 36
@functools.lru_cache(None)
def card_paper(ci, glow=False):
    im = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 10, CW - 5, CH - 5), radius=22, fill=(255, 248, 225), outline=YEL if glow else NAVY, width=12 if glow else 6)
    d.rectangle((CW / 2 - 60, 0, CW / 2 + 60, 26), fill=(240, 220, 160, 230))          # tape
    hint = CARDS[ci][1]
    return im
@functools.lru_cache(None)
def hint_img(ci):
    t = CARDS[ci][1]; f = font(38)
    im = Image.new("RGBA", (CW - 40, 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text(((CW - 40) / 2, 35), t, font=f, fill=NAVY, anchor="mm"); return im
@functools.lru_cache(None)
def num_badge(n):
    D = 64; im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((3, 3, D - 3, D - 3), fill=NAVY, outline=WHITE, width=4)
    d.text((D / 2, D / 2 + 2), str(n), font=font(36), fill=WHITE, anchor="mm"); return im
@functools.lru_cache(None)
def digit_tile(ch, D=TILE):
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 3, D - 4, D - 4), radius=18, fill=WHITE, outline=NAVY, width=7)
    d.text((D / 2, D / 2 + 4), ch, font=font(int(D * 0.62)), fill=NAVY, anchor="mm"); return im
@functools.lru_cache(None)
def ring_mark(col, D=TILE + 30):
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, D - 5, D - 5), radius=26, outline=NAVY, width=14)
    d.rounded_rectangle((6, 6, D - 7, D - 7), radius=24, outline=col, width=9); return im
@functools.lru_cache(None)
def strike(D=TILE):
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im); m = 14
    for p, q in (((m, m), (D - m, D - m)), ((D - m, m), (m, D - m))):
        d.line([p, q], fill=NAVY, width=20); d.line([p, q], fill=RED, width=12)
    return im

# overlays on tiles: (digit, kind, time)
STRIKES = {"0": T(45.00), "9": T(45.82), "5": T(46.69), "2": T(52.19), "6": T(52.19), "7": T(60.54)}
RINGS = [("1", YEL, T(48.86)), ("8", YEL, T(49.70)), ("3", GRN, T(63.26))]
GLOW = [(0, T(43.69), T(47.5)), (1, T(47.66), T(50.85)), (3, T(50.97), T(53.95)), (1, T(54.09), T(56.4)), (2, T(58.51), T(64.95))]

# ---------------------------------------------------------------- the lock
LOCK = (1215, 935); SLOT_DX = 120
FLY = [("1", (3, 0), 2, T(56.54)), ("3", (2, 0), 0, T(63.26)), ("8", (1, 2), 1, T(65.13))]   # digit, (card, pos), slot, time
NOTHERE = [(0, T(52.19)), (1, T(54.09))]
@functools.lru_cache(None)
def lock_panel():
    w, h = 440, 160; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=30, fill=NAVY, outline=WHITE, width=7)
    for i in range(3):
        x = w / 2 + (i - 1) * SLOT_DX
        d.rounded_rectangle((x - 50, 30, x + 50, 130), radius=16, fill=(34, 52, 100), outline=(90, 110, 160), width=4)
    return with_shadow(im, 10, 10, 0.25, 30)
@functools.lru_cache(None)
def qmark(): return txt("؟", 70, YEL, None, 4, 2, shadow=False)
@functools.lru_cache(None)
def mini_no():
    D = 104; im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((4, 4, D - 4, D - 4), fill=WHITE, outline=NAVY, width=7); d.ellipse((10, 10, D - 10, D - 10), outline=RED, width=7)
    d.text((D / 2, D / 2 + 3), "1", font=font(60), fill=NAVY, anchor="mm"); d.line([(24, D - 24), (D - 24, 24)], fill=RED, width=11)
    return with_shadow(im, 6, 6, 0.25, 20)
def slot_x(i): return LOCK[0] + (i - 1) * SLOT_DX

# ---------------------------------------------------------------- Tops host
POSES = [(0, "T02"), (T(2.52), "T18"), (T(6.39), "T34"), (T(8.90), "T20"), (T(13.30), "T22"), (T(17.87), "T20"),
         (T(23.82), "T22"), (T(29.31), "T20"), (T(35.43), "T29"), (CD, "T31"), (T(40.50), "T22"), (T(41.36), "T10"),
         (T(43.69), "T20"), (T(47.66), "T08"), (T(50.97), "T27"), (T(56.54), "T13"), (T(58.51), "T20"), (T(63.26), "T13"),
         (T(66.63), "T10"), (T(68.82), "T55"), (T(70.38), "T46"), (T(71.76), "T10"), (T(72.87), "T14"), (T(77.50), "T55")]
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

def frame(t):
    t_now[0] = t
    cv = Image.new("RGBA", (W, H), WHITE + (255,))
    ko = cl((t - 2.6) / 0.45)
    if ko > 0: put(cv, ("bg",), museum(), 960, 540, 1, ko)
    # ---- director + safe (intro), the safe comes back open at the end
    out = ic((t - OUT1) / 0.3)
    if T(4.0) <= t < OUT1 + 0.3:
        im = img("E122_safe"); s = SAFE_H / im.height
        put(cv, ("safe",), sh("E122_safe"), SAFE_X, SAFE_Y, s * ob((t - T(4.0)) / 0.4) * (1 - out), 1, anchor="b")
    if T(6.39) <= t < OUT1 + 0.3:
        nm, x, y, h = DIRECTOR; im = img(nm)
        put(cv, ("dir",), sh(nm), x, y, h / im.height * ob((t - T(6.39)) / 0.4) * bump(t, T(6.39), 0.4, 0.06) * (1 - out), 1, anchor="b")
    # ---- dim the hall while the notes are on
    dm = cl((t - DIM0) / 0.4) * (1 - cl((t - DIM1) / 0.4))
    if dm > 0: cv.alpha_composite(Image.new("RGBA", (W, H), (10, 18, 45, int(150 * dm))))
    notes_o = 1 - ic((t - BACK) / 0.35)
    if T(13.30) <= t < BACK + 0.35:
        for ci, (digs, hint, (cx, cy), a, dts, ht) in enumerate(CARDS):
            if t < a: continue
            glow = any(c == ci and g0 <= t < g1 for c, g0, g1 in GLOW)
            s = ob((t - a) / 0.4) * (bump(t, [g0 for c, g0, g1 in GLOW if c == ci and g0 <= t < g1][0], 0.4, 0.05) if glow else 1)
            put(cv, ("card", ci, glow), with_shadow(card_paper(ci, glow), 10, 10, 0.25, 30), cx, cy, s, notes_o)
            put(cv, ("nb", ci), num_badge(ci + 1), cx - CW / 2 + 22, cy - CH / 2 + 22, s, notes_o)
            for j, ch in enumerate(digs):
                if t < dts[j]: continue
                tx, ty = tile_pos(ci, j)
                fl = [f for f in FLY if f[1] == (ci, j) and t >= f[3]]
                put(cv, ("tile", ch), digit_tile(ch), tx, ty, s * ob((t - dts[j]) / 0.3, 2.4) * (1.15 if fl and t < fl[0][3] + 0.4 else 1), notes_o * (0.35 if fl else 1))
                if ch in STRIKES and t >= STRIKES[ch]:
                    put(cv, ("st",), strike(), tx, ty, ob((t - STRIKES[ch]) / 0.25, 2.6) * (1.4 - 0.4 * cl((t - STRIKES[ch]) / 0.2)), notes_o)
                for d_, col, rt in RINGS:
                    if d_ == ch and t >= rt:
                        put(cv, ("rg", col), ring_mark(col), tx, ty, ob((t - rt) / 0.3) * bump(t, rt + 0.3, 0.3, 0.08), notes_o)
            if t >= ht:
                put(cv, ("hint", ci), hint_img(ci), cx, cy + 74, ob((t - ht) / 0.3), notes_o)
    # ---- the lock
    if T(11.0) <= t < BACK + 0.35:
        lx, ly = LOCK; s = ob((t - T(11.0)) / 0.4) * bump(t, T(35.43), 0.45, 0.1)
        put(cv, ("lock",), lock_panel(), lx, ly, s, notes_o)
        filled = {f[2]: f for f in FLY if t >= f[3] + 0.7}
        for i in range(3):
            sx = slot_x(i)
            if i not in filled and t >= T(11.3):
                put(cv, ("q",), qmark(), sx, ly + 2, s * (1 + 0.06 * math.sin(t * 4 + i)), notes_o)
        for slot, a in NOTHERE:
            if a <= t < T(56.54):
                put(cv, ("no", slot), mini_no(), slot_x(slot), ly - 118, ob((t - a) / 0.3), notes_o * (1 - cl((t - T(56.3)) / 0.25)))
        for d_, (ci, j), slot, a in FLY:
            if t < a: continue
            k = io((t - a) / 0.7); sx0, sy0 = tile_pos(ci, j); ex, ey = slot_x(slot), ly
            x, y = lerp(sx0, ex, k), lerp(sy0, ey, k) - 120 * math.sin(math.pi * k)
            pulse = 1
            for i_, pt in enumerate((T(66.63), T(67.36), T(68.04))):
                if [0, 1, 2][i_] == slot: pulse = bump(t, pt, 0.35, 0.22)
            put(cv, ("fly", d_), digit_tile(d_), x, y, lerp(1.0, 0.86, k) * pulse, notes_o)
    # ---- the safe opens
    if BACK <= t < T(77.25):
        im_c, im_o = img("E122_safe"), img("E122_safe_open"); s = SAFE_H / im_c.height
        left = SAFE_X - im_c.width * s / 2; go = ic((t - T(77.0)) / 0.25)
        if t < BACK + 0.55:
            put(cv, ("safe",), sh("E122_safe"), SAFE_X, SAFE_Y, s * ob((t - BACK) / 0.35) * bump(t, BACK + 0.35, 0.2, 0.05), 1, anchor="b")
        else:
            put(cv, ("safeO",), sh("E122_safe_open"), left + im_o.width * s / 2, SAFE_Y, s * bump(t, BACK + 0.55, 0.35, 0.08) * (1 - go), 1, anchor="b")
            if t < BACK + 0.9:
                cv.alpha_composite(Image.new("RGBA", (W, H), (255, 245, 200, int(150 * (1 - cl((t - BACK - 0.55) / 0.35))))))
            for i, (dx, dy) in enumerate(((-200, -330), (190, -300), (-230, -120), (230, -90))):
                put(cv, ("sp", i), sparkle(), SAFE_X + 40 + dx, SAFE_Y - 210 + dy, ob((t - BACK - 0.6 - 0.1 * i) / 0.3) * (0.8 + 0.2 * math.sin(t * 10 + i)) * (1 - go))

    # ---- title (white, like riddles 1-6)
    if t < T(2.6):
        put(cv, ("lvl7",), card(7, NAVY, 380), CX, 560, life(t, 0.0, T(2.6), 0.35, 0.35), rot=6 * math.sin(math.pi * cl(t / 0.5)))
    top(cv, "l7", "اللغز السابع", 0.0, 1.3, 110)
    top(cv, "tt", "الخزنة!", 1.47, T(2.6), 120, YEL, 200)
    # ---- HUD (same layout as riddles 1-6)
    if t >= 0.3:
        n = 7 if t >= T(72.3) else 6
        put(cv, ("hud", n), hud_score(n), 175, 70, ob((t - 0.3) / 0.3) * bump(t, T(72.3), 0.35, 0.25))
        nxt = t >= T(77.50)
        put(cv, ("T", "lvl", nxt), txt("لغز 8 من 10" if nxt else "لغز 7 من 10", 54, WHITE, NAVY, 32, 8, WHITE),
            1730, 72, ob((t - 0.3) / 0.35) * bump(t, T(77.50), 0.35, 0.2))
    # ---- story text
    top(cv, "mus", "في المتحف…", T(2.52), T(3.4), 90)
    top(cv, "crown", "تاج الملكة الذهبي في خزنة", T(3.50), T(6.25), 80)
    top(cv, "forgot", "المدير نسي الرقم السري!", T(6.39), T(8.75), 90, RED, 185, True)
    top(cv, "luck", "لحسن الحظ…", T(8.90), T(9.8), 90)
    top(cv, "notes", "ترك أربع أوراق فيها تلميحات", T(9.91), T(13.15), 80, YEL, 185)
    top(cv, "c1", "الورقة الأولى", T(13.30), T(17.75), 84)
    top(cv, "c2", "الورقة الثانية", T(17.87), T(23.7), 84)
    top(cv, "c3", "الورقة الثالثة", T(23.82), T(29.2), 84)
    top(cv, "c4", "الورقة الرابعة", T(29.31), T(35.3), 84)
    top(cv, "what", "ما الرقم السري؟", T(35.43), T(36.6), 96, YEL, 185, True)
    top(cv, "pause", "أوقف الفيديو وفكّر!", T(36.72), T(38.25), 84, WHITE, 120)
    top(cv, "5s", "معك 5 ثوانٍ!", T(38.39), CD, 100, YEL, 120)
    if CD <= t < CD + 5:
        k = t - CD; n = 5 - int(k); fr = 1 - (k - int(k))
        put(cv, ("ring", n, round(fr, 2)), ring_timer(max(1, n), fr), CX, 128,
            0.86 * ob(k / 0.3) * bump(t, CD + int(k), 0.25, 0.12) * (1 - ic((t - (CD + 4.75)) / 0.25)))
    top(cv, "ans", "الجواب…", T(40.50), T(41.25), 96, WHITE, 120)
    top(cv, "381", "381!", T(41.36), T(43.55), 130, GRN, 185, True)
    top(cv, "e1", "لا صفر… لا تسعة… لا خمسة!", T(43.69), T(47.55), 80)
    top(cv, "e2", "الواحد والثمانية في الرقم!", T(47.66), T(50.85), 80, YEL, 185)
    top(cv, "e3", "الواحد ليس في الأول…", T(50.97), T(53.95), 84)
    top(cv, "e4", "…وليس في الوسط", T(54.09), T(56.45), 84)
    top(cv, "e5", "إذن الواحد في الآخر!", T(56.54), T(58.35), 90, GRN, 185, True)
    top(cv, "e6", "الصفر خرج… والسبعة لا مكان لها", T(58.51), T(63.15), 76)
    top(cv, "e7", "إذن الثلاثة في الأول!", T(63.26), T(65.0), 90, GRN, 185, True)
    top(cv, "e8", "والثمانية في الوسط!", T(65.13), T(66.5), 90, GRN, 185, True)
    top(cv, "e9", "381", T(66.63), T(68.7), 130, YEL, 185, True)
    top(cv, "open", "وانفتحت الخزنة!", T(68.82), T(70.25), 100, YEL, 185, True)
    top(cv, "if", "إذا أجبت صحيحًا…", T(70.38), T(71.65), 84)
    top(cv, "pt", "خذ نقطة!", T(71.76), T(72.75), 110, GRN, 185, True)
    if T(71.76) <= t < T(72.7):
        m = io((t - T(72.0)) / 0.5)
        put(cv, ("star",), star(), lerp(CX, 175, m), lerp(560, 70, m), ob((t - T(71.76)) / 0.3) * lerp(1, 0.4, m))
    top(cv, "n8", "واللغز الثامن…", T(72.87), T(74.2), 90)
    top(cv, "st", "في محطة القطار…", T(74.35), T(75.65), 90)
    top(cv, "time", "والوقت لا يكذب!", T(75.76), T(77.3), 100, YEL, 185, True)
    if t >= T(77.50):
        put(cv, ("T", "ready"), txt("استعد!", 120, RED), CX, 190, ob((t - T(77.50)) / 0.35))
        put(cv, ("lvl8",), card(8, RED, 380), CX, 590, ob((t - T(77.55)) / 0.4),
            rot=8 * math.sin(t * 9) * cl(1 - (t - T(77.9)) / 0.8) if t > T(77.8) else 0)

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
def paper():
    n = int(SR * 0.25); tt = np.arange(n) / SR; x = np.random.default_rng(2).normal(0, 1, n)
    return 0.5 * (x - sfx.lowpass(x, 1500)) * np.exp(-tt / 0.06)
def unlock():
    out = np.zeros(int(SR * 0.9)); a = sfx.lock_tick(); b = 1.3 * sfx.thud()
    out[:len(a)] += a; j = int(SR * 0.25); out[j:j + len(a)] += a; j = int(SR * 0.5); out[j:j + len(b)] += b[:len(out) - j]
    return out
sfx.FX.update(tick=tick, paper=paper, unlock=unlock, thud=sfx.thud, stamp=lambda: 1.2 * sfx.thud())

EVENTS = [(0.05, "popB", .8), (1.47, "whooshS", .6), (2.6, "whooshD", .5), (T(4.0), "thud", .6), (T(6.39), "boing", .6),
          (T(9.91), "whooshD", .5), (T(11.0), "lock", .7)]
for ci, c in enumerate(CARDS):
    EVENTS += [(c[3], "paper", .8)] + [(dt, "popS", .55) for dt in c[4]] + [(c[5], "click", .5)]
EVENTS += [(T(35.43), "drum", .5), (T(36.72), "boing", .5), (T(38.39), "popS", .6)] + [(CD + i, "tick", .9) for i in range(5)]
EVENTS += [(T(40.50), "rattle", .5), (T(41.36), "drum", .9), (T(41.36), "right", .7)]
EVENTS += [(a, "stamp", .45) for a in sorted(set(STRIKES.values()))] + [(rt, "popS", .5) for _, _, rt in RINGS]
EVENTS += [(a, "wrong", .35) for _, a in NOTHERE] + [(f[3], "whooshS", .55) for f in FLY] + [(f[3] + 0.7, "lock", .8) for f in FLY]
EVENTS += [(T(66.63), "popS", .5), (T(67.36), "popS", .5), (T(68.04), "popS", .5), (T(68.82), "unlock", 1.0), (T(69.4), "ding", .5),
           (T(71.76), "right", .8), (T(71.76), "popB", .6), (T(72.3), "coin", .9),
           (T(72.87), "whooshS", .5), (T(77.0), "whooshS", .4), (T(77.50), "drum", .9), (T(77.55), "popB", .8)]

if __name__ == "__main__":
    if len(sys.argv) == 3:
        a, b = float(sys.argv[1]), float(sys.argv[2])
        for tt in np.arange(a, b, 0.5): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    if len(sys.argv) == 2:   # list of times
        for tt in map(float, sys.argv[1].split(",")): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    render("out/long7_raw.mp4")
    sfx.build(EVENTS, END, "out/Riddle7_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/long7_raw.mp4", "-i", "audio/voice_edit.mp3",
                    "-i", "out/Riddle7_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Riddle7_Museum_preview.mp4"])
