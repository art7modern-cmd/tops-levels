"""Vertical Short 1080x1920 «لغز المصعد» (Fusha voice).
Abu Saeed lives on floor 10. Morning: lift down to 0. Evening: lift to 7, stairs to 10. Rain (umbrella) or with a neighbour: lift to 10.
Answer (never shown): he is short and only reaches button 7.  Building cut-away B41 (756x1344, floors measured), lift interior B42.
Run from kit_short/short9:  python3 ../tools/short9.py [t1,t2,...]"""
import sys, os, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H, FPS = 1080, 1920, 30
NAVY = (20, 35, 74); WHITE = (255, 255, 255); YEL = (255, 201, 40); RED = (232, 62, 62); GREEN = (60, 190, 100)
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "Omnes.ttf"); TOPS = os.path.join(HERE, "..", "tops")
os.makedirs("out", exist_ok=True); os.makedirs("ref", exist_ok=True)
GAP = 30.65
def T(x): return x + (5.0 if x > GAP else 0.0)
END = T(43.96) + 1.2

def cl(x): return max(0.0, min(1.0, x))
def ob(x, s=1.9):
    x = cl(x) - 1; return x * x * ((s + 1) * x + s) + 1
def oc(x): x = cl(x); return 1 - (1 - x) ** 3
def ic(x): x = cl(x); return x ** 3
def io(x): x = cl(x); return 3 * x * x - 2 * x * x * x
def lerp(a, b, k): return a + (b - a) * k
def bump(t, a, d=0.32, amt=0.15): return 1 + amt * math.sin(math.pi * cl((t - a) / d))
AR = "٠١٢٣٤٥٦٧٨٩"
def ar(n): return "".join(AR[int(c)] for c in str(n))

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

# ---------------------------------------------------------------- the building (picture px of B41, 756 x 1344)
FY = {10: 276, 9: 374, 8: 473, 7: 570, 6: 664, 5: 758, 4: 853, 3: 948, 2: 1044, 1: 1140, 0: 1258}   # floor lines (feet)
SHAFT_X = 388; CAB_W, CAB_H = 88, 78; STAIR_X0, STAIR_X1 = 478, 622; APT_X = 230; LOBBY_DOOR_X = 172
BUP = 3
@functools.lru_cache(None)
def building():
    b = Image.open("raw/B41.jpg").convert("RGB")
    b = ImageEnhance.Color(b).enhance(1.12)
    return b.resize((b.width * BUP, b.height * BUP), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 70, 2)).convert("RGBA")
BW, BH = 756, 1344
def fy(f):                                  # fractional floors allowed
    lo = int(math.floor(f)); hi = min(10, lo + 1)
    return lerp(FY[lo], FY[hi], f - lo)

# ---------------------------------------------------------------- script (story seconds; raw voice times before the gap)
TINT = []          # (t0, t1, colour, alpha)
# lift rides: (t0, t1, from, to)
RIDES = [(8.75, 10.55, 10, 0), (12.75, 14.55, 0, 7), (18.05, 19.0, 7, 0), (19.85, 22.05, 0, 10), (22.75, 23.55, 10, 0), (24.35, 25.85, 0, 10)]
def cab_floor(t):
    f = 10
    for a, b, f0, f1 in RIDES:
        if t < a: return f if t >= 0 else f0
        f = lerp(f0, f1, io((t - a) / (b - a))) if t < b else f1
    return f
def cab_floor_at(t):
    f = 10.0
    for a, b, f0, f1 in RIDES:
        if t < a: return f
        f = lerp(f0, f1, io((t - a) / (b - a))) if t < b else f1
    return f
DOORS = [(7.85, 8.55), (10.6, 11.4), (11.75, 12.55), (14.6, 15.9), (19.2, 19.8), (22.1, 22.9), (23.85, 24.3), (25.9, 26.6)]
def door_open(t):
    o = 0.0
    for a, b in DOORS:
        if a <= t <= b: o = max(o, min(io((t - a) / 0.25), io((b - t) / 0.25)))
    return o

