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
OCEAN = (14, 24, 56); LAND = (40, 54, 98); BORDER = (86, 106, 158)

# ---------------------------------------------------------------- the quiz (unique, checked answers)
#  (country EN name(s) in the data, Arabic name, capital (lon,lat), capital Arabic, trap or None, level)
Q = [
    (["France"], "فرنسا", (2.35, 48.86), "باريس", None, 0),
    (["Japan"], "اليابان", (139.69, 35.69), "طوكيو", None, 0),
    (["Egypt"], "مصر", (31.24, 30.04), "القاهرة", None, 0),
    (["Turkey"], "تركيا", (32.86, 39.93), "أنقرة", ((28.98, 41.01), "إسطنبول"), 1),
    (["Morocco", "Western Sahara"], "المغرب", (-6.84, 34.02), "الرباط", ((-7.59, 33.57), "الدار البيضاء"), 1),
    (["Australia"], "أستراليا", (149.13, -35.28), "كانبرا", ((151.21, -33.87), "سيدني"), 1),
    (["Canada"], "كندا", (-75.70, 45.42), "أوتاوا", ((-79.38, 43.65), "تورونتو"), 2),
    (["Brazil"], "البرازيل", (-47.88, -15.79), "برازيليا", ((-43.17, -22.91), "ريو دي جانيرو"), 2),
    (["Myanmar"], "ميانمار", (96.13, 19.76), "نايبيداو", ((96.16, 16.87), "يانغون"), 3),
]
LEVELS = [("سهل", GREEN), ("متوسط", ORANGE), ("صعب", RED), ("مستحيل", PURPLE)]

# ---------------------------------------------------------------- timeline
# Tops' voice (audio/tops.mp3) cut into its phrases (raw seconds), placed on the new timeline with a 3-2-1 gap per question
VSEG = [(0.0, 1.28), (1.5, 3.27), (3.63, 4.75), (5.14, 5.87), (6.09, 7.18), (7.51, 8.8), (9.08, 9.73), (9.93, 10.56), (10.8, 11.29),
        (11.57, 12.07), (12.3, 12.99), (13.36, 13.93), (14.07, 15.04), (15.47, 16.69), (16.94, 17.55), (17.81, 18.28), (18.51, 19.02),
        (19.31, 19.88), (20.11, 21.06), (21.25, 21.67), (21.87, 22.4), (22.53, 22.58), (22.82, 23.59), (23.81, 24.27), (24.55, 25.04),
        (25.22, 25.78), (26.1, 27.31), (27.45, 27.55), (27.78, 28.21), (28.42, 29.01), (29.21, 29.66), (29.87, 30.35), (30.62, 31.32),
        (31.54, 32.39), (32.61, 33.07), (33.24, 34.02), (34.31, 35.32), (35.55, 36.2), (36.47, 37.0), (37.25, 37.71), (37.88, 38.68),
        (38.96, 40.22), (40.43, 42.05), (42.24, 43.22), (43.44, 44.55), (44.91, 45.56), (45.82, 49.08)]
#        pre-level line, question, trap, «لا!», answer   (indices into VSEG)
ITEMV = [(None, 5, None, None, 6), (None, 7, None, None, 8), (None, 9, None, None, 10),
         ((11, 12), 13, 14, 15, 16), (None, 17, 18, 19, 20), (None, 22, 23, 24, 25),
         ((26, 26), 28, 29, 30, 31), (None, 32, 33, 34, 35), ((36, 36), 37, 38, 39, 40)]
def seglen(a, b=None): b = a if b is None else b; return VSEG[b][1] - VSEG[a][0]
PLACE = []                                     # (raw start, raw end, new time)
def place(a, b, t): PLACE.append((VSEG[a][0], VSEG[b][1], t)); return t + seglen(a, b)
FLY, CD = 0.65, 2.1
place(0, 1, 0.0); HOOK = 3.35
INTRO_END = place(2, 4, 3.40) + 0.1
IT = []; _t = INTRO_END
for pre, qv, tv, nv, av in ITEMV:
    it = {"s": _t, "pre": pre}
    qs = place(*pre, _t) + 0.2 if pre else _t + 0.35
    it["qs"] = qs; qe = place(qv, qv, qs)
    if tv is not None:
        it["tq"] = qe + 0.12; cs = place(tv, tv, it["tq"]) + 0.1
    else: cs = qe + 0.1
    it["cs"] = cs; it["rv"] = rv = cs + CD
    it["cr"] = cr = (place(nv, nv, rv) + 0.06) if nv is not None else rv
    ae = place(av, av, cr); it["end"] = max(ae + 0.25, cr + 1.3)
    IT.append(it); _t = it["end"]
