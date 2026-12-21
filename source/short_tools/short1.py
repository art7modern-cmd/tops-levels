"""Vertical Short 1080x1920 «مين سرق ذهب جدّتي؟» part 1, synced to audio/voice1.mp3.
Run from /home/claude/whodunit:  python3 tools/short1.py [t0 t1]  (optional preview range)"""
import sys, os, math, subprocess, functools, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import scipy.signal as ss

W, H, FPS = 1080, 1920, 30
NAVY = (20, 35, 74); WHITE = (255, 255, 255)
YEL = (255, 201, 40); BLU = (52, 120, 230); RED = (232, 62, 62); GRN = (40, 170, 85)
NIGHT = (24, 36, 76)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "Omnes.ttf")
END = 34.3
os.makedirs("out", exist_ok=True); os.makedirs("ref", exist_ok=True)

# ---------------------------------------------------------------- easing
def cl(x): return max(0.0, min(1.0, x))
def ob(x, s=1.9):
    x = cl(x) - 1; return x * x * ((s + 1) * x + s) + 1
def oc(x): x = cl(x); return 1 - (1 - x) ** 3
def ic(x): x = cl(x); return x ** 3
def io(x): x = cl(x); return 3 * x * x - 2 * x * x * x
def lerp(a, b, k): return a + (b - a) * k
def win(t, a, b, fi=0.15, fo=0.15):
    """opacity window: fade in at a, out at b"""
    if t < a or t > b: return 0.0
    return min(cl((t - a) / fi) if fi else 1, cl((b - t) / fo) if fo else 1)

# ---------------------------------------------------------------- art
@functools.lru_cache(None)
def img(name): return Image.open(f"cut/{name}.png").convert("RGBA")

def with_shadow(im, blur=12, dy=12, op=0.22, pad=40):
    w, h = im.width + 2 * pad, im.height + 2 * pad
    a = Image.new("L", (w, h), 0); a.paste(im.getchannel("A"), (pad, pad + dy))
    a = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * op))
    sh = Image.new("RGBA", (w, h), NAVY + (0,)); sh.putalpha(a); sh.alpha_composite(im, (pad, pad))
    return sh

@functools.lru_cache(None)
def sh(name): return with_shadow(img(name))

@functools.lru_cache(None)
def font(size): return ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)