# Abu Saeed path: list of (t, x, floorline-y, mode, sprite)   mode: walk / in / stair
def abu_state(t):
    """→ (x, y_feet, sprite, visible, in_cabin)"""
    if t < 7.6: return APT_X, FY[10], "abu", True, False
    if t < 8.1: u = io((t - 7.6) / 0.5); return lerp(APT_X, SHAFT_X, u), FY[10], "abu", True, False
    if t < 10.6: return SHAFT_X, fy(cab_floor_at(t)), "abu", True, True
    if t < 11.0: u = io((t - 10.6) / 0.4); return lerp(SHAFT_X, LOBBY_DOOR_X, u), FY[0], "abu", True, False
    if t < 11.2: return LOBBY_DOOR_X, FY[0], "abu", False, False
    if t < 11.9: u = io((t - 11.2) / 0.7); return lerp(LOBBY_DOOR_X, SHAFT_X, u), FY[0], "abu", True, False
    if t < 15.65: return SHAFT_X, fy(cab_floor_at(t)), "abu", True, True
    if t < 15.95: u = io((t - 15.65) / 0.3); return lerp(SHAFT_X, STAIR_X0, u), FY[7], "abu", True, False
    if t < 17.95:                            # stairs 7 → 10, zig-zag
        u = (t - 15.95) / 2.0; f = 7 + 3 * u; k = f - math.floor(f)
        x = lerp(STAIR_X0, STAIR_X1, k) if int(math.floor(f)) % 2 == 1 else lerp(STAIR_X1, STAIR_X0, k)
        return x, fy(min(10, f)), "abu", True, False
    if t < 18.4: u = io((t - 17.95) / 0.45); return lerp(STAIR_X0, APT_X, u), FY[10], "abu", True, False
    if t < 18.6: return LOBBY_DOOR_X, FY[0], "abu_umb", False, False
    if t < 19.4: u = io((t - 18.6) / 0.8); return lerp(LOBBY_DOOR_X, SHAFT_X, u), FY[0], "abu_umb", True, False
    if t < 22.6: return SHAFT_X, fy(cab_floor_at(t)), "abu_umb", True, True
    if t < 23.2: u = io((t - 22.6) / 0.5); return lerp(SHAFT_X, APT_X, u), FY[10], "abu_umb", True, False
    if t < 23.5: return LOBBY_DOOR_X, FY[0], "abu", False, False
    if t < 24.2: u = io((t - 23.5) / 0.7); return lerp(LOBBY_DOOR_X, SHAFT_X - 16, u), FY[0], "abu", True, False
    if t < 26.4: return SHAFT_X - 16, fy(cab_floor_at(t)), "abu", True, True
    return lerp(SHAFT_X - 16, APT_X, io((t - 26.4) / 0.6)), FY[10], "abu", True, False
def nb_state(t):
    if t < 23.5: return None
    if t < 24.2: u = io((t - 23.5) / 0.7); return lerp(LOBBY_DOOR_X - 40, SHAFT_X + 16, u), FY[0], True
    if t < 26.4: return SHAFT_X + 16, fy(cab_floor_at(t)), True
    return SHAFT_X + 16 + 60 * io((t - 26.4) / 0.6), FY[10], True

ABU_H = 66; NB_H = 71          # picture px (the neighbour slightly taller — natural)

# camera: (start, zoom, cx, cy)  cy may be "CAB" (follow the lift) or "ABU" (follow Abu Saeed)
FIT = W / BW
CAM = [(0.0, FIT, 378, 672), (3.40, 3.4, 290, 225), (7.55, 3.1, 320, 230), (8.6, 2.8, 388, "CAB"), (10.55, 3.0, 290, 1200),
       (12.6, 2.8, 388, "CAB"), (15.6, 3.2, 520, "ABU"), (17.95, 3.2, 320, 230),
       (18.03, 3.0, 290, 1200), (19.75, 2.8, 388, "CAB"), (22.6, 3.2, 320, 230),
       (22.72, 3.0, 290, 1200), (24.25, 2.8, 388, "CAB"), (26.23, FIT, 378, 672)]
MOVE = 0.55
def cam_target(t, entry):
    a, z, cx, cy = entry
    if cy == "CAB": cy = fy(cab_floor_at(t)) - 40
    elif cy == "ABU": cy = abu_state(t)[1] - 40
    return z, cx, cy
def cam(t):
    i = max(j for j, e in enumerate(CAM) if e[0] <= t)
    z1, x1, y1 = cam_target(t, CAM[i])
    if i == 0: return z1, x1, y1
    z0, x0, y0 = cam_target(t, CAM[i - 1])
    k = io((t - CAM[i][0]) / MOVE)
    return lerp(z0, z1, k), lerp(x0, x1, k), lerp(y0, y1, k)

# ---------------------------------------------------------------- building view
@functools.lru_cache(None)
def cabin_img(open_q, z_key):
    """lift cabin at screen scale z (key = rounded zoom)"""
    z = z_key / 100; w, h = int(CAB_W * z), int(CAB_H * z)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=int(6 * z), fill=(255, 236, 190), outline=NAVY, width=max(2, int(3 * z)))
    d.rectangle((int(4 * z), int(4 * z), w - int(4 * z), int(10 * z)), fill=(255, 250, 220))
    return im
