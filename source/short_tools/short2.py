"""Vertical Short 1080x1920 «مين سرق حصّالة أخوي؟» — snowstorm, roads closed since morning; blue says he
just drove back from the market (his car is buried in snow). Same build as short1 (tokens + top-down map).
Run from /home/claude/whodunit/short2:  python3 ../tools/short2.py [t0 t1]  (optional preview stills)"""
import sys, os, math, subprocess, functools, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import scipy.signal as ss

W, H, FPS = 1080, 1920, 30
NAVY = (20, 35, 74); WHITE = (255, 255, 255)
YEL = (255, 201, 40); BLU = (52, 120, 230); RED = (232, 62, 62); GRN = (40, 170, 85)
NIGHT = (24, 36, 76)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "Omnes.ttf")
END = 37.2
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
    "Y": ("E111", YEL, (162, 168), 275),
    "B": ("E108", BLU, (208, 195), 320),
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


@functools.lru_cache(None)
def sub_btn(done):
    t = txt("مشترك ✓" if done else "اشترك", 76, WHITE, None, 6, 4, shadow=False)
    w, h = t.width + 110, 150
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=70, fill=(120, 128, 150) if done else (230, 33, 23), outline=NAVY, width=8)
    im.alpha_composite(t, ((w - t.width) // 2, (h - t.height) // 2)); return with_shadow(im)

@functools.lru_cache(None)
def bell(on):
    im = Image.new("RGBA", (220, 240), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    col = YEL if on else (205, 210, 225)
    d.pieslice((30, 20, 190, 200), 180, 360, fill=col, outline=NAVY, width=9)
    d.polygon([(30, 110), (190, 110), (205, 175), (15, 175)], fill=col)
    d.line([(30, 110), (15, 175), (205, 175), (190, 110)], fill=NAVY, width=9)
    d.ellipse((85, 170, 135, 220), fill=col, outline=NAVY, width=8)
    d.ellipse((95, 5, 125, 35), fill=col, outline=NAVY, width=7)
    if on:
        for sx in (-1, 1):
            cx = 110 + sx * 100
            d.arc((cx - 30, 50, cx + 30, 130), 300 if sx > 0 else 120, 60 if sx > 0 else 240, fill=NAVY, width=8)
    return with_shadow(im)

@functools.lru_cache(None)
def ring(col, R=120, w=12):
    im = Image.new("RGBA", (2 * R + 20, 2 * R + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((10, 10, 2 * R + 10, 2 * R + 10), outline=NAVY, width=w + 8); d.ellipse((14, 14, 2 * R + 6, 2 * R + 6), outline=col, width=w)
    return im

# ---------------------------------------------------------------- backdrop: the snowy house (9:16, always full frame)
@functools.lru_cache(None)
def house(): return Image.open("bg_B17.png").convert("RGBA")
@functools.lru_cache(None)
def house_soft():
    h = house().filter(ImageFilter.GaussianBlur(10))
    h.alpha_composite(Image.new("RGBA", h.size, (235, 242, 255, 140))); return h
HOUSE_CAM = [(3.0, 1.0, 540, 960), (5.4, 1.12, 540, 900), (5.6, 1.12, 540, 900), (7.9, 1.35, 540, 1500)]
def house_cam(t):
    for (a, z0, x0, y0), (b, z1, x1, y1) in zip(HOUSE_CAM, HOUSE_CAM[1:]):
        if a <= t <= b:
            k = io((t - a) / (b - a)); return lerp(z0, z1, k), lerp(x0, x1, k), lerp(y0, y1, k)
    _, z, x, y = HOUSE_CAM[-1 if t > HOUSE_CAM[-1][0] else 0]; return z, x, y
def draw_house(cv, t, o):
    z, fx, fy = house_cam(t)
    ox = min(0, max(W - W * z, W / 2 - fx * z)); oy = min(0, max(H - H * z, H / 2 - fy * z))
    put(cv, ("house", round(z, 3)), house(), ox + W * z / 2, oy + H * z / 2, z, o)

# ---------------------------------------------------------------- map + camera
MAP = img("B18")                        # 933 x 673, cut px
S0 = 1000 / MAP.width
CX, CY = 540, 1010
VIEW = (30, 640, 1050, 1380)
MID = (MAP.width / 2, MAP.height / 2)
CAM = [  # time, zoom, focus x, focus y (cut px); foci get clamped so the zoomed map fills the card
    (0.0, 1, *MID), (8.16, 1, *MID), (8.75, 1.7, 225, 190), (11.05, 1.7, 225, 190), (11.5, 1, *MID),
    (14.55, 1, *MID), (15.1, 1.55, 590, 470), (18.2, 1.55, 590, 470), (18.7, 1.55, 800, 330),
    (21.4, 1.55, 800, 330), (21.9, 1.55, 220, 390), (24.75, 1.55, 220, 390), (25.3, 1.2, 220, 390)]
def cam(t):
    z, x, y = CAM[-1][1:]
    for (a, z0, x0, y0), (b, z1, x1, y1) in zip(CAM, CAM[1:]):
        if a <= t <= b:
            k = io((t - a) / (b - a)); z, x, y = lerp(z0, z1, k), lerp(x0, x1, k), lerp(y0, y1, k); break
    kk = S0 * z; hw, hh = (VIEW[2] - VIEW[0]) / 2 / kk, (VIEW[3] - VIEW[1]) / 2 / kk
    x = MID[0] if hw * 2 >= MAP.width else min(max(x, hw), MAP.width - hw)
    y = MID[1] if hh * 2 >= MAP.height else min(max(y, hh), MAP.height - hh)
    return z, x, y

def map_state(t):
    if t < 8.16 or t > 25.55: return None
    z, fx, fy = cam(t)
    m = ob((t - 8.16) / 0.65, 1.3); dy = (1 - m) * -1300
    ms = 1.0; o = 1.0
    if t > 24.95:
        e = ic((t - 24.95) / 0.55); ms = 1 - 0.75 * e; o = 1 - e
    return S0 * z * ms, fx, fy, dy, o

def M(px, py, st):
    k, fx, fy, dy, o = st
    return CX + (px - fx) * k, CY + (py - fy) * k + dy

@functools.lru_cache(None)
def map_img(): return with_shadow(MAP, 18, 16, 0.25, 50)
@functools.lru_cache(None)
def view_mask():
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle(VIEW, radius=44, fill=255); return m

# ---------------------------------------------------------------- snow
rng = np.random.default_rng(3)
FLAKES = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.6, 1.4), rng.uniform(0, 6.28)) for _ in range(170)]
def snow(cv, t, strength):
    if strength <= 0.01: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a = int(235 * strength)
    for x0, y0, sp, ph in FLAKES:
        y = (y0 + t * 260 * sp) % (H + 40) - 20
        x = (x0 + 40 * math.sin(t * 1.3 + ph) + t * 60 * sp) % (W + 40) - 20
        r = 4 + 5 * sp
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, a))
    cv.alpha_composite(lay)

