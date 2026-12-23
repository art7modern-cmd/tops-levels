"""Long-format riddle sample, 1920x1080: intro + riddle 1 «كعكة العيد». Synced to audio/voice_edit.mp3
(the original voice with a 5 s silence inserted at 47.8 s for the countdown).
Run from /home/claude/long1:  python3 tools/long1.py [t0 t1]  (stills for a range)"""
import sys, os, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import scipy.signal as ss

W, H, FPS = 1920, 1080, 30
NAVY = (20, 35, 74); WHITE = (255, 255, 255)
YEL = (255, 201, 40); BLU = (52, 120, 230); RED = (232, 62, 62); GRN = (40, 175, 90)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "Omnes.ttf")
TOPS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tops")
END = 74.0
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
    """scale-in with overshoot at a, shrink out before b"""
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
    p = f"cut/{name}.png" if os.path.exists(f"cut/{name}.png") else f"{TOPS}/{name}.png"
    return Image.open(p).convert("RGBA")
@functools.lru_cache(None)
def sh(name): return with_shadow(img(name))
@functools.lru_cache(None)
def sil(name):
    im = img(name); s = Image.new("RGBA", im.size, (38, 52, 96, 255)); s.putalpha(im.getchannel("A"))
    return with_shadow(s)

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

def words_rtl(cv, t, words, x0, y, gap=26):
    """words: (t_in, text, size, fill) laid right-to-left, centred on x0"""
    ims = [txt(w, sz, f, None, 8, 14) for _, w, sz, f in words]
    P = 76
    total = sum(i.width - P for i in ims) + gap * (len(ims) - 1)
    x = x0 + total / 2
    for (a, w, sz, f), im in zip(words, ims):
        put(cv, ("W", w, sz, f), im, x - (im.width - P) / 2, y, ob((t - a) / 0.35))
        x -= (im.width - P) + gap

# ---- drawn kit ----
@functools.lru_cache(None)
def card(n, col=NAVY, D=150):
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, D - 5, D - 5), radius=30, fill=col, outline=WHITE, width=7)
    d.text((D / 2, D / 2 + 4), str(n), font=font(int(D * 0.5)), fill=WHITE, anchor="mm", stroke_width=6, stroke_fill=NAVY)
    return with_shadow(im, 10, 10, 0.25, 30)

def diff_col(i):  # 0..9 green -> yellow -> red
    k = i / 9
    return tuple(int(v) for v in ((lerp(46, 255, k * 2), lerp(190, 201, k * 2), lerp(90, 40, k * 2)) if k < .5 else
                                   (255, lerp(201, 62, (k - .5) * 2), lerp(40, 62, (k - .5) * 2))))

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
def badge(text, col, iconname):
    icon = lens_icon() if iconname == "lens" else crown()
    t = txt(text, 64, WHITE, None, 10, 8, shadow=False)
    w, h = max(400, t.width + 80), 330
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=46, fill=col, outline=NAVY, width=9)
    ic_ = icon.resize((150, int(icon.height * 150 / icon.width)), Image.LANCZOS)
    im.alpha_composite(ic_, (int(w / 2 - ic_.width / 2), 30))
    im.alpha_composite(t, (int(w / 2 - t.width / 2), h - t.height - 22))
    return with_shadow(im)

@functools.lru_cache(None)
def crown():
    im = Image.new("RGBA", (300, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(20, 200), (35, 60), (95, 130), (150, 25), (205, 130), (265, 60), (280, 200)]
    d.polygon(pts, fill=YEL); d.line(pts + [pts[0]], fill=NAVY, width=10, joint="curve")
    d.rectangle((24, 175, 276, 205), fill=(240, 170, 20), outline=NAVY, width=8)
    for x, y in [(35, 60), (150, 25), (265, 60)]: d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=WHITE, outline=NAVY, width=7)
    return im

@functools.lru_cache(None)
def lens_icon():
    im = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(190, 190), (280, 280)], fill=NAVY, width=44); d.line([(195, 195), (275, 275)], fill=(150, 90, 50), width=28)
    d.ellipse((20, 20, 210, 210), fill=(210, 235, 255), outline=NAVY, width=18)
    d.ellipse((55, 55, 95, 95), fill=WHITE)
    return im

@functools.lru_cache(None)
def table():
    w, h = 900, 300
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for x in (110, w - 150):
        d.rounded_rectangle((x, 60, x + 40, h - 6), radius=10, fill=(150, 95, 55), outline=NAVY, width=7)
    d.rounded_rectangle((6, 6, w - 6, 80), radius=22, fill=(196, 130, 75), outline=NAVY, width=8)
    d.line([(40, 48), (w - 40, 48)], fill=(170, 110, 60), width=6)
    return with_shadow(im)

