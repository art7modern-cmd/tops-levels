"""Vertical Short 1080x1920 «القضية رقم ٥: قضية القصر» (Gulf voice).
Scene 1: the mansion cut-away (side view) at night — dark, lightning, lights flicker on, the millionaire's portrait, sirens.
Scene 2: the floor plan from above, bigger than the screen; camera visits the bedroom (chalk outline + tape),
the stairs (maid + candlestick) and the kitchen (butler). Answer: the butler (knew about the window). Not revealed.
Run from kit_short/short7:  python3 ../tools/short7.py [t1,t2,...]"""
import sys, os, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H, FPS = 1080, 1920, 30
NAVY = (20, 35, 74); WHITE = (255, 255, 255); YEL = (255, 201, 40); RED = (232, 62, 62)
WIFE_C, MAID_C, BUT_C = (150, 90, 205), (40, 150, 160), (90, 92, 110)
END = 45.4
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Omnes.ttf"); TOPS = os.path.join(HERE, "..", "tops")
os.makedirs("out", exist_ok=True); os.makedirs("ref", exist_ok=True)

def cl(x): return max(0.0, min(1.0, x))
def ob(x, s=1.9):
    x = cl(x) - 1; return x * x * ((s + 1) * x + s) + 1
def oc(x): x = cl(x); return 1 - (1 - x) ** 3
def ic(x): x = cl(x); return x ** 3
def io(x): x = cl(x); return 3 * x * x - 2 * x * x * x
def lerp(a, b, k): return a + (b - a) * k
def bump(t, a, d=0.32, amt=0.15): return 1 + amt * math.sin(math.pi * cl((t - a) / d))

@functools.lru_cache(None)
def img(name):
    p = f"cut/{name}.png" if os.path.exists(f"cut/{name}.png") else os.path.join(TOPS, f"{name}.png")
    return Image.open(p).convert("RGBA")
def with_shadow(im, blur=12, dy=12, op=0.22, pad=40):
    w, h = im.width + 2 * pad, im.height + 2 * pad
    a = Image.new("L", (w, h), 0); a.paste(im.getchannel("A"), (pad, pad + dy))
    a = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * op))
    s = Image.new("RGBA", (w, h), NAVY + (0,)); s.putalpha(a); s.alpha_composite(im, (pad, pad)); return s