# ---------------------------------------------------------------- timeline
TOK_BIG = {"Y": (230, 880), "B": (540, 880), "R": (850, 880)}
TOK_ROW = {"Y": (270, 1625), "B": (540, 1625), "R": (810, 1625)}
SPEAK = {"Y": (14.81, 18.38), "B": (18.38, 21.65), "R": (21.65, 24.95)}
HIT = {"Y": 31.48, "B": 32.30, "R": 33.16}

def tok_state(k, t):
    i = "YBR".index(k)
    bx, by = TOK_BIG[k]; rx, ry = TOK_ROW[k]
    big, small = 0.86, 0.50
    if t < 3.14:   # opening, then hide during the storm shots
        s = big * (1 + 0.12 * math.sin(math.pi * cl((t - 0.10 - 0.15 * i) / 0.3))) * (1 - ic((t - 2.85 - 0.05 * i) / 0.3))
        return bx, by + 8 * math.sin(t * 3 + i), s, 1
    if t < 8.2: return rx, ry, 0, 0
    if t < 24.95:
        s = small * ob((t - 8.3 - 0.1 * i) / 0.45); o = 1
        if 11.22 <= t < 12.8:   # counted one by one
            p = 11.3 + 0.35 * i; s *= 1 + 0.25 * math.sin(math.pi * cl((t - p) / 0.3))
        a, b = SPEAK[k]
        if 14.81 <= t < 24.95:
            on = a <= t < b
            if on: s *= 1 + 0.28 * ob((t - a) / 0.35) - 0.28 * ic((t - b + 0.3) / 0.3)
            else: o = 0.55
        return rx, ry + 5 * math.sin(t * 3 + i), s, o
    m = io((t - 24.95 - 0.06 * i) / 0.5)
    x, y, s = lerp(rx, bx, m), lerp(ry, by, m), lerp(small, big, m)
    s *= 1 + 0.18 * math.sin(math.pi * cl((t - HIT[k]) / 0.32))
    if t >= 34.13:
        ph = ((t - 34.13) / 0.45) % 3
        if int(ph) == i: s *= 1 + 0.12 * math.sin(math.pi * (ph - int(ph)))
    return x, y + 8 * math.sin(t * 3 + i), s, 1