def cabin_doors(z, open_q):
    w, h = int(CAB_W * z), int(CAB_H * z); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    half = w / 2; sh = half * (1 - open_q * 0.92)
    for x0, x1 in ((0, sh), (w - sh, w)):
        if x1 - x0 > 1:
            d.rectangle((x0, int(3 * z), x1, h - int(3 * z)), fill=(196, 204, 214), outline=NAVY, width=max(2, int(2 * z)))
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=int(6 * z), outline=NAVY, width=max(2, int(3 * z)))
    return im

def person(cv, name, x, y, hpx, o=1.0, rot=0.0, base_h=None):
    im = img(name); s = hpx / (base_h or (365 if name.startswith("abu") else im.height))
    put(cv, (name, "sh"), with_shadow(im, 6, 6, 0.25, 14), x, y - im.height * s / 2, s, o, rot)

def building_view(t, z, cx, cy, w=W, h=H):
    hw, hh = w / 2 / z, h / 2 / z
    cx = min(max(cx, hw), BW - hw) if 2 * hw < BW else BW / 2
    cy = min(max(cy, hh), BH - hh) if 2 * hh < BH else BH / 2
    box = tuple(int(round(v * BUP)) for v in (cx - hw, cy - hh, cx + hw, cy + hh))
    v = building().crop(box).resize((w, h), Image.BICUBIC)
    def S(px, py): return w / 2 + (px - cx) * z, h / 2 + (py - cy) * z
    # floor number tags on the left edge of every floor
    for f in range(11):
        x, y = S(104, (FY[f] + (FY[f + 1] if f < 10 else 190)) / 2 if f < 10 else (FY[10] + 190) / 2)
        x, y = S(104, (FY[f] + FY.get(f + 1, 190)) / 2) if f < 10 else S(104, (FY[10] + 190) / 2)
        sc = 0.34 * z / 1.43
        put(v, ("ftag", f), floor_tag(f), x, y, sc, 1)
    # lift cabin
    cf = cab_floor_at(t); cy_ = fy(cf); x0, y0 = S(SHAFT_X - CAB_W / 2, cy_ - CAB_H)
    zk = int(round(z * 100))
    paste_clip(v, cabin_img(0, zk), int(x0), int(y0))
    # people
    ax, ay, spr, vis, inside = abu_state(t)
    nb = nb_state(t)
    if vis:
        px, py = S(ax, ay)
        rot = 0
        if 15.95 <= t < 17.95: rot = 4 * math.sin(t * 14)
        person(v, spr, px, py - abs(math.sin(t * 9)) * 3 * z * (0 if inside else 1), ABU_H * z, 1, rot)
        if 15.95 <= t < 18.4:     # sweat drops
            for i in range(2):
                ph = (t * 1.6 + i * 0.5) % 1
                put(v, ("drop",), drop(), px + (18 + 8 * i) * z * (1 if i else -1), py - ABU_H * z * (0.95 - 0.4 * ph), 0.12 * z, 1 - ph)
    if nb:
        nx, ny, _ = nb; px, py = S(nx, ny)
        person(v, "neighbor", px, py, NB_H * z, 1)
    paste_clip(v, cabin_doors(z, door_open(t)), int(x0), int(y0))
    return v

@functools.lru_cache(None)
def floor_tag(f):
    return txt("الأرضي" if f == 0 else ar(f), 62, WHITE, (230, 90, 60) if f == 10 else NAVY, 22, 4, WHITE)
@functools.lru_cache(None)
def drop(col=(120, 200, 255)):
    im = Image.new("RGBA", (60, 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(30, 4), (52, 46), (8, 46)], fill=col); d.ellipse((8, 26, 52, 74), fill=col, outline=NAVY, width=4)
    d.line([(30, 4), (8, 46)], fill=NAVY, width=4); d.line([(30, 4), (52, 46)], fill=NAVY, width=4)
    d.ellipse((12, 30, 48, 70), fill=col); d.ellipse((20, 40, 30, 52), fill=WHITE); return im

# ---------------------------------------------------------------- weather / time of day
@functools.lru_cache(None)
def wash(col, a): return Image.new("RGBA", (W, H), col + (a,))
def rain(cv, t, o):
    d = ImageDraw.Draw(cv); rnd = np.random.RandomState(5)
    for i in range(110):
        x0 = rnd.randint(-100, W); sp = 1600 + rnd.randint(0, 600); ph = rnd.rand()
        y = ((t * sp / H + ph) % 1) * (H + 200) - 100; x = x0 + (y + 100) * 0.18
        d.line([(x, y), (x + 12, y + 55)], fill=(220, 235, 255, int(200 * o)), width=4)
