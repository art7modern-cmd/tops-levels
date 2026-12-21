"""Vertical Short 1080x1920 «اطلع من البيت!» — escape-room riddle on the top-down house (Fusha voice).
Lock: red = the hour on the red clock (4), blue = all blue books (4 on the bedroom shelf + 2 on the living-room table = 6),
yellow = all yellow ducks (2 in the bathtub + 1 in the kitchen sink + 1 hidden in the washing machine = 4). Decoys: red books, a pink duck. Answer 464 — never shown.
Pauses are added to the voice after each room name (counting time) and after «معك خمس ثوانٍ!» (CCTV 4-room grid + countdown).
Run from kit_short/short8:  python3 ../tools/short8.py [t1,t2,...]"""
import sys, os, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H, FPS = 1080, 1920, 30
NAVY = (20, 35, 74); WHITE = (255, 255, 255); YEL = (255, 201, 40); RED = (232, 62, 62); BLUE = (60, 130, 240)
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Omnes.ttf"); TOPS = os.path.join(HERE, "..", "tops")
os.makedirs("out", exist_ok=True); os.makedirs("ref", exist_ok=True)

# ---------------------------------------------------------------- voice timing (raw seconds) + inserted pauses
GAPS = [(24.35, 2.2), (25.55, 2.2), (26.57, 2.2), (27.55, 2.2), (29.12, 5.0)]
def T(x): return x + sum(d for g, d in GAPS if x > g)
END = T(36.99) + 1.4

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
        if len(_RS) > 2500: _RS.clear()
        _RS[k] = im.resize((max(1, int(im.width * q)), max(1, int(im.height * q))), Image.BICUBIC) if q != 1 else im
    return _RS[k]
def paste_clip(cv, im, x0, y0):
    cx0, cy0 = max(0, x0), max(0, y0); cx1, cy1 = min(cv.width, x0 + im.width), min(cv.height, y0 + im.height)
    if cx1 <= cx0 or cy1 <= cy0: return
    cv.alpha_composite(im.crop((cx0 - x0, cy0 - y0, cx1 - x0, cy1 - y0)), (cx0, cy0))
def put(cv, key, im, x, y, s=1.0, o=1.0, rot=0.0):
    if s <= 0.01 or o <= 0.004: return
    im2 = scaled(key, im, s)
    if rot: im2 = im2.rotate(rot, Image.BICUBIC, expand=True)
    if o < 0.999:
        im2 = im2.copy(); im2.putalpha(im2.getchannel("A").point(lambda v: int(v * o)))
    paste_clip(cv, im2, int(round(x - im2.width / 2)), int(round(y - im2.height / 2)))

# ---------------------------------------------------------------- the house world (map px = the 1152x864 picture)
MAPW, MAPH = 1152, 864
PADY = 700                                   # grass added above + below so the whole house can sit in a tall frame
UP = 3                                       # world rendered from a 3x upscale
@functools.lru_cache(None)
def world():
    m = Image.open("raw/B39.jpg").convert("RGB")
    wdt, hgt = MAPW, MAPH + 2 * PADY
    w = Image.new("RGB", (wdt, hgt)); d = ImageDraw.Draw(w)
    top = np.array(m.crop((0, 0, MAPW, 4))).reshape(-1, 3).mean(0); bot = np.array(m.crop((0, MAPH - 4, MAPW, MAPH))).reshape(-1, 3).mean(0)
    g0 = np.array([118, 168, 86.0])
    for y in range(PADY):
        d.line([(0, y), (wdt, y)], fill=tuple(int(v) for v in lerp(g0 * 0.92, top, (y / PADY) ** 2)))
    for y in range(PADY + MAPH, hgt):
        d.line([(0, y), (wdt, y)], fill=tuple(int(v) for v in lerp(bot, g0 * 0.9, ((y - PADY - MAPH) / PADY) ** 0.5)))
    w.paste(m, (0, PADY))
    rnd = np.random.RandomState(7)                # grass tufts + bushes on the added grass
    for _ in range(140):
        x = rnd.randint(0, wdt); y = rnd.choice([rnd.randint(10, PADY - 30), rnd.randint(PADY + MAPH + 20, hgt - 10)])
        d.line([(x, y), (x - 4, y - 10)], fill=(70, 120, 55), width=2); d.line([(x + 4, y), (x + 6, y - 9)], fill=(70, 120, 55), width=2)
    for i in range(16):
        x = 40 + i * 75 + rnd.randint(-20, 20); ys = [PADY - 70 - rnd.randint(0, 120), PADY + MAPH + 60 + rnd.randint(0, 140)]
        for y in ys:
            r = rnd.randint(28, 46); col = (78 + rnd.randint(0, 30), 150 + rnd.randint(0, 30), 70)
            for dx, dy, rr in ((0, 0, r), (r * 0.8, 8, r * 0.7), (-r * 0.8, 8, r * 0.7)):
                d.ellipse((x + dx - rr, y + dy - rr, x + dx + rr, y + dy + rr), fill=col, outline=NAVY, width=3)
            for dx, dy, rr in ((0, 0, r - 3), (r * 0.8, 8, r * 0.7 - 3), (-r * 0.8, 8, r * 0.7 - 3)):
                d.ellipse((x + dx - rr, y + dy - rr, x + dx + rr, y + dy + rr), fill=col)
    big = w.resize((wdt * UP, hgt * UP), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 70, 2))
    return big.convert("RGBA")