def title(cv, t, items):
    for a, b, text, size, fill, y, pill in items:
        if not (a <= t <= b + 0.2): continue
        put(cv, ("T", text, size, fill, pill), txt(text, size, fill, pill), 540, y, ob((t - a) / 0.35), 1 - cl((t - b) / 0.2))

def words_rtl(cv, t, words, y, gap=26):
    ims = [txt(w, sz, f, None, 8, 14) for _, w, sz, f in words]
    P = 76
    total = sum(i.width - P for i in ims) + gap * (len(ims) - 1)
    x = 540 + total / 2
    for (a, w, sz, f), im in zip(words, ims):
        put(cv, ("W", w, sz, f), im, x - (im.width - P) / 2, y, ob((t - a) / 0.35), 1)
        x -= (im.width - P) + gap

TITLES = [
    (0.00, 2.90, "أرسل هذا الفيديو", 92, WHITE, 300, None),
    (1.46, 2.90, "لأذكى خويّ عندك!", 124, YEL, 440, None),
    (3.14, 5.00, "عاصفة ثلج!", 130, WHITE, 300, None),
    (5.60, 7.95, "الطرق مسكّرة", 112, YEL, 300, None),
    (7.20, 7.95, "من الصبح!", 84, WHITE, 425, None),
    (8.16, 8.65, "وفجأة…", 130, YEL, 330, None),
    (8.70, 9.70, "حصّالة أخوي", 116, YEL, 300, None),
    (9.10, 9.70, "الصغير", 84, WHITE, 425, None),
    (9.74, 11.15, "اختفت!", 140, YEL, 300, None),
    (10.20, 11.15, "من غرفته", 84, WHITE, 430, None),
    (11.22, 12.75, "ثلاثة كانوا في البيت…", 88, WHITE, 330, None),
    (12.81, 14.60, "وواحد منهم", 88, WHITE, 290, None),
    (13.99, 14.60, "يكذب!", 140, YEL, 420, None),
    (15.98, 16.95, "كنت في الحديقة", 70, WHITE, 430, YEL),
    (17.02, 18.30, "أسوّي رجل ثلج", 70, WHITE, 430, YEL),
    (19.55, 20.55, "توّني راجع", 70, WHITE, 430, BLU),
    (20.55, 21.55, "بالسيارة من السوق", 70, WHITE, 430, BLU),
    (22.78, 24.08, "كنت جنب الدفاية", 70, WHITE, 430, RED),
    (24.14, 24.95, "أشرب شاي", 70, WHITE, 430, RED),
    (25.21, 26.80, "اشترك وفعّل الجرس", 92, WHITE, 300, None),
    (26.88, 28.65, "عشان ما يفوتك", 84, WHITE, 300, None),
    (27.60, 28.65, "اللغز الجاي!", 120, YEL, 430, None),
    (28.80, 31.30, "أوّل واحد يجاوب صح…", 88, WHITE, 300, None),
    (30.47, 31.30, "هو الأذكى!", 130, YEL, 430, None),
]
SAYS = [("Y", 14.81, 18.30, "الأصفر", "تقول:", YEL), ("B", 18.38, 21.55, "الأزرق", "يقول:", BLU), ("R", 21.65, 24.95, "الأحمر", "يقول:", RED)]
LABELS = [(8.70, 11.2, "غرفة أخوي", (225, 272)), (15.98, 24.95, "الحديقة", (612, 548)),
          (19.55, 24.95, "السيارة", (805, 360)), (22.78, 24.95, "الصالة", (232, 478))]
