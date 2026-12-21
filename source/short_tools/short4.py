"""Vertical Short 1080x1920 «القضية رقم ٤: مين أكل كيكة العيد؟» — riddle 1 of the long video as a Short, with names:
Yousef (yellow, football, honest), Reem (blue, painting, the bait), Ziyad (red, «I was asleep», chocolate on his cheek = liar).
Kitchen backdrop is the 16:9 picture panned vertically; the 896x686 house map is shown taller than the screen (camera travels).
Subscribe moved to the very end. Run from kit_short/short4:  python3 ../tools/short4.py [t0 t1 | t1,t2,...]"""
import sys, os, math, subprocess, functools, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import scipy.signal as ss

W, H, FPS = 1080, 1920, 30
NAVY = (20, 35, 74); WHITE = (255, 255, 255)
YEL = (255, 201, 40); BLU = (52, 120, 230); RED = (232, 62, 62); GRN = (40, 170, 85)
NIGHT = (24, 36, 76)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "Omnes.ttf")
END = 39.7
TOPS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tops")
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
def img(name):
    p = f"cut/{name}.png" if os.path.exists(f"cut/{name}.png") else os.path.join(TOPS, f"{name}.png")
    return Image.open(p).convert("RGBA")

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
    "Y": ("E104", YEL, (232, 200), 400),
    "B": ("E105", BLU, (200, 190), 380),
    "R": ("E106", RED, (287, 195), 430),
}
NAMES = {"Y": "يوسف", "B": "ريم", "R": "زياد"}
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


# ---------------------------------------------------------------- kitchen backdrop: the 16:9 picture scaled to full height, panned
KIT = Image.open("cut/I13.jpg").convert("RGBA")
KS = H / KIT.height; KW = KIT.width * KS                     # 3413 wide
@functools.lru_cache(None)
def kitchen_big(): return KIT.resize((int(KW), H), Image.LANCZOS)
@functools.lru_cache(None)
def kitchen_soft():
    k = kitchen_big().crop((int(KW / 2 - 540), 0, int(KW / 2 + 540), H)).filter(ImageFilter.GaussianBlur(12))
    k.alpha_composite(Image.new("RGBA", k.size, (255, 246, 232, 150))); return k
KCAM = [(3.0, 1.0, 1707), (6.4, 1.0, 1560), (9.5, 1.1, 1707), (12.9, 1.18, 1707)]    # time, zoom, centre x (big px)
def kcam(t):
    for (a, z0, x0), (b, z1, x1) in zip(KCAM, KCAM[1:]):
        if a <= t <= b:
            k = io((t - a) / (b - a)); return lerp(z0, z1, k), lerp(x0, x1, k)
    _, z, x = KCAM[-1 if t > KCAM[-1][0] else 0]; return z, x
def kpt(t, x, y):        # big-kitchen px -> screen (focus y fixed near the table)
    z, cx = kcam(t); fy = 1180
    ox = 540 - cx * z; oy = 960 - fy * z
    ox = min(0, max(W - KW * z, ox)); oy = min(0, max(H - H * z, oy))
    return ox + x * z, oy + y * z, z
def draw_kitchen(cv, t, o):
    x, y, z = kpt(t, KW / 2, H / 2)
    put(cv, ("kit", round(z, 3)), kitchen_big(), x, y, z, o)
CAKE_K = (1707, 1330)                                         # cake base on the table (big px)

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

# ---------------------------------------------------------------- the house map: taller than the screen, camera travels inside it
MAPI = Image.open("cut/B14.png").convert("RGBA")             # 896 x 686, transparent outside the house
MW, MH = float(MAPI.width), float(MAPI.height)
MAPBIG = MAPI.resize((MAPI.width * 4, MAPI.height * 4), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 80, 2))
MS = 4.0; S0 = H / MH                                         # zoom 1 = map height fills the screen
MID = (MW / 2, MH / 2)
ZOUT = W / MW / S0                                           # whole house visible
CAM = [(0, ZOUT, *MID), (13.10, ZOUT, *MID), (18.70, ZOUT, *MID), (19.30, 1.35, 190, 480), (21.95, 1.35, 190, 480),
       (22.55, 1.45, 740, 236), (24.70, 1.45, 740, 236), (25.30, 1.45, 165, 236), (28.35, 1.45, 165, 236), (28.75, ZOUT, *MID)]