WH = MAPH + 2 * PADY
def M(x, y): return x, y + PADY            # picture px → world px

# props (picture px): positions + size (width in picture px) + rotation
PROPS = [
    # bedroom shelf: 4 blue + 2 red (decoys)
    ("book_b", 378, 133, 30, 4), ("book_r", 414, 131, 30, -6),
    ("book_b", 378, 166, 30, -3), ("book_b", 414, 168, 30, 5),
    ("book_r", 378, 200, 30, 3), ("book_b", 414, 199, 30, -4),
    # living room coffee table: 2 blue
    ("book_b", 309, 480, 34, 14), ("book_b", 340, 500, 30, -20),
    # bathtub: 2 yellow + 1 pink (decoy)
    ("duck_y", 862, 220, 26, 0), ("duck_p", 886, 233, 26, 0), ("duck_y", 908, 214, 26, 0),
    # kitchen sink: 1 yellow (the hidden one)
    ("duck_y", 578, 186, 22, 0),
]
WASHER = (936, 401, 12.5)      # porthole glass of the washing machine: a yellow duck hides behind it
CLOCK = (252, 384, 34)          # red wall clock in the living room, showing 4:00
DOOR = (578, 600); POOL = (838, 765); TOPS_AT = (578, 548)

@functools.lru_cache(None)
def clock_img(D=400):
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = D / 2
    d.ellipse((6, 6, D - 6, D - 6), fill=(225, 45, 50), outline=NAVY, width=int(D * 0.035))
    d.ellipse((D * 0.12, D * 0.12, D * 0.88, D * 0.88), fill=(255, 252, 240), outline=NAVY, width=int(D * 0.02))
    for k in range(12):
        a = math.radians(k * 30 - 90); r0 = D * (0.31 if k % 3 else 0.29); r1 = D * 0.36
        d.line([(c + r0 * math.cos(a), c + r0 * math.sin(a)), (c + r1 * math.cos(a), c + r1 * math.sin(a))], fill=NAVY, width=int(D * (0.03 if k % 3 == 0 else 0.018)))
    for k, ch in ((0, "١٢"), (3, "٣"), (6, "٦"), (9, "٩")):
        a = math.radians(k * 30 - 90); r = D * 0.22
        d.text((c + r * math.cos(a), c + r * math.sin(a) + 2), ch, font=font(int(D * 0.11)), fill=NAVY, anchor="mm")
    for ang, L, wd in ((4 * 30 - 90, 0.19, 0.045), (-90, 0.3, 0.028)):     # 4 o'clock
        a = math.radians(ang); d.line([(c, c), (c + D * L * math.cos(a), c + D * L * math.sin(a))], fill=NAVY, width=int(D * wd))
    d.ellipse((c - D * 0.035, c - D * 0.035, c + D * 0.035, c + D * 0.035), fill=NAVY)
    return im