STARTS = [it["s"] for it in IT]
E = _t
ASK = E + 0.35; GEN = place(41, 42, ASK) + 0.25; FOLLOW = place(43, 44, GEN) + 0.3
END = place(45, 46, FOLLOW) + 0.9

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
        for p in polys: d.polygon(p, fill=LAND, outline=BORDER, width=3)
    # merged shapes: paint over the inner border, then redraw the real borders around them
    for n in MERGE:
        for p in F.get(n, []): d.polygon(p, fill=LAND, outline=LAND, width=5)
        for p in F.get(MERGE[n], []): d.polygon(p, fill=LAND, outline=LAND, width=5)
    for n in ("Algeria", "Mauritania", "Jordan", "Lebanon", "Syria", "Egypt", "Ethiopia", "Djibouti", "Kenya"):
        for p in F.get(n, []): d.line(p + [p[0]], fill=BORDER, width=3)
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
VIEW_OVR = {6: (-86.0, 58.0, 2300)}                       # Canada: ignore the far Arctic islands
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

def map_frame(t, lit):
    """lit: list of (country index, opacity)"""
    left, top, cw, ch = rect(t)
    box = (int(left), int(top), int(left + cw), int(top + ch))
    crop = Image.new("RGBA", (box[2] - box[0], box[3] - box[1]), OCEAN + (255,))
    ix0, iy0, ix1, iy1 = max(0, box[0]), max(0, box[1]), min(WW, box[2]), min(WH, box[3])
    if ix1 > ix0 and iy1 > iy0: crop.paste(world().crop((ix0, iy0, ix1, iy1)), (ix0 - box[0], iy0 - box[1]))
    for i, o in lit:
        if o <= 0.01: continue
        im, l, tp, _ = highlight(i)
        if o < 0.999: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * o)))
        crop.alpha_composite(im, (l - box[0], tp - box[1])) if (l - box[0] >= 0 and tp - box[1] >= 0 and l - box[0] + im.width <= crop.width and tp - box[1] + im.height <= crop.height) else paste_clip(crop, im, l - box[0], tp - box[1])
    cv = crop.resize((W, H), Image.BILINEAR)
    vg = vignette(); cv.alpha_composite(vg)
    return cv
@functools.lru_cache(None)
def vignette():
    y = np.linspace(-1, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None, :]
    a = np.clip((x ** 2 * 0.35 + y ** 2 * 0.6) - 0.15, 0, 1) * 150
    top = np.clip(1 - np.linspace(0, 1, H)[:, None] / 0.30, 0, 1) ** 1.5 * 170     # darker band behind the titles
    a = np.maximum(a, np.broadcast_to(top, a.shape))
    im = Image.new("RGBA", (W, H), (6, 10, 30, 0)); im.putalpha(Image.fromarray(a.astype(np.uint8))); return im

