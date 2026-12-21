"""Vertical Short 1080x1920 «مين أذكى… الشباب ولا البنات؟» (Gulf voice).
Two planets + 5 s countdown → boys' planet: spaceship crime with gravity off (Saad / Majed / Nasser, crystal stolen)
→ girls' planet: three girls in white + three dresses on a rack (Sara / Lama / Reem). No answers in the video.
Final frame keeps the centre empty for the poll sticker.
Run from kit_short/short5:  python3 ../tools/short5.py [t0 t1 | t1,t2,...]"""
import sys, os, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
NAVY = (20, 35, 74); WHITE = (255, 255, 255)
YEL = (255, 201, 40); RED = (232, 62, 62); SKY = (95, 175, 235)
BOY = (52, 120, 230); GIRL = (236, 92, 150)
SAAD_C = (240, 135, 35); MAJED_C = (55, 85, 200); NASSER_C = (145, 85, 210)
END = 58.6
GAP = 5.34                      # countdown 5.34 → 10.34 (pause inserted after «معك خمس ثواني!»)
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Omnes.ttf")
TOPS = os.path.join(HERE, "..", "tops")
os.makedirs("out", exist_ok=True); os.makedirs("ref", exist_ok=True)

# ---------------------------------------------------------------- easing
def cl(x): return max(0.0, min(1.0, x))
def ob(x, s=1.9):
    x = cl(x) - 1; return x * x * ((s + 1) * x + s) + 1
def oc(x): x = cl(x); return 1 - (1 - x) ** 3
def ic(x): x = cl(x); return x ** 3
def io(x): x = cl(x); return 3 * x * x - 2 * x * x * x
def lerp(a, b, k): return a + (b - a) * k
def bump(t, a, d=0.32, amt=0.15): return 1 + amt * math.sin(math.pi * cl((t - a) / d))

# ---------------------------------------------------------------- art
CHARS = {"saad", "majed", "nasser", "sara", "lama", "reem"}
@functools.lru_cache(None)
def img(name):
    p = f"cut/{name}.png" if os.path.exists(f"cut/{name}.png") else os.path.join(TOPS, f"{name}.png")
    im = Image.open(p).convert("RGBA")
    if name in CHARS:   # small sheet cut-outs: upscale once, sharpen
        im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 70, 2))
    return im

def with_shadow(im, blur=12, dy=12, op=0.22, pad=40):
    w, h = im.width + 2 * pad, im.height + 2 * pad
    a = Image.new("L", (w, h), 0); a.paste(im.getchannel("A"), (pad, pad + dy))
    a = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * op))
    s = Image.new("RGBA", (w, h), NAVY + (0,)); s.putalpha(a); s.alpha_composite(im, (pad, pad))
    return s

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
    q = round(s, 3); k = (key, q)
    if k not in _RS:
        if len(_RS) > 1500: _RS.clear()
        _RS[k] = im.resize((max(1, int(im.width * q)), max(1, int(im.height * q))), Image.BICUBIC) if q != 1 else im
    return _RS[k]

def paste_clip(cv, im, x0, y0):
    cx0, cy0 = max(0, x0), max(0, y0); cx1, cy1 = min(W, x0 + im.width), min(H, y0 + im.height)
    if cx1 <= cx0 or cy1 <= cy0: return
    cv.alpha_composite(im.crop((cx0 - x0, cy0 - y0, cx1 - x0, cy1 - y0)), (cx0, cy0))

def put(cv, key, im, x, y, s=1.0, o=1.0, rot=0.0):
    if s <= 0.01 or o <= 0.004: return
    im2 = scaled(key, im, s)
    if rot: im2 = im2.rotate(rot, Image.BICUBIC, expand=True)
    if o < 0.999:
        im2 = im2.copy(); im2.putalpha(im2.getchannel("A").point(lambda v: int(v * o)))
    paste_clip(cv, im2, int(round(x - im2.width / 2)), int(round(y - im2.height / 2)))

def fade(lay, o):
    if o < 0.999: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * o)))
    return lay