@functools.lru_cache(None)
def clock_face():
    D = 230; im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((6, 6, D - 6, D - 6), fill=WHITE, outline=NAVY, width=14)
    for i in range(12):
        a = i * math.pi / 6; r0, r1 = D * 0.36, D * 0.42
        d.line([(D / 2 + r0 * math.cos(a), D / 2 + r0 * math.sin(a)), (D / 2 + r1 * math.cos(a), D / 2 + r1 * math.sin(a))], fill=NAVY, width=7)
    return im

def clock(t, a):
    im = clock_face().copy(); d = ImageDraw.Draw(im); D = im.width; c = D / 2
    ang = -math.pi / 2 + 2 * math.pi * 1.0 * io((t - a) / 1.8)
    d.line([(c, c), (c + D * 0.30 * math.cos(ang), c + D * 0.30 * math.sin(ang))], fill=RED, width=10)
    d.line([(c, c), (c, c - D * 0.2)], fill=NAVY, width=12); d.ellipse((c - 14, c - 14, c + 14, c + 14), fill=NAVY)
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
def mark(kind, D=220):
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
def wall():
    x0, y0, x1, y1 = 560, 232, 1880, 1000
    im = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), radius=36, fill=(230, 237, 249), outline=NAVY, width=8)
    for i, yy in enumerate(range(90, y1 - y0 - 20, 80)):
        d.line([(70, yy), (x1 - x0 - 30, yy)], fill=(180, 194, 222), width=4 if i % 2 else 7)
        if i % 2 == 0:
            d.text((40, yy), str(200 - i * 10), font=font(28), fill=(120, 136, 172), anchor="mm")
    return im

@functools.lru_cache(None)
def kitchen(): return Image.open("cut/I13.jpg").convert("RGBA")

# ---- house map (B14, cut px) + round head tokens
MAPC, MAPS = (1220, 615), 700 / 686
def MP(px, py): return MAPC[0] + (px - 448) * MAPS, MAPC[1] + (py - 343) * MAPS
def msrc(x, y): return (x - 237, y - 44)
@functools.lru_cache(None)
def map_panel():
    x0, y0, x1, y1 = 575, 222, 1865, 1050
    im = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), radius=36, fill=(236, 242, 252), outline=NAVY, width=8)
    m = img("B14"); m2 = with_shadow(m.resize((int(m.width * MAPS), int(m.height * MAPS)), Image.LANCZOS), 14, 12, 0.25, 30)
    im.alpha_composite(m2, (int(MAPC[0] - m2.width / 2 - x0), int(MAPC[1] - m2.height / 2 - y0)))
    return im