def render_view(t, z, cx, cy, w=W, h=H, dim=0.0, tops_pose=None):
    """world view: z = screen px per picture px, centre (cx, cy) in WORLD px."""
    hw, hh = w / 2 / z, h / 2 / z
    cx = min(max(cx, hw), MAPW - hw) if hw * 2 < MAPW else MAPW / 2
    cy = min(max(cy, hh), WH - hh)
    box = tuple(int(round(v * UP)) for v in (cx - hw, cy - hh, cx + hw, cy + hh))
    v = world().crop(box).resize((w, h), Image.BICUBIC)
    def S(px, py):
        wx, wy = M(px, py); return w / 2 + (wx - cx) * z, h / 2 + (wy - cy) * z
    for name, px, py, size, rot in PROPS:
        x, y = S(px, py)
        if -60 < x < w + 60 and -60 < y < h + 60:
            if name.startswith("duck"):
                y += 1.2 * z * math.sin(t * 2.2 + px); rot += 4 * math.sin(t * 1.7 + py)
            im = img(name); s = size * z / im.width
            put(v, (name, "p"), with_shadow(im, 6, 6, 0.25, 14), x, y, s, 1, rot)
    # the hidden duck in the washing machine (only a bit shows through the round glass)
    x, y = S(WASHER[0], WASHER[1]); r = WASHER[2] * z
    if -80 < x < w + 80 and -80 < y < h + 80 and r > 3:
        R = int(r * 2) + 2; win = Image.new("RGBA", (R, R), (0, 0, 0, 0))
        dk = img("duck_y"); ds = 30 * z / dk.width
        dd = dk.resize((max(1, int(dk.width * ds)), max(1, int(dk.height * ds))), Image.BICUBIC).rotate(-28 + 6 * math.sin(t * 1.3), Image.BICUBIC, expand=True)
        win.alpha_composite(dd, (int(R / 2 + 0.25 * r - dd.width / 2 + dd.width * 0.18), int(R / 2 + 0.35 * r - dd.height / 2 + dd.height * 0.2)))
        glass = Image.new("RGBA", (R, R), (40, 60, 90, 95)); win = Image.alpha_composite(win, glass)
        m = Image.new("L", (R, R), 0); ImageDraw.Draw(m).ellipse((1, 1, R - 2, R - 2), fill=255)
        win.putalpha(Image.fromarray(np.minimum(np.array(win.getchannel("A")), np.array(m))))
        dg = ImageDraw.Draw(win); dg.arc((R * 0.18, R * 0.15, R * 0.82, R * 0.8), 200, 260, fill=(255, 255, 255, 200), width=max(1, int(r * 0.15)))
        paste_clip(v, win, int(x - R / 2), int(y - R / 2))
    x, y = S(CLOCK[0], CLOCK[1]); s = CLOCK[2] * z / 400
    put(v, ("clock",), clock_img(), x, y, s, 1)
    # pool sparkles + bobbing ring handled by the picture; add a few glints
    px, py = S(*POOL)
    for i in range(3):
        ph = (t * 0.7 + i / 3) % 1
        put(v, ("glint",), sparkle(WHITE), px - 60 * z + i * 55 * z, py - 10 * z + 18 * z * math.sin(i * 2), 0.12 * z * (1 - abs(ph - 0.5) * 2), 0.9)
    if tops_pose:
        pose, extra_rot, o = tops_pose
        x, y = S(*TOPS_AT); im = img(pose); hp = 110 * z; s = hp / im.height
        put(v, ("tops", pose), with_shadow(im, 8, 8, 0.25, 20), x, y - hp / 2, s, o, extra_rot)
    if dim > 0: v.alpha_composite(Image.new("RGBA", (w, h), (12, 20, 48, int(255 * dim))))
    return v