@functools.lru_cache(None)
def sh(name): return with_shadow(img(name))
@functools.lru_cache(None)
def font(size): return ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
@functools.lru_cache(None)
def txt(text, size, fill=WHITE, pill=None, padx=36, pady=14, outline=NAVY, shadow=True):
    stroke = max(5, size // 9); f = font(size)
    bb = ImageDraw.Draw(Image.new("RGBA", (10, 10))).textbbox((0, 0), text, font=f, stroke_width=stroke)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]; w, h = tw + 2 * padx, th + 2 * pady + 12
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if pill: d.rounded_rectangle((3, 3, w - 4, h - 4), radius=min(h // 2, 44), fill=pill, outline=outline, width=7)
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

# ---------------------------------------------------------------- people
SUS = {"W": ("wife", "الزوجة", WIFE_C, (110, 150), 190), "M": ("maid", "الخادمة", MAID_C, (160, 140), 200),
       "B": ("butler", "كبير الخدم", BUT_C, (130, 150), 215)}
ORDER = "WMB"
@functools.lru_cache(None)
def token(k, D=300):
    name, ar, col, (hx, hy), hw = SUS[k]
    ch = img(name); s = (D * 0.82) / hw
    c = ch.resize((int(ch.width * s), int(ch.height * s)), Image.LANCZOS)
    inner = Image.new("RGBA", (D, D), tuple(int(lerp(v, 255, 0.72)) for v in col) + (255,))
    inner.alpha_composite(c, (int(D / 2 - hx * s), int(D * 0.55 - hy * s)))
    m = Image.new("L", (D, D), 0); ImageDraw.Draw(m).ellipse((0, 0, D - 1, D - 1), fill=255)
    out = Image.new("RGBA", (D + 40, D + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    d.ellipse((0, 0, D + 39, D + 39), fill=NAVY); d.ellipse((6, 6, D + 33, D + 33), fill=WHITE); d.ellipse((12, 12, D + 27, D + 27), fill=col)
    inn = inner.resize((D - 24, D - 24), Image.LANCZOS); mm = m.resize((D - 24, D - 24), Image.LANCZOS)
    inn.putalpha(mm); out.alpha_composite(inn, (32, 32))
    return with_shadow(out, 14, 12, 0.25, 40)
@functools.lru_cache(None)
def name_pill(k, size=50): return txt(SUS[k][1], size, WHITE, SUS[k][2], 30, 6)

# ---------------------------------------------------------------- props
@functools.lru_cache(None)
def sparkle(col=YEL):
    im = Image.new("RGBA", (90, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    p = [(45, 2), (55, 35), (88, 45), (55, 55), (45, 88), (35, 55), (2, 45), (35, 35)]
    d.polygon(p, fill=col); d.line(p + [p[0]], fill=NAVY, width=5); return im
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
def ring(col, R=120, w=12):
    im = Image.new("RGBA", (2 * R + 20, 2 * R + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((10, 10, 2 * R + 10, 2 * R + 10), outline=NAVY, width=w + 8); d.ellipse((14, 14, 2 * R + 6, 2 * R + 6), outline=col, width=w)
    return im
@functools.lru_cache(None)
def comment_bar():
    t = txt("اكتب جوابك في التعليقات", 66, WHITE, shadow=False, padx=0, pady=0)
    w, h = t.width + 190, 150
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=34, fill=NAVY, outline=WHITE, width=6)
    bx = w - 120
    d.rounded_rectangle((bx, 38, bx + 84, 98), radius=14, fill=WHITE); d.polygon([(bx + 18, 96), (bx + 40, 96), (bx + 14, 118)], fill=WHITE)
    for k in range(3): d.ellipse((bx + 18 + k * 20, 62, bx + 28 + k * 20, 72), fill=NAVY)
    im.alpha_composite(t, (40, (h - t.height) // 2)); return with_shadow(im)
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
    d.ellipse((85, 170, 135, 220), fill=col, outline=NAVY, width=8); d.ellipse((95, 5, 125, 35), fill=col, outline=NAVY, width=7)
    return with_shadow(im)

# ---------------------------------------------------------------- scene 1: the mansion cut-away
SIDE = Image.open("raw/B37side.jpg").convert("RGB")
SK = 1000 / SIDE.height; SW = int(SIDE.width * SK); SY0 = 560    # mansion 1000 px tall inside a 1920-tall world with sky + garden
@functools.lru_cache(None)
def side_world():
    im = SIDE.resize((SW, 1000), Image.LANCZOS)
    top = np.array(im.crop((0, 0, SW, 6))).reshape(-1, 3).mean(0); bot = np.array(im.crop((0, 994, SW, 1000))).reshape(-1, 3).mean(0)
    w = Image.new("RGB", (SW, H)); d = ImageDraw.Draw(w)
    for y in range(SY0):
        k = y / SY0; d.line([(0, y), (SW, y)], fill=tuple(int(v) for v in lerp(top * 0.82, top, k)))
    for y in range(SY0 + 1000, H):
        k = (y - SY0 - 1000) / (H - SY0 - 1000); d.line([(0, y), (SW, y)], fill=tuple(int(v) for v in lerp(bot, bot * 0.8, k)))
    w.paste(im, (0, SY0))
    for i in range(7):        # a few code clouds in the extended sky
        cx, cy, r = 120 + i * 260, 120 + (i * 73) % 300, 60 + (i * 37) % 40
        for dx, dy, rr in ((0, 0, r), (r * 0.8, 10, r * 0.75), (-r * 0.8, 12, r * 0.7)):
            d.ellipse((cx + dx - rr, cy + dy - rr * 0.6, cx + dx + rr, cy + dy + rr * 0.6), fill=(255, 255, 255))
    big = w.resize((SW * 2, H * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 50, 2))
    return big.convert("RGBA")
SCAM = [(0, 1.0, SW / 2, 960), (8.2, 1.08, SW / 2, 1000), (9.37, 1.08, SW / 2, 1000), (10.4, 2.1, 540, 900), (12.66, 2.2, 540, 900)]
def scam(t):
    z, x, y = SCAM[-1][1:] if t > SCAM[-1][0] else SCAM[0][1:]
    for (a, z0, x0, y0), (b, z1, x1, y1) in zip(SCAM, SCAM[1:]):
        if a <= t <= b:
            k = io((t - a) / (b - a)); z, x, y = lerp(z0, z1, k), lerp(x0, x1, k), lerp(y0, y1, k); break
    hw, hh = W / 2 / z, H / 2 / z
    return z, min(max(x, hw), SW - hw), min(max(y, hh), H - hh)
def side_layer(t):
    z, cx, cy = scam(t); hw, hh = W / 2 / z, H / 2 / z
    c = side_world().crop(tuple(int(round(v * 2)) for v in (cx - hw, cy - hh, cx + hw, cy + hh)))
    return c.resize((W, H), Image.BICUBIC)
def dark(t):
    """1 = night / power out, 0 = lights on"""
    pat = [(0, 1), (6.16, 0.0), (6.28, 1), (6.45, 0.2), (6.6, 1), (6.95, 0.35), (7.1, 1), (7.9, 0.55), (8.05, 0.9)]
    v = 1
    for a, x in pat:
        if t >= a: v = x
    return v * (1 - io((t - 8.15) / 0.3))
@functools.lru_cache(None)
def night(a): return Image.new("RGBA", (W, H), (10, 18, 52, a))
@functools.lru_cache(None)
def vign():
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W * 0.6)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2)
    return np.clip((r - 0.6) / 0.45, 0, 1)
@functools.lru_cache(None)
def siren(col):
    a = (vign() * 190).astype(np.uint8); im = Image.new("RGBA", (W, H), col + (0,)); im.putalpha(Image.fromarray(a)); return im

# ---------------------------------------------------------------- scene 2: the floor plan from above
PLAN = Image.open("raw/B37plan.png").convert("RGBA")       # 1080 x 1920 = map px
PBIG = PLAN.resize((2160, 3840), Image.LANCZOS)
PLAN_IN = 12.66
PCAM = [(PLAN_IN, 1.0, 540, 960), (19.0, 1.0, 540, 960), (19.6, 1.6, 470, 420), (23.2, 1.6, 470, 420),
        (23.8, 1.6, 575, 840), (29.6, 1.6, 575, 840), (30.2, 1.55, 380, 1500), (35.8, 1.55, 380, 1500), (36.4, 1.0, 540, 960)]
def pcam(t):
    z, x, y = PCAM[-1][1:] if t > PCAM[-1][0] else PCAM[0][1:]
    for (a, z0, x0, y0), (b, z1, x1, y1) in zip(PCAM, PCAM[1:]):
        if a <= t <= b:
            k = io((t - a) / (b - a)); z, x, y = lerp(z0, z1, k), lerp(x0, x1, k), lerp(y0, y1, k); break
    hw, hh = W / 2 / z, H / 2 / z
    return z, min(max(x, hw), W - hw), min(max(y, hh), H - hh)
def MP(px, py, t):
    z, cx, cy = pcam(t); return W / 2 + (px - cx) * z, H / 2 + (py - cy) * z, z
def plan_layer(t):
    z, cx, cy = pcam(t); hw, hh = W / 2 / z, H / 2 / z
    c = PBIG.crop(tuple(int(round(v * 2)) for v in (cx - hw, cy - hh, cx + hw, cy + hh)))
    lay = c.resize((W, H), Image.BICUBIC)
    draw_crime_scene(lay, t)
    return lay

CHALK = (660, 430)       # chalk outline on the bedroom floor (map px)
def draw_crime_scene(lay, t):
    d = ImageDraw.Draw(lay)
    # chalk outline (no body)
    x, y, z = MP(*CHALK, t); s = z * 0.62
    def P(px, py): return (x + px * s, y + py * s)
    body = [P(-40, -60), P(40, -60), P(60, 60), P(110, 120), P(90, 140), P(40, 90), P(30, 180), P(-10, 180), P(-5, 90),
            P(-30, 90), P(-40, 180), P(-80, 180), P(-60, 70), P(-120, 110), P(-130, 85), P(-60, 30)]
    d.line(body + [body[0]], fill=(250, 250, 250), width=max(3, int(9 * s)), joint="curve")
    hx, hy = P(0, -110); r = 52 * s
    d.ellipse((hx - r, hy - r, hx + r, hy + r), outline=(250, 250, 250), width=max(3, int(9 * s)))
    # police tape across the bedroom doorway
    tape(lay, MP(690, 615, t), MP(800, 580, t), z)
    tape(lay, MP(540, 560, t), MP(860, 470, t), z, 0.9)
def tape(lay, a, b, z, o=1.0):
    (x0, y0, _), (x1, y1, _) = a, b
    L = math.hypot(x1 - x0, y1 - y0); ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    th = int(34 * z); im = Image.new("RGBA", (int(L) + 20, th), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width, th), fill=(255, 210, 40, int(255 * o)), outline=NAVY + (int(255 * o),), width=3)
    f = font(max(10, int(th * 0.6))); x = 10
    while x < im.width:
        d.text((x, th / 2), "ممنوع الاقتراب", font=f, fill=(20, 20, 20, int(255 * o)), anchor="lm"); x += int(th * 6)
    im = im.rotate(-ang, Image.BICUBIC, expand=True)
    paste_clip(lay, im, int((x0 + x1) / 2 - im.width / 2), int((y0 + y1) / 2 - im.height / 2))

# ---------------------------------------------------------------- timeline
TOK_BIG = {"W": (850, 860), "M": (540, 860), "B": (230, 860)}       # right-to-left
TOK_ROW = {"W": (810, 1665), "M": (540, 1665), "B": (270, 1665)}
NAME_T = {"W": 14.22, "M": 14.97, "B": 15.83}
SPEAK = {"W": (19.14, 23.10), "M": (23.35, 29.55), "B": (29.79, 35.80)}
SPOT = {"W": ("wife", (300, 570), 300), "M": ("maid", (585, 930), 300), "B": ("butler", (520, 1560), 300)}
ASK, HIT = 36.09, {"W": 38.69, "M": 39.50, "B": 40.36}
COMMENT, SUB = 41.61, 43.34
def tok_state(k, t):
    i = ORDER.index(k); bx, by = TOK_BIG[k]; rx, ry = TOK_ROW[k]
    if t < NAME_T[k] - 0.05: return bx, by, 0, 0
    if t < SPEAK["W"][0] - 0.1:
        s = 0.86 * ob((t - NAME_T[k]) / 0.45) * bump(t, NAME_T[k], 0.32, 0.12)
        return bx, by + 8 * math.sin(t * 3 + i), s, 1
    if t < ASK:
        m = io((t - SPEAK["W"][0] + 0.1) / 0.5)
        x, y, s = lerp(bx, rx, m), lerp(by, ry, m), lerp(0.86, 0.5, m); o = 1
        a, b = SPEAK[k]
        if t >= SPEAK["W"][0] + 0.4:
            if a <= t < b: s *= 1 + 0.25 * ob((t - a) / 0.35) - 0.25 * ic((t - b + 0.3) / 0.3)
            else: o = 0.55
        return x, y + 5 * math.sin(t * 3 + i), s, o
    m = io((t - ASK - 0.06 * i) / 0.5)
    x, y, s = lerp(rx, bx, m), lerp(ry, by, m), lerp(0.5, 0.86, m)
    s *= bump(t, HIT[k], 0.32, 0.18)
    if t >= COMMENT:
        ph = ((t - COMMENT) / 0.45) % 3
        if int(ph) == i: s *= 1 + 0.12 * math.sin(math.pi * (ph - int(ph)))
    return x, y + 8 * math.sin(t * 3 + i), s, 1

LOW1, LOW2, LOW3 = 1150, 1272, 1394
TITLES = [
    (0.00, 2.80, "أرسل هذا الفيديو", 92, WHITE, 300, None), (1.30, 2.80, "لأذكى خويّ عندك!", 124, YEL, 440, None),
    (3.06, 4.50, "إذا حلّيت هالقضية…", 92, WHITE, 300, None),
    (4.61, 8.25, "فأنت يا عبقري…", 104, YEL, 300, None), (6.16, 8.25, "يا سايكوباث!", 132, RED, 440, None),
    (8.40, 9.30, "المليونير…", 124, YEL, 300, None),
    (9.37, 12.55, "انلقى مقتول!", 124, RED, 300, None), (10.60, 12.55, "في غرفة نومه… فوق!", 84, WHITE, 430, None),
    (12.66, 14.10, "ثلاثة كانوا في القصر:", 86, WHITE, 300, None),
    (16.94, 18.95, "وواحد منهم", 92, WHITE, 290, None), (18.03, 18.95, "هو القاتل!", 140, RED, 430, None),
    (20.23, 23.05, "الصبح طلعت أصحّيه…", 64, WHITE, LOW2, WIFE_C), (21.90, 23.05, "ولقيته على الأرض!", 64, WHITE, LOW3, WIFE_C),
    (23.35, 26.00, "الخادمة…", 112, WHITE, 300, None), (24.22, 26.00, "لقوا معها سلاح الجريمة!", 78, RED, 430, None),
    (26.76, 29.50, "لقيت الشمعدان مرمي على الدرج…", 56, WHITE, 430, MAID_C), (28.91, 29.50, "وشلته!", 66, WHITE, 555, MAID_C),
    (31.18, 35.75, "أنا ما طلعت من المطبخ طول الليل…", 54, WHITE, 430, BUT_C),
    (33.44, 35.75, "حتى ما سمعت صوت الشباك وهو ينكسر!", 52, WHITE, 555, BUT_C),
    (36.09, 37.60, "أوّل واحد يجاوب صح…", 88, WHITE, 300, None), (37.72, 38.60, "هو الأذكى!", 130, YEL, 430, None),
]
SAYS = [("W", 19.14, 20.10, "تقول:", LOW1), ("M", 26.10, 26.70, "تقول:", 300), ("B", 29.79, 31.10, "يقول:", 300)]
def title(cv, t):
    for a, b, text, size, fill, y, pill in TITLES:
        if a <= t <= b + 0.2:
            put(cv, ("T", text, size, fill, pill), txt(text, size, fill, pill), 540, y, ob((t - a) / 0.35), 1 - cl((t - b) / 0.2))
def words_rtl(cv, t, words, y, gap=26):
    ims = [txt(w, sz, f, None, 8, 14) for _, w, sz, f in words]; P = 76
    total = sum(i.width - P for i in ims) + gap * (len(ims) - 1); x = 540 + total / 2
    for (a, w, sz, f), im in zip(words, ims):
        if t >= a: put(cv, ("W", w, sz, f), im, x - (im.width - P) / 2, y, ob((t - a) / 0.35), 1)
        x -= (im.width - P) + gap

def tops(cv, t):
    if t < 3.1:
        pose = "T02" if t < 1.3 else "T22"; o = 1 - cl((t - 2.9) / 0.2)
        im = img(pose); s = 560 / im.height * ob(t / 0.45) * bump(t, 1.3, 0.3, 0.05)
        put(cv, ("tops", pose), with_shadow(im), 540, 1935 - im.height * s / 2, s, o)
    elif t >= ASK - 0.1:
        pose = "T29" if t < COMMENT else ("T08" if t < SUB else "T55")
        im = img(pose); s = 540 / im.height * ob((t - ASK + 0.1) / 0.45)
        put(cv, ("tops", pose), with_shadow(im), 190, 1940 - im.height * s / 2, s, 1)
@functools.lru_cache(None)
def case_badge(): return txt("القضية رقم ٥", 52, WHITE, NAVY, 30, 6, WHITE)

# ---------------------------------------------------------------- frame
def frame(t):
    if t < PLAN_IN + 0.5:
        cv = side_layer(t)
        dk = dark(t)
        if dk > 0.01: cv.alpha_composite(night(int(165 * dk)))
        for c in (6.16, 6.45, 6.95):         # lightning
            f = 1 - abs(t - c) / 0.07
            if f > 0: cv.alpha_composite(Image.new("RGBA", (W, H), (235, 240, 255, int(200 * f))))
        if 9.37 <= t < PLAN_IN + 0.5:          # sirens
            ph = (t - 9.37) * 2.6; o = cl((t - 9.37) / 0.3) * (1 - cl((t - PLAN_IN) / 0.4))
            col = (230, 40, 50) if int(ph) % 2 == 0 else (40, 90, 240)
            sv = siren(col).copy(); sv.putalpha(sv.getchannel("A").point(lambda v: int(v * o * (0.6 + 0.4 * abs(math.sin(ph * math.pi))))))
            cv.alpha_composite(sv)
        if 8.40 <= t < 11.0:                   # the millionaire's portrait
            s = 1.15 * ob((t - 8.4) / 0.45) * (1 - ic((t - 10.6) / 0.4))
            put(cv, ("por",), sh("portrait"), 540, 860, s, 1, rot=-4 + 2 * math.sin(t * 2))
            put(cv, ("pn",), txt("المليونير", 64, WHITE, NAVY, 30, 8, WHITE), 540, 1250, ob((t - 8.6) / 0.35), 1 - cl((t - 10.6) / 0.3))
    else:
        cv = Image.new("RGBA", (W, H), NAVY + (255,))
    if t >= PLAN_IN:
        lay = plan_layer(t)
        d_in = ob((t - PLAN_IN) / 0.6, 1.3); dy = int((1 - d_in) * -1920)
        if dy < -1:
            l2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); l2.paste(lay, (0, dy)); lay = l2
        cv.alpha_composite(lay)
        dimo = max(cl((t - 13.4) / 0.4) * (1 - cl((t - SPEAK["W"][0] + 0.4) / 0.4)), cl((t - ASK) / 0.5))
        if dimo > 0: cv.alpha_composite(night(int(130 * dimo)))
        # speakers in their rooms
        for k, (name, (px, py), hgt) in SPOT.items():
            a, b = SPEAK[k]
            if not (a - 0.1 <= t < b + 0.35): continue
            x, y, z = MP(px, py, t); hp = hgt * z; s = hp / img(name).height * ob((t - a + 0.1) / 0.45) * (1 - ic((t - b) / 0.35))
            put(cv, (name, round(s, 3)), sh(name), x, y - hp / 2 + 5 * math.sin(t * 3), s, 1)
        # the candlestick with the maid
        if 24.22 <= t < SPEAK["M"][1] + 0.3:
            x, y, z = MP(SPOT["M"][1][0] + 105, SPOT["M"][1][1] - 120, t)
            sc = 150 * z / img("candle").height * ob((t - 24.22) / 0.4) * (1 - ic((t - SPEAK["M"][1]) / 0.3))
            put(cv, ("ring", 130), ring(RED, 130), x, y, z * 0.75 * (1 + 0.06 * math.sin(t * 8)) * ob((t - 24.4) / 0.4), 1 - cl((t - 26.0) / 0.3))
            put(cv, ("candle", round(sc, 3)), sh("candle"), x, y, sc, 1, rot=-10)
        # token strip during statements
        if SPEAK["W"][0] <= t < ASK + 0.4:
            a_ = cl((t - SPEAK["W"][0]) / 0.4) * (1 - cl((t - ASK) / 0.3))
            strip = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(strip).rounded_rectangle((60, 1540, 1020, 1790), radius=60, fill=(255, 255, 255, int(235 * a_)), outline=NAVY + (int(255 * a_),), width=7)
            cv.alpha_composite(strip)
    for k in ORDER:
        x, y, s, o = tok_state(k, t)
        if s > 0.01: put(cv, ("tok", k), token(k), x, y, s, o)
        if NAME_T[k] <= t < SPEAK["W"][0] - 0.1:
            put(cv, ("np", k), name_pill(k), x, y + 190, ob((t - NAME_T[k]) / 0.35), 1 - cl((t - SPEAK["W"][0] + 0.4) / 0.3))
        elif t >= ASK + 0.3:
            put(cv, ("np", k), name_pill(k), x, 1068, ob((t - HIT[k]) / 0.35), 1)
    if 18.03 <= t < 19.1:
        for i, k in enumerate(ORDER):
            x, y, s, o = tok_state(k, t)
            put(cv, ("qq",), txt("؟", 100, RED), x, y - 120, ob((t - 18.1 - 0.1 * i) / 0.3), 1 - cl((t - 18.9) / 0.2), rot=12 * math.sin(t * 14 + i))
    if t < 3.12:     # opening plane
        p_ = oc((t - 0.25) / 0.7); q = ic((t - 1.3) / 0.5)
        x = lerp(1000, 640, p_) + 600 * q; y = lerp(1250, 720, p_) - 700 * q
        if t >= 0.25: put(cv, ("plane",), plane(), x, y, 0.75, 1, rot=10)
        put(cv, ("crown",), crown(), 975, 345, 0.42 * ob((t - 1.5) / 0.4), 1 - cl((t - 2.85) / 0.2), rot=-22 + 4 * math.sin(t * 5))
    if ASK <= t < 38.7:
        put(cv, ("crown",), crown(), 540, 640, 0.9 * ob((t - ASK - 0.1) / 0.45) * (1 - ic((t - 38.4) / 0.3)), 1, rot=4 * math.sin(t * 4))
        if t >= 37.72:
            for i in range(6):
                a = i * 1.047 + t
                put(cv, ("spk",), sparkle(), 540 + math.cos(a) * 190, 640 + math.sin(a) * 120, 0.6 * ob((t - 37.72 - 0.05 * i) / 0.3), 1)
    title(cv, t)
    for k, a, b, verb, y in SAYS:
        if a <= t < b:
            words_rtl(cv, t, [(a, SUS[k][1], 96 if k != "B" else 84, SUS[k][2]), (a + 0.3, verb, 80, WHITE)], y)
    if t >= HIT["W"]:
        words_rtl(cv, t, [(HIT["W"], "الزوجة،", 100, (200, 150, 255)), (HIT["M"], "الخادمة،", 100, (120, 220, 230))], 300)
        words_rtl(cv, t, [(HIT["B"], "ولا", 96, WHITE), (HIT["B"] + 0.2, "كبير الخدم؟", 96, (210, 210, 225))], 440)
    if t >= COMMENT:
        put(cv, ("cbar",), comment_bar(), 590, 1240 + 6 * math.sin(t * 3), ob((t - COMMENT) / 0.4) * 0.92, 1)
    if t >= SUB:
        done = t >= SUB + 0.75; b_ = 1 + 0.15 * math.sin(math.pi * cl((t - SUB - 0.75) / 0.3))
        put(cv, ("sub", done), sub_btn(done), 640, 1470, ob((t - SUB - 0.1) / 0.35) * b_, 1)
        on = t >= SUB + 1.05
        put(cv, ("bell", on), bell(on), 935, 1465, 0.6 * ob((t - SUB) / 0.4), 1, rot=(14 * math.sin(t * 22) * cl(1 - (t - SUB - 1.05) / 1.2)) if on else 0)
    tops(cv, t)
    if t >= 0.3: put(cv, ("case",), case_badge(), 540, 110, ob((t - 0.3) / 0.4), 1)
    return cv

def render(path):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-color_primaries", "bt709",
           "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(round(END * FPS))): p.stdin.write(frame(i / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()

sys.path.insert(0, HERE)
import sfx
SR = sfx.SR
def chime():
    n = int(SR * 0.9); tt = np.arange(n) / SR
    return sum(0.18 * np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.35) for f in (1320, 1760, 2640))
def sirenS():
    n = int(SR * 2.6); tt = np.arange(n) / SR
    f = 760 + 220 * np.sign(np.sin(2 * np.pi * 1.3 * tt)); ph = 2 * np.pi * np.cumsum(f) / SR
    return 0.14 * np.sin(ph) * np.minimum(1, tt / 0.2) * np.minimum(1, (2.6 - tt) / 0.5)
def thunder():
    x = sfx.lowpass(np.random.RandomState(3).normal(0, 1, int(SR * 2.0)), 260); tt = np.arange(len(x)) / SR
    return 0.9 * x * np.exp(-tt / 0.7) * np.minimum(1, tt / 0.03) / (np.abs(x).max() + 1e-9)
def buzz():
    n = int(SR * 0.9); tt = np.arange(n) / SR
    return 0.12 * np.sign(np.sin(2 * np.pi * 100 * tt)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 7 * tt)))
sfx.FX.update(chime=chime, sirenS=sirenS, thunder=thunder, buzz=buzz, thud=sfx.thud)
EVENTS = [
    (0.10, "pop", .9), (0.25, "whoosh", .7), (1.30, "whooshS", .7), (1.50, "ding", .6),
    (3.06, "drum", .6), (4.61, "pop", .7), (6.16, "thunder", 1.0), (6.2, "buzz", .6), (8.15, "click", .8), (8.4, "popB", .8),
    (9.37, "sirenS", .9), (9.4, "wrong", .4), (PLAN_IN, "whooshD", .9), (14.22, "pop", .8), (14.97, "pop", .8), (15.83, "pop", .8),
    (16.94, "drum", .9), (18.03, "rattle", .7),
    (19.14, "whoosh", .8), (20.23, "pop", .7), (21.90, "pop", .6),
    (23.35, "whoosh", .8), (24.22, "thud", .9), (24.3, "ding", .4), (26.76, "pop", .7), (28.91, "pop", .6),
    (29.79, "whoosh", .8), (31.18, "pop", .7), (33.44, "pop", .6),
    (ASK, "whooshD", .8), (ASK + 0.1, "popB", .8), (37.72, "coin", .9),
    (HIT["W"], "pop", .9), (HIT["M"], "pop", .9), (HIT["B"], "pop", .9),
    (COMMENT, "popB", .9), (COMMENT + 0.1, "ding", .5), (SUB + 0.1, "popB", .8), (SUB + 0.75, "click", .9), (SUB + 1.05, "chime", .9)]

if __name__ == "__main__":
    if len(sys.argv) == 2:
        for tt in map(float, sys.argv[1].split(",")): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    render("out/short7_raw.mp4")
    sfx.build(EVENTS, END, "out/Short7_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/short7_raw.mp4", "-i", "audio/voice.mp3",
                    "-i", "out/Short7_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Short7_MansionCase_preview.mp4"], check=True)