@functools.lru_cache(None)
def txt(text, size, fill=WHITE, pill=None, padx=36, pady=14, outline=NAVY, shadow=True):
    stroke = max(5, size // 9)
    f = font(size)
    d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    bb = d0.textbbox((0, 0), text, font=f, stroke_width=stroke)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    w, h = tw + 2 * padx, th + 2 * pady + 12
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if pill:
        d.rounded_rectangle((3, 3, w - 4, h - 4), radius=min(h // 2, 44), fill=pill, outline=outline, width=7)
    d.text((w / 2, h / 2 + 2), text, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=NAVY)
    return with_shadow(im, 9, 9, 0.22, 30) if shadow else im

_RS = {}
def scaled(key, im, s):
    q = round(s, 3)
    k = (key, q)
    if k not in _RS:
        if len(_RS) > 1500: _RS.clear()
        w, h = max(1, int(im.width * q)), max(1, int(im.height * q))
        _RS[k] = im.resize((w, h), Image.BICUBIC) if q != 1 else im
    return _RS[k]

def put(cv, key, im, x, y, s=1.0, o=1.0, rot=0.0):
    if s <= 0.01 or o <= 0.004: return
    im2 = scaled(key, im, s)
    if rot:
        im2 = im2.rotate(rot, Image.BICUBIC, expand=True)
    if o < 0.999:
        im2 = im2.copy(); a = im2.getchannel("A").point(lambda v: int(v * o)); im2.putalpha(a)
    cv.alpha_composite(im2, (int(round(x - im2.width / 2)), int(round(y - im2.height / 2)))) if \
        (0 <= int(round(x - im2.width / 2)) and 0 <= int(round(y - im2.height / 2)) and
         int(round(x - im2.width / 2)) + im2.width <= W and int(round(y - im2.height / 2)) + im2.height <= H) \
        else paste_clip(cv, im2, int(round(x - im2.width / 2)), int(round(y - im2.height / 2)))

def paste_clip(cv, im, x0, y0):
    cx0, cy0 = max(0, x0), max(0, y0); cx1, cy1 = min(W, x0 + im.width), min(H, y0 + im.height)
    if cx1 <= cx0 or cy1 <= cy0: return
    cv.alpha_composite(im.crop((cx0 - x0, cy0 - y0, cx1 - x0, cy1 - y0)), (cx0, cy0))

# ---- suspect tokens (round heads like the reference) ----
SUS = {  # key: (char image, colour, head centre in cut px, head width)
    "Y": ("E97", YEL, (228, 218), 455),
    "B": ("E98", BLU, (240, 236), 455),
    "R": ("E99", RED, (245, 214), 480),
}
@functools.lru_cache(None)
def token(k, D=300):
    name, col, (hx, hy), hw = SUS[k]
    ch = img(name); s = (D * 0.80) / hw
    c = ch.resize((int(ch.width * s), int(ch.height * s)), Image.LANCZOS)
    inner = Image.new("RGBA", (D, D), tuple(int(lerp(v, 255, 0.72)) for v in col) + (255,))
    inner.alpha_composite(c, (int(D / 2 - hx * s), int(D * 0.55 - hy * s)))
    m = Image.new("L", (D, D), 0); ImageDraw.Draw(m).ellipse((0, 0, D - 1, D - 1), fill=255)
    out = Image.new("RGBA", (D + 40, D + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    d.ellipse((0, 0, D + 39, D + 39), fill=NAVY); d.ellipse((6, 6, D + 33, D + 33), fill=WHITE)
    d.ellipse((12, 12, D + 27, D + 27), fill=col)
    inn = inner.resize((D - 24, D - 24), Image.LANCZOS); mm = m.resize((D - 24, D - 24), Image.LANCZOS)
    inn.putalpha(mm); out.alpha_composite(inn, (32, 32))
    return with_shadow(out, 14, 12, 0.25, 40)

@functools.lru_cache(None)
def glow(col, R=260):
    im = Image.new("RGBA", (R * 2, R * 2), col + (0,)); a = Image.new("L", (R * 2, R * 2), 0)
    ImageDraw.Draw(a).ellipse((R * 0.45, R * 0.45, R * 1.55, R * 1.55), fill=120)
    im.putalpha(a.filter(ImageFilter.GaussianBlur(R * 0.28))); return im

@functools.lru_cache(None)
def crown():
    im = Image.new("RGBA", (300, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(20, 200), (35, 60), (95, 130), (150, 25), (205, 130), (265, 60), (280, 200)]
    d.polygon(pts, fill=YEL, outline=NAVY); d.line(pts + [pts[0]], fill=NAVY, width=10, joint="curve")
    d.rectangle((24, 175, 276, 205), fill=(240, 170, 20), outline=NAVY, width=8)
    for x, y in [(35, 60), (150, 25), (265, 60)]: d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=WHITE, outline=NAVY, width=7)
    return with_shadow(im)

@functools.lru_cache(None)
def plane():
    im = Image.new("RGBA", (240, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    a, b, c, e = (230, 15), (10, 95), (95, 120), (120, 190)
    d.polygon([a, b, c], fill=WHITE, outline=NAVY); d.polygon([a, c, e], fill=(215, 225, 245), outline=NAVY)
    for p, q in [(a, b), (b, c), (c, a), (c, e), (e, a)]: d.line([p, q], fill=NAVY, width=9)
    return with_shadow(im)

@functools.lru_cache(None)
def bolt():
    im = Image.new("RGBA", (220, 380), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    p = [(130, 8), (30, 200), (105, 200), (60, 372), (200, 140), (120, 140), (175, 8)]
    d.polygon(p, fill=YEL); d.line(p + [p[0]], fill=NAVY, width=10, joint="curve")
    return with_shadow(im)

@functools.lru_cache(None)
def bulb(on):
    im = Image.new("RGBA", (260, 340), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    gl = (255, 220, 70) if on else (175, 182, 200)
    d.ellipse((20, 10, 240, 230), fill=gl, outline=NAVY, width=10)
    d.rectangle((80, 200, 180, 250), fill=gl, outline=None)
    d.line([(80, 205), (80, 250)], fill=NAVY, width=10); d.line([(180, 205), (180, 250)], fill=NAVY, width=10)
    d.rounded_rectangle((70, 245, 190, 320), radius=16, fill=(150, 160, 185), outline=NAVY, width=10)
    d.line([(75, 272), (185, 272)], fill=NAVY, width=7); d.line([(75, 295), (185, 295)], fill=NAVY, width=7)
    d.line([(105, 175), (115, 120), (130, 160), (145, 120), (155, 175)], fill=NAVY if not on else (230, 140, 20), width=8)
    if on: d.ellipse((60, 45, 105, 90), fill=(255, 250, 220))
    return with_shadow(im)

@functools.lru_cache(None)
def xmark(size=200, col=RED):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    m = size * 0.18
    for p, q in [((m, m), (size - m, size - m)), ((size - m, m), (m, size - m))]:
        d.line([p, q], fill=NAVY, width=int(size * 0.24)); d.line([p, q], fill=col, width=int(size * 0.15))
    return im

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
def comment_bar():
    t = txt("اكتب جوابك في التعليقات", 66, WHITE, shadow=False, padx=0, pady=0)
    w, h = t.width + 190, 150
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=34, fill=NAVY, outline=WHITE, width=6)
    # speech bubble icon on the right (RTL)
    bx = w - 120
    d.rounded_rectangle((bx, 38, bx + 84, 98), radius=14, fill=WHITE)
    d.polygon([(bx + 18, 96), (bx + 40, 96), (bx + 14, 118)], fill=WHITE)
    for k in range(3): d.ellipse((bx + 18 + k * 20, 62, bx + 28 + k * 20, 72), fill=NAVY)
    im.alpha_composite(t, (40, (h - t.height) // 2))
    return with_shadow(im)

# ---------------------------------------------------------------- map + camera
MAP = img("B12")                       # 814 x 813, cut px
S0 = 1000 / MAP.width
CX, CY = 540, 1010
def src(x, y): return (x - 105, y - 105)   # source image px -> cut px
ROOM = {  # cut-px rectangles
    "living": (25, 25, 452, 397), "kitchen": (470, 25, 787, 290),
    "grandma": (25, 415, 337, 787), "kid": (480, 487, 787, 787),
}
CAM = [  # time, zoom, focus x, focus y (cut px) -- foci keep the zoomed map filling the card
    (0.0, 1, 407, 406), (7.45, 1, 407, 406), (8.15, 1.75, 240, 565), (11.35, 1.75, 240, 565),
    (11.95, 1, 407, 406), (15.05, 1, 407, 406), (15.6, 1.5, 280, 285), (18.6, 1.5, 280, 285),
    (19.15, 1.5, 535, 285), (22.1, 1.5, 535, 285), (22.65, 1.5, 535, 528), (25.95, 1.5, 535, 528),
    (26.5, 1, 407, 406)]
def cam(t):
    for (a, z0, x0, y0), (b, z1, x1, y1) in zip(CAM, CAM[1:]):
        if a <= t <= b:
            k = io((t - a) / (b - a)); return lerp(z0, z1, k), lerp(x0, x1, k), lerp(y0, y1, k)
    _, z, x, y = CAM[-1]; return z, x, y

def map_state(t):
    """returns (scale k, focus, dy, opacity) or None"""
    if t < 3.29 or t > 26.75: return None
    z, fx, fy = cam(t)
    m = ob((t - 3.29) / 0.65, 1.3)
    dy = (1 - m) * -1300
    ms = 1.0; o = 1.0
    if t > 26.1:
        e = ic((t - 26.1) / 0.6); ms = 1 - 0.75 * e; o = 1 - e
    return S0 * z * ms, fx, fy, dy, o

def M(px, py, st):
    k, fx, fy, dy, o = st
    return CX + (px - fx) * k, CY + (py - fy) * k + dy

def dark(t):
    """0 = lights on, 1 = power cut"""
    if t < 4.65: return 0.0
    pat = [(4.65, 1), (4.78, 0), (4.86, 1), (5.05, 0), (5.12, 1), (5.4, 0.3), (5.5, 1)]
    v = 0
    for a, x in pat:
        if t >= a: v = x
    return v

# dark map: navy wash with the candle left glowing
@functools.lru_cache(None)
def map_dark():
    m = MAP.copy(); w, h = m.size
    wash = Image.new("RGBA", (w, h), (10, 18, 52, 0))
    a = np.full((h, w), 0.58, np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    cx, cy = src(755, 795)
    r = np.hypot(xx - cx, yy - cy); a *= np.clip((r - 40) / 140, 0, 1) * 0.55 + 0.45 * (r > 60)
    a = np.minimum(a, 0.58)
    a *= np.array(m.getchannel("A"), np.float32) / 255
    wash.putalpha(Image.fromarray((a * 255).astype(np.uint8)))
    m.alpha_composite(wash); return m

@functools.lru_cache(None)
def map_img(d): return with_shadow(map_dark() if d else MAP, 18, 16, 0.25, 50)

VIEW = (30, 490, 1050, 1532)
@functools.lru_cache(None)
def view_mask():
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle(VIEW, radius=44, fill=255); return m

def draw_map(cv, t, st):
    k, fx, fy, dy, o = st
    d = dark(t)
    s = k / 1.0
    base = map_img(0)
    x, y = M(MAP.width / 2, MAP.height / 2, st)
    q = round(s, 3)
    put(cv, ("map", 0), base, x, y, q, o)
    if d > 0:
        put(cv, ("map", 1), map_img(1), x, y, q, o * d)

# ---------------------------------------------------------------- rain
rng = np.random.default_rng(3)
DROPS = [(rng.uniform(-200, W + 100), rng.uniform(0, H), rng.uniform(0.8, 1.2)) for _ in range(150)]
def rain(cv, t, strength, col):
    if strength <= 0.01: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a = int(255 * strength)
    for x0, y0, sp in DROPS:
        y = (y0 + t * 1900 * sp) % (H + 120) - 60
        x = (x0 + y * 0.25) % (W + 200) - 100
        d.line([(x, y), (x + 16, y + 64 * sp)], fill=col + (a,), width=5)
    cv.alpha_composite(lay)

# ---------------------------------------------------------------- timeline helpers
TOK_BIG = {"Y": (230, 880), "B": (540, 880), "R": (850, 880)}
TOK_ROW = {"Y": (270, 1625), "B": (540, 1625), "R": (810, 1625)}
SPEAK = {"Y": (15.17, 18.77), "B": (18.77, 22.28), "R": (22.28, 26.10)}

def tok_state(k, t):
    """position / scale of the round head tokens through the whole Short"""
    i = "YBR".index(k)
    bx, by = TOK_BIG[k]; rx, ry = TOK_ROW[k]
    big, small = 0.86, 0.50
    if t < 3.29:
        s = big * (1 + 0.12 * math.sin(math.pi * cl((t - 0.10 - 0.15 * i) / 0.3)))
        return bx, by + 8 * math.sin(t * 3 + i), s, 1
    if t < 26.25:
        m = io((t - 3.29 - 0.05 * i) / 0.55)
        x, y, s = lerp(bx, rx, m), lerp(by, ry, m), lerp(big, small, m)
        o = 1
        if 11.55 <= t < 13.15:   # counted one by one
            p = 11.6 + 0.35 * i
            s *= 1 + 0.25 * math.sin(math.pi * cl((t - p) / 0.3))
        a, b = SPEAK[k]
        if 15.17 <= t < 26.1:
            on = a <= t < b
            if on: s *= 1 + 0.28 * ob((t - a) / 0.35) - 0.28 * ic((t - b + 0.3) / 0.3)
            else: o = 0.55
        return x, y + 5 * math.sin(t * 3 + i), s, o
    m = io((t - 26.25 - 0.06 * i) / 0.6)
    x, y, s = lerp(rx, bx, m), lerp(ry, by, m), lerp(small, big, m)
    hit = {"Y": 28.82, "B": 29.63, "R": 30.47}[k]
    s *= 1 + 0.18 * math.sin(math.pi * cl((t - hit) / 0.32))
    if t >= 31.6:
        ph = ((t - 31.6) / 0.45) % 3
        if int(ph) == i: s *= 1 + 0.12 * math.sin(math.pi * (ph - int(ph)))
    return x, y + 8 * math.sin(t * 3 + i), s, 1

def title(cv, t, items):
    """items: list of (t_in, t_out, text, size, fill, y, pill)"""
    for a, b, text, size, fill, y, pill in items:
        if not (a <= t <= b + 0.2): continue
        s = ob((t - a) / 0.35)
        o = 1 - cl((t - b) / 0.2)
        put(cv, ("T", text, size, fill, pill), txt(text, size, fill, pill), 540, y, s, o)

def words_rtl(cv, t, words, y, gap=26):
    """words: list of (t_in, text, size, fill) laid right-to-left on one line"""
    ims = [txt(w, sz, f, None, 8, 14) for _, w, sz, f in words]
    P = 76
    total = sum(i.width - P for i in ims) + gap * (len(ims) - 1)
    x = 540 + total / 2
    for (a, w, sz, f), im in zip(words, ims):
        cx = x - (im.width - P) / 2
        put(cv, ("W", w, sz, f), im, cx, y, ob((t - a) / 0.35), 1)
        x -= (im.width - P) + gap

# ---------------------------------------------------------------- titles (voice-synced)
TITLES = [
    (0.00, 3.25, "أرسل هذا الفيديو", 92, WHITE, 300, None),
    (1.50, 3.25, "لأذكى خويّ عندك!", 124, YEL, 440, None),
    (3.29, 4.60, "ليلة عاصفة…", 120, WHITE, 330, None),
    (4.65, 7.45, "الكهرباء مقطوعة", 112, YEL, 300, None),
    (5.10, 7.45, "عن البيت كله!", 80, WHITE, 425, None),
    (7.50, 8.30, "وفجأة…", 130, YEL, 330, None),
    (8.34, 10.02, "علبة الذهب", 120, YEL, 300, None),
    (8.80, 10.02, "حقّت جدّتي", 84, WHITE, 425, None),
    (10.07, 11.50, "اختفت!", 140, YEL, 300, None),
    (10.50, 11.50, "من غرفتها", 84, WHITE, 430, None),
    (11.55, 13.10, "ثلاثة كانوا في البيت…", 88, WHITE, 330, None),
    (13.15, 15.10, "وواحد منهم", 88, WHITE, 290, None),
    (13.55, 15.10, "يكذب!", 140, YEL, 420, None),
    # alibis: name line + quote pill
    (16.29, 17.22, "كنت في الصالة", 70, WHITE, 430, YEL),
    (17.27, 18.72, "أتفرّج على التلفزيون", 70, WHITE, 430, YEL),
    (19.94, 20.89, "كنت في المطبخ", 70, WHITE, 430, BLU),
    (20.94, 22.22, "أسوّي لي سندويشة", 70, WHITE, 430, BLU),
    (23.42, 24.43, "كنت في غرفتي", 70, WHITE, 430, RED),
    (24.48, 26.05, "أقرأ على ضو الشمعة", 70, WHITE, 430, RED),
    (26.10, 28.75, "أوّل واحد يجاوب صح…", 88, WHITE, 300, None),
    (27.80, 28.75, "هو الأذكى!", 130, YEL, 430, None),
]
SAYS = [("Y", 15.17, 18.72, "الأصفر", YEL), ("B", 18.77, 22.22, "الأزرق", BLU), ("R", 22.28, 26.05, "الأحمر", RED)]
LABELS = [  # room labels on the map
    (8.34, 11.5, "غرفة جدّتي", src(285, 860)), (16.29, 26.1, "الصالة", src(340, 465)),
    (19.94, 26.1, "المطبخ", src(800, 378)), (23.42, 26.1, "غرفته", src(760, 865)),
]
CHAR_IN = {  # suspect walks from his token into his room
    "Y": ("E97", 15.17, src(395, 345), 240), "B": ("E98", 18.77, src(655, 290), 215),
    "R": ("E99", 22.28, src(680, 690), 225),
}

# ---------------------------------------------------------------- frame
def frame(t):
    # background: white, night-blue during the storm, flashes for lightning
    nb = cl((t - 3.29) / 0.3) * (1 - cl((t - 7.5) / 0.35))
    fl = max(math.exp(-((t - 3.48) / 0.05) ** 2), math.exp(-((t - 3.62) / 0.04) ** 2) * 0.7,
             math.exp(-((t - 6.28) / 0.05) ** 2))
    nb *= 1 - fl
    bg = tuple(int(lerp(255, c, nb)) for c in NIGHT)
    cv = Image.new("RGBA", (W, H), bg + (255,))

    # rain behind everything
    if 3.29 <= t <= 7.8: rain(cv, t, 0.55 * cl((t - 3.29) / 0.3) * (1 - cl((t - 7.5) / 0.3)), (170, 200, 255))
    elif 7.8 < t < 26.1: rain(cv, t, 0.16, (120, 160, 220))

    # opening glows behind the tokens
    for k, col in zip("YBR", (YEL, BLU, RED)):
        gx, gy = TOK_BIG[k]
        go = max(1 - cl((t - 3.29) / 0.3), cl((t - 26.4) / 0.5))
        put(cv, ("glow", col), glow(col), gx, gy, 1.0, go)

    st = map_state(t)
    top = cv
    if st:
        cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw_map(cv, t, st)
        k = st[0]
        # grandma's gold box
        bx, by = src(370, 645)
        if 8.34 <= t < 10.5:
            x, y = M(bx, by, st)
            s = ob((t - 8.34) / 0.4) * (1 - ic((t - 10.07) / 0.35)) * 135 / img("E100").width * k
            put(cv, "E100", sh("E100"), x, y + 6 * math.sin(t * 6), s, 1, rot=360 * ic((t - 10.07) / 0.35))
            for i in range(5):  # sparkles
                ang = t * 2 + i * 1.256
                if t < 10.07:
                    put(cv, ("spk",), sparkle(), x + math.cos(ang) * 95 * k, y + math.sin(ang) * 70 * k,
                        0.45 * k * (0.7 + 0.3 * math.sin(t * 9 + i)) * ob((t - 8.5 - 0.08 * i) / 0.3), 1)
        if 10.07 <= t < 10.9:  # poof
            x, y = M(bx, by, st); p = oc((t - 10.07) / 0.6)
            for i in range(7):
                a = i * 0.9
                put(cv, ("puff",), puff(), x + math.cos(a) * 110 * p * k, y + math.sin(a) * 80 * p * k,
                    (0.35 + 0.4 * p) * k, 1 - cl((t - 10.5) / 0.4))
        if 10.3 <= t < 11.55:  # red question mark where the box was
            x, y = M(bx, by, st)
            put(cv, ("q",), txt("؟", 150, RED), x, y + 8 * math.sin(t * 7), ob((t - 10.3) / 0.35) * k / 1.75, 1 - cl((t - 11.35) / 0.2))
        # TV highlight (the clue) while yellow talks about it
        if 17.27 <= t < 26.1:
            x, y = M(*src(175, 322), st)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            r = (70 + 6 * math.sin(t * 8)) * k * ob((t - 17.27) / 0.4) * (1 if t < 18.77 else 0.85)
            oo = 255 if t < 18.77 else 140
            d.ellipse((x - r * 0.8, y - r * 1.25, x + r * 0.8, y + r * 1.25), outline=YEL + (oo,), width=9)
            cv.alpha_composite(lay)
        # candle on the desk while red talks about it
        if 24.48 <= t < 26.4:
            x, y = M(*src(750, 790), st)
            put(cv, ("glowc",), glow((255, 200, 60), 160), x, y - 20 * k, k * (1 + 0.08 * math.sin(t * 11)), 0.9 * win(t, 24.48, 26.4, 0.3, 0.3))
            put(cv, "E101", sh("E101"), x, y - 15 * k, ob((t - 24.48) / 0.4) * 75 / img("E101").width * k, 1)
        # sandwich sparkle
        if 20.94 <= t < 21.9:
            px, py = CHAR_IN["B"][2]
            x, y = M(px - 5, py - 20, st)
            for i in range(3):
                put(cv, ("spk",), sparkle(), x + (i - 1) * 60 * k, y - 40 * k - 20 * i, 0.4 * k * ob((t - 20.94 - 0.1 * i) / 0.3), 1 - cl((t - 21.6) / 0.3))
        # suspects in their rooms (walking ones are drawn on top, unclipped)
        walkers = []
        for kk, (name, a, (px, py), hgt) in CHAR_IN.items():
            if t < a: continue
            tx, ty = M(px, py, st)
            fx, fy = TOK_ROW[kk]
            m = io((t - a) / 0.55)
            x, y = lerp(fx, tx, m), lerp(fy, ty, m) - 120 * math.sin(math.pi * m)
            s = hgt / img(name).height * k * lerp(0.35, 1, ob((t - a) / 0.6))
            bob = 4 * math.sin(t * 4 + ord(kk))
            o = st[4]
            if t < a + 0.6: walkers.append((name, x, y + bob, s, o))
            else: put(cv, name, sh(name), x, y + bob, s, o)
        # room labels
        for a, b, text, (px, py) in LABELS:
            if a <= t <= b:
                x, y = M(px, py, st)
                put(cv, ("lab", text), txt(text, 44, WHITE, NAVY, 26, 8, WHITE), x, y, ob((t - a) / 0.35) * min(1.2, k / 1.6), 1 - cl((t - b + 0.2) / 0.2))
        # clip to the viewport card
        clip = Image.new("RGBA", (W, H), (0, 0, 0, 0)); clip.paste(cv, (0, 0), view_mask())
        lay = cv; cv = top; cv.alpha_composite(clip)
        z = cam(t)[0]
        if z > 1.02:
            fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(fr).rounded_rectangle(VIEW, radius=44, outline=NAVY + (int(255 * cl((z - 1) / 0.25) * st[4]),), width=9)
            cv.alpha_composite(fr)
        for name, x, y, s, o in walkers: put(cv, name, sh(name), x, y, s, o)
        # lightning bolts during the storm
        for tb, bxp, rot in [(3.46, 860, -12), (6.26, 210, 10)]:
            if tb <= t < tb + 0.7:
                put(cv, ("bolt",), bolt(), bxp, 640, ob((t - tb) / 0.18) * 0.8, 1 - cl((t - tb - 0.45) / 0.25), rot)
        # light bulb going out
        if 4.65 <= t < 7.4:
            on = dark(t) < 0.5
            s = ob((t - 4.65) / 0.35) * (1 - ic((t - 7.1) / 0.3)) * 0.95
            put(cv, ("bulb", on), bulb(on), 540, 980, s, 1)
            if t >= 5.6:
                put(cv, ("x",), xmark(), 610, 1060, ob((t - 5.6) / 0.3) * (1 - ic((t - 7.1) / 0.3)), 1)

    # round head tokens
    for kk in "YBR":
        x, y, s, o = tok_state(kk, t)
        if s > 0.01: put(cv, ("tok", kk), token(kk), x, y, s, o)
    # "1 2 3" counting badges
    if 11.55 <= t < 13.4:
        for i, kk in enumerate("YBR"):
            x, y, s, o = tok_state(kk, t)
            a = 11.6 + 0.35 * i
            put(cv, ("n", i), txt(str(i + 1), 60, WHITE, NAVY, 26, 6, WHITE), x + 70, y - 80, ob((t - a) / 0.3), 1 - cl((t - 13.2) / 0.2))
    # question marks over everyone: "one of them is lying"
    if 13.55 <= t < 15.15:
        for i, kk in enumerate("YBR"):
            x, y, s, o = tok_state(kk, t)
            put(cv, ("qq",), txt("؟", 100, RED), x, y - 120, ob((t - 13.55 - 0.1 * i) / 0.3), 1 - cl((t - 14.95) / 0.2),
                rot=12 * math.sin(t * 14 + i))

    # opening paper plane + crown
    if t < 3.29:
        p = oc((t - 0.25) / 0.7); q = ic((t - 1.3) / 0.5)
        x = lerp(1000, 640, p) + 600 * q; y = lerp(1250, 720, p) - 700 * q
        if t >= 0.25: put(cv, ("plane",), plane(), x, y, 0.75, 1, rot=10)
        put(cv, ("crown",), crown(), 975, 345, 0.42 * ob((t - 1.55) / 0.4), 1 - cl((t - 3.1) / 0.2), rot=-22 + 4 * math.sin(t * 5))
    if 26.25 <= t < 29.0:
        put(cv, ("crown",), crown(), 540, 640, 0.9 * ob((t - 26.3) / 0.45) * (1 - ic((t - 28.6) / 0.3)), 1, rot=4 * math.sin(t * 4))
        if t >= 27.8:
            for i in range(6):
                a = i * 1.047 + t
                put(cv, ("spk",), sparkle(), 540 + math.cos(a) * 190, 640 + math.sin(a) * 120, 0.6 * ob((t - 27.8 - 0.05 * i) / 0.3), 1)

    # titles
    title(cv, t, TITLES)
    for kk, a, b, name, col in SAYS:
        if a <= t < b:
            words_rtl(cv, t, [(a, name, 100, col), (a + 0.25, "يقول:", 84, WHITE)], 300)
    # ending: colours question, name pills, comment bar
    if t >= 28.82:
        words_rtl(cv, t, [(28.82, "الأصفر،", 108, YEL), (29.63, "الأزرق،", 108, BLU)], 300)
        words_rtl(cv, t, [(30.47, "ولا", 108, WHITE), (30.6, "الأحمر؟", 108, RED)], 440)
        for kk, a, name, col in [("Y", 28.82, "الأصفر", YEL), ("B", 29.63, "الأزرق", BLU), ("R", 30.47, "الأحمر", RED)]:
            x, y, s, o = tok_state(kk, t)
            put(cv, ("pill", name), txt(name, 54, WHITE, col, 30, 6), x, 1088, ob((t - a) / 0.35), 1)
    if t >= 31.5:
        put(cv, ("cbar",), comment_bar(), 540, 1250 + 6 * math.sin(t * 3), ob((t - 31.5) / 0.4), 1)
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
def thunder():
    n = int(SR * 2.4); t = np.arange(n) / SR
    b, a = ss.butter(2, 220, fs=SR); x = ss.lfilter(b, a, rng.normal(0, 1, n))
    crack = ss.lfilter(*ss.butter(2, 2500, fs=SR), rng.normal(0, 1, n)) * np.exp(-t / 0.08)
    x = x / np.abs(x).max() * (np.minimum(1, t / 0.03) * np.exp(-t / 0.9)) * (1 + 0.5 * np.sin(2 * np.pi * 3 * t))
    return 0.9 * x + 0.35 * crack / np.abs(crack).max()
def rainbed():
    n = int(SR * 4.4); t = np.arange(n) / SR
    x = ss.lfilter(*ss.butter(2, [900, 6000], "band", fs=SR), rng.normal(0, 1, n))
    x /= np.abs(x).max()
    return 0.28 * x * np.minimum(1, t / 0.4) * np.minimum(1, (4.4 - t) / 0.5)
def powerdown():
    n = int(SR * 0.7); t = np.arange(n) / SR
    f = 520 * np.exp(-t * 2.6)
    return 0.3 * np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (1 - t / 0.7) * ss.lfilter(*ss.butter(1, 1500, fs=SR), np.ones(n))
sfx.FX.update(thunder=thunder, rainbed=rainbed, powerdown=powerdown)

EVENTS = [
    (0.10, "pop", .9), (0.25, "pop", .9), (0.40, "pop", .9), (0.30, "whoosh", .7), (1.30, "whooshS", .7),
    (1.55, "ding", .6), (1.50, "popB", .7),
    (3.29, "whooshD", .9), (3.30, "rainbed", 1), (3.46, "thunder", 1), (3.95, "popB", .8),
    (4.65, "click", .9), (4.86, "click", .9), (5.12, "click", .9), (5.30, "powerdown", .9), (5.60, "wrong", .8),
    (6.26, "thunder", .8),
    (7.50, "whoosh", .9), (8.34, "coin", .8), (8.60, "popS", .6),
    (10.07, "whooshS", .9), (10.10, "boing", .8), (10.30, "popB", .7),
    (11.95, "whooshS", .5), (11.60, "pop", .8), (11.95, "pop", .8), (12.30, "pop", .8),
    (13.15, "drum", .9), (13.55, "rattle", .7),
    (15.17, "whoosh", .8), (15.60, "popB", .8), (16.29, "pop", .7), (17.27, "click", .8), (17.30, "ding", .35),
    (18.77, "whoosh", .8), (19.20, "popB", .8), (19.94, "pop", .7), (20.94, "popS", .8),
    (22.28, "whoosh", .8), (22.70, "popB", .8), (23.42, "pop", .7), (24.48, "ding", .45),
    (26.10, "whooshD", .9), (26.30, "popB", .8), (27.80, "right", .8),
    (28.82, "pop", .9), (29.63, "pop", .9), (30.47, "pop", .9), (30.60, "popS", .7),
    (31.50, "whooshS", .8), (31.60, "click", .8), (33.10, "ding", .4),
]

if __name__ == "__main__":
    if len(sys.argv) == 3:
        a, b = float(sys.argv[1]), float(sys.argv[2])
        for tt in np.arange(a, b, 0.5): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    render("out/short1_raw.mp4")
    sfx.build(EVENTS, END, "out/Short1_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/short1_raw.mp4", "-i", "audio/voice1.mp3",
                    "-i", "out/Short1_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Short1_Grandma_Gold.mp4"])
    print("done")
