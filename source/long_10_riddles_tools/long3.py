"""Long-format riddle 3, 1920x1080: «ماذا تغيّر؟» — memory riddle in Uncle Hasan's bakery.
8 treats on the shelf, 5 s to memorise, lights out, the shelf comes back with 7 re-spaced treats.
Which one vanished? (the strawberry cake — the cat at the door has the cream on its whiskers).
Synced to r3/audio/voice_edit.mp3 (original voice + two inserted 5 s silences: memorise + think).
Run from /home/claude/long1:  python3 tools/long3.py [t0 t1]  (stills for a range)"""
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
END = 65.2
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
def bakery(): return Image.open(f"{CUT}/I16.jpg").convert("RGBA")

# ---------------------------------------------------------------- audio timeline
GAPS = [(13.05, 5.0), (32.22, 5.0)]      # memorise countdown, think countdown (in original voice time)
def T(x): return x + sum(d for g, d in GAPS if x >= g)
CD1, CD2 = T(13.05) - 5.0, T(32.22) - 5.0  # real start of each countdown

# ---------------------------------------------------------------- world (bakery at 1x) + camera
ITEMS = ["croissant", "cake", "donut", "cinnamon", "cupcake", "pretzel", "baguette", "cookie"]
ROW_Y = (428, 597); X0, X1 = 685, 1235; IS = 0.45
def slots(n): return [X0 + (X1 - X0) * (i + 0.5) / n for i in range(n)]
BEFORE = {k: (slots(4)[i % 4], ROW_Y[i // 4]) for i, k in enumerate(ITEMS)}
_after_rows = [["croissant", "donut", "cinnamon", "cookie"], ["cupcake", "pretzel", "baguette"]]
AFTER = {k: (slots(len(r))[i], ROW_Y[j]) for j, r in enumerate(_after_rows) for i, k in enumerate(r)}
BAKER = (1780, 1062, 0.62); CAT = (1532, 852, 0.46)
SHELF_CAM = (960, 440, 1.6, 1190, 540); FULL_CAM = (960, 540, 1.0, 960, 540); DOOR_CAM = (1532, 650, 1.6, 1190, 560)

def cam_at(t):
    keys = [(0, FULL_CAM), (T(7.61), FULL_CAM), (T(7.61) + 0.8, SHELF_CAM), (T(14.83), SHELF_CAM),
            (T(14.83) + 0.8, FULL_CAM), (T(19.10), FULL_CAM), (T(19.10) + 0.8, SHELF_CAM),
            (T(43.55), SHELF_CAM), (T(43.55) + 0.9, DOOR_CAM), (T(48.02), DOOR_CAM), (T(48.02) + 0.8, FULL_CAM)]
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

# ---------------------------------------------------------------- Tops host
POSES = [(0, "T02"), (T(3.0), "T18"), (T(7.61), "T10"), (CD1, "T31"), (T(13.73), "T29"), (T(17.98), "T22"),
         (T(21.19), "T29"), (T(27.47), "T31"), (T(29.15), "T08"), (CD2, "T31"), (T(32.98), "T22"),
         (T(33.86), "T46"), (T(35.15), "T28"), (T(42.46), "T13"), (T(44.74), "T55"), (T(45.6), "T28"),
         (T(49.37), "T46"), (T(51.76), "T14"), (T(54.3), "T55")]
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
def mirrored(name): return sh(name).transpose(Image.FLIP_LEFT_RIGHT)

@functools.lru_cache(None)
def glow_ring(D=260):
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((10, 10, D - 10, D - 10), outline=YEL, width=16); d.ellipse((10, 10, D - 10, D - 10), outline=NAVY, width=5)
    return im

@functools.lru_cache(None)
def num_badge(n):
    D = 74; im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((3, 3, D - 3, D - 3), fill=YEL, outline=NAVY, width=6)
    d.text((D / 2, D / 2 + 2), str(n), font=font(44), fill=NAVY, anchor="mm"); return im

@functools.lru_cache(None)
def cat_dash():
    s = sil("E115", (12, 16, 30, 230)); return s.transpose(Image.FLIP_LEFT_RIGHT)

def item_pos(k, t):
    """where treat k stands (world coords) and its opacity"""
    a_in = T(4.70) + 0.12 * ITEMS.index(k)
    o = cl((t - a_in) / 0.25)
    swap = T(16.3)                      # inside the dark: shelf becomes the 'after' shelf
    before = BEFORE[k]; after = AFTER.get(k)
    # answer: back to the original shelf to show where the cake was, then the 7 again
    back0, back1 = T(35.15), T(39.52)
    if t < swap: x, y = before
    elif t < back0: x, y = after if after else before; o *= 0 if not after else 1
    elif t < back1:
        m = io((t - back0) / 0.7)
        if after: x, y = lerp(after[0], before[0], m), lerp(after[1], before[1], m)
        else: x, y = before; o = cl((t - back0 - 0.2) / 0.35)
    else:
        m = io((t - back1) / 0.7)
        if after: x, y = lerp(before[0], after[0], m), lerp(before[1], after[1], m)
        else: x, y = before; o = 1 - cl((t - back1) / 0.4)
    return x, y, o, ob((t - a_in) / 0.35)

def frame(t):
    t_now[0] = t
    cv = Image.new("RGBA", (W, H), WHITE + (255,))
    lens = None
    c = cam(t); ox, oy, z = c
    ko = cl((t - T(2.6)) / 0.45)
    # ---- bakery (full frame, never shows past its edges)
    if ko > 0: put(cv, ("bg", round(z, 3)), bakery(), ox + 960 * z, oy + 540 * z, z, ko)
    # ---- treats on the shelf
    if ko > 0:
        for k in ITEMS:
            x, y, o, s_in = item_pos(k, t)
            if o <= 0.01: continue
            sx, sy = wpt(c, x, y)
            hl = 1.0
            if k in ("croissant", "donut") and T(37.65) <= t < T(39.4): hl = bump(t, T(37.65) + (0 if k == "croissant" else 0.5), 0.45, 0.22)
            put(cv, ("it", k), sh("P_" + k), sx, sy + 12 * IS * z, IS * z * s_in * hl, o * ko, anchor="b")
    # ---- baker (turns to the oven in the dark)
    if ko > 0:
        bx, by, bs = BAKER; sx, sy = wpt(c, bx, by)
        flip = T(15.4) <= t < T(17.98)
        im = mirrored("E114") if flip else sh("E114")
        put(cv, ("baker", flip), im, sx, sy, bs * z * ob((t - T(3.3)) / 0.45) * bump(t, T(17.98), 0.35, 0.05), ko, anchor="b")
    # ---- the cat at the door
    if t >= T(44.6):
        cx_, cy_, cs = CAT; sx, sy = wpt(c, cx_, cy_)
        put(cv, ("cat",), sh("E115"), sx, sy, cs * z * ob((t - T(44.6)) / 0.4), 1, anchor="b")
    # ---- lights out
    dark = cl((t - T(15.2)) / 0.35) * (1 - cl((t - T(17.98)) / 0.3))
    if dark > 0:
        cv.alpha_composite(Image.new("RGBA", (W, H), (8, 12, 30, int(200 * dark))))
        if T(16.0) <= t < T(16.9):   # something small dashes past the shelf…
            k = (t - T(16.0)) / 0.9; sx, sy = wpt(c, lerp(1400, 620, k), 600)
            put(cv, ("dash",), cat_dash(), sx, sy - 40 * abs(math.sin(k * 9)), 0.3 * z, 0.85, anchor="b")
    # ---- answer: cake big, glow on its old slot, count badges
    if T(33.86) <= t < T(35.6):
        put(cv, ("bigcake",), sh("P_cake"), CX, 600, 1.25 * ob((t - T(33.86)) / 0.4) * (1 - ic((t - T(35.2)) / 0.4)), 1)
    if T(35.6) <= t < T(39.5):
        sx, sy = wpt(c, *BEFORE["cake"])
        put(cv, ("gring",), glow_ring(), sx, sy - 55 * z, 0.62 * z * ob((t - T(35.6)) / 0.35) * bump(t, T(36.57), 0.4, 0.15), 1)
    if T(40.3) <= t < T(42.4):
        for i, k in enumerate(["croissant", "donut", "cinnamon", "cookie", "cupcake", "pretzel", "baguette"]):
            sx, sy = wpt(c, *AFTER[k])
            put(cv, ("nb", i + 1), num_badge(i + 1), sx, sy - 140 * IS * z * 1.9, ob((t - T(40.3) - 0.14 * i) / 0.3) * (1 - ic((t - T(42.1)) / 0.3)))
    if T(45.6) <= t < T(47.7):
        a = T(45.6); sx, sy = wpt(c, CAT[0], CAT[1])
        im = img("E115"); s_ = CAT[2] * z
        lx, ly = sx + (165 - im.width / 2) * s_, sy - 40 * s_ - (im.height - 240) * s_
        lens = (lx, ly, 120, 2.0, ob((t - a) / 0.3) * (1 - ic((t - (a + 1.85)) / 0.25)))

    # ---- title (white, like riddles 1 & 2)
    if t < T(2.9):
        put(cv, ("lvl3",), card(3, NAVY, 380), CX, 560, life(t, 0.0, T(2.9), 0.35, 0.35), rot=6 * math.sin(math.pi * cl(t / 0.5)))
    top(cv, "l3", "اللغز الثالث", 0.0, 1.3, 110)
    top(cv, "tt", "ماذا تغيّر؟", 1.4, T(2.9), 120, YEL, 200)
    # ---- HUD (same layout as riddles 1 & 2)
    if t >= 0.3:
        n = 3 if t >= T(50.0) else 2
        put(cv, ("hud", n), hud_score(n), 175, 70, ob((t - 0.3) / 0.3) * bump(t, T(50.0), 0.35, 0.25))
        nxt = t >= T(54.3)
        put(cv, ("T", "lvl", nxt), txt("لغز 4 من 10" if nxt else "لغز 3 من 10", 54, WHITE, NAVY, 32, 8, WHITE),
            1730, 72, ob((t - 0.3) / 0.35) * bump(t, T(54.3), 0.35, 0.2))
    # ---- story text
    top(cv, "bak", "مخبز العمّ حسن", T(3.0), T(4.6), 90)
    top(cv, "eight", "ثماني حلويات على الرفّ!", T(4.7), T(7.4), 84)
    top(cv, "look", "انظر إلى الرفّ جيّدًا…", T(7.61), T(9.2), 84)
    top(cv, "mem", "واحفظ كل قطعة!", T(9.36), T(10.9), 100, YEL, 185, True)
    top(cv, "5a", "معك 5 ثوانٍ…", T(11.11), T(12.5), 100, YEL, 185)
    top(cv, "go", "ابدأ!", T(12.6), CD1 + 0.05, 110, GRN, 185, True)
    if CD1 <= t < CD1 + 5:
        k = t - CD1; n = 5 - int(k); fr = 1 - (k - int(k))
        put(cv, ("ring", n, round(fr, 2)), ring_timer(max(1, n), fr), CX, 128,
            0.86 * ob(k / 0.3) * bump(t, CD1 + int(k), 0.25, 0.12) * (1 - ic((t - (CD1 + 4.75)) / 0.25)))
    top(cv, "end", "انتهى الوقت!", T(13.73), T(14.7), 100, RED, 185, True)
    top(cv, "turn", "العمّ حسن التفت إلى الفرن…", T(14.83), T(17.7), 80)
    top(cv, "back", "وعندما عاد…", T(17.98), T(19.0), 90)
    top(cv, "same", "كل شيء يبدو في مكانه…", T(19.1), T(21.0), 84)
    top(cv, "gone", "لكن قطعة واحدة اختفت!", T(21.19), T(23.5), 96, RED, 185, True)
    top(cv, "arr", "ورتّب الباقي حتى لا ترى الفراغ", T(23.61), T(27.2), 76)
    top(cv, "q", "ما القطعة التي اختفت؟", T(27.47), T(29.0), 96, YEL, 185, True)
    top(cv, "pause", "أوقف الفيديو وفكّر!", T(29.15), T(30.8), 90, WHITE, 120)
    top(cv, "5s", "معك 5 ثوانٍ!", T(30.91), CD2, 100, YEL, 120)
    if T(29.15) <= t < T(30.8):
        put(cv, ("pz",), mark("pause", 300), CX, 560, life(t, T(29.15), T(30.8)) * bump(t, T(29.8), 0.3, 0.08))
    if CD2 <= t < CD2 + 5:
        k = t - CD2; n = 5 - int(k); fr = 1 - (k - int(k))
        put(cv, ("ring", n, round(fr, 2)), ring_timer(max(1, n), fr), CX, 128,
            0.86 * ob(k / 0.3) * bump(t, CD2 + int(k), 0.25, 0.12) * (1 - ic((t - (CD2 + 4.75)) / 0.25)))
    top(cv, "ans", "الجواب…", T(32.98), T(33.7), 96, WHITE, 120)
    top(cv, "cake", "كعكة الفراولة!", T(33.86), T(35.0), 110, RED, 185, True)
    top(cv, "here", "كانت هنا!", T(35.15), T(36.45), 96)
    top(cv, "row", "في الصف العلوي…", T(36.57), T(37.5), 84)
    top(cv, "betw", "بين الكرواسون والدونات", T(37.65), T(39.4), 84)
    top(cv, "seven", "٧ قطع بدل ٨!", T(39.52), T(42.2), 100, YEL, 185, True)
    top(cv, "who", "ومن أخذها؟", T(42.46), T(43.4), 96)
    top(cv, "door", "انظر إلى الباب…", T(43.55), T(44.6), 84)
    top(cv, "catt", "القطّة!", T(44.74), T(45.5), 120, YEL, 185, True)
    top(cv, "cream", "وعلى شاربها كريمة الفراولة!", T(45.6), T(47.9), 84)
    top(cv, "if", "إذا أجبت صحيحًا…", T(48.02), T(49.25), 84)
    top(cv, "pt", "خذ نقطة!", T(49.37), T(50.4), 110, GRN, 185, True)
    if T(49.37) <= t < T(50.3):
        m = io((t - T(49.75)) / 0.5)
        put(cv, ("star",), star(), lerp(CX, 175, m), lerp(560, 70, m), ob((t - T(49.37)) / 0.3) * lerp(1, 0.4, m))
    top(cv, "n4", "واللغز الرابع…", T(50.5), T(51.6), 90)
    top(cv, "foot", "سنبحث عن آثار الأقدام!", T(51.76), T(54.2), 84)
    if t >= T(54.3):
        put(cv, ("T", "ready"), txt("استعد!", 120, RED), CX, 190, ob((t - T(54.3)) / 0.35))
        put(cv, ("lvl4",), card(4, RED, 380), CX, 590, ob((t - T(54.35)) / 0.4),
            rot=8 * math.sin(t * 9) * cl(1 - (t - T(54.7)) / 0.8) if t > T(54.6) else 0)

    tops(cv, t)

    if lens and lens[4] > 0.02:
        lx, ly, r, zz, o = lens; r *= o
        if r > 14:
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
rng = np.random.default_rng(9)
def tick():
    n = int(SR * 0.08); tt = np.arange(n) / SR
    return 0.5 * np.sin(2 * np.pi * 1800 * tt) * np.exp(-tt / 0.012) + 0.25 * np.sin(2 * np.pi * 900 * tt) * np.exp(-tt / 0.02)
def swish(): return 0.8 * sfx.whoosh(0.3)
def stampfx(): return 1.2 * sfx.thud()
sfx.FX.update(tick=tick, swish=swish, stamp=stampfx)

EVENTS = [(0.05, "popB", .8), (1.4, "whooshS", .6), (T(2.6), "whooshD", .5), (T(3.3), "popB", .6)] + [
    (T(4.70) + 0.12 * i, "pop", .55) for i in range(8)] + [
    (T(7.61), "whoosh", .5), (T(9.36), "ding", .4), (T(12.6), "popB", .7)] + [
    (CD1 + i, "tick", .9) for i in range(5)] + [
    (T(13.73), "wrong", .6), (T(14.83), "whoosh", .5), (T(15.2), "whooshD", .7), (T(15.3), "rumble", .5),
    (T(16.0), "whooshS", .6), (T(17.98), "ding", .5), (T(19.1), "whoosh", .5), (T(21.19), "boing", .7),
    (T(27.47), "drum", .5), (T(29.15), "boing", .6), (T(30.91), "popS", .6)] + [
    (CD2 + i, "tick", .9) for i in range(5)] + [
    (T(32.98), "rattle", .5), (T(33.86), "drum", .9), (T(33.86), "right", .7), (T(35.15), "whooshS", .6),
    (T(35.6), "popB", .6), (T(37.65), "popS", .5), (T(38.15), "popS", .5), (T(39.52), "whooshS", .6)] + [
    (T(40.3) + 0.14 * i, "pop", .5) for i in range(7)] + [
    (T(43.55), "whoosh", .6), (T(44.6), "boing", .8), (T(45.6), "whooshS", .5),
    (T(48.02), "whoosh", .5), (T(49.37), "right", .8), (T(49.37), "popB", .6), (T(50.0), "coin", .9),
    (T(50.5), "whooshS", .5), (T(54.3), "drum", .9), (T(54.35), "popB", .8)]

if __name__ == "__main__":
    if len(sys.argv) == 3:
        a, b = float(sys.argv[1]), float(sys.argv[2])
        for tt in np.arange(a, b, 0.5): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    render("out/long3_raw.mp4")
    sfx.build(EVENTS, END, "out/Riddle3_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/long3_raw.mp4", "-i", "audio/voice_edit.mp3",
                    "-i", "out/Riddle3_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Riddle3_Bakery_preview.mp4"])