def cam(t):
    z, x, y = CAM[-1][1:]
    for (a, z0, x0, y0), (b, z1, x1, y1) in zip(CAM, CAM[1:]):
        if a <= t <= b:
            k = io((t - a) / (b - a)); z, x, y = lerp(z0, z1, k), lerp(x0, x1, k), lerp(y0, y1, k); break
    k = S0 * z; hw, hh = W / 2 / k, H / 2 / k
    x = MID[0] if hw * 2 >= MW else min(max(x, hw), MW - hw)
    y = MID[1] if hh * 2 >= MH else min(max(y, hh), MH - hh)
    return z, x, y
def M(px, py, t):
    z, fx, fy = cam(t); k = S0 * z
    return W / 2 + (px - fx) * k, H / 2 + (py - fy) * k, k
def map_layer(t):
    z, fx, fy = cam(t); k = S0 * z
    hw, hh = W / 2 / k, H / 2 / k
    x0, y0 = fx - hw, fy - hh
    bx0, by0 = max(0, x0), max(0, y0); bx1, by1 = min(MW, fx + hw), min(MH, fy + hh)
    crop = MAPBIG.crop(tuple(int(round(v * MS)) for v in (bx0, by0, bx1, by1)))
    tw, th = int(round((bx1 - bx0) * k)), int(round((by1 - by0) * k))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lay.alpha_composite(crop.resize((tw, th), Image.BICUBIC), (int(round((bx0 - x0) * k)), int(round((by0 - y0) * k))))
    return lay, k
MAP_IN, MAP_OUT = 13.10, 28.75

# ---------------------------------------------------------------- timeline
TOK_BIG = {"Y": (230, 860), "B": (540, 860), "R": (850, 860)}
TOK_ROW = {"Y": (270, 1640), "B": (540, 1640), "R": (810, 1640)}
SPEAK = {"Y": (18.79, 22.05), "B": (22.10, 24.80), "R": (24.82, 28.45)}
HIT = {"Y": 31.41, "B": 32.20, "R": 32.84}
COMMENT, SUB = 33.79, 35.49
NAME_T = {"Y": 14.65, "B": 15.44, "R": 16.14}

def tok_state(k, t):
    i = "YBR".index(k)
    bx, by = TOK_BIG[k]; rx, ry = TOK_ROW[k]
    big, small = 0.86, 0.50
    if t < 3.12:
        s = big * (1 + 0.12 * math.sin(math.pi * cl((t - 0.10 - 0.15 * i) / 0.3))) * (1 - ic((t - 2.85 - 0.05 * i) / 0.3))
        return bx, by + 8 * math.sin(t * 3 + i), s, 1
    if t < MAP_IN: return rx, ry, 0, 0
    if t < MAP_OUT:
        s = small * ob((t - 13.25 - 0.1 * i) / 0.45); o = 1
        s *= 1 + 0.28 * math.sin(math.pi * cl((t - NAME_T[k]) / 0.35))
        a, b = SPEAK[k]
        if 18.79 <= t < MAP_OUT:
            on = a <= t < b
            if on: s *= 1 + 0.28 * ob((t - a) / 0.35) - 0.28 * ic((t - b + 0.3) / 0.3)
            else: o = 0.55
        return rx, ry + 5 * math.sin(t * 3 + i), s, o
    m = io((t - MAP_OUT - 0.06 * i) / 0.5)
    x, y, s = lerp(rx, bx, m), lerp(ry, by, m), lerp(small, big, m)
    s *= 1 + 0.18 * math.sin(math.pi * cl((t - HIT[k]) / 0.32))
    if t >= COMMENT:
        ph = ((t - COMMENT) / 0.45) % 3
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

