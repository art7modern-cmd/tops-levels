"""Vertical Short 1080x1920 «القضية رقم ٣: مين خرّب كيكة العروس؟» — henna night: everyone's henna is wet, nobody may touch
anything. Red says she was braiding her little sister's hair (impossible with wet henna; smudged fingertips + henna print in
the cream). New in this one: the top-down map fills the whole screen (camera travels room to room), Tops hosts, case badge.
Run from kit_short/short3:  python3 ../tools/short3.py [t0 t1 | t1,t2,...]  (preview stills)"""
import sys, os, math, subprocess, functools, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import scipy.signal as ss

W, H, FPS = 1080, 1920, 30
NAVY = (20, 35, 74); WHITE = (255, 255, 255)
YEL = (255, 201, 40); BLU = (52, 120, 230); RED = (232, 62, 62); GRN = (40, 170, 85)
NIGHT = (24, 36, 76)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "Omnes.ttf")
END = 40.0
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
    "Y": ("E126_yellow", YEL, (105, 92), 168),
    "B": ("E126_blue", BLU, (105, 92), 168),
    "R": ("E126_red", RED, (110, 92), 168),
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


# ---------------------------------------------------------------- backdrop: the henna-night room (9:16, always full frame)
@functools.lru_cache(None)
def room(): return Image.open("cut/B26.png").convert("RGBA")
@functools.lru_cache(None)
def room_soft():
    h = room().filter(ImageFilter.GaussianBlur(10))
    h.alpha_composite(Image.new("RGBA", h.size, (255, 244, 230, 150))); return h
ROOM_CAM = [(3.0, 1.0, 540, 960), (6.9, 1.15, 540, 1150), (7.3, 1.15, 540, 1150), (9.7, 1.3, 540, 1300)]
def room_cam(t):
    for (a, z0, x0, y0), (b, z1, x1, y1) in zip(ROOM_CAM, ROOM_CAM[1:]):
        if a <= t <= b:
            k = io((t - a) / (b - a)); return lerp(z0, z1, k), lerp(x0, x1, k), lerp(y0, y1, k)
    _, z, x, y = ROOM_CAM[-1 if t > ROOM_CAM[-1][0] else 0]; return z, x, y
def draw_room(cv, t, o):
    z, fx, fy = room_cam(t)
    ox = min(0, max(W - W * z, W / 2 - fx * z)); oy = min(0, max(H - H * z, H / 2 - fy * z))
    put(cv, ("room", round(z, 3)), room(), ox + W * z / 2, oy + H * z / 2, z, o)

# ---------------------------------------------------------------- the house map: full screen, the camera travels inside it
MAPBIG = Image.open("cut/B27_big.png").convert("RGBA")       # 2160 x 3840 = map 425 x 756 at x5.08
MW, MH = 425.0, 756.0; MS = MAPBIG.width / MW               # big px per map px
S0 = W / MW                                                  # screen px per map px at zoom 1 (map fills the screen)
MID = (MW / 2, MH / 2)
ZR = 1.9                                                     # room close-up
CAM = [(0.0, 1, *MID), (9.66, 1, *MID), (10.2, ZR, 215, 120), (13.55, ZR, 215, 120), (14.2, 1, *MID),
       (17.30, 1, *MID), (17.95, ZR, 130, 640), (21.25, ZR, 130, 640), (21.9, ZR, 120, 470), (25.15, ZR, 120, 470),
       (25.8, ZR, 160, 300), (28.3, ZR, 160, 300), (28.85, 1, *MID)]
def cam(t):
    z, x, y = CAM[-1][1:]
    for (a, z0, x0, y0), (b, z1, x1, y1) in zip(CAM, CAM[1:]):
        if a <= t <= b:
            k = io((t - a) / (b - a)); z, x, y = lerp(z0, z1, k), lerp(x0, x1, k), lerp(y0, y1, k); break
    hw, hh = MW / 2 / z, MH / 2 / z                          # clamp: the map always fills the screen
    return z, min(max(x, hw), MW - hw), min(max(y, hh), MH - hh)
