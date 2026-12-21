"""Vertical Short 1080x1920 «تحدّي العواصم» — our take on the capitals-map format (hazerfazer style):
a dark navy world map, the country lights up in our yellow, 3-2-1, the famous WRONG city pops first (trap) and gets
crossed out, then the real capital pins in and flies into a 9-row list (سهل/متوسط/صعب/مستحيل).
Map: johan/world.geo.json (public domain), drawn in code; Western Sahara drawn as part of Morocco, no Israel/West Bank
border (one shape), Somaliland inside Somalia, Northern Cyprus inside Cyprus.
Voice: reuses the hook + «تابعونا…» lines from short19. Font: Baloo Bhaijaan 2 (our font).
Run from kit_short/short21:  python3 ../tools/short21.py [t,…]"""
import sys, os, math, json, subprocess, functools, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import short9 as K
from short9 import W, H, NAVY, WHITE, YEL, cl, ob, oc, ic, io, lerp, bump, with_shadow, put, paste_clip, crown, sparkle, plane, draw_logo, yt_pill, wash
import short14

FONTS = os.path.join(HERE, "..", "fonts")
@functools.lru_cache(None)
def bfont(size, w="ExtraBold"): return ImageFont.truetype(os.path.join(FONTS, f"BalooBhaijaan2-{w}.ttf"), size, layout_engine=ImageFont.Layout.RAQM)
@functools.lru_cache(None)
def txt(text, size, fill=WHITE, shadow=True, weight=None, stroke=None):
    stroke = max(5, size // 9) if stroke is None else stroke; f = bfont(size)
    bb = ImageDraw.Draw(Image.new("RGBA", (10, 10))).textbbox((0, 0), text, font=f, stroke_width=stroke)
    w, h = bb[2] - bb[0] + 60, bb[3] - bb[1] + 52
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((w / 2, h / 2 + 2), text, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=NAVY)
    return with_shadow(im, 9, 9, 0.22, 30) if shadow else im
short14.txt = txt; K.font = lambda size: bfont(size)

RED = (235, 70, 70); GREEN = (90, 210, 110); ORANGE = (255, 150, 60); PURPLE = (185, 140, 255)
OCEAN = (150, 214, 244); LAND = (250, 236, 200); BORDER = (38, 58, 112)
PASTEL = [(255, 226, 170), (198, 236, 190), (255, 205, 196), (214, 206, 246), (255, 242, 186), (190, 226, 238), (246, 214, 236), (222, 240, 196)]
def land_col(n): return PASTEL[sum(map(ord, n)) % len(PASTEL)]

# ---------------------------------------------------------------- the quiz (unique, checked answers)
#  (country EN name(s) in the data, Arabic name, capital (lon,lat), capital Arabic, trap or None, level)
Q = [
    (["Syria"], "سوريا", (36.29, 33.51), "دمشق", None, 0),
    (["Saudi Arabia"], "السعودية", (46.72, 24.71), "الرياض", None, 0),
    (["Egypt"], "مصر", (31.24, 30.04), "القاهرة", None, 0),
    (["United Arab Emirates"], "الإمارات", (54.37, 24.45), "أبوظبي", ((55.27, 25.20), "دبي"), 1),
    (["Morocco", "Western Sahara"], "المغرب", (-6.84, 34.02), "الرباط", ((-7.59, 33.57), "الدار البيضاء"), 1),
    (["Turkey"], "تركيا", (32.86, 39.93), "أنقرة", ((28.98, 41.01), "إسطنبول"), 1),
    (["United States of America"], "أمريكا", (-77.04, 38.91), "واشنطن", ((-74.0, 40.71), "نيويورك"), 2),
    (["Australia"], "أستراليا", (149.13, -35.28), "كانبرا", ((151.21, -33.87), "سيدني"), 2),
    (["Brazil"], "البرازيل", (-47.88, -15.79), "برازيليا", ((-43.17, -22.91), "ريو دي جانيرو"), 2),
]
LEVELS = [("سهل", GREEN), ("متوسط", ORANGE), ("صعب", RED), ("مستحيل", PURPLE)]

# ---------------------------------------------------------------- timeline
# Tops' voice (audio/tops2.mp3) cut into its phrases (raw seconds)
VSEG = [(0.0, 1.26), (1.42, 3.29), (3.58, 4.69), (4.99, 6.33), (6.62, 7.84), (8.08, 8.68), (8.98, 9.72), (9.95, 10.41), (10.8, 11.32),
        (11.59, 12.29), (12.59, 14.25), (14.6, 15.98), (16.2, 16.72), (16.91, 17.54), (17.78, 18.35), (18.6, 19.23), (19.44, 19.91),
        (20.34, 20.93), (21.13, 21.76), (21.97, 22.46), (22.74, 23.33), (23.54, 24.11), (24.54, 25.08), (25.31, 25.96), (26.14, 26.82),
        (27.08, 27.78), (28.0, 28.52), (28.7, 29.21), (29.51, 30.29), (30.51, 31.25), (31.44, 31.95), (32.13, 32.94), (33.21, 34.46),
        (34.64, 36.23), (36.4, 37.37), (37.53, 38.79), (39.06, 39.72), (39.92, 43.23)]
#        pre-level line(s), question, «لا!», answer
ITEMV = [(None, 4, None, 5), (None, 6, None, 7), (None, 8, None, 9),
         ((10, 10), 11, 12, 13), (None, 14, 15, 16), (None, 17, 18, 19),
         ((20, 21), 22, 23, 24), (None, 25, 26, 27), ((28, 28), 29, 30, None)]                     # the last one stays open: viewers write it in the comments
MYST = 8
CHAR = {3: "tourist", 4: "chef", 5: "girlh", 6: "boy", 7: "oldman", 8: "girl"}   # who falls for the trap
def seglen(a, b=None): b = a if b is None else b; return VSEG[b][1] - VSEG[a][0]
PLACE = []                                     # (raw start, raw end, new time)
def place(a, b, t): PLACE.append((VSEG[a][0], VSEG[b][1], t)); return t + seglen(a, b)
FLY, CD, TRAP_HOLD = 0.65, 2.1, 1.0
place(0, 1, 0.0); HOOK = 3.40
INTRO_END = place(2, 3, 3.45) + 0.15
IT = []; _t = INTRO_END
for k_, (pre, qv, nv, av) in enumerate(ITEMV):
    it = {"s": _t, "pre": pre}
    qs = place(*pre, _t) + 0.2 if pre else _t + 0.35
    it["qs"] = qs; qe = place(qv, qv, qs)
    if Q[k_][4]:
        it["tq"] = qe + 0.1; cs = it["tq"] + TRAP_HOLD
    else: cs = qe + 0.1
    it["cs"] = cs; it["rv"] = rv = cs + CD
    it["cr"] = cr = (place(nv, nv, rv) + 0.05) if nv is not None else rv
    if av is None: it["end"] = cr + 1.6
    else: ae = place(av, av, cr); it["end"] = max(ae + 0.35, cr + 1.35)
    IT.append(it); _t = it["end"]
STARTS = [it["s"] for it in IT]
E = _t
ASK = E + 0.35; GEN = place(32, 33, ASK) + 0.25; FOLLOW = place(34, 35, GEN) + 0.3
END = place(36, 37, FOLLOW) + 1.0

# ---------------------------------------------------------------- the world
WW = 7000; R = WW / (2 * math.pi); LAT0, LAT1 = 80.0, -58.0
def merc(lat): return R * math.log(math.tan(math.pi / 4 + math.radians(max(-85, min(85, lat))) / 2))
Y0 = merc(LAT0); WH = int(Y0 - merc(LAT1))
def wxy(lon, lat): return ((lon + 180) / 360 * WW, Y0 - merc(lat))
GEO = os.path.join(HERE, "..", "geo", "countries.geo.json")
@functools.lru_cache(None)
def features():
    d = json.load(open(GEO)); out = {}
    for f in d["features"]:
        n = f["properties"]["name"]
        if n in ("Antarctica", "French Southern and Antarctic Lands"): continue
        g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        out[n] = [[wxy(x, y) for x, y in poly[0]] for poly in polys]
    return out
MERGE = {"Western Sahara": "Morocco", "West Bank": "Israel", "Somaliland": "Somalia", "Northern Cyprus": "Cyprus"}

@functools.lru_cache(None)
def world():
    F = features()
    im = Image.new("RGB", (WW, WH), OCEAN); d = ImageDraw.Draw(im)
    for n, polys in F.items():
        for p in polys: d.polygon(p, fill=land_col(MERGE.get(n, n)), outline=BORDER, width=4)
    # merged shapes: paint over the inner border, then redraw the real borders around them
    for n in MERGE:
        c = land_col(MERGE[n])
        for p in F.get(n, []): d.polygon(p, fill=c, outline=c, width=6)
        for p in F.get(MERGE[n], []): d.polygon(p, fill=c, outline=c, width=6)
    for n in ("Algeria", "Mauritania", "Jordan", "Lebanon", "Syria", "Egypt", "Ethiopia", "Djibouti", "Kenya"):
        for p in F.get(n, []): d.line(p + [p[0]], fill=BORDER, width=4)
    return im.convert("RGBA")

@functools.lru_cache(None)
def highlight(i):
    """yellow country with a soft glow, in world pixels: (image, left, top)"""
    F = features(); pts = [p for n in Q[i][0] for p in F[n]]
    xs = [x for p in pts for x, _ in p]; ys = [y for p in pts for _, y in p]
    m = 70; l, t = int(min(xs)) - m, int(min(ys)) - m; w, h = int(max(xs)) + m - l, int(max(ys)) + m - t
    mask = Image.new("L", (w, h), 0); d = ImageDraw.Draw(mask)
    for p in pts: d.polygon([(x - l, y - t) for x, y in p], fill=255)
    glow = mask.filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(min(255, v * 1.6) * 0.75))
    im = Image.new("RGBA", (w, h), YEL + (0,)); im.putalpha(glow)
    fill = Image.new("RGBA", (w, h), YEL + (255,)); fill.putalpha(mask); im.alpha_composite(fill)
    edge = mask.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3))
    e = Image.new("RGBA", (w, h), (255, 240, 170, 255)); e.putalpha(edge.point(lambda v: 200 if v > 40 else 0)); im.alpha_composite(e)
    return im, l, t, (min(xs), min(ys), max(xs), max(ys))