LOW, LOW2 = 1250, 1385       # statement lines below the room when the speaker stands in a top room
TITLES = [
    (0.00, 2.80, "أرسل هذا الفيديو", 92, WHITE, 300, None),
    (1.40, 2.80, "لأذكى خويّ عندك!", 124, YEL, 440, None),
    (3.12, 4.10, "يوم العيد…", 130, YEL, 300, None),
    (4.23, 6.55, "كيكة الشوكولاتة", 110, WHITE, 300, None),
    (5.30, 6.55, "على طاولة المطبخ", 84, WHITE, 430, None),
    (6.71, 7.85, "وما أحد عندها…", 104, WHITE, 300, None),
    (7.98, 9.45, "عشر دقايق بس!", 116, YEL, 300, None),
    (9.59, 10.30, "وفجأة…", 130, YEL, 300, None),
    (10.38, 12.05, "قطعة كبيرة من الكيكة", 92, WHITE, 300, None),
    (12.14, 13.05, "اختفت!", 150, RED, 300, None),
    (13.17, 14.55, "ثلاثة كانوا في البيت:", 88, WHITE, 300, None),
    (16.95, 18.60, "وواحد منهم", 92, WHITE, 290, None),
    (17.75, 18.60, "يكذب!", 150, YEL, 430, None),
    (19.81, 20.80, "كنت برّا ألعب كورة", 70, WHITE, 430, YEL),
    (20.85, 21.95, "طول الوقت", 74, WHITE, 430, YEL),
    (23.03, 24.62, "كنت في غرفتي أرسم لوحة", 66, WHITE, LOW2, BLU),
    (25.89, 27.05, "كنت نايم", 74, WHITE, LOW2, RED),
    (27.10, 28.40, "وما قمت من سريري أبد", 66, WHITE, LOW2, RED),
    (28.75, 30.35, "أوّل واحد يجاوب صح…", 88, WHITE, 300, None),
    (30.44, 31.25, "هو الأذكى!", 130, YEL, 430, None),
]
SAYS = [("Y", 18.79, 19.75, "يوسف", "يقول:", YEL, 300), ("B", 22.10, 23.0, "ريم", "تقول:", BLU, LOW),
        ("R", 24.82, 25.85, "زياد", "يقول:", RED, LOW)]
# map px: spots, clue rings, room labels
CHAR_IN = {"Y": ("E104", 18.79, (250, 570), 118), "B": ("E105", 22.10, (800, 196), 118), "R": ("E106", 24.82, (232, 224), 112)}
CLUES = [(20.85, 22.05, (137, 548), 30), (23.03, 24.80, (652, 165), 34), (27.10, 28.45, (80, 112), 40)]
LABELS = [(19.3, 21.95, "الحديقة", (95, 505)), (22.55, 24.7, "غرفة الرسم", (640, 260)), (25.3, 28.3, "غرفة زياد", (95, 255))]

@functools.lru_cache(None)
def case_badge(): return txt("القضية رقم ٤", 52, WHITE, NAVY, 30, 6, WHITE)
@functools.lru_cache(None)
def name_pill(k, size=50):
    col = SUS[k][1]; return txt(NAMES[k], size, WHITE, col, 30, 6)

def tops(cv, t):
    if t < 3.1:
        pose = "T02" if t < 1.4 else "T22"; o = 1 - cl((t - 2.9) / 0.2)
        im = img(pose); s = 600 / im.height * ob(t / 0.45) * (1 + 0.05 * math.sin(math.pi * cl((t - 1.4) / 0.3)))
        put(cv, ("tops", pose), with_shadow(im), 540, 1935 - im.height * s / 2, s, o)
    elif t >= 31.3:
        pose = "T29" if t < COMMENT else ("T08" if t < SUB else "T55")
        im = img(pose); s = 540 / im.height * ob((t - 31.3) / 0.45)
        put(cv, ("tops", pose), with_shadow(im), 190, 1940 - im.height * s / 2, s, 1)