@functools.lru_cache(None)
def sun():
    im = Image.new("RGBA", (260, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(12):
        a = math.radians(k * 30); d.line([(130 + 80 * math.cos(a), 130 + 80 * math.sin(a)), (130 + 120 * math.cos(a), 130 + 120 * math.sin(a))], fill=(255, 190, 40), width=14)
    d.ellipse((60, 60, 200, 200), fill=YEL, outline=NAVY, width=8); return with_shadow(im)
@functools.lru_cache(None)
def moon():
    im = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((10, 10, 210, 210), fill=(255, 226, 120), outline=NAVY, width=9)
    m = Image.new("L", (220, 220), 0); ImageDraw.Draw(m).ellipse((70, -10, 250, 170), fill=255)
    im.paste(Image.new("RGBA", (220, 220), (0, 0, 0, 0)), (0, 0), m)
    ImageDraw.Draw(im).arc((70, -10, 250, 170), 95, 205, fill=NAVY, width=9)
    return with_shadow(im)
@functools.lru_cache(None)
def cloud():
    im = Image.new("RGBA", (300, 190), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for b in [(20, 70, 150, 180), (80, 20, 220, 160), (160, 60, 285, 180)]: d.ellipse(b, fill=(170, 180, 205), outline=NAVY, width=8)
    for b in [(26, 76, 144, 174), (86, 26, 214, 154), (166, 66, 279, 174)]: d.ellipse(b, fill=(170, 180, 205))
    d.rectangle((60, 120, 240, 172), fill=(170, 180, 205)); d.line([(55, 178), (245, 178)], fill=NAVY, width=8)
    return with_shadow(im)

# ---------------------------------------------------------------- lift interior (B42)
INT = [(12.95, 15.55)]
@functools.lru_cache(None)
def interior():
    b = Image.open("raw/B42.jpg").convert("RGB")
    return b.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2)).convert("RGBA")
SX = W / 756
DOOR_BOX = tuple(int(v * SX) for v in (220, 393, 540, 1092)); DISPLAY = (378 * SX, 304 * SX)
@functools.lru_cache(None)
def hallway(floor):
    x0, y0, x1, y1 = DOOR_BOX; w, h = x1 - x0, y1 - y0
    im = Image.new("RGBA", (w, h), (245, 225, 190, 255)); d = ImageDraw.Draw(im)
    d.rectangle((0, int(h * 0.72), w, h), fill=(196, 150, 105)); d.line([(0, int(h * 0.72)), (w, int(h * 0.72))], fill=NAVY, width=6)
    d.rectangle((w * 0.12, h * 0.22, w * 0.42, h * 0.72), fill=(150, 95, 60), outline=NAVY, width=6)
    d.ellipse((w * 0.36, h * 0.47, w * 0.4, h * 0.51), fill=YEL)
    sign = txt(ar(floor), 150, WHITE, NAVY, 40, 10, WHITE, shadow=False); im.alpha_composite(sign, (int(w * 0.62 - sign.width / 2), int(h * 0.3 - sign.height / 2)))
    return im
def interior_view(t):
    v = interior().copy(); d = ImageDraw.Draw(v)
    f = cab_floor_at(t); n = int(round(f))
    x0, y0, x1, y1 = DOOR_BOX
    o = door_open(t)
    if o > 0.01:
        hall = hallway(7); v.alpha_composite(hall, (x0, y0))
        door = interior().crop(DOOR_BOX); half = (x1 - x0) // 2; sh = int(half * o * 0.95)
        v.alpha_composite(door.crop((0, 0, half, y1 - y0)), (x0 - sh, y0))
        v.alpha_composite(door.crop((half, 0, x1 - x0, y1 - y0)), (x0 + half + sh, y0))
        frame = interior().crop((x0 - 30, y0 - 30, x1 + 30, y1 + 10)); m = Image.new("L", frame.size, 255)
        ImageDraw.Draw(m).rectangle((30, 30, frame.width - 31, frame.height - 11), fill=0); v.paste(frame, (x0 - 30, y0 - 30), m)
    # display: digits + arrow
    dx, dy = DISPLAY; moving = any(a <= t <= b for a, b, *_ in RIDES)
    d.text((dx + 22, dy + 4), ar(n), font=font(118), fill=(255, 120, 60), anchor="mm")
    if moving:
        ax = dx - 92; up = True
        d.polygon([(ax, dy - 34), (ax - 26, dy + 10), (ax + 26, dy + 10)], fill=(255, 120, 60))
    return v

# ---------------------------------------------------------------- graphics for the question
@functools.lru_cache(None)
def panel_img():
    w, h = 300, 1180
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=40, fill=(205, 212, 224), outline=NAVY, width=10)
    d.rounded_rectangle((22, 22, w - 23, h - 23), radius=30, outline=(240, 244, 250), width=6)
    for i, f in enumerate(range(10, -1, -1)):
        y = 90 + i * 100; lit = (f == 7)
        d.ellipse((w / 2 - 44, y - 44, w / 2 + 44, y + 44), fill=(255, 240, 170) if lit else WHITE, outline=NAVY, width=7)
        d.text((w / 2, y + 3), "ط" if False else (ar(f) if f else "٠"), font=font(52), fill=NAVY, anchor="mm")
    return with_shadow(im, 14, 14, 0.3, 40)