def map_frame(t):
    z, fx, fy = cam(t); hw, hh = MW / 2 / z, MH / 2 / z
    box = tuple(int(round(v * MS)) for v in (fx - hw, fy - hh, fx + hw, fy + hh))
    return MAPBIG.crop(box).resize((W, H), Image.BILINEAR if z < 1.05 else Image.BICUBIC)
def M(px, py, t):
    z, fx, fy = cam(t); k = S0 * z
    return W / 2 + (px - fx) * k, H / 2 + (py - fy) * k, k
MAP_IN, MAP_OUT = 9.66, 28.85

# ---------------------------------------------------------------- henna marks drawn in code
@functools.lru_cache(None)
def henna_print(D=34):
    k = 4; im = Image.new("RGBA", (D * k, int(D * 1.3) * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((2 * k, 2 * k, (D - 2) * k, (int(D * 1.3) - 2) * k), fill=(196, 92, 30, 225))
    for i in range(3):
        r = max(2, D / 2 - 5 - i * 4) * k; cx, cy = D / 2 * k, D * 0.65 * k
        d.arc((cx - r, cy - r * 1.2, cx + r, cy + r * 1.2), 200, 340, fill=(140, 55, 15, 255), width=k * 2)
    return im.resize((D, int(D * 1.3)), Image.LANCZOS)
@functools.lru_cache(None)
def cake_bad():
    c = img("E126_cake_bad").copy(); p = henna_print(30); c.alpha_composite(p, (118 - 15, 52 - 19)); return with_shadow(c)

# ---------------------------------------------------------------- timeline
TOK_BIG = {"Y": (230, 860), "B": (540, 860), "R": (850, 860)}
TOK_ROW = {"Y": (270, 1640), "B": (540, 1640), "R": (810, 1640)}
SPEAK = {"Y": (17.42, 21.35), "B": (21.44, 25.20), "R": (25.31, 28.46)}
HIT = {"Y": 35.09, "B": 35.96, "R": 36.79}
COMMENT = 37.75

def tok_state(k, t):
    i = "YBR".index(k)
    bx, by = TOK_BIG[k]; rx, ry = TOK_ROW[k]
    big, small = 0.86, 0.50
    if t < 3.10:   # opening, then hide during the henna-room shots
        s = big * (1 + 0.12 * math.sin(math.pi * cl((t - 0.10 - 0.15 * i) / 0.3))) * (1 - ic((t - 2.80 - 0.05 * i) / 0.3))
        return bx, by + 8 * math.sin(t * 3 + i), s, 1
    if t < 9.7: return rx, ry, 0, 0
    if t < MAP_OUT:
        s = small * ob((t - 9.8 - 0.1 * i) / 0.45); o = 1
        if 13.78 <= t < 15.5:   # counted one by one
            p = 13.9 + 0.4 * i; s *= 1 + 0.25 * math.sin(math.pi * cl((t - p) / 0.3))
        a, b = SPEAK[k]
        if 17.42 <= t < MAP_OUT:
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

TITLES = [
    (0.00, 2.75, "أرسل هذا الفيديو", 92, WHITE, 300, None),
    (1.40, 2.75, "لأذكى خويّة عندك!", 124, YEL, 440, None),
    (3.10, 4.45, "ليلة حنّة أختي…", 118, WHITE, 300, None),
    (4.64, 6.95, "كل البنات", 100, WHITE, 300, None),
    (5.75, 6.95, "حاطّين حنّة!", 118, YEL, 430, None),
    (7.26, 9.55, "ممنوع يلمسون شي", 100, WHITE, 300, None),
    (8.75, 9.55, "لين تنشف!", 124, YEL, 430, None),
    (9.92, 10.60, "وفجأة…", 130, YEL, 300, None),
    (10.77, 12.70, "فراولة كيكة العروس", 96, WHITE, 300, None),
    (12.79, 13.60, "اختفت!", 150, RED, 300, None),
    (13.78, 15.50, "ثلاث بنات في البيت…", 92, WHITE, 300, None),
    (15.67, 17.20, "ووحدة منهم", 92, WHITE, 290, None),
    (16.30, 17.20, "تكذب!", 150, YEL, 430, None),
    (18.60, 19.78, "كنت قاعدة على الكنبة", 66, WHITE, 430, YEL),
    (20.00, 21.30, "أنطر حنّتي تنشف", 70, WHITE, 430, YEL),
    (22.67, 23.75, "كنت قاعدة جنب أمي", 70, WHITE, 430, BLU),
    (23.97, 25.15, "وهي تنقش لي الحنّة", 70, WHITE, 430, BLU),
    (26.53, 27.32, "كنت أسوّي ضفاير", 70, WHITE, 430, RED),
    (27.50, 28.46, "لأختي الصغيرة", 70, WHITE, 430, RED),
    (28.85, 30.40, "اشترك وفعّل الجرس", 92, WHITE, 300, None),
    (30.50, 32.20, "عشان ما يفوتك", 84, WHITE, 300, None),
    (31.25, 32.20, "اللغز الجاي!", 120, YEL, 430, None),
    (32.46, 34.95, "أوّل وحدة تجاوب صح…", 88, WHITE, 300, None),
    (34.11, 34.95, "هي الأذكى!", 130, YEL, 430, None),
]
SAYS = [("Y", 17.42, 18.55, "الأصفر", "تقول:", YEL), ("B", 21.44, 22.62, "الأزرق", "تقول:", BLU), ("R", 25.31, 26.48, "الأحمر", "تقول:", RED)]
# map px: rooms, spots, clue rings
LABELS = [(10.6, 13.5, "غرفة العروس", (215, 178)), (17.95, 21.2, "الصالة", (62, 560)),
          (21.9, 25.1, "زاوية الحنّة", (175, 410)), (25.8, 28.3, "غرفة البنات", (125, 215))]
CHAR_IN = {"Y": ("E126_yellow", 17.42, (128, 640), 98), "B": ("E126_blue", 21.44, (100, 528), 98), "R": ("E126_red", 25.31, (215, 362), 98)}
CLUES = [(19.9, 21.35, (182, 600), 22), (23.9, 25.2, (160, 462), 26), (27.4, 28.46, (95, 262), 30)]
CAKE = (262, 160, 64)          # map px: feet, height

# ---------------------------------------------------------------- Tops (host)
def tops(cv, t):
    if t < 3.05:          # opening: big, bottom centre
        pose = "T02" if t < 1.4 else "T22"; o = 1 - cl((t - 2.85) / 0.2)
        im = img(pose); s = 640 / im.height * ob(t / 0.45) * (1 + 0.05 * math.sin(math.pi * cl((t - 1.4) / 0.3)))
        put(cv, ("tops", pose), with_shadow(im), 540, 1935 - im.height * s / 2, s, o)
    elif t >= 35.0:       # asks the question
        pose = "T29" if t < COMMENT else "T08"
        im = img(pose); s = 560 / im.height * ob((t - 35.0) / 0.45)
        put(cv, ("tops", pose), with_shadow(im), 205, 1940 - im.height * s / 2, s, 1)

@functools.lru_cache(None)
def case_badge():
    return txt("القضية رقم ٣", 52, WHITE, NAVY, 30, 6, WHITE)

# ---------------------------------------------------------------- frame
def frame(t):
    cv = Image.new("RGBA", (W, H), WHITE + (255,))
    ho = cl((t - 3.10) / 0.3)
    if ho > 0 and t < MAP_IN + 0.7: draw_room(cv, t, ho)
    if t >= MAP_OUT - 0.2:
        put(cv, ("rsoft",), room_soft(), 540, 960, 1, cl((t - MAP_OUT + 0.2) / 0.5))

    for k, col in zip("YBR", (YEL, BLU, RED)):   # glows behind the big tokens
        gx, gy = TOK_BIG[k]
        put(cv, ("glow", col), glow(col), gx, gy, 1.0, max(1 - cl((t - 2.9) / 0.3), cl((t - MAP_OUT - 0.4) / 0.5)))

    # henna hands + «don't touch»
    if 4.64 <= t < 9.6:
        o = 1 - cl((t - 9.35) / 0.25)
        im = img("E126_yellow"); s = 820 / im.height * ob((t - 4.64) / 0.45)
        put(cv, ("yh",), with_shadow(im), 540, 1500, s, o)
        if t >= 7.26:
            put(cv, ("xh",), xmark(260), 540, 1320, ob((t - 7.35) / 0.3), o)
        for i in range(4):
            a = t * 1.6 + i * 1.57
            put(cv, ("hsp", i), sparkle(), 540 + math.cos(a) * 330, 1330 + math.sin(a) * 200, 0.55 * ob((t - 4.9 - 0.1 * i) / 0.3), o)

    # ---- the house map, full screen
    if MAP_IN <= t < MAP_OUT + 0.4:
        lay = map_frame(t)
        d_in = ob((t - MAP_IN) / 0.6, 1.3); dy = (1 - d_in) * -1920
        o = 1 - cl((t - MAP_OUT) / 0.4)
        if dy < -1: lay2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay2.paste(lay, (0, int(dy))); lay = lay2
        if o < 0.999: lay = lay.copy(); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * o)))
        cv.alpha_composite(lay)                     # (not put(): its cache would freeze the first map frame)
        _, _, k = M(0, 0, t)
        # the cake: whole and sparkling → poof → ruined, with a henna print in the cream
        cx, cy, ch = CAKE; x, y, _ = M(cx, cy, t); y += dy
        cs = ch / img("E126_cake").height * k
        if 10.2 <= t < 12.95:
            put(cv, ("cake", round(k, 2)), sh("E126_cake"), x, y - img("E126_cake").height * cs / 2, cs * ob((t - 10.2) / 0.4), o)
            for i in range(5):
                a = t * 2 + i * 1.256
                put(cv, ("spk",), sparkle(), x + math.cos(a) * 70 * k / 3, y - 110 * k / 3 * 1.5 + math.sin(a) * 50 * k / 3, 0.45 * ob((t - 10.4 - 0.08 * i) / 0.3), o)
        if t >= 12.85:
            bs = ch / img("E126_cake_bad").height * k
            put(cv, ("cakeb", round(k, 2)), cake_bad(), x, y - img("E126_cake_bad").height * bs / 2, bs * ob((t - 12.85) / 0.35), o)
        if 12.79 <= t < 13.7:
            p_ = oc((t - 12.79) / 0.6)
            for i in range(7):
                a = i * 0.9
                put(cv, ("puff",), puff(), x + math.cos(a) * 100 * p_, y - 90 + math.sin(a) * 70 * p_, 0.35 + 0.4 * p_, 1 - cl((t - 13.3) / 0.4))
        if 13.0 <= t < 13.7:
            put(cv, ("q",), txt("؟", 150, RED), x + 170, y - 250, ob((t - 13.0) / 0.3), 1 - cl((t - 13.5) / 0.2))
        # clue rings
        for a, b, (px, py), r in CLUES:
            if a <= t < b + 0.3:
                x, y, k = M(px, py, t)
                rr = r * k * (1 + 0.06 * math.sin(t * 8)) * ob((t - a) / 0.4)
                put(cv, ("ring", r), ring(YEL, r), x, y, rr / r, 1 - cl((t - b) / 0.3))
        walkers = []
        for kk, (name, a, (px, py), hgt) in CHAR_IN.items():
            if t < a: continue
            tx, ty, k = M(px, py, t); fx, fy = TOK_ROW[kk]
            hpx = hgt * k; s_ = hpx / img(name).height
            m = io((t - a) / 0.55)
            x, y = lerp(fx, tx, m), lerp(fy, ty - hpx / 2, m) - 140 * math.sin(math.pi * m)
            s = s_ * lerp(0.35, 1, ob((t - a) / 0.6))
            bob = 4 * math.sin(t * 4 + ord(kk))
            a_, b_ = SPEAK[kk]               # while the camera visits the rooms, only the speaker is shown
            vis = 1 - cl((t - b_) / 0.3)
            if vis <= 0.01: continue
            if t < a + 0.6: walkers.append((name, x, y + bob, s, o * vis))
            else: put(cv, (name, round(s, 3)), sh(name), x, y + bob, s, o * vis)
        for a, b, text, (px, py) in LABELS:
            if a <= t <= b:
                x, y, k = M(px, py, t)
                put(cv, ("lab", text), txt(text, 46, WHITE, NAVY, 26, 8, WHITE), x, y, ob((t - a) / 0.35), o * (1 - cl((t - b + 0.2) / 0.2)))
        # strip behind the token row so the faces read on the busy map
        if t >= 9.8:
            strip = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(strip).rounded_rectangle((60, 1520, 1020, 1765), radius=60, fill=(255, 255, 255, int(235 * cl((t - 9.8) / 0.4) * o)), outline=NAVY + (int(255 * cl((t - 9.8) / 0.4) * o),), width=7)
            cv.alpha_composite(strip)
        for name, x, y, s, oo in walkers: put(cv, (name, round(s, 3)), sh(name), x, y, s, oo)

    for kk in "YBR":
        x, y, s, o = tok_state(kk, t)
        if s > 0.01: put(cv, ("tok", kk), token(kk), x, y, s, o)
    if 13.78 <= t < 15.6:
        for i, kk in enumerate("YBR"):
            x, y, s, o = tok_state(kk, t)
            put(cv, ("n", i), txt(str(i + 1), 60, WHITE, NAVY, 26, 6, WHITE), x + 70, y - 80, ob((t - 13.9 - 0.4 * i) / 0.3), 1 - cl((t - 15.4) / 0.2))
    if 16.30 <= t < 17.3:
        for i, kk in enumerate("YBR"):
            x, y, s, o = tok_state(kk, t)
            put(cv, ("qq",), txt("؟", 100, RED), x, y - 120, ob((t - 16.3 - 0.1 * i) / 0.3), 1 - cl((t - 17.1) / 0.2), rot=12 * math.sin(t * 14 + i))

    # opening paper plane + crown
    if t < 3.10:
        p_ = oc((t - 0.25) / 0.7); q = ic((t - 1.3) / 0.5)
        x = lerp(1000, 640, p_) + 600 * q; y = lerp(1250, 720, p_) - 700 * q
        if t >= 0.25: put(cv, ("plane",), plane(), x, y, 0.75, 1, rot=10)
        put(cv, ("crown",), crown(), 975, 345, 0.42 * ob((t - 1.50) / 0.4), 1 - cl((t - 2.8) / 0.2), rot=-22 + 4 * math.sin(t * 5))
    # subscribe + bell
    if 28.85 <= t < 32.45:
        out = 1 - ic((t - 32.1) / 0.3)
        done = t >= 29.6
        bump_ = 1 + 0.15 * math.sin(math.pi * cl((t - 29.6) / 0.3))
        put(cv, ("sub", done), sub_btn(done), 440, 1260, ob((t - 29.25) / 0.35) * bump_ * out, 1)
        on = t >= 29.9
        put(cv, ("bell", on), bell(on), 760, 1255, 0.62 * ob((t - 29.2) / 0.4) * out, 1, rot=(14 * math.sin(t * 22) * cl(1 - (t - 29.9) / 1.2)) if on else 0)
        if 29.5 <= t < 30.05:
            r = oc((t - 29.5) / 0.5)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse((440 - 120 * r, 1260 - 120 * r, 440 + 120 * r, 1260 + 120 * r), outline=(255, 255, 255, int(255 * (1 - r))), width=10)
            cv.alpha_composite(lay)
    if 32.46 <= t < 35.05:
        put(cv, ("crown",), crown(), 540, 640, 0.9 * ob((t - 32.5) / 0.45) * (1 - ic((t - 34.75) / 0.3)), 1, rot=4 * math.sin(t * 4))
        if t >= 34.11:
            for i in range(6):
                a = i * 1.047 + t
                put(cv, ("spk",), sparkle(), 540 + math.cos(a) * 190, 640 + math.sin(a) * 120, 0.6 * ob((t - 34.11 - 0.05 * i) / 0.3), 1)

    title(cv, t, TITLES)
    for kk, a, b, name, verb, col in SAYS:
        if a <= t < b:
            words_rtl(cv, t, [(a, name, 100, col), (a + 0.25, verb, 84, WHITE)], 300)
    if t >= HIT["Y"]:
        words_rtl(cv, t, [(HIT["Y"], "الأصفر،", 108, YEL), (HIT["B"], "الأزرق،", 108, BLU)], 300)
        words_rtl(cv, t, [(HIT["R"], "ولا", 108, WHITE), (HIT["R"] + 0.2, "الأحمر؟", 108, RED)], 440)
        for kk, name, col in [("Y", "الأصفر", YEL), ("B", "الأزرق", BLU), ("R", "الأحمر", RED)]:
            x, y, s, o = tok_state(kk, t)
            put(cv, ("pill", name), txt(name, 54, WHITE, col, 30, 6), x, 1068, ob((t - HIT[kk]) / 0.35), 1)
    if t >= COMMENT:
        put(cv, ("cbar",), comment_bar(), 590, 1250 + 6 * math.sin(t * 3), ob((t - COMMENT) / 0.4) * 0.92, 1)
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
rng = np.random.default_rng(3)
def chime():
    n = int(SR * 0.9); tt = np.arange(n) / SR
    return sum(0.18 * np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.35) for f in (1320, 1760, 2640))