# ---------------------------------------------------------------- frame
def frame(t):
    cv = Image.new("RGBA", (W, H), WHITE + (255,))
    ko = cl((t - 3.12) / 0.3)
    if ko > 0 and t < MAP_IN + 0.7: draw_kitchen(cv, t, ko)
    if t >= MAP_IN - 0.1:
        put(cv, ("ksoft",), kitchen_soft(), 540, 960, 1, cl((t - MAP_IN + 0.1) / 0.4))

    for k, col in zip("YBR", (YEL, BLU, RED)):
        gx, gy = TOK_BIG[k]
        put(cv, ("glow", col), glow(col), gx, gy, 1.0, max(1 - cl((t - 2.95) / 0.3), cl((t - MAP_OUT - 0.4) / 0.5)))

    # ---- cake on the kitchen table: whole → poof → a big slice missing
    if 4.23 <= t < MAP_IN + 0.5:
        x, y, z = kpt(t, *CAKE_K); o = 1 - cl((t - MAP_IN) / 0.4)
        cw = 640 * z
        name = "E102" if t < 12.14 else "E103"
        s = cw / img(name).width
        put(cv, (name, round(s, 3)), sh(name), x, y - img(name).height * s / 2, s * ob((t - (4.23 if name == "E102" else 12.14)) / 0.4) * (1 + 0.06 * math.sin(math.pi * cl((t - 12.14) / 0.3))), o)
        if 4.6 <= t < 12.1:
            for i in range(5):
                a = t * 2 + i * 1.256
                put(cv, ("spk",), sparkle(), x + math.cos(a) * 300 * z, y - 260 * z + math.sin(a) * 170 * z, 0.6 * ob((t - 4.6 - 0.08 * i) / 0.3), 1 - cl((t - 11.9) / 0.2))
        if 12.14 <= t < 13.0:
            p_ = oc((t - 12.14) / 0.6)
            for i in range(7):
                a = i * 0.9
                put(cv, ("puff",), puff(), x + 150 * z + math.cos(a) * 110 * p_, y - 220 * z + math.sin(a) * 80 * p_, 0.4 + 0.45 * p_, 1 - cl((t - 12.6) / 0.4))
        if 12.4 <= t < 13.2:
            put(cv, ("q",), txt("؟", 170, RED), x + 330 * z, y - 470 * z, ob((t - 12.4) / 0.3), 1 - cl((t - 13.0) / 0.2))
    # ten-minute clock
    if 7.98 <= t < 9.6:
        m = 180 + 10 * io((t - 8.2) / 0.9)
        put(cv, ("clk", round(m * 4)), clock_img(round(m * 4)), 860, 640, 1.2 * ob((t - 7.98) / 0.35), 1 - cl((t - 9.35) / 0.25))

    # ---- the house map
    if MAP_IN <= t < MAP_OUT + 0.4:
        lay, k = map_layer(t)
        d_in = ob((t - MAP_IN) / 0.6, 1.3); dy = int((1 - d_in) * -1920)
        o = 1 - cl((t - MAP_OUT) / 0.4)
        if dy < -1:
            l2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); l2.paste(lay, (0, dy)); lay = l2
        if o < 0.999: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * o)))
        cv.alpha_composite(lay)
        for a, b, (px, py), r in CLUES:
            if a <= t < b + 0.3:
                x, y, k = M(px, py, t)
                put(cv, ("ring", r), ring(YEL, r), x, y + dy, k * (1 + 0.06 * math.sin(t * 8)) * ob((t - a) / 0.4), 1 - cl((t - b) / 0.3))
        walkers = []
        for kk, (name, a, (px, py), hgt) in CHAR_IN.items():
            if t < a: continue
            a_, b_ = SPEAK[kk]; vis = 1 - cl((t - b_) / 0.3)
            if vis <= 0.01: continue
            tx, ty, k = M(px, py, t); fx, fy = TOK_ROW[kk]
            hpx = hgt * k; s_ = hpx / img(name).height
            m = io((t - a) / 0.55)
            x, y = lerp(fx, tx, m), lerp(fy, ty - hpx / 2, m) - 140 * math.sin(math.pi * m)
            s = s_ * lerp(0.35, 1, ob((t - a) / 0.6)); bob = 4 * math.sin(t * 4 + ord(kk))
            if t < a + 0.6: walkers.append((name, x, y + bob, s, o * vis))
            else: put(cv, (name, round(s, 3)), sh(name), x, y + bob, s, o * vis)
        for a, b, text, (px, py) in LABELS:
            if a <= t <= b:
                x, y, k = M(px, py, t)
                put(cv, ("lab", text), txt(text, 46, WHITE, NAVY, 26, 8, WHITE), x, y, ob((t - a) / 0.35), o * (1 - cl((t - b + 0.2) / 0.2)))
        if t >= 13.25:
            strip = Image.new("RGBA", (W, H), (0, 0, 0, 0)); a_ = cl((t - 13.25) / 0.4) * o
            ImageDraw.Draw(strip).rounded_rectangle((60, 1520, 1020, 1785), radius=60, fill=(255, 255, 255, int(235 * a_)), outline=NAVY + (int(255 * a_),), width=7)
            cv.alpha_composite(strip)
        for name, x, y, s, oo in walkers: put(cv, (name, round(s, 3)), sh(name), x, y, s, oo)

    for kk in "YBR":
        x, y, s, o = tok_state(kk, t)
        if s > 0.01: put(cv, ("tok", kk), token(kk), x, y, s, o)
        # names under the faces
        if t < 3.12:
            put(cv, ("np", kk), name_pill(kk), x, y + 190, ob((t - 0.5 - 0.12 * "YBR".index(kk)) / 0.35), 1 - cl((t - 2.85) / 0.25))
        elif MAP_IN + 0.3 <= t < MAP_OUT:
            put(cv, ("nps", kk), name_pill(kk, 36), x, y + 100, ob((t - NAME_T[kk]) / 0.35) if t < 18.5 else 1, o * (1 - cl((t - MAP_OUT + 0.3) / 0.3)))
        elif t >= MAP_OUT + 0.3:
            put(cv, ("np", kk), name_pill(kk), x, 1068, ob((t - HIT[kk]) / 0.35), 1)
    if 16.95 <= t < 18.75:
        for i, kk in enumerate("YBR"):
            x, y, s, o = tok_state(kk, t)
            put(cv, ("qq",), txt("؟", 100, RED), x, y - 120, ob((t - 17.75 - 0.1 * i) / 0.3), 1 - cl((t - 18.55) / 0.2), rot=12 * math.sin(t * 14 + i))

    # opening plane + crown
    if t < 3.12:
        p_ = oc((t - 0.25) / 0.7); q = ic((t - 1.3) / 0.5)
        x = lerp(1000, 640, p_) + 600 * q; y = lerp(1250, 720, p_) - 700 * q
        if t >= 0.25: put(cv, ("plane",), plane(), x, y, 0.75, 1, rot=10)
        put(cv, ("crown",), crown(), 975, 345, 0.42 * ob((t - 1.50) / 0.4), 1 - cl((t - 2.85) / 0.2), rot=-22 + 4 * math.sin(t * 5))
    if 28.75 <= t < 31.35:
        put(cv, ("crown",), crown(), 540, 640, 0.9 * ob((t - 28.8) / 0.45) * (1 - ic((t - 31.05) / 0.3)), 1, rot=4 * math.sin(t * 4))
        if t >= 30.44:
            for i in range(6):
                a = i * 1.047 + t
                put(cv, ("spk",), sparkle(), 540 + math.cos(a) * 190, 640 + math.sin(a) * 120, 0.6 * ob((t - 30.44 - 0.05 * i) / 0.3), 1)

    title(cv, t, TITLES)
    for kk, a, b, name, verb, col, y in SAYS:
        if a <= t < b:
            words_rtl(cv, t, [(a, name, 100, col), (a + 0.25, verb, 84, WHITE)], y)
    if t >= HIT["Y"]:
        words_rtl(cv, t, [(HIT["Y"], "يوسف،", 112, YEL), (HIT["B"], "ريم،", 112, BLU)], 300)
        words_rtl(cv, t, [(HIT["R"], "ولا", 108, WHITE), (HIT["R"] + 0.2, "زياد؟", 112, RED)], 440)
    if t >= COMMENT:
        put(cv, ("cbar",), comment_bar(), 590, 1240 + 6 * math.sin(t * 3), ob((t - COMMENT) / 0.4) * 0.92, 1)
    # subscribe + bell at the very end
    if t >= SUB:
        done = t >= SUB + 0.75
        bump_ = 1 + 0.15 * math.sin(math.pi * cl((t - SUB - 0.75) / 0.3))
        put(cv, ("sub", done), sub_btn(done), 640, 1470, ob((t - SUB - 0.1) / 0.35) * bump_, 1)
        on = t >= SUB + 1.05
        put(cv, ("bell", on), bell(on), 935, 1465, 0.6 * ob((t - SUB) / 0.4), 1, rot=(14 * math.sin(t * 22) * cl(1 - (t - SUB - 1.05) / 1.2)) if on else 0)
        if SUB + 0.65 <= t < SUB + 1.2:
            r = oc((t - SUB - 0.65) / 0.5)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse((640 - 120 * r, 1470 - 120 * r, 640 + 120 * r, 1470 + 120 * r), outline=(255, 255, 255, int(255 * (1 - r))), width=10)
            cv.alpha_composite(lay)
    tops(cv, t)
    if t >= 0.3:
        put(cv, ("case",), case_badge(), 540, 110, ob((t - 0.3) / 0.4), 1)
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
def chime():
    n = int(SR * 0.9); tt = np.arange(n) / SR
    return sum(0.18 * np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.35) for f in (1320, 1760, 2640))