# ---------------------------------------------------------------- graphics
@functools.lru_cache(None)
def sparkle(col=YEL):
    im = Image.new("RGBA", (90, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    p = [(45, 2), (55, 35), (88, 45), (55, 55), (45, 88), (35, 55), (2, 45), (35, 35)]
    d.polygon(p, fill=col); d.line(p + [p[0]], fill=NAVY, width=5); return im
LK = 1.6                                                 # padlock picture upscale
LOCK_WIN = [(319, 368), (212, 368), (104, 368)]          # window centres in the cut (red, blue, yellow = right → left)
@functools.lru_cache(None)
def lock_img(state="???"):
    im = img("lock"); im = im.resize((int(im.width * LK), int(im.height * LK)), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    for (wx, wy), ch in zip(LOCK_WIN, state):
        d.text((wx * LK, wy * LK + 4), "؟" if ch == "?" else ch, font=font(int(70 * LK)), fill=NAVY, anchor="mm")
    return with_shadow(im, 18, 18, 0.3, 40)
_LW, _LH = img("lock").width * LK, img("lock").height * LK
DIAL_X = [(wx - img("lock").width / 2) * LK for wx, wy in LOCK_WIN]
@functools.lru_cache(None)
def icon(kind):
    if kind == "clock": return with_shadow(clock_img(220), 8, 8, 0.25, 20)
    im = img("book_b" if kind == "book" else "duck_y")
    s = 220 / im.width; return with_shadow(im.resize((220, int(im.height * s)), Image.LANCZOS), 8, 8, 0.25, 20)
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
def countdown_img(n, frac, D=230):
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((4, 4, D - 4, D - 4), fill=WHITE, outline=NAVY, width=10)
    d.arc((20, 20, D - 20, D - 20), -90, -90 + 360 * frac / 60, fill=RED if n <= 2 else YEL, width=22)
    d.text((D / 2, D / 2 + 6), "٠١٢٣٤٥"[n], font=font(120), fill=NAVY, anchor="mm")
    return with_shadow(im, 12, 12, 0.3, 30)
@functools.lru_cache(None)
def comment_bar():
    t = txt("اكتب الرقم في التعليقات", 66, WHITE, shadow=False, padx=0, pady=0)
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
@functools.lru_cache(None)
def cctv_base(w, h):
    im = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, w + 23, h + 23), radius=26, fill=NAVY)
    return im
@functools.lru_cache(None)
def cctv_frame(label, w, h):
    im = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w + 23, h + 23), radius=26, outline=NAVY, width=12)
    d.rounded_rectangle((12, 12, w + 11, h + 11), radius=18, outline=WHITE, width=4)
    lab = txt(label, 38, WHITE, (40, 55, 100), 18, 4, WHITE, shadow=False)
    im.alpha_composite(lab, (20, h + 12 - lab.height - 8))
    return im

# ---------------------------------------------------------------- camera (screen px per picture px, centre in world px)
def wc(px, py): return M(px, py)
ROOMS = {"living": (T(23.09), 3.55, wc(312, 470), "غرفة الجلوس"), "bed": (T(24.46), 3.55, wc(330, 205), "غرفة النوم"),
         "bath": (T(25.66), 3.75, wc(850, 225), "الحمّام"), "kitchen": (T(26.66), 3.55, wc(578, 230), "المطبخ")}
FIT = W / MAPW
# camera moves: from `start`, glide to (zoom, centre) over MOVE seconds
MOVE = 0.8
CAM = [(0.0, FIT, wc(576, 432)), (3.14, 2.6, wc(830, 745)), (5.67, 3.2, wc(578, 515))]
for k in ("living", "bed", "bath", "kitchen"):
    a, z, c, _ = ROOMS[k]; CAM.append((a - 0.15, z, c))
CAM.append((T(27.62), 3.2, wc(578, 515)))
def cam(t):
    if t < CAM[1][0]: return CAM[0][1], CAM[0][2]
    i = max(j for j, (a, z, c) in enumerate(CAM) if a <= t)
    a, z1, c1 = CAM[i]; _, z0, c0 = CAM[i - 1]
    k = io((t - a) / MOVE)
    return lerp(z0, z1, k), (lerp(c0[0], c1[0], k), lerp(c0[1], c1[1], k))

# ---------------------------------------------------------------- timeline
T_LOCKSHOW, T_LOCKUP = T(8.47), T(19.59)
COL_T = [T(10.56), T(11.26), T(12.12)]
ICON_T = [T(12.98), T(14.80), T(17.19)]
CD0 = T(28.95) + 0.05; CD1 = CD0 + 5.0
ASK = T(29.29); GENIUS = T(31.72); COMMENT = T(33.12); FREE = T(34.79); SUB = T(36.16)
TITLES = [
    (0.00, 2.85, "أرسل هذا الفيديو", 92, WHITE, 300), (1.30, 2.85, "لأذكى صديقٍ لديك!", 112, YEL, 440),
    (3.14, 5.55, "توبس يريد المسبح!", 100, YEL, 300),
    (5.67, 8.30, "لكنّ الباب مقفل!", 112, RED, 300), (6.70, 8.30, "بقفلٍ سرّي!", 92, WHITE, 430),
    (8.47, 12.85, "في القفل ثلاثة أرقام:", 84, WHITE, 300),
    (19.59, 21.90, "وكلُّها مخبّأةٌ في البيت!", 80, YEL, 300),
    (22.00, 22.95, "هيّا نبحث…", 112, WHITE, 355),
    (27.66, 33.90, "معك خمس ثوانٍ!", 96, YEL, 300),
]
TITLES = [(T(a) if a > 1 else a, T(b), text, sz, f, y) for a, b, text, sz, f, y in TITLES]
TITLES[-1] = (T(27.66), CD1 - 0.1, "معك خمس ثوانٍ!", 96, YEL, 355)
TITLES += [(ASK, GENIUS - 0.2, "ما هو الرقم السرّي؟", 96, YEL, 300), (T(30.77), COMMENT - 0.1, "إن عرفته…", 96, WHITE, 300),
           (GENIUS, COMMENT - 0.1, "فأنت عبقري!", 124, YEL, 430), (FREE, END, "لنُخرج توبس!", 104, YEL, 300)]