HEAD = {"Y": ("E104", YEL, (232, 223), 430), "B": ("E105", BLU, (200, 211), 400), "R": ("E106", RED, (286, 238), 560)}
@functools.lru_cache(None)
def token(k, D=200):
    name, col, (hx, hy), hw = HEAD[k]
    ch = img(name); s = (D * 0.80) / hw
    c = ch.resize((int(ch.width * s), int(ch.height * s)), Image.LANCZOS)
    inner = Image.new("RGBA", (D, D), tuple(int(lerp(v, 255, 0.72)) for v in col) + (255,))
    inner.alpha_composite(c, (int(D / 2 - hx * s), int(D * 0.55 - hy * s)))
    m = Image.new("L", (D, D), 0); ImageDraw.Draw(m).ellipse((0, 0, D - 1, D - 1), fill=255)
    out = Image.new("RGBA", (D + 30, D + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    d.ellipse((0, 0, D + 29, D + 29), fill=NAVY); d.ellipse((5, 5, D + 24, D + 24), fill=WHITE); d.ellipse((10, 10, D + 19, D + 19), fill=col)
    inn = inner.resize((D - 20, D - 20), Image.LANCZOS); inn.putalpha(m.resize((D - 20, D - 20), Image.LANCZOS))
    out.alpha_composite(inn, (25, 25)); return with_shadow(out, 10, 10, 0.25, 30)
MAPI = [(30.11, 33.12), (34.39, 36.49), (37.74, 41.11), (59.91, 61.92)]
def map_on(t):
    v = 0.0
    for a, b in MAPI:
        if a - 0.05 <= t <= b: v = max(v, min(cl((t - a + 0.05) / 0.2), cl((b - t) / 0.2)))
    return v
DOOR = msrc(690, 535)
SPOT = {"Y": (msrc(480, 630), 30.11, "الحديقة", msrc(600, 640)), "B": (msrc(905, 175), 34.39, "غرفة الرسم", msrc(990, 225)),
        "R": (msrc(400, 205), 37.74, "غرفة النوم", msrc(420, 275))}
PATH = [msrc(*p) for p in [(400, 215), (470, 285), (520, 330), (600, 420), (690, 400), (690, 330), (630, 280)]]
def path_pts(step=34):
    out = []; acc = 0
    for (x0, y0), (x1, y1) in zip(PATH, PATH[1:]):
        L = math.hypot(x1 - x0, y1 - y0); n = 0
        while acc + n * step < L:
            k = (acc + n * step) / L; out.append((lerp(x0, x1, k), lerp(y0, y1, k), math.atan2(y1 - y0, x1 - x0))); n += 1
        acc = acc + n * step - L
    return out
FOOT = path_pts()
@functools.lru_cache(None)
def foot():
    im = Image.new("RGBA", (40, 56), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((6, 14, 34, 54), fill=NAVY + (240,)); d.ellipse((10, 2, 30, 16), fill=NAVY + (240,)); return im

def draw_map(cv, t, mo):
    put(cv, ("mpanel",), map_panel(), 1220, 636, 1, mo)
    for k in "YBR":
        (tx, ty), a, lab, (lx, ly) = SPOT[k]
        if t < a: continue
        m = io((t - a) / 0.8)
        x, y = MP(lerp(DOOR[0], tx, m), lerp(DOOR[1], ty, m))
        hop = abs(math.sin(m * math.pi * 4)) * 14 * (1 - m)
        active = any(p <= t < q for p, q in MAPI[:3] if p == a)
        o = mo * (1 if active or t >= 59.9 and k == "R" else 0.55)
        if k == "R" and t >= 59.91:  # red walks his footprints to the kitchen
            f = io((t - 60.1) / 1.4); i = min(len(FOOT) - 1, int(f * (len(FOOT) - 1)))
            x, y = MP(FOOT[i][0], FOOT[i][1])
        put(cv, ("lab", lab), txt(lab, 40, WHITE, NAVY, 22, 6, WHITE), *MP(lx, ly), ob((t - a - 0.5) / 0.3) * mo)
        put(cv, ("tok", k), token(k), x, y - hop, 0.62 * bump(t, a + 0.8, 0.3, 0.15), o)
    if t >= 59.91:
        f = io((t - 60.1) / 1.4); n = int(f * len(FOOT))
        for j, (fx, fy, ang) in enumerate(FOOT[:n]):
            side = 9 if j % 2 else -9
            x, y = MP(fx - math.sin(ang) * side, fy + math.cos(ang) * side)
            put(cv, ("foot", round(math.degrees(ang) / 15)), foot(), x, y, 0.75, mo, rot=-math.degrees(ang) - 90 + 0)
        put(cv, ("lab", "المطبخ"), txt("المطبخ", 40, WHITE, NAVY, 22, 6, WHITE), *MP(*msrc(770, 330)), ob((t - 60.0) / 0.3) * mo)
        if t >= 61.4:
            put(cv, "E103s", sh("E103"), *MP(*msrc(700, 228)), 0.16 * ob((t - 61.4) / 0.3), mo)

# ---------------------------------------------------------------- suspects (lineup)
SUS = {  # name, colour, x in lineup, clue points (cut px)
    "Y": ("E104", YEL, 1600), "B": ("E105", BLU, 1210), "R": ("E106", RED, 800),
}
LH = 640                    # suspect height on the wall
LB = 965                    # their feet
def sus_state(k, t):
    """x, bottom, height, opacity, silhouette-mix"""
    name, col, x = SUS[k]
    i = "YBR".index(k)
    if t < 26.18 or t > 73.5: return None
    a = 26.30 + 0.22 * i
    s = ob((t - a) / 0.4)
    h = LH * s; o = 1.0; xs = x; bot = LB
    silm = 1 - cl((t - 27.59 - 0.12 * i) / 0.35)
    # speaking spotlight
    spk = {"Y": (28.83, 33.12), "B": (33.12, 36.49), "R": (36.49, 41.11)}
    if 28.83 <= t < 41.11:
        p, q = spk[k]
        if p <= t < q: h *= 1 + 0.10 * io((t - p) / 0.3) - 0.10 * io((t - q + 0.3) / 0.3)
        else: o = 0.45
    if 47.8 <= t < 52.8:
        h *= 1 + 0.03 * math.sin(t * 3 + i)
    # answer: red to the centre, then blue
    if t >= 53.35:
        if k == "R":
            m = io((t - 54.27) / 0.55)
            xs = lerp(x, 1180, m); h = lerp(LH, 820, m); bot = lerp(LB, 1040, m)
            if t >= 61.92:
                e = io((t - 61.92) / 0.5); xs = lerp(1180, 1650, e); h = lerp(820, 560, e); o = lerp(1, 0.5, e)
            if t >= 68.0:
                e = io((t - 68.0) / 0.5); o = 0.5 * (1 - e)
        elif k == "B":
            e1 = io((t - 54.27) / 0.4)
            o = 1 - e1
            if t >= 61.92:
                e = io((t - 61.92) / 0.55); o = e; xs = 1080; h = lerp(560, 820, e); bot = 1040
            if t >= 68.0:
                o = 1 - io((t - 68.0) / 0.5)
        else:
            o = 1 - io((t - 54.27) / 0.4)
    return xs, bot, h, o, silm

def sus_point(k, t, px, py):
    """screen position of a point (cut px) on a suspect"""
    st = sus_state(k, t); name = SUS[k][0]; im = img(name)
    xs, bot, h, o, _ = st; s = h / im.height
    return xs + (px - im.width / 2) * s, bot - (im.height - py) * s, s

# ---------------------------------------------------------------- Tops host
POSES = [(0, "T02"), (3.52, "T10"), (6.12, "T12"), (8.07, "T28"), (12.90, "T55"), (15.52, "T08"),
         (22.48, "T29"), (26.18, "T22"), (44.48, "T28"), (53.35, "T13"), (55.20, "T22"),
         (61.92, "T27"), (68.19, "T46"), (70.37, "T14"), (71.46, "T55")]
def tops(cv, t):
    pose, a = POSES[0][1], 0
    for tt, p in POSES:
        if t >= tt: pose, a = p, tt
    im = img(pose); h = 760 * bump(t, a, 0.25, 0.06)
    if t < 0.5: h *= ob(t / 0.45)
    s = h / im.height
    put(cv, ("tops", pose), sh(pose), 290, 1075 + 40 * s + 3 * math.sin(t * 2.5), s, 1, anchor="b")

# ---------------------------------------------------------------- frame
CX = 1190   # centre of the stage right of Tops
def frame(t):
    cv = Image.new("RGBA", (W, H), WHITE + (255,))
    lens = None
    ko = cl((t - 18.15) / 0.45) * (1 - cl((t - 26.18) / 0.4))
    if ko > 0:
        z = 1.0 + 0.05 * cl((t - 18.15) / 8)
        put(cv, ("kit",), kitchen(), 960, 540, round(z, 3), ko)

    # ---- intro: 10 riddles, harder each time
    if 0.96 <= t < 6.6:
        for i in range(10):
            a = 1.0 + 0.13 * i
            # grid (2 rows x 5, RTL) -> staircase
            gx = CX + 460 - (i % 5) * 230; gy = 450 + (i // 5) * 240
            sx = CX + 560 - i * 126; sy = 860 - i * 62
            m = io((t - 3.52 - 0.04 * i) / 0.6)
            x, y = lerp(gx, sx, m), lerp(gy, sy, m)
            s = ob((t - a) / 0.35) * lerp(1, 0.78, m) * (1 - ic((t - 6.2) / 0.35))
            col = NAVY if m < 0.5 else diff_col(i)
            put(cv, ("card", i, col), card(i + 1, col, 200), x, y, s)
        put(cv, ("T", "10"), txt("10 ألغاز!", 120, YEL), CX, 170, life(t, 0.96, 3.5))
        put(cv, ("T", "hard"), txt("كل لغز أصعب!", 110, WHITE), CX, 170, life(t, 3.52, 6.1))
    if 6.12 <= t < 8.0:
        put(cv, ("T", "ans"), txt("أجب…", 120, WHITE), CX, 200, life(t, 6.12, 8.0))
        put(cv, ("T", "pts"), txt("واحسب نقاطك!", 110, YEL), CX, 340, life(t, 6.79, 8.0))
        m = io((t - 7.45) / 0.5)
        put(cv, ("star",), star(), lerp(CX, 160, m), lerp(640, 70, m), ob((t - 6.79) / 0.4) * lerp(1.5, 0.4, m) * (1 if t < 7.9 else 0))
    if 8.07 <= t < 12.85:
        put(cv, ("T", "end"), txt("في النهاية…", 96, WHITE), CX, 170, life(t, 8.07, 12.85))
        put(cv, ("bdg", 1), badge("محقق مبتدئ", (170, 190, 225), "lens"), CX + 330, 560, 1.25 * life(t, 9.59, 12.85) * (0.92 if t > 11.45 else 1))
        put(cv, ("T", "or"), txt("أم", 90, WHITE), CX, 560, life(t, 11.30, 12.85))
        put(cv, ("bdg", 2), badge("شارلوك", YEL, "crown"), CX - 330, 560, 1.25 * life(t, 11.45, 12.85) * bump(t, 11.8, 0.4, 0.08),
            rot=4 * math.sin(t * 4) if t > 11.45 else 0)
        if t > 11.6:
            for i in range(5):
                a = t * 1.5 + i * 1.256
                put(cv, ("spk",), sparkle(), CX - 300 + math.cos(a) * 320, 560 + math.sin(a) * 250, 0.6 * ob((t - 11.6 - 0.06 * i) / 0.3))

    # ---- riddle 1 title card
    if 12.90 <= t < 14.6:
        s = life(t, 12.90, 14.55)
        put(cv, ("lvl1",), card(1, NAVY, 380), CX, 560, s, rot=6 * math.sin(math.pi * cl((t - 12.9) / 0.5)))
        put(cv, ("T", "l1"), txt("اللغز الأول", 110, WHITE), CX, 200, life(t, 12.9, 14.55))
    # HUD
    if t >= 7.9:
        n = 1 if t >= 69.75 else 0
        put(cv, ("hud", n), hud_score(n), 175, 70, ob((t - 7.9) / 0.3) * bump(t, 69.75, 0.35, 0.25))
    if t >= 14.4:
        put(cv, ("T", "lvl"), txt("لغز 1 من 10" if t < 71.46 else "لغز 2 من 10", 54, WHITE, NAVY, 32, 8, WHITE), 1730, 72,
            ob((t - 14.4) / 0.35) * bump(t, 71.46, 0.35, 0.2))

    # ---- the cake story
    if 14.19 <= t < 26.6:
        out = 1 - ic((t - 26.18) / 0.4)
        put(cv, ("T", "cake"), txt("كعكة العيد!", 120, YEL), CX, 190, life(t, 14.19, 15.45))
        put(cv, ("T", "made"), txt("كعكة شوكولاتة للعيد", 84, WHITE), CX, 180, life(t, 15.52, 18.1))
        put(cv, ("T", "kit"), txt("على طاولة المطبخ", 84, WHITE), CX, 180, life(t, 18.15, 20.37))
        put(cv, ("T", "10m"), txt("عشر دقائق فقط…", 90, WHITE), CX, 180, life(t, 20.42, 22.43))
        put(cv, ("T", "back"), txt("وعندما عادت…", 90, WHITE), CX, 180, life(t, 22.48, 23.62))
        put(cv, ("T", "miss"), txt("قطعة ناقصة!", 120, RED), CX, 185, life(t, 23.67, 26.18) * bump(t, 23.67, 0.4, 0.1))
        # table
        mv = io((t - 18.15) / 0.5)
        cx_, cy = lerp(CX - 60, 956, mv), lerp(560, 613, mv)
        k0 = lerp(0.78, 0.62, mv)
        cs = ob((t - 14.19) / 0.45) * k0 * out
        if t < 23.67: put(cv, "E102", sh("E102"), cx_, cy, cs * (1 + 0.015 * math.sin(t * 3)))
        else:
            put(cv, "E103", sh("E103"), cx_, cy, cs * bump(t, 23.67, 0.3, 0.08) * (1 + 0.015 * math.sin(t * 3)))
            # red circle on the gap
            gx, gy = cx_ + (650 - 426) * k0, cy + (300 - 317) * k0
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            r = 150 * ob((t - 24.0) / 0.4) * out
            if r > 2: d.ellipse((gx - r, gy - r * 0.8, gx + r, gy + r * 0.8), outline=RED + (255,), width=12)
            cv.alpha_composite(lay)
        if 23.67 <= t < 24.5:  # poof where the slice went
            p = oc((t - 23.67) / 0.6)
            for i in range(7):
                a = i * 0.9
                put(cv, ("puff",), puff(), cx_ + 140 + math.cos(a) * 160 * p, cy - 40 + math.sin(a) * 110 * p, 0.6 + 0.5 * p, 1 - cl((t - 24.1) / 0.4))
        if 15.52 <= t < 18.15:
            for i in range(6):
                a = t * 1.2 + i * 1.047
                put(cv, ("spk",), sparkle(), cx_ + math.cos(a) * 380, cy + math.sin(a) * 250, 0.7 * ob((t - 15.6 - 0.07 * i) / 0.3))
        # clock: 10 minutes
        if 20.42 <= t < 22.48:
            s = life(t, 20.42, 22.48)
            put(cv, ("clock", round(t * 30)), clock(t, 20.6), 900, 300, 0.8 * s)
            n = int(round(10 * io((t - 20.6) / 1.6)))
            put(cv, ("cnt", n), txt(f"{n} د", 64, YEL), 1060, 300, s)
        # mum
        if t >= 22.48:
            m = io((t - 22.48) / 0.5)
            x = lerp(2150, 1690, m) + (8 * math.sin(t * 40) if 23.67 <= t < 24.3 else 0)
            put(cv, "E107", sh("E107"), x, 1060, 600 / img("E107").height * out, 1, anchor="b")
            if t >= 23.8:
                put(cv, ("T", "!!"), txt("!", 130, RED), x + 180, 380, ob((t - 23.8) / 0.3) * out, rot=-12)

    # ---- lineup wall
    if 26.18 <= t < 73.6:
        wm = io((t - 26.18) / 0.5)
        wo = 1 - io((t - 53.35) / 0.5)
        if wo > 0.01: put(cv, ("wall",), wall(), lerp(2600, 1220, wm), 616, 1, wo)
        if 26.18 <= t < 28.8:
            put(cv, ("T", "3"), txt("في البيت ثلاثة…", 90, WHITE), CX, 120, life(t, 26.18, 27.55))
            put(cv, ("T", "close"), txt("لنرَهم عن قرب!", 90, YEL), CX, 120, life(t, 27.59, 28.78))
        order = ["Y", "B", "R"]
        if t >= 53.35: order = ["Y", "R", "B"] if t >= 61.92 else ["Y", "B", "R"]
        for k in order:
            st = sus_state(k, t)
            if not st: continue
            xs, bot, h, o, silm = st
            name, col, _ = SUS[k]
            s = h / img(name).height
            if silm < 1: put(cv, name, sh(name), xs, bot + 40 * s, s, o * (1 - silm) if silm > 0 else o, anchor="b")
            if silm > 0: put(cv, ("sil", name), sil(name), xs, bot + 40 * s, s, o * silm, anchor="b")
            # number placard
            if t < 53.35:
                i = "YBR".index(k)
                put(cv, ("plc", k), txt(str(i + 1), 54, WHITE, col, 26, 4), xs, 975, ob((t - 26.4 - 0.2 * i) / 0.3) * wo * (0.5 + 0.5 * o))
        mo = map_on(t)
        if mo > 0: draw_map(cv, t, mo)
        # alibis
        for k, a, b, name, col, quote in [("Y", 28.83, 33.08, "الأصفر", YEL, "كنت في الخارج ألعب الكرة طوال الوقت"),
                                          ("B", 33.12, 36.45, "الأزرق", BLU, "كنت في غرفتي أرسم لوحة"),
                                          ("R", 36.49, 41.05, "الأحمر", RED, "كنت نائمًا، ولم أنهض من سريري أبدًا")]:
            if a <= t < b:
                words_rtl(cv, t, [(a, name, 84, col), (a + 0.25, "يقول:", 72, WHITE)], CX, 70)
                qa = {"Y": 30.11, "B": 34.39, "R": 37.74}[k]
                put(cv, ("q", k), txt(quote, 54, WHITE, col, 34, 8), CX, 168, ob((t - qa) / 0.35))
        put(cv, ("T", "look"), txt("ركّز جيدًا في الصور…", 84, WHITE), CX, 120, life(t, 41.11, 42.75))
        put(cv, ("T", "liar"), txt("واحد منهم يكذب!", 96, YEL), CX, 120, life(t, 42.80, 44.43))
        if 42.8 <= t < 44.45:
            for i, k in enumerate("YBR"):
                xs, bot, h, o, _ = sus_state(k, t)
                put(cv, ("qq",), txt("؟", 110, RED), xs, bot - h - 10, ob((t - 42.95 - 0.12 * i) / 0.3) * (1 - ic((t - 44.2) / 0.25)), rot=12 * math.sin(t * 12 + i))
        if 41.11 <= t < 44.4:  # lens sweeps over the three
            p = io((t - 41.3) / 2.9)
            lx = lerp(1640, 740, p); ly = 560 + 140 * math.sin(p * math.pi * 3)
            lens = (lx, ly, 120, 2.0, ob((t - 41.11) / 0.3) * (1 - ic((t - 44.1) / 0.3)))
        # pause + countdown
        put(cv, ("T", "pause"), txt("أوقف الفيديو وفكّر!", 90, WHITE), CX, 120, life(t, 44.48, 46.05))
        put(cv, ("T", "5s"), txt("معك 5 ثوانٍ!", 100, YEL), CX, 120, life(t, 46.09, 47.75))
        if 44.48 <= t < 46.05:
            put(cv, ("pz",), mark("pause", 300), CX, 560, life(t, 44.48, 46.05) * bump(t, 45.2, 0.3, 0.08))
        if 47.8 <= t < 52.85:
            k = (t - 47.8); n = 5 - int(k); fr = 1 - (k - int(k))
            put(cv, ("ring", n, round(fr, 2)), ring_timer(max(1, n), fr), CX, 128, 0.86 * ob((t - 47.8) / 0.3) * bump(t, 47.8 + int(k), 0.25, 0.12) * (1 - ic((t - 52.6) / 0.25)))
        # answer
        put(cv, ("T", "ansr"), txt("الجواب…", 96, WHITE), CX, 120, life(t, 53.35, 54.22))
        if 54.27 <= t < 61.9:
            put(cv, ("T", "red"), txt("الأحمر!", 120, RED), 1610, 330, life(t, 54.27, 59.85) * bump(t, 54.27, 0.4, 0.1))
            put(cv, ("stamp",), stamp("الكذّاب"), 1610, 520, life(t, 54.6, 59.85), rot=-10)
        if 55.20 <= t < 59.95:
            ch = (326, 428); cr = (336, 598)
            m = io((t - 57.72) / 0.6)
            px, py = lerp(ch[0], cr[0], m), lerp(ch[1], cr[1], m)
            x, y, s = sus_point("R", t, px, py)
            lens = (x, y, 150, 2.2, ob((t - 55.2) / 0.35) * (1 - ic((t - 59.6) / 0.3)))
            put(cv, ("T", "choc"), txt("شوكولاتة!", 70, WHITE, (120, 70, 40), 30, 6), x - 400, y - 40, life(t, 56.47, 57.7))
            put(cv, ("T", "crumb"), txt("فتات كعك!", 70, WHITE, (120, 70, 40), 30, 6), x - 400, y, life(t, 57.9, 59.85))
        put(cv, ("T", "slp"), txt("نائم؟", 100, WHITE), CX, 120, life(t, 59.91, 60.58))
        put(cv, ("T", "no"), txt("بالتأكيد لا!", 100, RED), CX, 120, life(t, 60.62, 61.88))
        # blue: it's paint
        if 61.92 <= t < 68.1:
            put(cv, ("T", "blue"), txt("والأزرق؟", 100, BLU), CX, 120, life(t, 61.92, 62.75))
            put(cv, ("T", "notc"), txt("ليست شوكولاتة…", 90, WHITE), CX, 120, life(t, 62.79, 64.3))
            put(cv, ("T", "paint"), txt("إنها ألوان رسم!", 100, YEL), CX, 120, life(t, 64.34, 68.1))
            if t >= 62.6:
                a = (138, 511); b = (338, 541)
                m = io((t - 65.91) / 0.7)
                x, y, s = sus_point("B", t, lerp(a[0], b[0], m), lerp(a[1], b[1], m))
                lens = (x, y, 150, 2.2, ob((t - 62.6) / 0.35) * (1 - ic((t - 67.8) / 0.3)))
                if t >= 66.4:
                    for i, c in enumerate((RED, BLU, YEL)):
                        put(cv, ("dot", c), sparkle(c), x + 230 + i * 70, y - 200 + 30 * math.sin(t * 5 + i), 0.7 * ob((t - 66.5 - 0.12 * i) / 0.3) * (1 - ic((t - 67.8) / 0.3)))
    # ---- point + next riddle
    if 68.19 <= t < 71.4:
        put(cv, ("ok",), mark("ok", 300), CX, 520, life(t, 68.19, 71.4))
        put(cv, ("T", "right"), txt("إذا أجبت صحيحًا…", 90, WHITE), CX, 200, life(t, 68.19, 69.48))
        put(cv, ("T", "pt"), txt("خذ نقطة!", 120, YEL), CX, 200, life(t, 69.52, 71.4))
        if 69.52 <= t < 69.8:
            m = io((t - 69.52) / 0.28)
            put(cv, ("star",), star(), lerp(CX, 120, m), lerp(800, 70, m), lerp(1, 0.45, m))
    if 69.0 <= t < 69.55:
        put(cv, ("star",), star(), CX, 800, ob((t - 69.0) / 0.3))
    if t >= 70.37:
        put(cv, ("T", "cont"), txt("وتابع معي…", 90, WHITE), CX, 200, life(t, 70.37, 71.42))
        put(cv, ("T", "harder"), txt("اللغز الثاني أصعب!", 110, RED), CX, 200, ob((t - 71.46) / 0.35))
        if t >= 71.46:
            put(cv, ("lvl2",), card(2, RED, 380), CX, 590, ob((t - 71.46) / 0.4), rot=8 * math.sin(t * 9) * cl(1 - (t - 72.2) / 0.8) if t > 71.8 else 0)

    tops(cv, t)

    # ---- magnifying lens (real zoom of the frame underneath)
    if lens and lens[4] > 0.02:
        lx, ly, r, z, o = lens; r *= o
        if r > 6:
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
rng = np.random.default_rng(5)
def tick():
    n = int(SR * 0.08); t = np.arange(n) / SR
    return 0.5 * np.sin(2 * np.pi * 1800 * t) * np.exp(-t / 0.012) + 0.25 * np.sin(2 * np.pi * 900 * t) * np.exp(-t / 0.02)
def roll(dur=0.9):
    n = int(SR * dur); t = np.arange(n) / SR
    x = ss.lfilter(*ss.butter(2, 300, fs=SR), rng.normal(0, 1, n)) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 24 * t)))
    return 0.9 * x / np.abs(x).max() * (t / dur) ** 1.2
def stampfx(): return 1.2 * sfx.thud()
def swish(): return 0.8 * sfx.whoosh(0.3)
sfx.FX.update(tick=tick, roll=roll, stamp=stampfx, swish=swish)

EVENTS = [(0.05, "popB", .8)] + [(1.0 + 0.13 * i, "pop", .6) for i in range(10)] + [
    (3.52, "rise", .9), (6.12, "whooshS", .6), (6.79, "coin", .7), (7.45, "whooshS", .6), (7.9, "popS", .7),
    (8.07, "whooshS", .5), (9.59, "popB", .8), (11.45, "popB", .8), (11.6, "ding", .5),
    (12.90, "drum", .9), (12.95, "whoosh", .7), (14.19, "popB", .9), (14.4, "popS", .6),
    (15.6, "ding", .35), (18.15, "whooshD", .6), (18.5, "rumble", .5), (20.42, "popB", .7), (20.6, "rattle", .5),
    (22.48, "whoosh", .7), (23.67, "boing", .8), (23.7, "whooshS", .8), (24.0, "wrong", .7),
    (26.18, "whoosh", .9)] + [(26.30 + 0.22 * i, "popB", .8) for i in range(3)] + [
    (27.59, "ding", .45), (28.83, "popS", .7), (30.11, "pop", .6), (33.12, "popS", .7), (34.39, "pop", .6),
    (36.49, "popS", .7), (37.74, "pop", .6), (41.11, "swish", .7), (42.95, "rattle", .6),
    (44.48, "popB", .8), (46.09, "popS", .7)] + [(47.8 + i, "tick", .9) for i in range(5)] + [
    (52.6, "roll", .8), (53.35, "drum", .9), (54.27, "right", .7), (54.6, "stamp", .9),
    (55.2, "swish", .6), (56.47, "popS", .7), (57.72, "swish", .5), (57.9, "popS", .7), (59.91, "boing", .6),
    (60.62, "wrong", .7), (61.92, "whoosh", .7), (62.6, "swish", .5), (64.34, "popS", .7), (65.91, "swish", .5)] + [
    (66.5 + 0.12 * i, "pop", .6) for i in range(3)] + [
    (68.19, "right", .8), (69.0, "popB", .7), (69.52, "whooshS", .7), (69.75, "coin", .9),
    (70.37, "whooshS", .5), (71.46, "drum", .9), (71.5, "popB", .8),
    (30.11, "whooshS", .6), (34.39, "whooshS", .6), (37.74, "whooshS", .6), (59.91, "whooshS", .6),
    (30.95, "popB", .6), (35.2, "popB", .6), (38.55, "popB", .6), (61.45, "coin", .5)] + [
    (60.1 + 1.4 * k / 12, "click", .35) for k in range(12)]

if __name__ == "__main__":
    if len(sys.argv) == 3:
        a, b = float(sys.argv[1]), float(sys.argv[2])
        for tt in np.arange(a, b, 0.5): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    render("out/long1_raw.mp4")
    sfx.build(EVENTS, END, "out/Riddle1_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/long1_raw.mp4", "-i", "audio/voice_edit.mp3",
                    "-i", "out/Riddle1_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Riddle1_Cake_preview.mp4"])
    print("done")