def tickclock():
    out = np.zeros(int(SR * 1.0))
    for i in range(8):
        c = sfx.click(); j = int(SR * 0.11 * i); out[j:j + len(c)] += 0.7 * c[:len(out) - j]
    return out
sfx.FX.update(chime=chime, tickclock=tickclock)

EVENTS = [
    (0.10, "pop", .9), (0.25, "pop", .9), (0.40, "pop", .9), (0.30, "whoosh", .7), (1.30, "whooshS", .7),
    (1.50, "ding", .6), (1.45, "popB", .7),
    (3.12, "whooshD", .9), (3.2, "chime", .5), (4.23, "popB", .8), (4.6, "coin", .5), (7.98, "popS", .7), (8.2, "tickclock", .9),
    (9.59, "drum", .6), (12.14, "whooshS", .9), (12.17, "boing", .8), (12.4, "popB", .7), (12.6, "wrong", .4),
    (13.10, "whoosh", .9), (14.65, "pop", .8), (15.44, "pop", .8), (16.14, "pop", .8),
    (16.95, "drum", .9), (17.75, "rattle", .7),
    (18.79, "whoosh", .8), (19.3, "popB", .8), (19.81, "pop", .7), (20.85, "ding", .35),
    (22.10, "whoosh", .8), (22.6, "popB", .8), (23.03, "pop", .7), (23.4, "ding", .35),
    (24.82, "whoosh", .8), (25.35, "popB", .8), (25.89, "pop", .7), (27.10, "ding", .35),
    (28.75, "whooshD", .8), (28.8, "popB", .8), (30.44, "coin", .9),
    (31.3, "whooshS", .6), (HIT["Y"], "pop", .9), (HIT["B"], "pop", .9), (HIT["R"], "pop", .9),
    (COMMENT, "popB", .9), (COMMENT + 0.1, "ding", .5),
    (SUB + 0.1, "popB", .8), (SUB + 0.75, "click", .9), (SUB + 0.8, "popS", .7), (SUB + 1.05, "chime", .9)]

if __name__ == "__main__":
    if len(sys.argv) == 3:
        a, b = float(sys.argv[1]), float(sys.argv[2])
        for tt in np.arange(a, b, 0.5): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    if len(sys.argv) == 2:
        for tt in map(float, sys.argv[1].split(",")): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    render("out/short4_raw.mp4")
    sfx.build(EVENTS, END, "out/Short4_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/short4_raw.mp4", "-i", "audio/voice.mp3",
                    "-i", "out/Short4_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Short4_EidCake_preview.mp4"])