def title(cv, t):
    for a, b, text, size, fill, y in TITLES:
        if a <= t <= b + 0.2:
            put(cv, ("T", text, size, fill), txt(text, size, fill), 540, y, ob((t - a) / 0.35), 1 - cl((t - b) / 0.2))
def words_rtl(cv, t, words, y, gap=26, o=1.0):
    ims = [txt(w, sz, f, None, 8, 14) for _, w, sz, f in words]; P = 76
    total = sum(i.width - P for i in ims) + gap * (len(ims) - 1); x = 540 + total / 2
    for (a, w, sz, f), im in zip(words, ims):
        if t >= a: put(cv, ("W", w, sz, f), im, x - (im.width - P) / 2, y, ob((t - a) / 0.35), o)
        x -= (im.width - P) + gap

def tops_pose(t):
    if t < 5.67: return ("tops_happy", 0, 1)
    if t < T_LOCKSHOW: return ("tops_pull", 6 * math.sin(t * 28) * cl(1 - (t - 6.6) / 1.4), 1)
    return ("tops_sad", 0, 1)

def lock_state(t):
    """(x, y, scale, opacity) of the big lock"""
    if t < T_LOCKSHOW - 0.05: return None
    if t < T_LOCKUP:
        s = 0.82 * ob((t - T_LOCKSHOW) / 0.45); return 540, 900, s, 1
    if t < ASK:
        u = io((t - T_LOCKUP) / 0.6); return 540, lerp(900, 125, u), lerp(0.82, 0.22, u), 1
    u = io((t - ASK) / 0.6); return 540, lerp(125, 860, u), lerp(0.22, 0.7, u), 1

def draw_lock(cv, t):
    st = lock_state(t)
    if not st: return
    x, y, s, o = st
    rot = 0
    if t >= ASK: rot = 4 * math.sin(t * 18) * cl(1 - (t - ASK - 0.5) / 1.0) + 1.5 * math.sin(t * 3)
    if 5.67 <= t < T_LOCKSHOW: pass
    put(cv, ("lock",), lock_img(), x, y, s, o, rot)
    # icons under the dials (explanation) / next to the mini lock
    for i, (kind, a) in enumerate(zip(("clock", "book", "duck"), ICON_T)):
        if t < a or t >= ASK: continue
        dx = DIAL_X[i] * s; ix = x + dx; iy = y + (_LH / 2 + 70) * s
        pulse = bump(t, a, 0.35, 0.25)
        put(cv, ("icon", kind), icon(kind), ix, iy, 0.8 * s / 0.82 * ob((t - a) / 0.4) * pulse, o)