# ---------------------------------------------------------------- UI
PANEL = (10, 18, 46, 215)
@functools.lru_cache(None)
def pin():
    im = Image.new("RGBA", (60, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((6, 6, 54, 54), fill=WHITE, outline=NAVY, width=8); return with_shadow(im, 6, 6, 0.4, 16)
@functools.lru_cache(None)
def label(text, fill, fg=NAVY, size=58):
    f = bfont(size); bb = ImageDraw.Draw(Image.new("RGBA", (10, 10))).textbbox((0, 0), text, font=f)
    w, h = bb[2] - bb[0] + 64, bb[3] - bb[1] + 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=fill, outline=WHITE, width=5)
    d.text((w / 2, h / 2 + 2), text, font=f, fill=fg, anchor="mm"); return with_shadow(im, 8, 8, 0.35, 22)
@functools.lru_cache(None)
def xmark():
    im = Image.new("RGBA", (150, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for a, b in (((22, 22), (128, 128)), ((128, 22), (22, 128))):
        d.line([a, b], fill=NAVY, width=34); d.line([a, b], fill=RED, width=22)
    return im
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
        title(cv, "i2", "من السهل… إلى المستحيل!", 76, WHITE, 470, 4.9, STARTS[0] - 0.15, t)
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
            k10 = int(rem / CD * 10 + 0.999)
            put(cv, ("ring", k10), ring(k10), 935, 330, 0.85, 1)
            n = int(math.ceil(rem / (CD / 3)))
            put(cv, ("cd", n), txt(str(n), 84, WHITE), 935, 328, ob(((t - it["cs"]) % (CD / 3)) / 0.25), 1)
        rv = it["rv"]
        if q[4] and t >= it["tq"]:                      # the famous wrong city
            (lon, lat), name = q[4]; x, y = S(t, *wxy(lon, lat)); tq = it["tq"]
            o = out * (1 - cl((t - it["cr"] - 0.6) / 0.25))
            shake = 10 * math.sin(t * 60) * cl(1 - (t - rv) / 0.4) if t >= rv else 0
            put(cv, ("pinT",), pin(), x, y, ob((t - tq) / 0.3), o)
            nm = name + "؟" if t < rv else name
            put(cv, ("labT", nm), label(nm, RED, WHITE, 52), x + shake, y - 80, ob((t - tq) / 0.35), o, rot=(4 * math.sin(t * 7)) if t < rv else 0)
            if t >= rv: put(cv, ("X",), xmark(), x, y - 80, ob((t - rv) / 0.25), o)
        cr = it["cr"]
        if t >= cr:                                     # the real capital
            x, y = S(t, *wxy(*q[2]))
            fly = ic((t - cr - 0.7) / 0.45)
            lx, ly = lerp(x, LX, fly), lerp(y - 80, row_y(i), fly)
            put(cv, ("pinC",), pin(), x, y, ob((t - cr) / 0.3) * bump(t, cr + 0.3, 0.25, 0.25), out)
            if fly < 1: put(cv, ("labC", q[3]), label(q[3], YEL), lx, ly, ob((t - cr) / 0.35) * lerp(1, 0.6, fly), 1)
            if t < cr + 0.6:
                for k in range(8):
                    a = k * 0.785; r = 120 * oc((t - cr) / 0.6)
                    put(cv, ("spk",), sparkle(), x + math.cos(a) * r, y + math.sin(a) * r, 0.4, 1 - cl((t - cr) / 0.6))
        if t >= cr + 1.15: done = i + 1
    # ---------- Tops, reacting and talking
    if INTRO_END - 3.5 <= t < FOLLOW:
        ps = tops_pose(t); im = tpose(ps)
        talk = env_at(t)
        o = cl((t - 3.45) / 0.3) * (1 - cl((t - FOLLOW + 0.3) / 0.3))
        put(cv, ("tp", ps), im, 185, 1895 - im.height / 2 - 14 * talk + 4 * math.sin(t * 3),
            (1 + 0.035 * talk) * ob((t - 3.45) / 0.4) * bump(t, pose_since(t), 0.22, 0.08), o)
    # ---------- list
    if lv > 0 and t < FOLLOW:
        hl = (i if (i is not None and t >= IT[i]["rv"]) else -1)
        mv = io((t - E) / 0.8) if t >= E else 0
        put(cv, ("list", done, hl), list_panel(done, hl), lerp(LX, 650, mv), lerp((LY0 + LIST_H) / 2, 1430, mv) + (1 - oc(lv)) * 900,
            lerp(1, 1.12, mv), min(1, lv * 2) * (1 - cl((t - FOLLOW + 0.3) / 0.3)))
    # ---------- ending
    if t >= E and t < FOLLOW:
        title(cv, "e1", "كم عاصمةً عرفت؟", 110, YEL, 290, ASK, GEN - 0.1, t)
        put(cv, ("cbar",), short14.comment_bar(), 540, 440 + 6 * math.sin(t * 3), ob((t - ASK - 0.4) / 0.4) * 0.9, 1 - cl((t - GEN + 0.1) / 0.2))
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
        draw_logo(cv, t, FOLLOW, 540, 520)
        put(cv, ("ytp",), yt_pill(), 540, 830, ob((r - 0.4) / 0.4), 1)
        title(cv, "f1", "لدينا الكثيرُ من الألغاز!", 80, YEL, 1000, 0.9, 99, r)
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
        ev += [(it["cr"], "ding", .9), (it["cr"] + 0.05, "coin", .5), (it["cr"] + 0.7, "whooshS", .5), (it["cr"] + 1.15, "popS", .6)]
    ev += [(E, "whooshD", .8), (ASK, "popB", .8), (ASK + 0.4, "pop", .6), (GEN, "coin", .9), (GEN + 0.35, "right", .7),
           (FOLLOW, "whooshD", .8), (FOLLOW + 0.4, "pop", .6), (FOLLOW + 1.8, "popB", .8), (FOLLOW + 2.5, "click", .9), (FOLLOW + 2.8, "chime", .9)]
    return ev
sfx.FX.update(tick=sfx.FX.get("tick", sfx.lock_tick), chime=sfx.FX.get("chime", sfx.FX["ding"]))

def voice_track():
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "audio/tops.mp3", "-ar", "44100", "-ac", "1", "out/tops_raw.wav"], check=True)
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