def daf(dur=6.2):   # soft henna-night frame drum bed
    out = np.zeros(int(SR * dur)); n = int(SR * 0.18); tt = np.arange(n) / SR
    hit = 0.5 * np.sin(2 * np.pi * 110 * tt) * np.exp(-tt / 0.06) + 0.12 * rng.normal(0, 1, n) * np.exp(-tt / 0.02)
    for i, b in enumerate(np.arange(0, dur - 0.2, 0.36)):
        j = int(b * SR); g = 1.0 if i % 4 == 0 else 0.55
        out[j:j + n] += g * hit[:len(out) - j]
    tt = np.arange(len(out)) / SR
    return 0.55 * out * np.minimum(1, tt / 0.4) * np.minimum(1, (dur - tt) / 0.6)
sfx.FX.update(chime=chime, daf=daf)

EVENTS = [
    (0.10, "pop", .9), (0.25, "pop", .9), (0.40, "pop", .9), (0.30, "whoosh", .7), (1.30, "whooshS", .7),
    (1.50, "ding", .6), (1.45, "popB", .7),
    (3.10, "whooshD", .9), (3.20, "daf", 1), (4.64, "popB", .8), (4.9, "chime", .5), (7.26, "wrong", .8),
    (9.66, "whoosh", .9), (10.2, "coin", .8), (10.35, "popS", .6),
    (12.79, "whooshS", .9), (12.82, "boing", .8), (13.0, "popB", .7), (13.2, "wrong", .4),
    (13.90, "pop", .8), (14.30, "pop", .8), (14.70, "pop", .8),
    (15.67, "drum", .9), (16.30, "rattle", .7),
    (17.42, "whoosh", .8), (17.95, "popB", .8), (18.60, "pop", .7), (19.9, "ding", .35),
    (21.44, "whoosh", .8), (21.95, "popB", .8), (22.67, "pop", .7), (23.9, "ding", .35),
    (25.31, "whoosh", .8), (25.85, "popB", .8), (26.53, "pop", .7), (27.4, "ding", .35),
    (28.85, "whooshD", .9), (29.25, "popB", .8), (29.6, "click", .9), (29.65, "popS", .7), (29.9, "chime", .9),
    (32.46, "whoosh", .7), (32.5, "popB", .8), (34.11, "coin", .9),
    (35.0, "whooshS", .6), (HIT["Y"], "pop", .9), (HIT["B"], "pop", .9), (HIT["R"], "pop", .9),
    (COMMENT, "popB", .9), (COMMENT + 0.1, "ding", .5)]

if __name__ == "__main__":
    if len(sys.argv) == 3:
        a, b = float(sys.argv[1]), float(sys.argv[2])
        for tt in np.arange(a, b, 0.5): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    if len(sys.argv) == 2:
        for tt in map(float, sys.argv[1].split(",")): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    render("out/short3_raw.mp4")
    sfx.build(EVENTS, END, "out/Short3_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/short3_raw.mp4", "-i", "audio/voice.mp3",
                    "-i", "out/Short3_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Short3_HennaCake_preview.mp4"])