# ---------------------------------------------------------------- frame
PANELS = [("living", 290, 760), ("bed", 790, 760), ("bath", 290, 1330), ("kitchen", 790, 1330)]
PW, PH = 470, 530
def frame(t):
    z, (cx, cy) = cam(t)
    dim = 0.0
    if T_LOCKSHOW <= t < T(22.0): dim = 0.55 * cl((t - T_LOCKSHOW) / 0.4) * (1 - cl((t - T(21.85)) / 0.3))
    if t >= ASK: dim = 0.5 * cl((t - ASK) / 0.4)
    cv = render_view(t, z, cx, cy, dim=dim, tops_pose=tops_pose(t))
    # «door locked» shake at 5.67
    # CCTV grid during the countdown
    if CD0 - 0.3 <= t < ASK + 0.2:
        o = cl((t - CD0 + 0.3) / 0.3) * (1 - cl((t - ASK) / 0.2))
        cv.alpha_composite(Image.new("RGBA", (W, H), (12, 20, 48, int(200 * o))))
        for k, px, py in PANELS:
            a, zr, c, label = ROOMS[k]
            zz = zr * PW / W * 1.45
            if k == "bath": c = wc(888, 312)
            pv = render_view(t, zz, c[0], c[1], PW, PH)
            fr = cctv_base(PW, PH).copy(); fr.alpha_composite(pv, (12, 12))
            fr.alpha_composite(cctv_frame(label, PW, PH))
            d = ImageDraw.Draw(fr)
            if int(t * 2) % 2 == 0: d.ellipse((30, 30, 56, 56), fill=RED)
            d.text((66, 43), "REC", font=font(30), fill=WHITE, anchor="lm")
            s = 0.6 + 0.4 * ob((t - CD0 + 0.3) / 0.45)
            put(cv, ("panel", k, int(t * FPS)), fr, px, py, s, o)
        rem = max(0.0, CD1 - max(t, CD0)); n = min(5, math.ceil(rem - 1e-6)); frac = int(round(rem / 5 * 60))
        put(cv, ("cd", n, frac), countdown_img(n, frac), 540, 1045, ob((t - CD0) / 0.35) * bump(t, CD1 - n, 0.25, 0.1), o)
    # room name pills during the tour
    for k in ("living", "bed", "bath", "kitchen"):
        a, zr, c, label = ROOMS[k]
        nxt = {"living": ROOMS["bed"][0], "bed": ROOMS["bath"][0], "bath": ROOMS["kitchen"][0], "kitchen": T(27.62)}[k]
        if a <= t < nxt:
            put(cv, ("room", k), txt(label, 84, WHITE, NAVY, 40, 10, WHITE), 540, 355, ob((t - a) / 0.35), 1 - cl((t - nxt + 0.2) / 0.2))
    draw_lock(cv, t)
    if T(8.47) <= t < T(12.9):
        words_rtl(cv, t, [(COL_T[0], "أحمر،", 100, RED), (COL_T[1], "أزرق،", 100, BLUE), (COL_T[2], "أصفر", 100, YEL)], 440, o=1 - cl((t - T(12.75)) / 0.15))
    for (a, b, w1, c1, w2, at2) in ((T(12.98), T(14.70), "الأحمر…", RED, "كم الساعة؟", T(13.84)),
                                    (T(14.80), T(17.10), "الأزرق…", BLUE, "كم كتاباً أزرق؟", T(15.71)),
                                    (T(17.19), T(19.50), "والأصفر…", YEL, "كم بطّةً صفراء؟", T(18.11))):
        if a <= t < b + 0.1:
            words_rtl(cv, t, [(a, w1, 100, c1)], 300, o=1 - cl((t - b) / 0.12))
            words_rtl(cv, t, [(at2, w2, 88, WHITE)], 430, o=1 - cl((t - b) / 0.12))
    title(cv, t)
    if t < 3.12:
        p_ = oc((t - 0.25) / 0.7); q = ic((t - 1.3) / 0.5)
        if t >= 0.25: put(cv, ("plane",), plane(), lerp(1000, 640, p_) + 600 * q, lerp(1250, 720, p_) - 700 * q, 0.75, 1, rot=10)
        put(cv, ("crown",), crown(), 975, 345, 0.42 * ob((t - 1.5) / 0.4), 1 - cl((t - 2.85) / 0.2), rot=-22 + 4 * math.sin(t * 5))
    if GENIUS <= t < COMMENT + 0.2:
        for i in range(8):
            a = i * 0.785 + t * 1.5
            put(cv, ("spk",), sparkle(), 540 + math.cos(a) * 330, 860 + math.sin(a) * 360, 0.55 * ob((t - GENIUS - 0.04 * i) / 0.3), 1 - cl((t - COMMENT) / 0.2))
    if t >= ASK:     # Tops big, sad, bottom-left
        pose = "tops_sad" if t < COMMENT else "tops_happy"
        im = img(pose); s = 560 / im.height * ob((t - ASK) / 0.45) * bump(t, COMMENT, 0.3, 0.06)
        put(cv, ("topsB", pose), with_shadow(im), 190, 1940 - im.height * s / 2, s, 1)
    if t >= COMMENT:
        put(cv, ("cbar",), comment_bar(), 590, 1310 + 6 * math.sin(t * 3), ob((t - COMMENT) / 0.4) * 0.92, 1)
    if t >= SUB:
        done = t >= SUB + 0.6; b_ = 1 + 0.15 * math.sin(math.pi * cl((t - SUB - 0.6) / 0.3))
        put(cv, ("sub", done), sub_btn(done), 640, 1520, ob((t - SUB) / 0.35) * b_, 1)
        on = t >= SUB + 0.9
        put(cv, ("bell", on), bell(on), 935, 1515, 0.6 * ob((t - SUB) / 0.4), 1, rot=(14 * math.sin(t * 22) * cl(1 - (t - SUB - 0.9) / 1.2)) if on else 0)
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
def tick():
    n = int(SR * 0.08); tt = np.arange(n) / SR
    return 0.5 * np.sin(2 * np.pi * 1900 * tt) * np.exp(-tt / 0.015)