RECAP = [("الصباح:", "ينزل إلى الأرضي", GREEN, True), ("المساء:", "إلى السابع… ثم الدرج!", (240, 120, 60), False),
         ("المطر:", "إلى العاشر مباشرة", GREEN, True), ("مع الجار:", "إلى العاشر مباشرة", GREEN, True)]
@functools.lru_cache(None)
def recap_row(i):
    a, b, col, ok = RECAP[i]
    t1 = txt(a, 42, YEL, None, 6, 2, shadow=False); t2 = txt(b, 42, WHITE, None, 6, 2, shadow=False)
    w, h = 640, 158
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 3, w - 4, h - 4), radius=34, fill=(28, 45, 95), outline=col, width=7)
    im.alpha_composite(t1, (w - 24 - t1.width, 2)); im.alpha_composite(t2, (w - 24 - t2.width, h - 2 - t2.height))
    d.ellipse((22, 49, 82, 109), fill=col, outline=WHITE, width=5)
    d.text((52, 81), "✓" if ok else "!", font=font(44), fill=WHITE, anchor="mm")
    return with_shadow(im, 9, 9, 0.25, 24)
@functools.lru_cache(None)
def countdown_img(n, frac, D=230):
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((4, 4, D - 4, D - 4), fill=WHITE, outline=NAVY, width=10)
    d.arc((20, 20, D - 20, D - 20), -90, -90 + 360 * frac / 60, fill=RED if n <= 2 else YEL, width=22)
    d.text((D / 2, D / 2 + 6), AR[n], font=font(120), fill=NAVY, anchor="mm")
    return with_shadow(im, 12, 12, 0.3, 30)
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
def comment_bar():
    t = txt("اكتب جوابك في التعليقات", 66, WHITE, shadow=False, padx=0, pady=0)
    w, h = t.width + 190, 150
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=34, fill=NAVY, outline=WHITE, width=6)
    bx = w - 120
    d.rounded_rectangle((bx, 38, bx + 84, 98), radius=14, fill=WHITE); d.polygon([(bx + 18, 96), (bx + 40, 96), (bx + 14, 118)], fill=WHITE)
    for k in range(3): d.ellipse((bx + 18 + k * 20, 62, bx + 28 + k * 20, 72), fill=NAVY)
    im.alpha_composite(t, (40, (h - t.height) // 2)); return with_shadow(im)
# channel logo (../brand/logo.png): pops in, then a shine sweeps across it every 1.6 s
BRAND = os.path.join(HERE, "..", "brand")
LOGO_W = 380
@functools.lru_cache(None)
def logo_img():
    im = Image.open(os.path.join(BRAND, "logo.png")).convert("RGBA")
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 10 else 0).getbbox())
    return with_shadow(im.resize((LOGO_W, int(im.height * LOGO_W / im.width)), Image.LANCZOS), 12, 12, 0.3, 30)
@functools.lru_cache(None)
def shine_band(w, h):
    sk = int(h * 0.45); band = Image.new("L", (w + sk, h), 0); d = ImageDraw.Draw(band)
    for i in range(w):
        a = int(235 * math.sin(math.pi * i / w) ** 1.5); d.line([(i + sk, 0), (i, h)], fill=a, width=2)
    return band
def draw_logo(cv, t, t0, cx, cy, s=1.0):
    if t < t0: return
    lg = logo_img(); u = t - t0
    sc = s * ob(u / 0.55, 2.4) * (1 + 0.025 * math.sin(u * 3) * cl((u - 0.6) / 0.3))
    im = lg.resize((max(1, int(lg.width * sc)), max(1, int(lg.height * sc))), Image.BICUBIC) if abs(sc - 1) > 1e-3 else lg.copy()
    ph = ((u - 0.6) % 1.6) / 1.0
    if u > 0.6 and ph < 1:
        w, h = im.size; x = int(-90 - h * 0.45 + (w + h * 0.45 + 180) * ph)
        band = Image.new("L", (w, h), 0); band.paste(shine_band(90, h), (x, 0))
        m = Image.fromarray((np.array(band, np.float32) * np.array(im.getchannel("A"), np.float32) / 255).astype(np.uint8))
        im.paste(Image.new("RGBA", (w, h), (255, 255, 255, 255)), (0, 0), m)
    paste_clip(cv, im, int(cx - im.width / 2), int(cy - im.height / 2))
    if u > 0.6 and 0.75 < ph < 1.0:      # a little star where the shine leaves the logo
        k = (ph - 0.75) / 0.25
        put(cv, ("lstar",), sparkle(WHITE), cx + im.width * 0.36, cy - im.height * 0.3, 0.5 * math.sin(math.pi * k), 1, rot=k * 90)