# ---------------------------------------------------------------- code-drawn props
@functools.lru_cache(None)
def sparkle(col=YEL):
    im = Image.new("RGBA", (90, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    p = [(45, 2), (55, 35), (88, 45), (55, 55), (45, 88), (35, 55), (2, 45), (35, 35)]
    d.polygon(p, fill=col); d.line(p + [p[0]], fill=NAVY, width=5); return im

@functools.lru_cache(None)
def puff():
    im = Image.new("RGBA", (120, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((6, 6, 114, 114), fill=(238, 232, 250), outline=NAVY, width=6); return im

@functools.lru_cache(None)
def glow(col, R=260, a=120):
    im = Image.new("RGBA", (R * 2, R * 2), col + (0,)); m = Image.new("L", (R * 2, R * 2), 0)
    ImageDraw.Draw(m).ellipse((R * 0.45, R * 0.45, R * 1.55, R * 1.55), fill=a)
    im.putalpha(m.filter(ImageFilter.GaussianBlur(R * 0.28))); return im

@functools.lru_cache(None)
def moon():
    im = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((10, 10, 210, 210), fill=(255, 226, 120), outline=NAVY, width=9)
    m = Image.new("L", (220, 220), 0); ImageDraw.Draw(m).ellipse((70, -10, 250, 170), fill=255)
    cut = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); im.paste(cut, (0, 0), m)
    d = ImageDraw.Draw(im); d.arc((70, -10, 250, 170), 95, 205, fill=NAVY, width=9)
    return with_shadow(im, 8, 8, 0.25, 24)

@functools.lru_cache(None)
def floater(kind):
    """small floating objects in the cabin (no water/cup — nothing that hints the answer)"""
    im = Image.new("RGBA", (200, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if kind.startswith("book"):
        col = {"book1": (230, 80, 80), "book2": (70, 160, 110), "book3": (250, 180, 50)}[kind]
        d.rounded_rectangle((40, 30, 160, 170), radius=10, fill=col, outline=NAVY, width=8)
        d.rectangle((48, 38, 70, 162), fill=tuple(int(v * 0.75) for v in col))
        d.line([(90, 70), (140, 70)], fill=WHITE, width=8); d.line([(90, 95), (130, 95)], fill=WHITE, width=8)
    elif kind == "pencil":
        d.polygon([(20, 120), (150, 40), (170, 72), (40, 152)], fill=YEL, outline=NAVY)
        d.polygon([(150, 40), (190, 22), (170, 72)], fill=(245, 215, 170), outline=NAVY)
        d.line([(20, 120), (150, 40), (190, 22), (170, 72), (40, 152), (20, 120)], fill=NAVY, width=7)
        d.polygon([(20, 120), (40, 152), (12, 150), (6, 128)], fill=(240, 130, 150), outline=NAVY)
    elif kind == "apple":
        d.ellipse((30, 50, 170, 180), fill=(230, 60, 60), outline=NAVY, width=8)
        d.line([(100, 55), (108, 18)], fill=NAVY, width=9)
        d.ellipse((110, 16, 160, 46), fill=(80, 180, 90), outline=NAVY, width=6)
        d.ellipse((60, 80, 85, 105), fill=(255, 200, 200))
    elif kind == "sock":
        p = [(70, 20), (130, 20), (130, 120), (175, 150), (160, 185), (70, 160)]
        d.polygon(p, fill=(120, 190, 240)); d.line(p + [p[0]], fill=NAVY, width=8, joint="curve")
        d.rectangle((70, 20, 130, 45), fill=WHITE, outline=NAVY, width=6)
    elif kind == "ball":
        d.ellipse((30, 30, 170, 170), fill=(255, 140, 60), outline=NAVY, width=8)
        d.arc((30, 30, 170, 170), 0, 360, fill=NAVY, width=8); d.line([(100, 30), (100, 170)], fill=NAVY, width=6)
        d.arc((-10, 30, 90, 170), -60, 60, fill=NAVY, width=6); d.arc((110, 30, 210, 170), 120, 240, fill=NAVY, width=6)
    elif kind == "wrench":
        d.line([(50, 150), (140, 60)], fill=NAVY, width=34); d.line([(50, 150), (140, 60)], fill=(175, 185, 205), width=20)
        d.ellipse((115, 20, 185, 90), fill=(175, 185, 205), outline=NAVY, width=8)
        d.polygon([(150, 30), (175, 10), (195, 45), (165, 60)], fill=(0, 0, 0, 0))
        d.ellipse((25, 125, 75, 175), fill=(175, 185, 205), outline=NAVY, width=8)
    elif kind == "headset":
        d.arc((40, 30, 160, 150), 180, 360, fill=NAVY, width=18); d.arc((40, 30, 160, 150), 180, 360, fill=(90, 100, 130), width=8)
        for x in (28, 140): d.rounded_rectangle((x, 85, x + 34, 150), radius=12, fill=(240, 90, 90), outline=NAVY, width=7)
    return with_shadow(im, 8, 8, 0.2, 20)

@functools.lru_cache(None)
def xmark(size=150, col=RED):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im); m = size * 0.18
    for p, q in [((m, m), (size - m, size - m)), ((size - m, m), (m, size - m))]:
        d.line([p, q], fill=NAVY, width=int(size * 0.24)); d.line([p, q], fill=col, width=int(size * 0.15))
    return im

@functools.lru_cache(None)
def no_red_icon():
    """mini red dress with an X: «سارة ما تحب الأحمر»"""
    c = Image.new("RGBA", (230, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.ellipse((5, 5, 225, 225), fill=WHITE, outline=NAVY, width=9)
    dr = img("dress_r"); s = 175 / dr.height; dr = dr.resize((int(dr.width * s), 175), Image.LANCZOS)
    c.alpha_composite(dr, (115 - dr.width // 2, 28))
    c.alpha_composite(xmark(170), (30, 30))
    return with_shadow(c, 9, 9, 0.25, 24)

@functools.lru_cache(None)
def sky_icon():
    """sky-blue cloud: «لمى لابسة لون السما»"""
    c = Image.new("RGBA", (230, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.ellipse((5, 5, 225, 225), fill=(205, 232, 252), outline=NAVY, width=9)
    for b in [(40, 95, 120, 165), (80, 65, 165, 150), (125, 95, 195, 165), (40, 120, 195, 170)]:
        d.ellipse(b, fill=SKY) if b[1] != 120 else d.rounded_rectangle(b, radius=25, fill=SKY)
    d.arc((40, 95, 120, 165), 100, 270, fill=NAVY, width=7); d.arc((80, 65, 165, 150), 190, 350, fill=NAVY, width=7)
    d.arc((125, 95, 195, 165), 270, 80, fill=NAVY, width=7); d.line([(65, 170), (170, 170)], fill=NAVY, width=7)
    return with_shadow(c, 9, 9, 0.25, 24)

@functools.lru_cache(None)
def comment_bar(text):
    t = txt(text, 62, WHITE, shadow=False, padx=0, pady=0)
    w, h = t.width + 190, 146
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=34, fill=NAVY, outline=WHITE, width=6)
    bx = w - 120
    d.rounded_rectangle((bx, 38, bx + 84, 98), radius=14, fill=WHITE)
    d.polygon([(bx + 18, 96), (bx + 40, 96), (bx + 14, 118)], fill=WHITE)
    for k in range(3): d.ellipse((bx + 18 + k * 20, 62, bx + 28 + k * 20, 72), fill=NAVY)
    im.alpha_composite(t, (40, (h - t.height) // 2))
    return with_shadow(im)

@functools.lru_cache(None)
def countdown_img(n, frac, D=270):
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((4, 4, D - 4, D - 4), fill=WHITE, outline=NAVY, width=10)
    d.arc((22, 22, D - 22, D - 22), -90, -90 + 360 * frac / 60, fill=RED if n <= 2 else YEL, width=26)
    d.arc((22, 22, D - 22, D - 22), -90, 270, fill=NAVY + (40,), width=2)
    d.text((D / 2, D / 2 + 6), "٠١٢٣٤٥"[n], font=font(140), fill=NAVY, anchor="mm")
    return with_shadow(im, 12, 12, 0.3, 30)

@functools.lru_cache(None)
def vs_badge():
    im = Image.new("RGBA", (170, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((5, 5, 165, 165), fill=YEL, outline=NAVY, width=9)
    d.text((85, 90), "VS", font=font(70), fill=WHITE, anchor="mm", stroke_width=7, stroke_fill=NAVY)
    return with_shadow(im, 9, 9, 0.25, 24)

@functools.lru_cache(None)
def rack():
    """clothes rail for the three dresses (dresses hang at x = 380 / 540 / 700 screen)"""
    im = Image.new("RGBA", (580, 460), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for x in (20, 560):
        d.rounded_rectangle((x - 11, 20, x + 11, 430), radius=10, fill=(235, 236, 248), outline=NAVY, width=7)
        d.rounded_rectangle((x - 50, 420, x + 50, 448), radius=12, fill=(235, 236, 248), outline=NAVY, width=7)
    d.rounded_rectangle((0, 8, 580, 36), radius=14, fill=(235, 236, 248), outline=NAVY, width=7)
    return with_shadow(im, 10, 10, 0.22, 30)

@functools.lru_cache(None)
def ground():
    """the pink planet's surface for the girls' scene"""
    im = Image.new("RGBA", (W, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((-700, 30, W + 700, 2400), fill=(248, 182, 212), outline=NAVY, width=11)
    d.ellipse((-640, 70, W + 640, 2400), outline=(255, 214, 232), width=14)
    rnd = np.random.RandomState(4)
    for _ in range(14):
        x, y, r = rnd.randint(30, W - 30), rnd.randint(150, 500), rnd.randint(14, 24)
        c = (238, 120, 165)
        d.ellipse((x - r, y - r, x, y), fill=c); d.ellipse((x, y - r, x + r, y), fill=c)
        d.polygon([(x - r, y - r / 2), (x + r, y - r / 2), (x, y + r)], fill=c)
    return im

# ---------------------------------------------------------------- backgrounds
@functools.lru_cache(None)
def space(): return Image.open("cut/space.png").convert("RGBA")
SHIP = Image.open("cut/ship_big.jpg").convert("RGBA")         # 3413 x 1920 (1344x756 picture at full height)
SW = SHIP.width
SC = 1920 / 756                                                # source px -> ship px
SCAM = [(12.6, 1.0, 1707, 960), (17.9, 1.0, 1707, 960), (18.7, 1.3, 1707, 1060), (20.5, 1.3, 1707, 1060),
        (21.0, 1.0, 1707, 960), (26.3, 1.0, 1707, 960), (26.9, 1.0, 820, 960), (29.6, 1.0, 820, 960),
        (30.1, 1.0, 1250, 960), (31.95, 1.0, 1250, 960), (32.45, 1.0, 2650, 960), (35.5, 1.0, 2650, 960),
        (36.0, 1.0, 1707, 960)]
def scam(t):
    z, x, y = SCAM[-1][1:] if t > SCAM[-1][0] else SCAM[0][1:]
    for (a, z0, x0, y0), (b, z1, x1, y1) in zip(SCAM, SCAM[1:]):
        if a <= t <= b:
            k = io((t - a) / (b - a)); z, x, y = lerp(z0, z1, k), lerp(x0, x1, k), lerp(y0, y1, k); break
    hw, hh = W / 2 / z, H / 2 / z
    return z, min(max(x, hw), SW - hw), min(max(y, hh), 1920 - hh)
def S(bx, by, t):            # ship px -> screen
    z, cx, cy = scam(t); return W / 2 + (bx - cx) * z, H / 2 + (by - cy) * z, z
def ship_layer(t):
    z, cx, cy = scam(t); hw, hh = W / 2 / z, H / 2 / z
    c = SHIP.crop(tuple(int(round(v)) for v in (cx - hw, cy - hh, cx + hw, cy + hh)))
    return c.resize((W, H), Image.BICUBIC) if c.size != (W, H) else c.copy()

DOME = (672 * SC, 452 * SC)            # crystal spot on the pillow inside the glass case
FLOAT = [("book1", 1000, 1790, 0.0), ("book2", 1130, 1800, 1.3), ("book3", 1260, 1785, 2.1), ("pencil", 1420, 1810, 0.7),
         ("apple", 2150, 1800, 1.9), ("sock", 560, 1800, 2.6), ("ball", 2450, 1790, 0.4), ("wrench", 2920, 1810, 1.1),
         ("headset", 2650, 1795, 2.9), ("book2", 3150, 1800, 3.4), ("apple", 800, 1805, 4.0), ("pencil", 1960, 1815, 4.6)]
G_OFF = 14.26

# ---------------------------------------------------------------- people
BOYS = [("S", "saad", "سعد", SAAD_C), ("M", "majed", "ماجد", MAJED_C), ("N", "nasser", "ناصر", NASSER_C)]
GIRLS = [("sara", "سارة"), ("lama", "لمى"), ("reem", "ريم")]
X3 = [820, 540, 260]                    # right-to-left: first named on the right
@functools.lru_cache(None)
def token(name, col, D=300):
    ch = img(name); hx, hy, hw = ch.width * 0.5, ch.height * 0.25, ch.width * 1.0
    s = (D * 0.95) / hw
    c = ch.resize((int(ch.width * s), int(ch.height * s)), Image.LANCZOS)
    inner = Image.new("RGBA", (D, D), tuple(int(lerp(v, 255, 0.72)) for v in col) + (255,))
    inner.alpha_composite(c, (int(D / 2 - hx * s), int(D * 0.52 - hy * s)))
    m = Image.new("L", (D, D), 0); ImageDraw.Draw(m).ellipse((0, 0, D - 1, D - 1), fill=255)
    out = Image.new("RGBA", (D + 40, D + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    d.ellipse((0, 0, D + 39, D + 39), fill=NAVY); d.ellipse((6, 6, D + 33, D + 33), fill=WHITE)
    d.ellipse((12, 12, D + 27, D + 27), fill=col)
    inn = inner.resize((D - 24, D - 24), Image.LANCZOS); mm = m.resize((D - 24, D - 24), Image.LANCZOS)
    inn.putalpha(mm); out.alpha_composite(inn, (32, 32))
    return with_shadow(out, 14, 12, 0.25, 40)

@functools.lru_cache(None)
def name_pill(text, col, size=50): return txt(text, size, WHITE, col, 30, 6)

# ---------------------------------------------------------------- timeline (voice_edit seconds)
CD0, CD1 = GAP, GAP + 5
BOYS_IN, SHIP_IN = 10.40, 12.62
INTRO3, SAYS0, ASK_B, CMT_B = 20.84, 26.40, 35.81, 36.84
GIRLS_PL, GIRLS_IN = 38.55, 40.45
END_IN = 53.95
B_NAME = {"S": 22.36, "M": 23.07, "N": 23.86}
B_SAY = {"S": (26.61, 29.62), "M": (29.95, 31.97), "N": (32.21, 35.55)}
B_SPOT = {"S": (1060, 1180), "M": (1440, 1180), "N": (2420, 1180)}       # ship px where each one floats while talking
G_NAME = {"sara": 41.64, "lama": 42.35, "reem": 42.99}
DRESS_T = {"dress_r": 44.95, "dress_b": 45.59, "dress_y": 46.35}
DRESS_X = {"dress_r": 700, "dress_b": 540, "dress_y": 380}
ASK_G, CMT_G = 50.70, 52.41
VOTE_B, VOTE_G = 55.71, 56.51

TITLES = [
    (0.00, 2.65, "مين أذكى…", 120, WHITE, 270, None),
    (2.77, 10.30, "اختار كوكبك!", 116, YEL, 270, None),
    (3.97, 10.30, "معك خمس ثواني!", 84, WHITE, 400, None),
    (10.55, 11.60, "كوكب الشباب…", 110, WHITE, 270, None),
    (11.77, 12.62, "جريمة!", 170, RED, 420, None),
    (12.87, 14.10, "في مركبة فضائية…", 96, WHITE, 270, None),
    (14.26, 17.75, "الجاذبية انقطعت", 98, YEL, 270, None),
    (15.53, 17.75, "طول الليل…", 84, WHITE, 400, None),
    (16.33, 17.75, "وكل شي صار يطير!", 84, WHITE, 400, None),
    (17.95, 18.65, "وفجأة…", 130, YEL, 270, None),
    (18.75, 20.70, "حجر الطاقة", 112, WHITE, 270, None),
    (19.88, 20.70, "انسرق!", 160, RED, 410, None),
    (20.84, 24.50, "ثلاثة كانوا في المركبة:", 80, WHITE, 270, None),
    (24.64, 26.30, "وواحد منهم", 96, WHITE, 270, None),
    (25.80, 26.30, "يكذب!", 150, YEL, 410, None),
    (27.61, 29.60, "كنت نايم…", 74, WHITE, 410, SAAD_C),
    (28.51, 29.60, "مربوط في كيس النوم", 66, WHITE, 540, SAAD_C),
    (30.99, 31.95, "كنت أقرأ كتاب", 74, WHITE, 410, MAJED_C),
    (33.24, 35.52, "صبّيت لنفسي كاس ماي…", 66, WHITE, 410, NASSER_C),
    (34.98, 35.52, "وشربته", 74, WHITE, 540, NASSER_C),
    (35.81, 38.40, "مين السارق؟", 124, YEL, 300, None),
    (38.64, 40.30, "وهلّا…", 120, WHITE, 270, None),
    (39.43, 40.30, "كوكب البنات!", 120, (255, 160, 200), 410, None),
    (40.64, 43.50, "ثلاث بنات:", 104, WHITE, 270, None),
    (43.63, 46.95, "وثلاث فساتين:", 100, WHITE, 270, None),
    (47.08, 48.70, "سارة ما تحب الأحمر", 70, WHITE, 300, GIRL),
    (48.81, 50.55, "ولمى لابسة لون السما", 68, WHITE, 300, GIRL),
    (50.70, 53.90, "مين لابسة", 100, WHITE, 255, None),
    (50.95, 53.90, "الفستان الأحمر؟", 100, RED, 385, None),
    (54.10, END, "وصوّتوا!", 124, YEL, 270, None),
    (54.85, END, "مين أذكى؟", 104, WHITE, 410, None),
]

def title(cv, t, items):
    for a, b, text, size, fill, y, pill in items:
        if not (a <= t <= b + 0.2): continue
        put(cv, ("T", text, size, fill, pill), txt(text, size, fill, pill), 540, y, ob((t - a) / 0.35), 1 - cl((t - b) / 0.2))

def words_rtl(cv, t, words, y, gap=26, o=1.0):
    ims = [txt(w, sz, f, None, 8, 14) for _, w, sz, f in words]
    P = 76
    total = sum(i.width - P for i in ims) + gap * (len(ims) - 1)
    x = 540 + total / 2
    for (a, w, sz, f), im in zip(words, ims):
        if t >= a: put(cv, ("W", w, sz, f), im, x - (im.width - P) / 2, y, ob((t - a) / 0.35), o)
        x -= (im.width - P) + gap

def tops(cv, t):
    if t < 10.45:
        pose = "T13" if t < 2.77 else ("T28" if t < CD0 else "T12")
        im = img(pose); s = 430 / im.height * ob(t / 0.45) * bump(t, 2.77, 0.3, 0.06) * (1 - ic((t - 10.2) / 0.25))
        put(cv, ("tops", pose), with_shadow(im), 165, 1935 - im.height * s / 2, s, 1)

# ---------------------------------------------------------------- scenes
PL_B, PL_G = (275, 900), (805, 900)            # intro planets
def planets_intro(cv, t):
    """t < SHIP_IN: two planets, countdown, then the blue one zooms in"""
    for key, (px, py), a, lab, col, label_t in [("planet_b", PL_B, 0.97, "كوكب الشباب", BOY, 0.97),
                                                 ("planet_g", PL_G, 1.76, "كوكب البنات", GIRL, 1.76)]:
        if t < a: continue
        s = 1.55 * ob((t - a) / 0.45)
        x, y = px, py + 14 * math.sin(t * 2.2 + px)
        o = 1.0
        if CD0 <= t < CD1:     # alternate pulse while choosing
            s *= 1 + 0.06 * math.sin((t - CD0) * math.pi * 2 + (0 if key == "planet_b" else math.pi))
        if key == "planet_b" and t >= BOYS_IN:
            k = io((t - BOYS_IN) / 0.9); x, y = lerp(px, 540, k), lerp(y, 980, k); s = lerp(s, 2.6, k)
            z = ic((t - 12.30) / 0.35); s *= 1 + 9 * z
        if key == "planet_g" and t >= BOYS_IN: o = 1 - cl((t - BOYS_IN) / 0.3)
        put(cv, ("gl", key), glow(col, 300, 140), x, y, 1.0 + 0.4 * (s > 2), o * 0.9)
        put(cv, (key, round(s, 2)), sh(key), x, y, round(s, 2), o)
        lo = 1 - cl((t - BOYS_IN) / 0.25)
        put(cv, ("np", lab), name_pill(lab, col, 56), px, 1135, ob((t - label_t) / 0.35), lo)
    if 1.76 <= t < BOYS_IN + 0.3:
        put(cv, ("vs",), vs_badge(), 540, 900, 0.85 * ob((t - 2.0) / 0.4), 1 - cl((t - BOYS_IN) / 0.25))
    if 3.97 <= t < CD1 + 0.3:
        rem = max(0.0, CD1 - max(t, CD0)); n = min(5, math.ceil(rem - 1e-6)) if t >= CD0 else 5
        frac = int(round(rem / 5 * 60))
        s = 1.0 * ob((t - 3.97) / 0.4) * (bump(t, CD1 - n, 0.25, 0.1) if CD0 <= t < CD1 else 1)
        put(cv, ("cd", n, frac), countdown_img(n, frac), 540, 1470, s, 1 - cl((t - CD1 - 0.05) / 0.25))

def boys_ship(cv, t):
    lay = ship_layer(t); o = cl((t - SHIP_IN + 0.15) / 0.3) * (1 - cl((t - GIRLS_PL) / 0.35))
    if o <= 0: return
    cv.alpha_composite(fade(lay, o))
    # floating objects: lift off when the gravity goes, then keep drifting
    lift = io((t - G_OFF - 0.2) / 1.6)
    for i, (kind, bx, by, ph) in enumerate(FLOAT):
        yy = by - 820 * lift * (0.75 + 0.25 * math.sin(ph * 1.7)) + 18 * math.sin(t * 1.3 + ph) * lift
        xx = bx + 40 * math.sin(t * 0.7 + ph * 2) * lift
        x, y, z = S(xx, yy, t)
        if -150 < x < W + 150:
            put(cv, ("fl", kind), floater(kind), x, y, 0.85 * z, o, rot=(t * 22 + ph * 50) * lift)
    # the energy crystal in the glass case, until it vanishes
    if t < 20.5:
        x, y, z = S(*DOME, t)
        gone = t >= 19.88
        if not gone:
            put(cv, ("gl", "cr"), glow((190, 120, 255), 260, 170), x, y, z * (1 + 0.08 * math.sin(t * 5)), o)
            s = z * 0.82 * bump(t, 18.75, 0.35, 0.2)
            put(cv, ("crystal", round(s, 3)), sh("crystal"), x, y - 6 * math.sin(t * 2), s, o * (1 - cl((t - 19.75) / 0.13)))
        else:
            p_ = oc((t - 19.88) / 0.5)
            for i in range(7):
                a = i * 0.9
                put(cv, ("puff",), puff(), x + math.cos(a) * 150 * p_, y + math.sin(a) * 110 * p_, (0.45 + 0.5 * p_) * z, o * (1 - cl((t - 20.2) / 0.3)))
            put(cv, ("q",), txt("؟", 170, RED), x + 230, y - 180, ob((t - 20.0) / 0.3), o * (1 - cl((t - 20.45) / 0.2)))
    if 15.53 <= t < 17.8:
        put(cv, ("moon",), moon(), 880, 640, 0.8 * ob((t - 15.53) / 0.4), 1 - cl((t - 17.6) / 0.2), rot=8 * math.sin(t * 3))

    # --- the three astronauts, floating
    if INTRO3 <= t < SAYS0 + 0.3:
        for i, (k, name, nm, col) in enumerate(BOYS):
            a = B_NAME[k] - 0.15 if k != "S" else 21.2
            a = min(a, B_NAME[k] - 0.1)
            if t < a: continue
            im = img(name); s = 560 / im.height * ob((t - a) / 0.45) * (1 - ic((t - SAYS0) / 0.3))
            x, y = X3[i], 1130 + 16 * math.sin(t * 2 + i * 2)
            put(cv, (name, round(s, 3)), sh(name), x, y, s, o, rot=6 * math.sin(t * 1.5 + i))
            put(cv, ("np", nm), name_pill(nm, col, 54), x, 1480 + 8 * math.sin(t * 2 + i * 2), ob((t - B_NAME[k]) / 0.35), o * (1 - cl((t - SAYS0) / 0.25)))
            if 25.80 <= t < 26.45:
                put(cv, ("qq",), txt("؟", 100, RED), x + 70, y - 330, ob((t - 25.85 - 0.1 * i) / 0.3), 1 - cl((t - 26.25) / 0.2), rot=12 * math.sin(t * 14 + i))
    # --- statements: speaker floats in the cabin, the others wait in the strip
    if SAYS0 <= t < ASK_B + 0.4:
        a_ = cl((t - SAYS0) / 0.35) * (1 - cl((t - ASK_B) / 0.3))
        strip = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(strip).rounded_rectangle((60, 1540, 1020, 1790), radius=60, fill=(255, 255, 255, int(235 * a_)), outline=NAVY + (int(255 * a_),), width=7)
        cv.alpha_composite(strip)
        for i, (k, name, nm, col) in enumerate(BOYS):
            a, b = B_SAY[k]
            if a - 0.1 <= t < b + 0.3 and t < ASK_B:
                bx, by = B_SPOT[k]; x, y, z = S(bx, by, t)
                im = img(name); s = 560 / im.height * ob((t - a + 0.1) / 0.45) * (1 - ic((t - b) / 0.3))
                y += 16 * math.sin(t * 2 + i)
                put(cv, (name, round(s, 3)), sh(name), x, y, s, 1, rot=5 * math.sin(t * 1.5 + i))
                # «X يقول:» above the statement
                if t < b: words_rtl(cv, t, [(a, nm, 100, col), (a + 0.3, "يقول:", 84, WHITE)], 270)
    # --- tokens: strip during statements, then big in the middle for the question
    for i, (k, name, nm, col) in enumerate(BOYS):
        if t < SAYS0 or t >= GIRLS_PL + 0.4: continue
        rx, ry = X3[i], 1665; bx, by = X3[i], 880
        if t < ASK_B:
            s = 0.5 * ob((t - SAYS0 - 0.1 * i) / 0.45); oo = 1.0
            a, b = B_SAY[k]
            if t >= B_SAY["S"][0]:
                if a <= t < b: s *= 1 + 0.25 * ob((t - a) / 0.35) - 0.25 * ic((t - b + 0.3) / 0.3)
                else: oo = 0.55
            x, y = rx, ry + 5 * math.sin(t * 3 + i)
        else:
            m = io((t - ASK_B - 0.06 * i) / 0.5)
            x, y, s = lerp(rx, bx, m), lerp(ry, by, m), lerp(0.5, 0.86, m); oo = 1.0
            if t >= CMT_B:
                ph = ((t - CMT_B) / 0.45) % 3
                if int(ph) == i: s *= 1 + 0.12 * math.sin(math.pi * (ph - int(ph)))
            y += 8 * math.sin(t * 3 + i)
        fo = 1 - cl((t - GIRLS_PL) / 0.35)
        put(cv, ("tok", name), token(name, col), x, y, s, oo * fo)
        if t >= ASK_B + 0.3:
            put(cv, ("np", nm), name_pill(nm, col, 54), x, 1085, ob((t - ASK_B - 0.3 - 0.1 * i) / 0.35), fo)
    if t >= CMT_B and t < GIRLS_PL + 0.4:
        put(cv, ("cbar", "b"), comment_bar("اكتب الحل في التعليقات"), 540, 1290 + 6 * math.sin(t * 3), ob((t - CMT_B) / 0.4) * 0.95, 1 - cl((t - GIRLS_PL) / 0.35))

def girls_trans(cv, t):
    """space again, the pink planet comes in and zooms (38.55 → 40.6)"""
    if not (GIRLS_PL <= t < GIRLS_IN + 0.3): return
    s = 2.0 * ob((t - 38.75) / 0.5) * (1 + 0.3 * io((t - 39.43) / 0.6)) * (1 + 9 * ic((t - 40.10) / 0.35))
    put(cv, ("gl", "g2"), glow(GIRL, 300, 140), 540, 960, 1.4, 0.9)
    put(cv, ("planet_g", round(s, 2)), sh("planet_g"), 540, 960 + 14 * math.sin(t * 2), round(s, 2), 1)

def girls_scene(cv, t):
    if t < GIRLS_IN - 0.1: return
    o = cl((t - GIRLS_IN + 0.1) / 0.3) * (1 - cl((t - END_IN) / 0.35))
    g = ground(); dy = int(30 * (1 - oc((t - GIRLS_IN) / 0.5)) + 600 * ic((t - END_IN) / 0.5))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.alpha_composite(g, (0, H - g.height + dy))
    cv.alpha_composite(fade(lay, o))
    # rack + dresses
    if t >= 43.63:
        ro = cl((t - 43.63) / 0.3) * o
        put(cv, ("rack",), rack(), 540, 745, ob((t - 43.63) / 0.4), ro)
        for key in ("dress_r", "dress_b", "dress_y"):
            a = DRESS_T[key]
            if t < a: continue
            s = 340 / img(key).height * ob((t - a) / 0.45)
            if key == "dress_r" and t >= ASK_G:
                s *= 1 + 0.07 * math.sin((t - ASK_G) * 6) * cl((t - ASK_G) / 0.3)
            sway = 3 * math.sin(t * 2 + DRESS_X[key])
            put(cv, (key, round(s, 3)), sh(key), DRESS_X[key], 525 + img(key).height * s / 2, s, o, rot=sway)
        if 44.95 <= t < 47.05:
            wo = 1 - cl((t - 46.85) / 0.2)
            words_rtl(cv, t, [(44.95, "أحمر،", 92, RED), (45.59, "أزرق،", 92, SKY), (46.35, "أصفر", 92, YEL)], 410, o=wo)
    # the girls
    for i, (name, nm) in enumerate(GIRLS):
        a = G_NAME[name]
        if t < a - 0.1: continue
        im = img(name); s = 540 / im.height * ob((t - a + 0.1) / 0.45)
        x = X3[i]; y = 1620 - im.height * s / 2 + dy
        if t >= CMT_G:
            ph = ((t - CMT_G) / 0.45) % 3
            if int(ph) == i: s *= 1 + 0.06 * math.sin(math.pi * (ph - int(ph)))
        put(cv, (name, round(s, 3)), sh(name), x, y, s, o)
        put(cv, ("np", nm), name_pill(nm, GIRL, 54), x, 1690 + dy, ob((t - a) / 0.35), o)
        if 51.6 <= t < END_IN + 0.3:
            put(cv, ("qq",), txt("؟", 96, RED), x, 1010 + dy, ob((t - 51.6 - 0.12 * i) / 0.3), o, rot=10 * math.sin(t * 6 + i))
    # clue icons above Sara / Lama (gone before the question so no girl is marked differently)
    if 47.9 <= t < ASK_G + 0.3:
        put(cv, ("ic", "r"), no_red_icon(), X3[0], 1005, 0.62 * ob((t - 47.9) / 0.4), o * (1 - cl((t - ASK_G) / 0.25)))
    if 49.75 <= t < ASK_G + 0.3:
        put(cv, ("ic", "s"), sky_icon(), X3[1], 1005, 0.62 * ob((t - 49.75) / 0.4), o * (1 - cl((t - ASK_G) / 0.25)))
    if t >= CMT_G:
        put(cv, ("cbar", "g"), comment_bar("اكتبي الحل في التعليقات"), 540, 1815, ob((t - CMT_G) / 0.4) * 0.92, o)

PL_EB, PL_EG = (280, 1420), (800, 1420)       # final planets: low, the middle stays empty for the poll
def end_scene(cv, t):
    if t < END_IN + 0.1: return
    for key, (px, py), lab, col, a, hit in [("planet_b", PL_EB, "الشباب", BOY, END_IN + 0.15, VOTE_B),
                                             ("planet_g", PL_EG, "البنات", GIRL, END_IN + 0.3, VOTE_G)]:
        s = 1.35 * ob((t - a) / 0.5) * bump(t, hit, 0.35, 0.18)
        y = py + 12 * math.sin(t * 2 + px)
        put(cv, ("gl", key), glow(col, 300, 140), px, y, 1.0, 0.9 * cl((t - a) / 0.4))
        put(cv, (key, round(s, 2)), sh(key), px, y, round(s, 2), 1)
        put(cv, ("np", lab), name_pill(lab, col, 64), px, 1640, ob((t - a - 0.15) / 0.4) * bump(t, hit, 0.35, 0.2), 1)

@functools.lru_cache(None)
def badge(text, col): return txt(text, 50, WHITE, col, 30, 6, WHITE)

# ---------------------------------------------------------------- frame
def frame(t):
    cv = space().copy()
    if t < SHIP_IN + 0.2: planets_intro(cv, t)
    if SHIP_IN - 0.2 <= t < GIRLS_PL + 0.4: boys_ship(cv, t)
    girls_trans(cv, t)
    if t >= GIRLS_IN - 0.1: girls_scene(cv, t)
    end_scene(cv, t)
    # white flashes on the two zoom-throughs
    for c in (12.62, 40.45):
        f = 1 - abs(t - c) / 0.25
        if f > 0: cv.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * f))))
    title(cv, t, TITLES)
    if t < 2.7:   # «الشباب» «ولا البنات؟»
        words_rtl(cv, t, [(0.97, "الشباب", 104, (130, 190, 255)), (1.76, "ولا البنات؟", 104, (255, 160, 200))], 400, o=1 - cl((t - 2.55) / 0.15))
    tops(cv, t)
    if SHIP_IN <= t < GIRLS_PL:
        put(cv, ("bdg", "b"), badge("كوكب الشباب", BOY), 540, 110, ob((t - SHIP_IN - 0.2) / 0.4), 1 - cl((t - GIRLS_PL + 0.3) / 0.3))
    if GIRLS_IN <= t < END_IN:
        put(cv, ("bdg", "g"), badge("كوكب البنات", GIRL), 540, 110, ob((t - GIRLS_IN - 0.2) / 0.4), 1 - cl((t - END_IN + 0.3) / 0.3))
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

sys.path.insert(0, HERE)
import sfx
SR = sfx.SR
def chime():
    n = int(SR * 0.9); tt = np.arange(n) / SR
    return sum(0.18 * np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.35) for f in (1320, 1760, 2640))
def tick():
    n = int(SR * 0.08); tt = np.arange(n) / SR
    return 0.5 * np.sin(2 * np.pi * 1900 * tt) * np.exp(-tt / 0.015)
def siren():
    n = int(SR * 0.9); tt = np.arange(n) / SR
    f = 700 + 250 * np.sign(np.sin(2 * np.pi * 3.3 * tt)); ph = 2 * np.pi * np.cumsum(f) / SR
    return 0.16 * np.sign(np.sin(ph)) * 0.5 * np.exp(-tt / 0.6) + 0.12 * np.sin(ph) * np.exp(-tt / 0.6)
sfx.FX.update(chime=chime, tick=tick, siren=siren)

EVENTS = [
    (0.10, "whooshS", .6), (0.97, "popB", .9), (1.76, "popB", .9), (2.0, "pop", .7), (2.77, "ding", .5),
    (3.97, "popB", .8),
    *[(CD0 + i, "tick", 1.0) for i in range(5)], (CD1, "ding", .8),
    (BOYS_IN, "whoosh", .8), (11.77, "siren", .8), (12.3, "rise", .5), (12.55, "whooshD", .9),
    (12.87, "pop", .6), (G_OFF, "boing", .6), (14.6, "whooshS", .5), (15.53, "chime", .4), (16.33, "boing", .5),
    (17.95, "drum", .7), (18.75, "coin", .7), (19.88, "whooshS", .9), (19.9, "boing", .7), (20.0, "wrong", .5),
    (21.2, "pop", .8), (B_NAME["M"] - 0.1, "pop", .8), (B_NAME["N"] - 0.1, "pop", .8),
    (24.64, "drum", .8), (25.80, "rattle", .7),
    (SAYS0, "whoosh", .7), (26.61, "popB", .8), (27.61, "pop", .6), (28.51, "pop", .6),
    (29.95, "whoosh", .7), (30.1, "popB", .8), (30.99, "pop", .6),
    (32.21, "whoosh", .7), (32.4, "popB", .8), (33.24, "pop", .6), (34.98, "pop", .6),
    (ASK_B, "whooshS", .7), (ASK_B + 0.2, "drum", .7), (CMT_B, "popB", .9), (CMT_B + 0.1, "ding", .5),
    (GIRLS_PL, "whooshD", .8), (38.75, "popB", .8), (39.43, "chime", .6), (40.1, "rise", .5), (40.4, "whooshD", .9),
    (G_NAME["sara"] - 0.1, "pop", .8), (G_NAME["lama"] - 0.1, "pop", .8), (G_NAME["reem"] - 0.1, "pop", .8),
    (43.63, "whooshS", .6), (DRESS_T["dress_r"], "popB", .8), (DRESS_T["dress_b"], "popB", .8), (DRESS_T["dress_y"], "popB", .8),
    (47.08, "pop", .7), (47.9, "wrong", .4), (48.81, "pop", .7), (49.75, "ding", .4),
    (ASK_G, "drum", .7), (51.6, "rattle", .6), (CMT_G, "popB", .9), (CMT_G + 0.1, "ding", .5),
    (END_IN, "whooshD", .8), (54.10, "popB", .8), (54.85, "pop", .7), (VOTE_B, "coin", .7), (VOTE_G, "coin", .7),
    (57.4, "chime", .6)]

if __name__ == "__main__":
    if len(sys.argv) == 3:
        a, b = float(sys.argv[1]), float(sys.argv[2])
        for tt in np.arange(a, b, 0.5): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    if len(sys.argv) == 2:
        for tt in map(float, sys.argv[1].split(",")): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    render("out/short5_raw.mp4")
    sfx.build(EVENTS, END, "out/Short5_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/short5_raw.mp4", "-i", "audio/voice_edit.mp3",
                    "-i", "out/Short5_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Short5_BoysVsGirls_preview.mp4"])