CHAR_IN = {"Y": ("E111", 14.81, (535, 465), 165), "B": ("E108", 18.38, (812, 440), 160), "R": ("E99", 21.65, (165, 430), 150)}
CLUES = [(17.02, 18.38, (615, 462), 62), (19.90, 21.65, (795, 232), 105), (22.78, 24.95, (168, 342), 52)]
PIGGY = (283, 150)

# ---------------------------------------------------------------- frame
def frame(t):
    cv = Image.new("RGBA", (W, H), WHITE + (255,))
    # snowy house: full in the storm shots, soft & light behind the map and the ending
    ho = cl((t - 3.14) / 0.3)
    if ho > 0:
        if t < 8.6: draw_house(cv, t, ho)
        if t >= 7.95:
            put(cv, ("hsoft",), house_soft(), 540, 960, 1, cl((t - 7.95) / 0.5))
    snow(cv, t, 0.9 * ho if t < 8.2 else 0.55)

    for k, col in zip("YBR", (YEL, BLU, RED)):   # glows behind the big tokens
        gx, gy = TOK_BIG[k]
        put(cv, ("glow", col), glow(col), gx, gy, 1.0, max(1 - cl((t - 3.0) / 0.3), cl((t - 25.4) / 0.5)))

    # closed road: barrier flash
    if 5.6 <= t < 7.95:
        put(cv, ("x",), xmark(), 540, 1560, ob((t - 6.0) / 0.3) * 0.9, 1 - cl((t - 7.7) / 0.25))

    st = map_state(t)
    top = cv
    if st:
        cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        k = st[0]
        x, y = M(*MID, st); put(cv, ("map",), map_img(), x, y, round(k, 3), st[4])
        # the money tin on the empty shelf, then poof
        if 8.70 <= t < 10.2:
            x, y = M(*PIGGY, st)
            s = ob((t - 8.7) / 0.4) * (1 - ic((t - 9.74) / 0.35)) * 95 / img("E124").width * k
            put(cv, "E124", sh("E124"), x, y + 6 * math.sin(t * 6), s, 1, rot=360 * ic((t - 9.74) / 0.35))
            for i in range(5):
                ang = t * 2 + i * 1.256
                if t < 9.74:
                    put(cv, ("spk",), sparkle(), x + math.cos(ang) * 75 * k, y + math.sin(ang) * 55 * k,
                        0.4 * k * (0.7 + 0.3 * math.sin(t * 9 + i)) * ob((t - 8.85 - 0.08 * i) / 0.3), 1)
        if 9.74 <= t < 10.6:
            x, y = M(*PIGGY, st); p_ = oc((t - 9.74) / 0.6)
            for i in range(7):
                a = i * 0.9
                put(cv, ("puff",), puff(), x + math.cos(a) * 90 * p_ * k, y + math.sin(a) * 65 * p_ * k, (0.3 + 0.35 * p_) * k, 1 - cl((t - 10.2) / 0.4))
        if 10.0 <= t < 11.3:
            x, y = M(*PIGGY, st)
            put(cv, ("q",), txt("؟", 150, RED), x, y + 8 * math.sin(t * 7), ob((t - 10.0) / 0.35) * k / 1.9, 1 - cl((t - 11.1) / 0.2))
        # little brother crying in his room
        if 10.2 <= t < 11.4:
            x, y = M(175, 205, st)
            put(cv, ("sami",), sh("E113"), x, y, 140 / img("E113").height * k * ob((t - 10.2) / 0.4), 1 - cl((t - 11.2) / 0.2))
        # clue rings (snowman / buried car / heater) while each suspect speaks
        for a, b, (px, py), r in CLUES:
            if a <= t < b + 0.3:
                x, y = M(px, py, st)
                rr = r * k * (1 + 0.06 * math.sin(t * 8)) * ob((t - a) / 0.4)
                put(cv, ("ring", r), ring(YEL, r), x, y, rr / r, 1 - cl((t - b) / 0.3))
        if 22.78 <= t < 25.2:   # heater glow
            x, y = M(168, 342, st)
            put(cv, ("glowh",), glow((255, 170, 60), 160), x, y, k * (1 + 0.08 * math.sin(t * 11)), 0.85 * win(t, 22.78, 25.2, 0.3, 0.3))
        walkers = []
        for kk, (name, a, (px, py), hgt) in CHAR_IN.items():
            if t < a: continue
            tx, ty = M(px, py, st); fx, fy = TOK_ROW[kk]
            m = io((t - a) / 0.55)
            x, y = lerp(fx, tx, m), lerp(fy, ty, m) - 120 * math.sin(math.pi * m)
            s = hgt / img(name).height * k * lerp(0.35, 1, ob((t - a) / 0.6))
            bob = 4 * math.sin(t * 4 + ord(kk))
            if t < a + 0.6: walkers.append((name, x, y + bob, s, st[4]))
            else: put(cv, name, sh(name), x, y + bob, s, st[4])
        for a, b, text, (px, py) in LABELS:
            if a <= t <= b:
                x, y = M(px, py, st)
                put(cv, ("lab", text), txt(text, 44, WHITE, NAVY, 26, 8, WHITE), x, y, ob((t - a) / 0.35) * min(1.2, k / 1.6), 1 - cl((t - b + 0.2) / 0.2))
        clip = Image.new("RGBA", (W, H), (0, 0, 0, 0)); clip.paste(cv, (0, 0), view_mask())
        cv = top; cv.alpha_composite(clip)
        z = cam(t)[0]
        if z > 1.02:
            fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(fr).rounded_rectangle(VIEW, radius=44, outline=NAVY + (int(255 * cl((z - 1) / 0.25) * st[4]),), width=9)
            cv.alpha_composite(fr)
        for name, x, y, s, o in walkers: put(cv, name, sh(name), x, y, s, o)

    for kk in "YBR":
        x, y, s, o = tok_state(kk, t)
        if s > 0.01: put(cv, ("tok", kk), token(kk), x, y, s, o)
    if 11.22 <= t < 13.0:
        for i, kk in enumerate("YBR"):
            x, y, s, o = tok_state(kk, t)
            put(cv, ("n", i), txt(str(i + 1), 60, WHITE, NAVY, 26, 6, WHITE), x + 70, y - 80, ob((t - 11.3 - 0.35 * i) / 0.3), 1 - cl((t - 12.8) / 0.2))
    if 13.99 <= t < 14.8:
        for i, kk in enumerate("YBR"):
            x, y, s, o = tok_state(kk, t)
            put(cv, ("qq",), txt("؟", 100, RED), x, y - 120, ob((t - 13.99 - 0.1 * i) / 0.3), 1 - cl((t - 14.6) / 0.2), rot=12 * math.sin(t * 14 + i))

    # opening paper plane + crown
    if t < 3.14:
        p_ = oc((t - 0.25) / 0.7); q = ic((t - 1.3) / 0.5)
        x = lerp(1000, 640, p_) + 600 * q; y = lerp(1250, 720, p_) - 700 * q
        if t >= 0.25: put(cv, ("plane",), plane(), x, y, 0.75, 1, rot=10)
        put(cv, ("crown",), crown(), 975, 345, 0.42 * ob((t - 1.55) / 0.4), 1 - cl((t - 2.9) / 0.2), rot=-22 + 4 * math.sin(t * 5))
    # subscribe + bell
    if 25.21 <= t < 28.8:
        out = 1 - ic((t - 28.45) / 0.3)
        done = t >= 25.95
        bump_ = 1 + 0.15 * math.sin(math.pi * cl((t - 25.95) / 0.3))
        put(cv, ("sub", done), sub_btn(done), 440, 1260, ob((t - 25.6) / 0.35) * bump_ * out, 1)
        on = t >= 26.25
        put(cv, ("bell", on), bell(on), 760, 1255, 0.62 * ob((t - 25.55) / 0.4) * out, 1, rot=(14 * math.sin(t * 22) * cl(1 - (t - 26.25) / 1.2)) if on else 0)
        if 25.85 <= t < 26.4:   # tap ripple
            r = oc((t - 25.85) / 0.5)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse((440 - 120 * r, 1260 - 120 * r, 440 + 120 * r, 1260 + 120 * r), outline=(255, 255, 255, int(255 * (1 - r))), width=10)
            cv.alpha_composite(lay)
    if 28.8 <= t < 31.4:
        put(cv, ("crown",), crown(), 540, 640, 0.9 * ob((t - 28.85) / 0.45) * (1 - ic((t - 31.1) / 0.3)), 1, rot=4 * math.sin(t * 4))
        if t >= 30.47:
            for i in range(6):
                a = i * 1.047 + t
                put(cv, ("spk",), sparkle(), 540 + math.cos(a) * 190, 640 + math.sin(a) * 120, 0.6 * ob((t - 30.47 - 0.05 * i) / 0.3), 1)

    title(cv, t, TITLES)
    for kk, a, b, name, verb, col in SAYS:
        if a <= t < b:
            words_rtl(cv, t, [(a, name, 100, col), (a + 0.25, verb, 84, WHITE)], 300)
    if t >= 31.48:
        words_rtl(cv, t, [(31.48, "الأصفر،", 108, YEL), (32.30, "الأزرق،", 108, BLU)], 300)
        words_rtl(cv, t, [(33.16, "ولا", 108, WHITE), (33.35, "الأحمر؟", 108, RED)], 440)
        for kk, name, col in [("Y", "الأصفر", YEL), ("B", "الأزرق", BLU), ("R", "الأحمر", RED)]:
            x, y, s, o = tok_state(kk, t)
            put(cv, ("pill", name), txt(name, 54, WHITE, col, 30, 6), x, 1088, ob((t - HIT[kk]) / 0.35), 1)
    if t >= 34.13:
        put(cv, ("cbar",), comment_bar(), 540, 1250 + 6 * math.sin(t * 3), ob((t - 34.13) / 0.4), 1)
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
def windbed(dur=5.0):
    n = int(SR * dur); tt = np.arange(n) / SR
    x = ss.lfilter(*ss.butter(2, [250, 1400], "band", fs=SR), rng.normal(0, 1, n)); x /= np.abs(x).max()
    return 0.45 * x * (0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * tt + 1)) * np.minimum(1, tt / 0.6) * np.minimum(1, (dur - tt) / 0.8)