@functools.lru_cache(None)
def yt_pill():
    t = txt("ألغاز لك ولعائلتك", 60, WHITE, None, 6, 4, shadow=False)
    w, h = t.width + 230, 150
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=70, fill=NAVY, outline=WHITE, width=7)
    d.rounded_rectangle((w - 175, 32, w - 35, 118), radius=28, fill=(230, 33, 23), outline=WHITE, width=5)
    d.polygon([(w - 122, 52), (w - 122, 98), (w - 80, 75)], fill=WHITE)
    im.alpha_composite(t, (35, (h - t.height) // 2)); return with_shadow(im)
@functools.lru_cache(None)
def yt_card():
    w, h = 900, 300
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=50, fill=WHITE, outline=NAVY, width=8)
    d.rounded_rectangle((w - 250, 70, w - 50, 230), radius=46, fill=(230, 33, 23), outline=NAVY, width=7)
    d.polygon([(w - 175, 110), (w - 175, 190), (w - 105, 150)], fill=WHITE)
    t1 = txt("ألغاز توبس", 74, NAVY, None, 6, 4, outline=WHITE, shadow=False)
    t2 = txt("ألغاز لك ولعائلتك", 50, (230, 33, 23), None, 6, 4, outline=WHITE, shadow=False)
    im.alpha_composite(t1, (w - 290 - t1.width, 50)); im.alpha_composite(t2, (w - 290 - t2.width, 160))
    return with_shadow(im)
@functools.lru_cache(None)
def like_btn(on):
    w, h = 300, 150
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=70, fill=(60, 120, 235) if on else WHITE, outline=NAVY, width=8)
    c = WHITE if on else NAVY
    d.rounded_rectangle((60, 66, 92, 118), radius=6, fill=c)                       # cuff
    d.rounded_rectangle((98, 62, 170, 118), radius=14, fill=c)                     # hand
    d.polygon([(110, 64), (126, 26), (146, 30), (140, 64)], fill=c)                # thumb
    t = txt("إعجاب", 44, c, None, 4, 2, outline=(60, 120, 235) if not on else NAVY, shadow=False)
    im.alpha_composite(t, (178, (h - t.height) // 2)); return with_shadow(im)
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

# ---------------------------------------------------------------- titles
TITLES = [(0.00, 3.05, "أرسل هذا الفيديو", 92, WHITE, 300), (1.30, 3.05, "لأذكى صديقٍ لديك!", 112, YEL, 440),
          (3.45, 6.90, "هذا أبو سعيد…", 104, WHITE, 300), (5.04, 6.90, "يسكن في الطابق العاشر", 76, YEL, 430),
          (6.99, 10.95, "كلَّ صباح…", 110, YEL, 300), (8.04, 10.95, "ينزل إلى الأرضي", 82, WHITE, 430),
          (11.13, 12.55, "لكن في المساء…", 104, (255, 170, 90), 300),
          (15.68, 17.95, "ثم يصعد الدرج إلى العاشر!", 76, WHITE, 300),
          (18.03, 22.60, "في الأيام الممطرة…", 96, (150, 205, 255), 300), (19.71, 22.60, "إلى العاشر مباشرة!", 84, WHITE, 430),
          (22.72, 26.10, "وكذلك…", 110, WHITE, 300), (23.65, 26.10, "مع أحد الجيران!", 88, YEL, 430),
          (26.23, 27.75, "لماذا يفعل ذلك؟", 104, YEL, 300), (27.84, 29.00, "فكّر جيداً…", 104, WHITE, 300),
          (29.05, GAP + 5.0, "معك خمس ثوانٍ!", 96, YEL, 300)]
TITLES += [(T(30.86), T(33.50), "إن عرفت الجواب…", 92, WHITE, 300), (T(32.08), T(33.50), "فأنت عبقري!", 124, YEL, 430),
           (T(35.52), T(40.30), "تابعونا على يوتيوب!", 92, WHITE, 300), (T(40.45), END, "إذا أعجبك التحدي…", 88, YEL, 300)]
def title(cv, t):
    for a, b, text, size, fill, y in TITLES:
        if a <= t <= b + 0.2:
            put(cv, ("T", text, size, fill), txt(text, size, fill), 540, y, ob((t - a) / 0.35), 1 - cl((t - b) / 0.2))

# ---------------------------------------------------------------- frame
Q0 = 26.23; CD0, CD1 = GAP, GAP + 5.0
GEN = T(32.08); COMMENT = T(33.64); YT = T(35.52); LIKE = T(42.10); SUB = T(42.10) + 0.9
def frame(t):
    if any(a <= t < b for a, b in INT):
        cv = interior_view(t)
        a, b = INT[0]; f = max(1 - (t - a) / 0.15, 1 - (b - t) / 0.15)
        if f > 0: cv.alpha_composite(wash((255, 255, 255), int(230 * f)))
    else:
        z, cx, cy = cam(t)
        cv = building_view(t, z, cx, cy)
    # time of day / weather
    if 6.99 <= t < 10.95:
        o = cl((t - 6.99) / 0.4) * (1 - cl((t - 10.7) / 0.3))
        cv.alpha_composite(wash((255, 240, 200), int(60 * o)))
        put(cv, ("sun",), sun(), 900, 560, 0.7 * ob((t - 7.0) / 0.4), o, rot=t * 20)
    if 11.13 <= t < 18.0 and not any(a <= t < b for a, b in INT):
        o = cl((t - 11.13) / 0.4) * (1 - cl((t - 17.8) / 0.3))
        cv.alpha_composite(wash((40, 30, 90), int(70 * o)))
        put(cv, ("moon",), moon(), 910, 560, 0.6 * ob((t - 11.2) / 0.4), o)
    if 18.03 <= t < 22.75:
        o = cl((t - 18.03) / 0.4) * (1 - cl((t - 22.5) / 0.3))
        cv.alpha_composite(wash((30, 50, 90), int(80 * o))); rain(cv, t, o)
        put(cv, ("cloud",), cloud(), 860, 560, 0.75 * ob((t - 18.1) / 0.4), o)
    # «دينغ» at arrivals
    for tb, flo in ((10.6, 0), (14.6, 7), (22.1, 10), (25.9, 10)):
        if tb <= t < tb + 0.9 and not any(a <= t < b for a, b in INT):
            put(cv, ("ding",), txt("دينغ!", 70, WHITE, (60, 150, 230), 26, 6, WHITE), 540, 1560, ob((t - tb) / 0.3), 1 - cl((t - tb - 0.7) / 0.2), rot=-6)
    if 22.1 <= t < 22.75:
        put(cv, ("ok10",), txt("✓ العاشر", 80, WHITE, GREEN, 30, 8, WHITE), 540, 1400, ob((t - 22.1) / 0.3), 1)
    # question part
    if t >= Q0:
        o = cl((t - Q0) / 0.4)
        cv.alpha_composite(wash((12, 20, 48), int(165 * o)))
    if Q0 <= t < T(30.86):
        o = 1 - cl((t - T(30.7)) / 0.25)
        for i in range(4):
            put(cv, ("recap", i), recap_row(i), 370, 610 + i * 175, ob((t - Q0 - 0.15 * i) / 0.4), o)
        put(cv, ("panel",), panel_img(), 880, 1080, 0.82 * ob((t - 27.84) / 0.45), o)
        if t >= 29.05:
            rem = max(0.0, CD1 - max(t, CD0)); n = min(5, math.ceil(rem - 1e-6)) if t >= CD0 else 5
            frac = int(round(rem / 5 * 60))
            put(cv, ("cd", n, frac), countdown_img(n, frac), 370, 1420, ob((t - 29.05) / 0.4) * (bump(t, CD1 - n, 0.25, 0.1) if CD0 <= t < CD1 else 1), o)
    if GEN <= t < COMMENT + 0.2:
        put(cv, ("crown",), crown(), 540, 760, 0.9 * ob((t - GEN) / 0.4) * (1 - ic((t - COMMENT) / 0.25)), 1, rot=4 * math.sin(t * 4))
        for i in range(8):
            a = i * 0.785 + t * 1.5
            put(cv, ("spk",), sparkle(), 540 + math.cos(a) * 260, 760 + math.sin(a) * 180, 0.5 * ob((t - GEN - 0.04 * i) / 0.3), 1 - cl((t - COMMENT) / 0.2))
    if COMMENT <= t < YT + 0.3:
        put(cv, ("cbar",), comment_bar(), 540, 560 + 6 * math.sin(t * 3), ob((t - COMMENT) / 0.4) * 0.92, 1 - cl((t - YT) / 0.3))
    if t >= YT:
        draw_logo(cv, t, YT, 540, 760)
        put(cv, ("ytp",), yt_pill(), 540, 1060, ob((t - YT - 0.5) / 0.4) * bump(t, T(37.2), 0.3, 0.08), 1)
        im = img("tops_happy"); s = 600 / im.height * ob((t - YT) / 0.45)
        put(cv, ("topsH",), with_shadow(im), 200, 1930 - im.height * s / 2, s, 1)
    if t >= T(40.45):
        on = t >= LIKE + 0.3
        put(cv, ("like", on), like_btn(on), 700, 1260, ob((t - T(40.45)) / 0.35) * bump(t, LIKE + 0.3, 0.3, 0.18), 1)
    if t >= SUB:
        done = t >= SUB + 0.6; b_ = 1 + 0.15 * math.sin(math.pi * cl((t - SUB - 0.6) / 0.3))
        put(cv, ("sub", done), sub_btn(done), 640, 1450, ob((t - SUB) / 0.35) * b_, 1)
        onb = t >= SUB + 0.9
        put(cv, ("bell", onb), bell(onb), 935, 1445, 0.6 * ob((t - SUB) / 0.4), 1, rot=(14 * math.sin(t * 22) * cl(1 - (t - SUB - 0.9) / 1.2)) if onb else 0)
    title(cv, t)
    if t < 3.12:
        p_ = oc((t - 0.25) / 0.7); q = ic((t - 1.3) / 0.5)
        if t >= 0.25: put(cv, ("plane",), plane(), lerp(1000, 640, p_) + 600 * q, lerp(1250, 720, p_) - 700 * q, 0.75, 1, rot=10)
        put(cv, ("crown0",), crown(), 975, 345, 0.42 * ob((t - 1.5) / 0.4), 1 - cl((t - 2.85) / 0.2), rot=-22 + 4 * math.sin(t * 5))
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
def lift_ding():
    n = int(SR * 1.2); tt = np.arange(n) / SR
    return 0.3 * np.sin(2 * np.pi * 1320 * tt) * np.exp(-tt / 0.5) + 0.2 * np.sin(2 * np.pi * 990 * tt) * np.exp(-tt / 0.6) * (tt > 0.18)
def hum():
    n = int(SR * 1.8); tt = np.arange(n) / SR
    return 0.06 * np.sin(2 * np.pi * 70 * tt) * np.minimum(1, tt / 0.2) * np.minimum(1, (1.8 - tt) / 0.3)
def rainS():
    x = sfx.lowpass(np.random.RandomState(4).normal(0, 1, int(SR * 4.6)), 3500); tt = np.arange(len(x)) / SR
    return 0.12 * x / (np.abs(x).max() + 1e-9) * np.minimum(1, tt / 0.4) * np.minimum(1, (4.6 - tt) / 0.5)
def steps():
    out = np.zeros(int(SR * 2.0))
    for k in range(10):
        n = int(SR * 0.06); tt = np.arange(n) / SR; s = 0.4 * np.sin(2 * np.pi * 160 * tt) * np.exp(-tt / 0.02)
        i = int(SR * k * 0.2); out[i:i + n] += s
    return out
def chime():
    n = int(SR * 0.9); tt = np.arange(n) / SR
    return sum(0.18 * np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.35) for f in (1320, 1760, 2640))
sfx.FX.update(tick=tick, lift_ding=lift_ding, hum=hum, rainS=rainS, steps=steps, chime=chime)
EVENTS = [(0.10, "pop", .9), (0.25, "whoosh", .7), (1.30, "whooshS", .7), (1.50, "ding", .6), (3.40, "whoosh", .6), (5.04, "pop", .6),
          (6.99, "chime", .5), (11.13, "drum", .5), (18.03, "rainS", .9), (22.72, "pop", .6), (23.65, "pop", .6),
          *[(a, "hum", 1.0) for a, b, *_ in RIDES], *[(a, "lift_ding", .9) for a in (10.6, 14.6, 22.1, 25.9)],
          *[(a, "click", .5) for a, b in DOORS], (15.95, "steps", .8), (12.95, "whooshS", .6), (15.55, "whooshS", .6),
          (Q0, "whooshD", .8), (27.84, "popB", .8), *[(CD0 + i, "tick", 1.0) for i in range(5)], (CD1, "ding", .7),
          (GEN, "coin", .9), (COMMENT, "popB", .9), (YT, "popB", .8), (T(37.2), "pop", .6), (T(40.45), "pop", .7), (LIKE + 0.3, "click", .9),
          (SUB, "popB", .8), (SUB + 0.6, "click", .9), (SUB + 0.9, "chime", .9)]

def voice_edit():
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "audio/voice.mp3", "-filter_complex",
                    f"[0:a]atrim=0:{GAP},asetpts=N/SR/TB[a];anullsrc=r=44100:cl=mono,atrim=0:5[s];[0:a]atrim={GAP},asetpts=N/SR/TB[b];[a][s][b]concat=n=3:v=0:a=1[o]",
                    "-map", "[o]", "-ar", "44100", "-ac", "1", "-b:a", "192k", "audio/voice_edit.mp3"], check=True)

if __name__ == "__main__":
    if len(sys.argv) == 2:
        for tt in map(float, sys.argv[1].split(",")): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    voice_edit()
    render("out/short9_raw.mp4")
    sfx.build(EVENTS, END, "out/Short9_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/short9_raw.mp4", "-i", "audio/voice_edit.mp3",
                    "-i", "out/Short9_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Short9_Elevator_preview.mp4"], check=True)