FY = 860                                                  # where the country centre sits on screen
VIEW_OVR = {0: (38.0, 34.0, 24 / 360 * 7000), 3: (54.6, 24.4, 9.5 / 360 * 7000), 4: (-7.2, 32.2, 15 / 360 * 7000), 6: (-77.5, 39.3, 17 / 360 * 7000), 7: (146.5, -32.5, 30 / 360 * 7000)}
def view_for(i):
    if i in VIEW_OVR:
        lon, lat, cw = VIEW_OVR[i]; x, y = wxy(lon, lat); return x, y, cw
    _, _, _, (x0, y0, x1, y1) = highlight(i)
    cap = wxy(*Q[i][2]); cx = (x0 + x1) / 2 * 0.7 + cap[0] * 0.3; cy = (y0 + y1) / 2 * 0.7 + cap[1] * 0.3
    cw = max((x1 - x0) * 2.2, (y1 - y0) * 2.2 * 1080 / 820, 760)
    return cx, cy, min(cw, 2300)
VIEW_WORLD = (wxy(20, 25)[0], wxy(20, 25)[1], 2300)
VIEW_END = (wxy(20, 18)[0], wxy(20, 18)[1], 2300)

def cam(t):
    if t < INTRO_END:
        cx, cy, cw = VIEW_WORLD; return cx + 60 * math.sin(t * 0.6), cy, cw
    if t >= E:
        a = view_for(len(Q) - 1); u = io((t - E) / 1.0)
        return lerp(a[0], VIEW_END[0], u), lerp(a[1], VIEW_END[1], u), math.exp(lerp(math.log(a[2]), math.log(VIEW_END[2]), u))
    i = max(k for k, s in enumerate(STARTS) if s <= t)
    a = VIEW_WORLD if i == 0 else view_for(i - 1); b = view_for(i)
    u = io((t - STARTS[i]) / FLY)
    lift = 1 + 0.35 * math.sin(math.pi * u) * min(1, math.hypot(b[0] - a[0], b[1] - a[1]) / 1500)
    cw = math.exp(lerp(math.log(a[2]), math.log(b[2]), u)) * lift
    return lerp(a[0], b[0], u), lerp(a[1], b[1], u), min(cw, 2300)

def rect(t):
    cx, cy, cw = cam(t); ch = cw * H / W
    left = cx - cw / 2; top = cy - FY / W * cw
    return left, top, cw, ch
def S(t, wx, wy):
    left, top, cw, ch = rect(t); k = W / cw; return (wx - left) * k, (wy - top) * k