def tock():
    n = int(SR * 0.06); tt = np.arange(n) / SR
    return 0.22 * np.sin(2 * np.pi * 900 * tt) * np.exp(-tt / 0.02)
def chime():
    n = int(SR * 0.9); tt = np.arange(n) / SR
    return sum(0.18 * np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.35) for f in (1320, 1760, 2640))
def sad():
    out = []
    for f, d in ((392, 0.28), (370, 0.28), (349, 0.28), (330, 0.7)):
        n = int(SR * d); tt = np.arange(n) / SR
        out.append(0.18 * np.sign(np.sin(2 * np.pi * f * tt * (1 + 0.01 * np.sin(2 * np.pi * 6 * tt)))) * np.minimum(1, (d - tt) / 0.1) * 0.6)
    return np.concatenate(out)
def splash():
    x = sfx.lowpass(np.random.RandomState(3).normal(0, 1, int(SR * 0.8)), 1800); tt = np.arange(len(x)) / SR
    return 0.35 * x * np.exp(-tt / 0.25) / (np.abs(x).max() + 1e-9)
sfx.FX.update(tick=tick, tock=tock, chime=chime, sad=sad, splash=splash)
EVENTS = [(0.10, "pop", .9), (0.25, "whoosh", .7), (1.30, "whooshS", .7), (1.50, "ding", .6),
          (3.14, "whoosh", .7), (3.7, "splash", .7), (5.67, "whooshS", .6), (5.9, "rattle", 1.0), (6.25, "lock", 1.0), (6.7, "sad", .8),
          (T_LOCKSHOW, "popB", .9), *[(a, "pop", .9) for a in COL_T], *[(a, "popB", .8) for a in ICON_T],
          (T_LOCKUP, "whoosh", .7), (T(22.0), "drum", .6)]
for k in ("living", "bed", "bath", "kitchen"):
    a = ROOMS[k][0]; EVENTS += [(a, "whooshS", .7), (a + 0.1, "pop", .7)] + [(a + 0.9 + i * 0.5, "tock", .6) for i in range(5)]
EVENTS += [(CD0 - 0.3, "whooshD", .8), *[(CD0 + i, "tick", 1.0) for i in range(5)], (CD1, "ding", .7),
           (ASK, "drum", .8), (ASK + 0.3, "rattle", .8), (GENIUS, "coin", .9), (COMMENT, "popB", .9), (COMMENT + 0.1, "ding", .5),
           (FREE, "pop", .7), (SUB + 0.1, "popB", .8), (SUB + 0.6, "click", .9), (SUB + 0.9, "chime", .9)]

def voice_edit():
    flt, parts, prev = [], [], 0.0
    for j, (at, dur) in enumerate(GAPS):
        flt.append(f"[0:a]atrim={prev}:{at},asetpts=N/SR/TB[p{j}];anullsrc=r=44100:cl=mono,atrim=0:{dur}[s{j}]"); parts += [f"[p{j}]", f"[s{j}]"]; prev = at
    flt.append(f"[0:a]atrim={prev},asetpts=N/SR/TB[pz]"); parts.append("[pz]")
    flt.append("".join(parts) + f"concat=n={len(parts)}:v=0:a=1[o]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "audio/voice.mp3", "-filter_complex", ";".join(flt),
                    "-map", "[o]", "-ar", "44100", "-ac", "1", "-b:a", "192k", "audio/voice_edit.mp3"], check=True)

if __name__ == "__main__":
    if len(sys.argv) == 2:
        for tt in map(float, sys.argv[1].split(",")): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    voice_edit()
    render("out/short8_raw.mp4")
    sfx.build(EVENTS, END, "out/Short8_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/short8_raw.mp4", "-i", "audio/voice_edit.mp3",
                    "-i", "out/Short8_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Short8_EscapeHouse_preview.mp4"], check=True)