def chime():
    n = int(SR * 0.9); tt = np.arange(n) / SR
    return sum(0.18 * np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.35) for f in (1320, 1760, 2640))
sfx.FX.update(windbed=windbed, chime=chime)

EVENTS = [
    (0.10, "pop", .9), (0.25, "pop", .9), (0.40, "pop", .9), (0.30, "whoosh", .7), (1.30, "whooshS", .7),
    (1.55, "ding", .6), (1.50, "popB", .7),
    (3.14, "whooshD", .9), (3.20, "windbed", 1), (5.6, "whooshS", .6), (6.0, "wrong", .8),
    (8.16, "whoosh", .9), (8.75, "coin", .8), (8.9, "popS", .6),
    (9.74, "whooshS", .9), (9.78, "boing", .8), (10.0, "popB", .7), (10.2, "wrong", .4),
    (11.30, "pop", .8), (11.65, "pop", .8), (12.00, "pop", .8),
    (12.81, "drum", .9), (13.99, "rattle", .7),
    (14.81, "whoosh", .8), (15.3, "popB", .8), (15.98, "pop", .7), (17.02, "ding", .35),
    (18.38, "whoosh", .8), (18.9, "popB", .8), (19.55, "pop", .7), (19.9, "ding", .35),
    (21.65, "whoosh", .8), (22.15, "popB", .8), (22.78, "pop", .7), (24.14, "popS", .6),
    (25.21, "whooshD", .9), (25.6, "popB", .8), (25.95, "click", .9), (26.0, "popS", .7), (26.25, "chime", .9),
    (26.88, "whooshS", .6), (27.6, "popB", .7),
    (28.80, "whooshS", .7), (28.85, "popB", .7), (30.47, "right", .8),
    (31.48, "pop", .9), (32.30, "pop", .9), (33.16, "pop", .9), (33.35, "popS", .7),
    (34.13, "whooshS", .8), (34.25, "click", .8), (35.8, "ding", .4),
]

if __name__ == "__main__":
    if len(sys.argv) == 3:
        a, b = float(sys.argv[1]), float(sys.argv[2])
        for tt in np.arange(a, b, 0.5): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    render("out/short2_raw.mp4")
    sfx.build(EVENTS, END, "out/Short2_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/short2_raw.mp4", "-i", "audio/voice.mp3",
                    "-i", "out/Short2_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Short2_Piggy_Snow.mp4"])
    print("done")