SS = 2                                                    # supersampling for smooth cartoon outlines
@functools.lru_cache(None)
def shapes():
    """per country: list of (numpy world-pts, bbox) + which segments to skip (inner borders of merged shapes)"""
    F = features(); out = {}
    for n, polys in F.items():
        partner = None
        for a_, b_ in MERGE.items():
            if n == a_: partner = b_
            if n == b_: partner = a_
        pset = set()
        if partner:
            for p in F.get(partner, []): pset |= {(round(x, 2), round(y, 2)) for x, y in p}
        lst = []
        for p in polys:
            arr = np.array(p); bb = (arr[:, 0].min(), arr[:, 1].min(), arr[:, 0].max(), arr[:, 1].max())
            keep = None
            if pset:
                inn = np.array([(round(x, 2), round(y, 2)) in pset for x, y in p])
                keep = ~(inn & np.roll(inn, -1))              # segment i→i+1 is inner if both ends are shared
            lst.append((arr, bb, keep))
        out[n] = (land_col(MERGE.get(n, n)), lst)
    return out
@functools.lru_cache(None)
def waves():
    rnd = np.random.RandomState(7); pts = []
    for _ in range(900): pts.append((rnd.uniform(0, WW), rnd.uniform(-300, WH + 300)))
    return pts
def draw_map(t, hl):
    """the light cartoon map at SS× and the lit countries on their own layer"""
    left, top, cw, ch = rect(t); k = W * SS / cw
    cv = Image.new("RGB", (W * SS, H * SS), OCEAN); d = ImageDraw.Draw(cv)
    for wx, wy in waves():                                # little white wave marks in the sea
        x, y = (wx - left) * k, (wy - top) * k
        if -40 < x < W * SS + 40 and -40 < y < H * SS + 40:
            r = 7 * SS; d.arc((x - 3 * r, y - r, x, y + r), 200, 340, fill=(205, 236, 250), width=3 * SS); d.arc((x, y - r, x + 3 * r, y + r), 200, 340, fill=(205, 236, 250), width=3 * SS)
    vis = lambda bb: not (bb[2] < left or bb[0] > left + cw or bb[3] < top or bb[1] > top + ch)
    S_ = shapes(); lw = max(2, int(round(3 * SS * min(1.6, max(0.8, 900 / cw)))))
    for n, (col, lst) in S_.items():
        for arr, bb, keep in lst:
            if vis(bb): d.polygon([tuple(v) for v in (arr - (left, top)) * k], fill=col)
    for n, (col, lst) in S_.items():
        for arr, bb, keep in lst:
            if not vis(bb): continue
            pts = (arr - (left, top)) * k
            if keep is None: d.line([tuple(v) for v in pts] + [tuple(pts[0])], fill=BORDER, width=lw, joint="curve")
            else:
                for j in range(len(pts)):
                    if keep[j]: d.line([tuple(pts[j]), tuple(pts[(j + 1) % len(pts)])], fill=BORDER, width=lw)
    base = cv.resize((W, H), Image.LANCZOS).convert("RGBA")
    return base, k, left, top, lw
def map_frame(t, lit):
    """lit: list of (country index, opacity)"""
    base, k, left, top, lw = draw_map(t, lit)
    F = features()
    for i, o in lit:
        if o <= 0.01: continue
        S_ = shapes(); polys = [(arr, keep) for n in Q[i][0] for arr, bb, keep in S_[n][1]]
        lay = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        mask = Image.new("L", (W, H), 0); dm = ImageDraw.Draw(mask)
        for arr, keep in polys:
            pts = [tuple(v) for v in (arr - (left, top)) * k]
            d.polygon(pts, fill=YEL + (255,)); dm.polygon([(x / SS, y / SS) for x, y in pts], fill=255)
        for arr, keep in polys:
            pts = [tuple(v) for v in (arr - (left, top)) * k]
            if keep is None: d.line(pts + [pts[0]], fill=BORDER + (255,), width=int(lw * 1.6), joint="curve")
            else:
                for j in range(len(pts)):
                    if keep[j]: d.line([pts[j], pts[(j + 1) % len(pts)]], fill=BORDER + (255,), width=int(lw * 1.6))
        glow = Image.new("RGBA", (W, H), (255, 255, 255, 0)); glow.putalpha(mask.filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(min(255, v * 2.2) * 0.85 * o)))
        base.alpha_composite(glow)
        lay = lay.resize((W, H), Image.LANCZOS)
        if o < 0.999: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * o)))
        base.alpha_composite(lay)
    base.alpha_composite(vignette())
    return base
@functools.lru_cache(None)
def vignette():
    y = np.linspace(-1, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None, :]
    a = np.clip((x ** 2 * 0.35 + y ** 2 * 0.6) - 0.25, 0, 1) * 70
    top = np.clip(1 - np.linspace(0, 1, H)[:, None] / 0.26, 0, 1) ** 1.6 * 90       # soft band behind the titles
    a = np.maximum(a, np.broadcast_to(top, a.shape))
    im = Image.new("RGBA", (W, H), (20, 40, 90, 0)); im.putalpha(Image.fromarray(a.astype(np.uint8))); return im

# ---------------------------------------------------------------- UI
PANEL = (10, 18, 46, 215)
@functools.lru_cache(None)
def pin(col):
    """map pin (teardrop) in the label colour"""
    S2 = 3; w, h = 70 * S2, 96 * S2; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    r = 30 * S2; cx, cy = w // 2, r + 4 * S2
    d.polygon([(cx - r * 0.82, cy + r * 0.5), (cx + r * 0.82, cy + r * 0.5), (cx, h - 4 * S2)], fill=col)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col); d.ellipse((cx - r * 0.42, cy - r * 0.42, cx + r * 0.42, cy + r * 0.42), fill=WHITE)
    im = im.resize((w // S2, h // S2), Image.LANCZOS); return with_shadow(im, 6, 6, 0.3, 16)
PIN_TIP = 48 - 4                                          # pin image: tip is this far below the centre
GOOD = (38, 166, 91)
@functools.lru_cache(None)
def label(text, fill, fg=WHITE, size=58, check=False):
    """soft rounded tag: white text, no navy (green = right, red = wrong)"""
    f = bfont(size); bb = ImageDraw.Draw(Image.new("RGBA", (10, 10))).textbbox((0, 0), text, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]; ic_ = 30 if check else 0
    w, h = tw + 64 + ic_, th + 42
    S2 = 2; im = Image.new("RGBA", (w * S2, h * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S2 - 1, h * S2 - 1), radius=h * S2 // 2, fill=fill)
    gl = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).rounded_rectangle((8, 6, w * S2 - 9, h * S2 // 2 - 2), radius=h * S2 // 2, fill=(255, 255, 255, 45))
    im.alpha_composite(gl); im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.text(((w + ic_) / 2, h / 2 + 2), text, font=f, fill=fg, anchor="mm")
    if check:                                             # his check sits on the left end, a bit bigger than the tag
        ck = checkmark(int(h * 1.25)); big = Image.new("RGBA", (w + ck.width // 2, max(h, ck.height)), (0, 0, 0, 0))
        oy = (big.height - h) // 2; big.alpha_composite(im, (ck.width // 2, oy)); big.alpha_composite(ck, (0, (big.height - ck.height) // 2 - 6)); im = big
    return with_shadow(im, 10, 10, 0.28, 24)
@functools.lru_cache(None)
def stopwatch(n, k10):
    """his gold stopwatch, the number in the teal face, a sweep that empties with the time"""
    im = Image.open("raw22/stopwatch.png").convert("RGBA").crop((90, 20, 500, 500)); cx, cy = 299 - 90, 296 - 20
    d = ImageDraw.Draw(im); r = 100
    if k10 < 10:
        d.pieslice((cx - r, cy - r, cx + r, cy + r), -90 + 360 * k10 / 10, 270, fill=(20, 120, 140, 110))
    t_ = txt(str(n), 150, WHITE, shadow=False); im.alpha_composite(t_, (int(cx - t_.width / 2), int(cy - t_.height / 2) + 4))
    return with_shadow(im.resize((im.width * 2 // 3, im.height * 2 // 3), Image.LANCZOS), 10, 10, 0.3, 26)
@functools.lru_cache(None)
def bubble(text):
    f = bfont(76); bb = ImageDraw.Draw(Image.new("RGBA", (10, 10))).textbbox((0, 0), text, font=f)
    w, h = bb[2] - bb[0] + 90, bb[3] - bb[1] + 60; S2 = 2
    im = Image.new("RGBA", ((w + 20) * S2, (h + 60) * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10 * S2, 0, (w + 10) * S2, h * S2), radius=40 * S2, fill=WHITE)
    d.polygon([((w * 0.55) * S2, (h - 5) * S2), ((w * 0.75) * S2, (h - 5) * S2), ((w * 0.72) * S2, (h + 55) * S2)], fill=WHITE)
    im = im.resize((w + 20, h + 60), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.text((10 + w / 2, h / 2 + 2), text, font=f, fill=RED, anchor="mm")
    return with_shadow(im, 10, 10, 0.25, 24)
@functools.lru_cache(None)
def charimg(name, h=640):
    im = Image.open(f"cut22/{name}.png").convert("RGBA"); im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    return with_shadow(im, 12, 12, 0.3, 30)
# ---- his 3D logo pieces, animated: disk pops, T-O-P-S drop in one by one, «ألغاز» springs up, then a shine sweeps
@functools.lru_cache(None)
def piece(name, h):
    im = Image.open(f"raw22/{name}.png").convert("RGBA"); im = im.crop(im.getbbox())
    return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
LOGO_LET = [("L_T", -150, -112, 150, -8), ("L_O", -52, -96, 122, 4), ("L_P", 42, -92, 140, 6), ("L_S", 132, -100, 150, 10)]
def logo_anim(cv, r, x, y, sc=1.0):
    disk = piece("L_disk", int(520 * sc))
    s0 = ob(r / 0.4); put(cv, ("ldisk", sc), disk, x, y + 8 * math.sin(r * 2.2), s0, 1)
    for k, (nm, dx, dy, h, rot) in enumerate(LOGO_LET):
        a = 0.25 + 0.14 * k; u = cl((r - a) / 0.45)
        if u <= 0: continue
        yy = y + dy * sc - (1 - oc(u)) * 700 + 18 * math.sin(math.pi * cl((r - a - 0.45) / 0.25)) * (r < a + 0.7)
        put(cv, (nm, sc), piece(nm, int(h * sc)), x + dx * sc, yy + 8 * math.sin(r * 2.2 + k), ob(u), 1, rot=rot * (1 - oc(u)) * 3 + 3 * math.sin(r * 3 + k) * 0.3)
    a = 0.95; u = cl((r - a) / 0.4)
    if u > 0: put(cv, ("lalg", sc), piece("L_alghaz", int(185 * sc)), x, y + 128 * sc + 8 * math.sin(r * 2.2), ob(u) * bump(r, a + 0.4, 0.3, 0.08), 1)
    if 1.5 <= r < 2.3:                                   # shine sweep across the whole logo
        k = (r - 1.5) / 0.8; band = Image.new("L", (W, H), 0); d = ImageDraw.Draw(band)
        cxs = x - 420 * sc + 840 * sc * k
        d.polygon([(cxs - 40, y - 330 * sc), (cxs + 50, y - 330 * sc), (cxs - 60, y + 330 * sc), (cxs - 150, y + 330 * sc)], fill=170)
        band = band.filter(ImageFilter.GaussianBlur(14))
        m = Image.new("L", (W, H), 0); dd = ImageDraw.Draw(m); R_ = 255 * sc; dd.ellipse((x - R_, y - R_, x + R_, y + R_), fill=255)
        from PIL import ImageChops
        band = ImageChops.multiply(band, m); sh = Image.new("RGBA", (W, H), (255, 255, 255, 0)); sh.putalpha(band); cv.alpha_composite(sh)
@functools.lru_cache(None)
def xmark():                                              # his glossy red X
    im = Image.open("raw22/ic_x.png").convert("RGBA"); im = im.crop(im.getbbox())
    return with_shadow(im.resize((120, int(120 * im.height / im.width)), Image.LANCZOS), 6, 6, 0.3, 16)
@functools.lru_cache(None)
def checkmark(h):                                         # his glossy green check
    im = Image.open("raw22/ic_check.png").convert("RGBA"); im = im.crop(im.getbbox())
    return im.resize((int(h * im.width / im.height), h), Image.LANCZOS)
@functools.lru_cache(None)
def ring(k10):                                            # countdown ring, k in tenths remaining
    im = Image.new("RGBA", (190, 190), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((8, 8, 182, 182), fill=PANEL); d.arc((14, 14, 176, 176), -90, -90 + 360 * k10 / 10, fill=YEL, width=14)
    return im

# list panel: rows for 9 answers under 4 level headers
LX, LY0, LW = 785, 1150, 500
def rows():
    out = []; y = LY0 + 40; lvl = -1
    for i, q in enumerate(Q):
        if q[5] != lvl:
            lvl = q[5]; out.append(("h", lvl, y)); y += 50
        out.append(("r", i, y)); y += 60
    return out, y + 20
ROWS, LIST_H = rows()
def row_y(i): return next(y for k, j, y in ROWS if k == "r" and j == i)
@functools.lru_cache(None)
def list_panel(n_done, hl):
    """n_done answers written in; hl = row index currently being written (glow)"""
    h = LIST_H - LY0; im = Image.new("RGBA", (LW, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, LW - 1, h - 1), radius=34, fill=PANEL, outline=(255, 255, 255, 50), width=3)
    for k, j, y in ROWS:
        y -= LY0
        if k == "h":
            name, col = LEVELS[j]; d.text((LW - 34, y), name, font=bfont(40), fill=col, anchor="rm")
        else:
            col = LEVELS[Q[j][5]][1]
            if j == hl: d.rounded_rectangle((14, y - 28, LW - 14, y + 28), radius=16, fill=col + (70,))
            d.text((LW - 34, y), str(j + 1), font=bfont(44), fill=(200, 210, 235) if j >= n_done else col, anchor="rm")
            if j < n_done: d.text((LW - 84, y), Q[j][3], font=bfont(46), fill=WHITE, anchor="rm")
    return with_shadow(im, 12, 12, 0.35, 30)

# answers column on the right, no panel: faint numbered slots that turn into green tags
AX, AY0, ADY = 1045, 520, 66
LVC = [GREEN, ORANGE, RED, PURPLE]
@functools.lru_cache(None)
def slot(k, city):
    h = 54; f = bfont(38); fn = bfont(34)
    tw = ImageDraw.Draw(Image.new("RGBA", (10, 10))).textbbox((0, 0), city or "", font=f)[2] if city else 0
    w = max(96, tw + 110); S2 = 2
    im = Image.new("RGBA", (w * S2, h * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S2 - 1, h * S2 - 1), radius=h * S2 // 2, fill=((ORANGE if city == "؟" else GOOD) + (255,)) if city else (255, 255, 255, 150))
    col = LVC[Q[k][5]]; r = (h - 12) * S2 // 2; cx = w * S2 - 6 * S2 - r; cy = h * S2 // 2
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WHITE if city else col)
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    d.text((w - 6 - r / S2, h / 2 + 1), str(k + 1), font=fn, fill=col if city else WHITE, anchor="mm")
    if city: d.text((w - 16 - 2 * r / S2, h / 2 + 2), city, font=f, fill=WHITE, anchor="rm")
    return with_shadow(im, 8, 8, 0.25, 18)
def answers(cv, t, done):
    if t < STARTS[0] - 0.4 or t >= FOLLOW: return
    o = cl((t - STARTS[0] + 0.4) / 0.4) * (1 - cl((t - FOLLOW + 0.3) / 0.3))
    for k in range(len(Q)):
        y = AY0 + k * ADY; filled = k < done
        if k == MYST and t >= IT[k]["cr"] + 0.3:
            put(cv, ("slotq",), slot(k, "؟"), AX - slot(k, "؟").width / 2 + 12, y, ob((t - IT[k]["cr"] - 0.3) / 0.3) * (1 + 0.06 * math.sin(t * 7)), o); continue
        im = slot(k, Q[k][3] if filled else None)
        pop = 1.0
        if filled and k < len(IT):
            t0 = IT[k]["cr"] + 0.9; pop = ob((t - t0) / 0.3) * bump(t, t0 + 0.3, 0.25, 0.12) if t < t0 + 0.6 else 1
            if t < t0 + 0.6:
                for j in range(6):
                    a = j * 1.05; r = 70 * oc((t - t0) / 0.5)
                    put(cv, ("spa",), sparkle(), AX - im.width / 2 + math.cos(a) * r, y + math.sin(a) * r * 0.6, 0.3, 1 - cl((t - t0) / 0.5))
        put(cv, ("slot", k, filled), im, AX - im.width / 2 + 12, y, max(0.3, pop) if filled else ob((t - STARTS[0] + 0.4 - 0.05 * k) / 0.3), o)

def title(cv, key, text, size, fill, y, a, b, t):
    if a <= t <= b + 0.2:
        put(cv, ("T", key), txt(text, size, fill), 540, y, ob((t - a) / 0.3) * bump(t, a + 0.3, 0.25, 0.06), 1 - cl((t - b) / 0.2))

# ---------------------------------------------------------------- frames
def state(t):
    """index of the current question, phase time, how many answers are already in the list"""
    if t < STARTS[0]: return None, 0, 0
    if t >= E: return None, 0, len(Q)
    i = max(k for k, s in enumerate(STARTS) if s <= t); return i, t - STARTS[i], i
def item_len(q): return IT[Q.index(q)]["end"] - IT[Q.index(q)]["s"]

def frame(t):
    i, u, done = state(t)
    lit = []
    if i is not None:
        lit.append((i, cl((u - FLY + 0.15) / 0.35) * (1 - cl((t - IT[i]["end"] + 0.2) / 0.2))))
    if t >= E: lit = [(k, cl((t - E - 0.6 - 0.07 * k) / 0.3)) for k in range(len(Q))]
    if t >= FOLLOW:
        cv = blurred_end().copy()
    else:
        cv = map_frame(t, lit)
    lv = list_visible(t)
    # ---------- hook
    if t < HOOK:
        title(cv, "h1", "أرسِلْ هذا الفيديو…", 92, WHITE, 300, 0.0, HOOK - 0.1, t)
        title(cv, "h2", "لأذكى صديقٍ لديك!", 110, YEL, 440, 1.51, HOOK - 0.1, t)
        p_ = oc((t - 0.25) / 0.7); q = ic((t - 1.4) / 0.5)
        if t >= 0.25: put(cv, ("plane",), plane(), lerp(1000, 640, p_) + 600 * q, lerp(1350, 820, p_) - 700 * q, 0.8, 1, rot=10)
        put(cv, ("crown0",), crown(), 540, 640, 0.6 * ob((t - 1.6) / 0.4), 1 - cl((t - 3.1) / 0.2), rot=-22 + 4 * math.sin(t * 5))
    elif t < STARTS[0]:
        title(cv, "i1", "تحدّي العواصم!", 120, YEL, 330, HOOK + 0.05, STARTS[0] - 0.15, t)
        title(cv, "i2", "كم واحدةً ستعرف؟", 84, WHITE, 470, 4.99 - 3.58 + 3.45, STARTS[0] - 0.15, t)
    # ---------- question
    if i is not None:
        it = IT[i]; q = Q[i]; s0 = it["s"]; L = it["end"] - s0; out = 1 - cl((t - it["end"] + 0.25) / 0.25)
        if it["pre"]:                                   # level banner: «متوسط» / «صعب» / «مستحيل!»
            nm, col = LEVELS[q[5]]; pe = it["qs"] - 0.1
            if t < pe + 0.2:
                put(cv, ("lvl", nm), label(nm + ("!" if q[5] == 3 else ""), col, WHITE, 120), 540, 560,
                    ob((t - s0) / 0.35) * bump(t, s0 + 0.35, 0.3, 0.1), 1 - cl((t - pe) / 0.2), rot=3 * math.sin(t * 6))
        title(cv, ("q1", i), "ما عاصمةُ", 84, WHITE, 270, it["qs"] - 0.1, it["end"] - 0.2, t)
        title(cv, ("q2", i), q[1] + "؟", 124, YEL, 410, it["qs"], it["end"] - 0.2, t)
        rem = it["rv"] - t
        if it["cs"] <= t < it["rv"]:
            k10 = int(rem / CD * 10 + 0.999); n = int(math.ceil(rem / (CD / 3)))
            ph = ((t - it["cs"]) % (CD / 3)) / (CD / 3)
            put(cv, ("sw", n, k10), stopwatch(n, k10), 190, 1150, ob((t - it["cs"]) / 0.3) * (1 + 0.08 * (1 - oc(ph * 3))), 1, rot=6 * math.sin(t * 30) * (1 - cl(ph * 4)))
        rv = it["rv"]
        cr = it["cr"]
        def offs(px, py, qx, qy):                       # push a label away from the other pin
            dx, dy = px - qx, py - qy; L_ = math.hypot(dx, dy)
            if L_ > 260: return 0, -95
            ux = dx / L_ if L_ > 1 else 1; return ux * 150, -95 + (dy / L_ if L_ > 1 else 0) * 60
        cx_, cy_ = S(t, *wxy(*q[2]))
        if q[4] and t >= it["tq"]:                      # the famous wrong city
            (lon, lat), name = q[4]; x, y = S(t, *wxy(lon, lat)); tq = it["tq"]
            o = out * (1 - cl((t - cr - 0.7) / 0.25))
            shake = 10 * math.sin(t * 60) * cl(1 - (t - rv) / 0.4) if t >= rv else 0
            ox, oy = offs(x, y, cx_, cy_)
            put(cv, ("pinT",), pin(RED), x, y - PIN_TIP, ob((t - tq) / 0.3), o)
            nm = name + "؟" if t < rv else name
            put(cv, ("labT", nm), label(nm, RED, WHITE, 52), x + ox + shake, y + oy - 40, ob((t - tq) / 0.35), o, rot=(4 * math.sin(t * 7)) if t < rv else 0)
            if t >= rv: put(cv, ("X",), xmark(), x + ox, y + oy - 40, ob((t - rv) / 0.25), o)
        if i == MYST and t >= cr:                       # no answer: a big «؟» on the country
            bx, by = S(t, *wxy(-51.0, -10.0))
            put(cv, ("qbig",), txt("؟", 230, YEL), bx, by + 10 * math.sin(t * 5), ob((t - cr) / 0.4) * (1 + 0.06 * math.sin(t * 8)), out, rot=8 * math.sin(t * 3))
        if t >= cr and i != MYST:                       # the real capital
            x, y = cx_, cy_
            if q[4]:
                tx, ty = S(t, *wxy(*q[4][0])); ox, oy = offs(x, y, tx, ty)
            else: ox, oy = 0, -95
            put(cv, ("pinC",), pin(GOOD), x, y - PIN_TIP, ob((t - cr) / 0.3) * bump(t, cr + 0.3, 0.25, 0.25), out)
            put(cv, ("labC", q[3]), label(q[3], GOOD, WHITE, 60, True), x + ox, y + oy - 40, ob((t - cr) / 0.35) * bump(t, cr + 0.35, 0.25, 0.1), out)
            if t < cr + 0.6:
                for k in range(8):
                    a = k * 0.785; r = 120 * oc((t - cr) / 0.6)
                    put(cv, ("spk",), sparkle(), x + math.cos(a) * r, y + math.sin(a) * r, 0.4, 1 - cl((t - cr) / 0.6))
        if i in CHAR and t >= it["tq"]:                 # the funny character who falls for it
            who = CHAR[i]; tq = it["tq"]; wrong = t >= rv
            im = charimg(who + ("_b" if wrong else "_a"))
            inn = oc((t - tq) / 0.35); gone = ic((t - it["end"] + 0.45) / 0.4)
            bx = 800 + (1 - inn) * 500 + gone * 500
            jig = (10 * math.sin((t - rv) * 40) * cl(1 - (t - rv) / 0.5)) if wrong else 4 * math.sin(t * 5)
            put(cv, ("ch", who, wrong), im, bx + jig, 1900 - im.height / 2 + 6 * math.sin(t * 4), bump(t, rv, 0.3, 0.12) if wrong else 1, 1)
            if not wrong:
                put(cv, ("bub", q[4][1]), bubble(q[4][1] + "!"), bx - 60, 1900 - im.height - 70, ob((t - tq - 0.15) / 0.35), 1, rot=-3 + 2 * math.sin(t * 6))
        if t >= cr + 0.9 and i != MYST: done = i + 1
    # ---------- Tops, reacting and talking
    if 3.45 <= t < FOLLOW:
        ps = tops_pose(t); im = tpose(ps)
        talk = env_at(t)
        o = cl((t - 3.45) / 0.3) * (1 - cl((t - FOLLOW + 0.3) / 0.3))
        put(cv, ("tp", ps), im, 185, 1895 - im.height / 2 - 14 * talk + 4 * math.sin(t * 3),
            (1 + 0.035 * talk) * ob((t - 3.45) / 0.4) * bump(t, pose_since(t), 0.22, 0.08), o)
    # ---------- list
    answers(cv, t, done)
    if False and lv > 0 and t < FOLLOW:
        hl = (i if (i is not None and t >= IT[i]["rv"]) else -1)
        mv = io((t - E) / 0.8) if t >= E else 0
        put(cv, ("list", done, hl), list_panel(done, hl), lerp(LX, 650, mv), lerp((LY0 + LIST_H) / 2, 1430, mv) + (1 - oc(lv)) * 900,
            lerp(1, 1.12, mv), min(1, lv * 2) * (1 - cl((t - FOLLOW + 0.3) / 0.3)))
    # ---------- ending
    if t >= E and t < FOLLOW:
        title(cv, "e1", "كم عاصمةً عرفت؟", 104, YEL, 270, ASK, GEN - 0.1, t)
        title(cv, "e1b", "وما عاصمةُ البرازيل؟", 84, WHITE, 400, ASK + 0.6, GEN - 0.1, t)
        put(cv, ("cbar",), short14.comment_bar(), 540, 1150 + 6 * math.sin(t * 3), ob((t - ASK - 1.0) / 0.4) * 0.9, 1 - cl((t - GEN + 0.1) / 0.2))
        if t >= GEN:
            o = 1 - cl((t - FOLLOW + 0.3) / 0.3)
            cv.alpha_composite(wash((10, 14, 36), int(110 * cl((t - GEN) / 0.3) * o)))
            put(cv, ("crown",), crown(), 540, 700, 0.85 * ob((t - GEN) / 0.4), o, rot=4 * math.sin(t * 4))
            title(cv, "e2", "عرفتَ التسعة؟", 90, WHITE, 290, GEN + 0.1, FOLLOW - 0.3, t)
            title(cv, "e3", "فأنت عبقري!", 116, YEL, 430, GEN + 0.35, FOLLOW - 0.3, t)
            for k in range(8):
                a = k * 0.785 + t * 1.5
                put(cv, ("spk2",), sparkle(), 540 + math.cos(a) * 280, 700 + math.sin(a) * 170, 0.5 * ob((t - GEN - 0.04 * k) / 0.3), o)
    if t >= FOLLOW:
        r = t - FOLLOW
        logo_anim(cv, r, 540, 520, 1.0)
        put(cv, ("ytp",), yt_pill(), 540, 870, ob((r - 1.2) / 0.4), 1)
        title(cv, "f1", "لدينا الكثيرُ من الألغاز!", 80, YEL, 1030, 1.4, 99, r)
        sb = 1.8
        if r >= sb:
            done_ = r >= sb + 0.7; b_ = 1 + 0.15 * math.sin(math.pi * cl((r - sb - 0.7) / 0.3))
            put(cv, ("sub", done_), sub_pill(done_), 590, 1180, ob((r - sb) / 0.35) * b_, 1)
            onb = r >= sb + 1.0
            put(cv, ("bell",), icon("ic_bell", 170), 945, 1180, ob((r - sb - 0.15) / 0.4) * bump(r, sb + 1.0, 0.3, 0.2), 1,
                rot=(16 * math.sin(r * 22) * cl(1 - (r - sb - 1.0) / 1.2)) if onb else 0)
        im = tops(); put(cv, ("tops",), im, 200, 1900 - im.height / 2, ob(r / 0.45), 1)
    return cv

def list_visible(t): return cl((t - HOOK - 0.3) / 0.6)
TPOSE = {"present": "kit_long/tops/T12.png", "think": "kit_long/tops/T28.png", "confused": "kit_long/tops/T29.png",
         "wow": "kit_short/short11/cut/tops_wow.png", "thumb": "kit_long/tops/T34.png", "up": "kit_long/tops/T13.png",
         "point": "kit_short/short11/cut/tops_point.png", "side": "kit_long/tops/T08.png"}
@functools.lru_cache(None)
def tpose(name, h=500):
    im = Image.open(os.path.join(HERE, "..", "..", TPOSE[name])).convert("RGBA"); bb = im.getbbox(); im = im.crop(bb)
    return with_shadow(im.resize((int(im.width * h / im.height), h), Image.LANCZOS), 12, 12, 0.35, 30)
def pose_track():
    tr = [(3.4, "present")]
    for i, it in enumerate(IT):
        tr.append((it["s"], ("wow" if Q[i][5] == 3 else "up") if it["pre"] else "present"))
        if it["pre"]: tr.append((it["qs"], "present"))
        if Q[i][4]: tr.append((it["tq"], "confused"))
        tr.append((it["cs"], "think"))
        if Q[i][4]: tr.append((it["rv"], "side"))
        tr.append((it["cr"], "thumb"))
    tr += [(E, "present"), (ASK, "point"), (GEN, "up")]
    return tr
PT = pose_track()
def tops_pose(t): return [p for a, p in PT if a <= t][-1]
def pose_since(t): return [a for a, p in PT if a <= t][-1]
ENV = None
def env_at(t):
    if ENV is None: return 0.0
    k = int(t * 30); return float(ENV[k]) if 0 <= k < len(ENV) else 0.0
@functools.lru_cache(None)
def blurred_end():
    im = map_frame(E + 1.2, [(k, 1.0) for k in range(len(Q))]).filter(ImageFilter.GaussianBlur(20))
    im.alpha_composite(wash((12, 20, 48), 120)); return im
CUT = os.path.join(HERE, "..", "short18", "cut")
@functools.lru_cache(None)
def icon(name, h):
    im = Image.open(os.path.join(CUT, f"{name}.png")).convert("RGBA"); return with_shadow(im.resize((int(im.width * h / im.height), h), Image.LANCZOS), 12, 12, 0.3, 30)
@functools.lru_cache(None)
def sub_pill(done, h=170):
    src = Image.open(os.path.join(CUT, "ic_sub.png")).convert("RGBA"); k = h / src.height; src = src.resize((int(src.width * k), h), Image.LANCZOS)
    t = txt("مشترك" if done else "اشترك", 66, WHITE, shadow=False)
    L, Rr = int(src.width * 0.42), int(src.width * 0.22); w = L + t.width + Rr - 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); im.paste(src.crop((0, 0, L, h)), (0, 0))
    im.paste(src.crop((L, 0, L + 1, h)).resize((w - L - Rr, h)), (L, 0)); im.paste(src.crop((src.width - Rr, 0, src.width, h)), (w - Rr, 0))
    if done:
        from PIL import ImageEnhance
        a = im.getchannel("A"); g = ImageEnhance.Color(im.convert("RGB")).enhance(0.0).convert("RGBA"); g.putalpha(a); im = g
    im.alpha_composite(t, (L - 30, (h - t.height) // 2 - 4)); return with_shadow(im, 12, 12, 0.3, 30)
@functools.lru_cache(None)
def tops():
    im = Image.open(os.path.join(HERE, "..", "..", "dinar", "cut", "tops_point.png")).convert("RGBA"); h = 560
    return with_shadow(im.resize((int(im.width * h / im.height), h), Image.LANCZOS), 14, 14, 0.35, 34)

# ---------------------------------------------------------------- render + sound
def render(path):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(int(round(END * 30))):
        im = frame(n / 30).convert("RGB"); assert im.size == (W, H); p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()

sfx = K.sfx; SR = sfx.SR
sfx.FX.update(thud=sfx.thud)
def music():
    n = int(SR * END); out = np.zeros(n); beat = 60 / 112; rnd = np.random.RandomState(3)
    def add(i, x, g):
        if 0 <= i < n: seg = x[:n - i]; out[i:i + len(seg)] += g * seg
    def kick():
        L = int(SR * 0.25); u = np.arange(L) / SR; return np.sin(2 * np.pi * (45 + 90 * np.exp(-u / 0.03)) * u) * np.exp(-u / 0.12)
    def hat():
        L = int(SR * 0.05); return (rnd.normal(0, 1, L) - sfx.lowpass(rnd.normal(0, 1, L), 6000)) * np.exp(-np.arange(L) / SR / 0.012)
    def pluck(f, d=0.3):
        L = int(SR * d); u = np.arange(L) / SR
        return (np.sin(2 * np.pi * f * u) + 0.35 * np.sin(4 * np.pi * f * u)) * np.exp(-u / 0.12) * np.minimum(1, u / 0.003)
    def pad(f, d):
        L = int(SR * d); u = np.arange(L) / SR
        return sum(np.sin(2 * np.pi * f * m * u) / m for m in (1, 2, 3)) * np.minimum(1, u / 0.3) * np.minimum(1, (d - u) / 0.3)
    scale = [261.63, 293.66, 329.63, 392.0, 440.0, 523.25]            # bright pentatonic
    pat = [0, 2, 4, 2, 5, 4, 2, 1]; chords = [130.81, 110.0, 87.31, 98.0]
    for b in range(int(END / beat) + 1):
        t = b * beat; i = int(t * SR); lvl = 0.55 if (t < HOOK or t >= FOLLOW) else 1.0
        add(i, kick(), 0.45 * lvl * (1 if b % 2 == 0 else 0.0))
        add(i, hat(), 0.08 * lvl); add(int((t + beat / 2) * SR), hat(), 0.06 * lvl)
        if b % 4 == 0: add(i, pad(chords[(b // 4) % 4], 4 * beat), 0.05 * lvl)
        add(i, pluck(scale[pat[b % 8]]), 0.06 * lvl)
    return out
def events():
    ev = [(0.05, "whooshS", .6), (0.25, "whoosh", .6), (1.55, "popB", .7), (1.6, "ding", .5), (HOOK, "whooshD", .8), (HOOK + 0.3, "popB", .8)]
    for i, it in enumerate(IT):
        q = Q[i]; ev += [(it["s"], "whooshS", .7), (it["s"] + FLY - 0.1, "popS", .6), (it["qs"], "popB", .5)]
        if it["pre"]: ev += [(it["s"], "drum", .6)]
        ev += [(it["cs"] + k * CD / 3, "tick", .9) for k in range(3)]
        if q[4]: ev += [(it["tq"], "pop", .6), (it["rv"], "wrong", .8), (it["rv"], "boing", .4)]
        if i == MYST: ev += [(it["cr"], "drum", .8), (it["cr"] + 0.1, "boing", .6)]
        else: ev += [(it["cr"], "ding", .9), (it["cr"] + 0.05, "coin", .5), (it["cr"] + 0.9, "popS", .6)]
    ev += [(E, "whooshD", .8), (ASK, "popB", .8), (ASK + 0.4, "pop", .6), (GEN, "coin", .9), (GEN + 0.35, "right", .7),
           (FOLLOW, "whooshD", .8), (FOLLOW + 0.05, "popB", .8)] + [(FOLLOW + 0.25 + 0.14 * k + 0.4, "pop", .7) for k in range(4)] + [(FOLLOW + 1.35, "boing", .5), (FOLLOW + 1.5, "chime", .7), (FOLLOW + 1.8, "popB", .8), (FOLLOW + 2.5, "click", .9), (FOLLOW + 2.8, "chime", .9)]
    return ev
sfx.FX.update(tick=sfx.FX.get("tick", sfx.lock_tick), chime=sfx.FX.get("chime", sfx.FX["ding"]))

def voice_track():
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "audio/tops2.mp3", "-ar", "44100", "-ac", "1", "out/tops_raw.wav"], check=True)
    with wave.open("out/tops_raw.wav") as w_: raw = np.frombuffer(w_.readframes(w_.getnframes()), np.int16).astype(np.float32)
    sr = 44100; out = np.zeros(int(END * sr) + sr, np.float32)
    for a, b, t in PLACE:
        seg = raw[int(a * sr):int(b * sr)].copy(); f = min(len(seg), int(0.012 * sr))
        seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        i = int(t * sr); out[i:i + len(seg)] += seg
    out = out[:int(END * sr)]
    with wave.open("out/voice.wav", "wb") as w_:
        w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(sr); w_.writeframes(np.clip(out, -32767, 32767).astype(np.int16).tobytes())
    return out
def make_env():
    global ENV
    v = voice_track(); sr = 44100; n = int(END * 30); e = np.zeros(n)
    for k in range(n):
        seg = v[int(k / 30 * sr):int((k + 1) / 30 * sr)]
        e[k] = np.sqrt((seg ** 2).mean()) if len(seg) else 0
    e = e / max(1e-6, np.percentile(e, 97)); ENV = np.clip(np.convolve(e, np.ones(3) / 3, "same"), 0, 1)

if __name__ == "__main__":
    os.makedirs("out", exist_ok=True); os.makedirs("ref", exist_ok=True)
    if len(sys.argv) == 2:
        make_env()
        for tt in map(float, sys.argv[1].split(",")): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    print(f"END {END:.2f}  items at {[round(s, 2) for s in STARTS]}", file=sys.stderr)
    make_env()
    render("out/raw.mp4")
    voice_track()
    fx = sfx.build(events(), END, "out/fx.wav"); m = music()[:len(fx)]
    mix = 0.5 * fx[:len(m)] + 0.5 * m; mix *= 0.95 / max(1e-6, np.abs(mix).max())
    with wave.open("out/fxm.wav", "wb") as w_:
        w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes((mix * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/raw.mp4", "-i", "out/voice.wav", "-i", "out/fxm.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.5[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Short21_Capitals_preview.mp4"], check=True)
