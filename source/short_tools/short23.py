"""Vertical Short 1080x1920 «مين عم يسرق كهربا جدّو؟» — power cut in the building, only Jiddo has solar power,
his battery drains; the neighbour (candle), the uncle (asleep), Abu Saeed («I was at the market all day»).
Clue: Abu Saeed's balcony has freshly washed laundry dripping + a washing machine. Answer (never shown): Abu Saeed.
Run from kit_short/short23:  python3 ../tools/short23.py [t,…]"""
import sys, os, math, subprocess, functools, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import short9 as K
from short9 import W, H, NAVY, WHITE, YEL, cl, ob, oc, ic, io, lerp, bump, with_shadow, put, paste_clip, crown, sparkle, plane, wash
import short14

FONTS = os.path.join(HERE, "..", "fonts")
@functools.lru_cache(None)
def bfont(size, w="ExtraBold"): return ImageFont.truetype(os.path.join(FONTS, f"BalooBhaijaan2-{w}.ttf"), size, layout_engine=ImageFont.Layout.RAQM)
@functools.lru_cache(None)
def txt(text, size, fill=WHITE, shadow=True, weight=None):
    stroke = max(5, size // 9); f = bfont(size)
    bb = ImageDraw.Draw(Image.new("RGBA", (10, 10))).textbbox((0, 0), text, font=f, stroke_width=stroke)
    w, h = bb[2] - bb[0] + 60, bb[3] - bb[1] + 52
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((w / 2, h / 2 + 2), text, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=NAVY)
    return with_shadow(im, 9, 9, 0.22, 30) if shadow else im
short14.txt = txt
RED = (232, 62, 62); GREEN = (60, 190, 90); ORANGE = (255, 150, 50); PINK = (240, 120, 170); BLUE = (70, 140, 230)

# ---------------------------------------------------------------- voice (raw phrase times) + the 5-second gap
V = [(0.0, 1.29), (1.5, 3.2), (3.7, 7.2), (7.49, 8.71), (8.97, 10.7), (10.98, 14.01), (14.4, 15.57), (15.87, 18.27),
     (18.74, 19.8), (20.03, 21.65), (22.05, 22.89), (23.14, 24.71), (25.11, 26.36), (26.59, 28.27), (28.58, 29.72),
     (30.16, 31.3), (31.53, 32.35), (32.67, 34.2), (34.52, 35.94), (36.19, 37.46), (37.84, 39.48), (39.68, 42.31)]
GAP, D = 37.62, 5.0
def T(x): return x + (D if x > GAP else 0)
def v(i): return V[i][0]
CD0, CD1 = GAP, GAP + D
COMMENT, SUB = T(v(20)), T(v(21))
END = T(V[21][1]) + 0.9

# ---------------------------------------------------------------- the building (B62, 768x1376) with a camera
@functools.lru_cache(None)
def b62():
    """B62 + a red herring: a satellite dish on the roof corner whose cable runs down the wall into the uncle's window
    (it carries TV signal, not power: it starts at the dish, not at Jiddo's battery)"""
    im = Image.open("raw/B62.jpg").convert("RGBA"); S2 = 3
    lay = Image.new("RGBA", (im.width * S2, im.height * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    P = lambda x, y: (x * S2, y * S2)
    cab = [(112, 196), (108, 260), (110, 420), (107, 600), (110, 780), (108, 930), (130, 952), (175, 958), (206, 955)]
    pts = [P(*q) for q in cab]
    d.line(pts, fill=(18, 26, 58, 255), width=11 * S2, joint="curve"); d.line(pts, fill=(78, 84, 104, 255), width=6 * S2, joint="curve")
    for x, y in cab[1:-2:2]:                                  # little clips holding it to the wall
        d.rounded_rectangle((P(x - 5, y - 3), P(x + 5, y + 3)), radius=2 * S2, fill=(200, 200, 210, 255), outline=(18, 26, 58, 255), width=S2)
    # the dish (on its pole), facing up-left
    d.line([P(118, 200), P(118, 165)], fill=(18, 26, 58, 255), width=7 * S2); d.line([P(118, 200), P(118, 165)], fill=(150, 155, 170, 255), width=3 * S2)
    d.ellipse((P(80, 118), P(140, 172)), fill=(225, 228, 236, 255), outline=(18, 26, 58, 255), width=3 * S2)
    d.ellipse((P(92, 128), P(128, 162)), fill=(205, 208, 220, 255))
    d.line([P(110, 145), P(138, 128)], fill=(18, 26, 58, 255), width=3 * S2); d.ellipse((P(134, 122), P(144, 132)), fill=(60, 64, 80, 255))
    im.alpha_composite(lay.resize(im.size, Image.LANCZOS)); return im.convert("RGB")
@functools.lru_cache(None)
def b63(): return Image.open("raw/B63.jpg").convert("RGB").resize((W, int(W * 1376 / 768)), Image.LANCZOS).crop((0, 0, W, H)).convert("RGBA")
FULL = (384, 688, 1.0)
CAMS = [(0.0, (384, 640, 1.18)), (2.8, FULL), (7.3, FULL), (7.75, (275, 330, 1.75)), (9.2, (260, 175, 2.0)),
        (14.4, (275, 330, 1.6)), (18.6, (275, 545, 1.75)), (21.9, (250, 930, 1.75)), (25.0, (520, 770, 1.9)),
        (30.0, FULL)]
def cam(t):
    if t <= CAMS[0][0]: return CAMS[0][1]
    for (t0, a), (t1, b) in zip(CAMS, CAMS[1:]):
        if t < t1:
            u = io(cl((t - t1 + 0.6) / 0.6)) if t1 - t0 > 0.6 else io((t - t0) / (t1 - t0))
            return tuple(lerp(p, q, u) for p, q in zip(a, b))
    return CAMS[-1][1]
def building(t):
    cx, cy, z = cam(t); cw = 768 / z; ch = cw * H / W
    cx = min(max(cx, cw / 2), 768 - cw / 2); cy = min(max(cy, ch / 2), 1376 - ch / 2)
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return b62().resize((W, H), Image.LANCZOS, box=box).convert("RGBA")

# ---------------------------------------------------------------- UI pieces
@functools.lru_cache(None)
def portrait(name, col, d=380, crop=0.62):
    """head-and-shoulders in a coloured ring"""
    im = Image.open(f"cut/{name}.png").convert("RGBA"); bb = im.getbbox(); im = im.crop(bb)
    hh = int(im.height * crop); im = im.crop((0, 0, im.width, hh))
    s = d * 0.95 / max(im.width, im.height * 0.95); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    disc = Image.new("RGBA", (d, d), (0, 0, 0, 0)); ImageDraw.Draw(disc).ellipse((0, 0, d - 1, d - 1), fill=(236, 244, 255, 255))
    lay = Image.new("RGBA", (d, d), (0, 0, 0, 0)); lay.alpha_composite(im, ((d - im.width) // 2, d - im.height + int(d * 0.06)))
    m = Image.new("L", (d, d), 0); ImageDraw.Draw(m).ellipse((6, 6, d - 7, d - 7), fill=255)
    lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.getchannel("A")), np.asarray(m)))); disc.alpha_composite(lay)
    ring = Image.new("RGBA", (d + 24, d + 24), (0, 0, 0, 0)); dr = ImageDraw.Draw(ring)
    dr.ellipse((0, 0, d + 23, d + 23), fill=col); ring.alpha_composite(disc, (12, 12))
    return with_shadow(ring, 14, 14, 0.35, 34)
@functools.lru_cache(None)
def pill(text, col, size=58):
    f = bfont(size); bb = ImageDraw.Draw(Image.new("RGBA", (10, 10))).textbbox((0, 0), text, font=f)
    w, h = bb[2] - bb[0] + 70, bb[3] - bb[1] + 40; S2 = 2
    im = Image.new("RGBA", (w * S2, h * S2), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, w * S2 - 1, h * S2 - 1), radius=h * S2 // 2, fill=col)
    im = im.resize((w, h), Image.LANCZOS); ImageDraw.Draw(im).text((w / 2, h / 2 + 2), text, font=f, fill=WHITE, anchor="mm")
    return with_shadow(im, 10, 10, 0.3, 24)
@functools.lru_cache(None)
def bubble(lines, size=60):
    f = bfont(size); d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    ws = [d0.textbbox((0, 0), l, font=f) for l in lines]; tw = max(b[2] - b[0] for b in ws); lh = size * 1.25
    w, h = int(tw + 90), int(lh * len(lines) + 50); S2 = 2
    im = Image.new("RGBA", (w * S2, (h + 50) * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S2 - 1, h * S2), radius=44 * S2, fill=WHITE)
    d.polygon([(w * 0.42 * S2, (h - 4) * S2), (w * 0.58 * S2, (h - 4) * S2), (w * 0.5 * S2, (h + 46) * S2)], fill=WHITE)
    im = im.resize((w, h + 50), Image.LANCZOS); d = ImageDraw.Draw(im)
    for k, l in enumerate(lines): d.text((w / 2, 25 + lh * (k + 0.5)), l, font=f, fill=NAVY, anchor="mm")
    return with_shadow(im, 10, 10, 0.25, 24)
@functools.lru_cache(None)
def battery(lv10):
    w, h = 420, 200; S2 = 2; im = Image.new("RGBA", (w * S2, h * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, (w - 40) * S2, h * S2 - 1), radius=34 * S2, fill=(20, 32, 70, 230), outline=WHITE, width=12 * S2)
    d.rounded_rectangle(((w - 44) * S2, 60 * S2, w * S2 - 1, (h - 60) * S2), radius=12 * S2, fill=WHITE)
    lv = lv10 / 10; col = GREEN if lv > 0.5 else (ORANGE if lv > 0.2 else RED)
    if lv > 0: d.rounded_rectangle((26 * S2, 26 * S2, (26 + (w - 92) * lv) * S2, (h - 26) * S2), radius=20 * S2, fill=col)
    im = im.resize((w, h), Image.LANCZOS)
    t_ = txt(f"{int(round(lv * 100))}%", 70, WHITE, shadow=False); im.alpha_composite(t_, ((w - 40 - t_.width) // 2, (h - t_.height) // 2 + 2))
    return with_shadow(im, 12, 12, 0.35, 30)
@functools.lru_cache(None)
def bolt(col=YEL):
    im = Image.new("RGBA", (240, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    p = [(140, 10), (40, 200), (115, 200), (80, 350), (210, 140), (130, 140), (180, 10)]
    d.polygon(p, fill=col, outline=NAVY, width=12); return with_shadow(im, 10, 10, 0.3, 24)
@functools.lru_cache(None)
def xdraw():
    im = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for a, b in (((40, 40), (260, 260)), ((260, 40), (40, 260))): d.line([a, b], fill=NAVY, width=64); d.line([a, b], fill=RED, width=44)
    return with_shadow(im, 10, 10, 0.3, 20)
@functools.lru_cache(None)
def heart(col=RED):
    S2 = 4; im = Image.new("RGBA", (120 * S2, 110 * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((5 * S2, 5 * S2, 62 * S2, 62 * S2), fill=col); d.ellipse((58 * S2, 5 * S2, 115 * S2, 62 * S2), fill=col)
    d.polygon([(8 * S2, 45 * S2), (112 * S2, 45 * S2), (60 * S2, 105 * S2)], fill=col)
    return im.resize((120, 110), Image.LANCZOS)
@functools.lru_cache(None)
def icon(name, h):
    im = Image.open(f"cut/{name}.png").convert("RGBA"); return with_shadow(im.resize((int(im.width * h / im.height), h), Image.LANCZOS), 12, 12, 0.3, 30)
@functools.lru_cache(None)
def stopwatch(n, k10):
    im = Image.open("raw/stopwatch.png").convert("RGBA").crop((90, 20, 500, 500)); cx, cy = 299 - 90, 296 - 20
    d = ImageDraw.Draw(im); r = 100
    if k10 < 10: d.pieslice((cx - r, cy - r, cx + r, cy + r), -90 + 360 * k10 / 10, 270, fill=(20, 120, 140, 110))
    t_ = txt(str(n), 150, WHITE, shadow=False); im.alpha_composite(t_, (int(cx - t_.width / 2), int(cy - t_.height / 2) + 4))
    return with_shadow(im, 10, 10, 0.3, 26)
@functools.lru_cache(None)
def sub_pill(done, h=170):
    src = Image.open("cut/ic_sub.png").convert("RGBA"); k = h / src.height; src = src.resize((int(src.width * k), h), Image.LANCZOS)
    t_ = txt("مشترك" if done else "اشترك", 66, WHITE, shadow=False)
    L, Rr = int(src.width * 0.42), int(src.width * 0.22); w = L + t_.width + Rr - 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); im.paste(src.crop((0, 0, L, h)), (0, 0))
    im.paste(src.crop((L, 0, L + 1, h)).resize((w - L - Rr, h)), (L, 0)); im.paste(src.crop((src.width - Rr, 0, src.width, h)), (w - Rr, 0))
    if done:
        a = im.getchannel("A"); g = ImageEnhance.Color(im.convert("RGB")).enhance(0.0).convert("RGBA"); g.putalpha(a); im = g
    im.alpha_composite(t_, (L - 30, (h - t_.height) // 2 - 4)); return with_shadow(im, 12, 12, 0.3, 30)
def title(cv, key, text, size, fill, y, a, b, t):
    if a <= t <= b + 0.2:
        put(cv, ("T", key), txt(text, size, fill), 540, y, ob((t - a) / 0.3) * bump(t, a + 0.3, 0.25, 0.06), 1 - cl((t - b) / 0.2))

SUS = [("jara", "الجارة", PINK, 8, 9, ("كنتُ أقرأُ", "على ضوءِ الشمعة")),
       ("amm", "العم", BLUE, 10, 11, ("كنتُ نائماً", "طوالَ اليوم")),
       ("abu", "أبو سعيد", ORANGE, 12, 13, ("كنتُ في السوق", "طوالَ النهار!"))]

@functools.lru_cache(maxsize=2)
def dark_bg(): im = b62().resize((W, H), Image.LANCZOS).convert("RGBA").filter(ImageFilter.GaussianBlur(14)); im.alpha_composite(wash((10, 16, 40), 130)); return im

def frame(t):
    if t >= COMMENT - 0.3: cv = dark_bg().copy()
    else: cv = building(t)
    # power cut flicker
    if v(2) <= t < v(2) + 0.9:
        u = t - v(2); fl = (u < 0.12) or (0.25 < u < 0.33) or (u > 0.5)
        cv.alpha_composite(wash((0, 0, 0), int(150 * (1 if fl else 0.2) * (1 - cl((u - 0.5) / 0.4)))))
    # the clue close-up during «انظرْ جيداً…»
    if 33.0 <= t < 34.7:
        o = cl((t - 33.0) / 0.25) * (1 - cl((t - 34.45) / 0.25)); z = 1 + 0.06 * (t - 33.0)
        im = b63(); im2 = im.resize((int(W * z), int(H * z)), Image.BILINEAR).crop(((int(W * z) - W) // 2, (int(H * z) - H) // 2, (int(W * z) - W) // 2 + W, (int(H * z) - H) // 2 + H))
        if o < 1: im2 = im2.copy(); im2.putalpha(int(255 * o))
        cv.alpha_composite(im2)
    # ---------------- hook
    title(cv, "h1", "أرسِلْ هذا الفيديو…", 92, WHITE, 280, 0.0, 3.3, t)
    title(cv, "h2", "لأذكى صديقٍ لديك!", 108, YEL, 410, v(1), 3.3, t)
    if t < 3.4:
        p_ = oc((t - 0.25) / 0.7); q = ic((t - 1.4) / 0.5)
        if t >= 0.25: put(cv, ("plane",), plane(), lerp(1000, 640, p_) + 600 * q, lerp(1350, 820, p_) - 700 * q, 0.8, 1, rot=10)
        put(cv, ("crown0",), crown(), 540, 640, 0.6 * ob((t - 1.6) / 0.4), 1 - cl((t - 3.1) / 0.2), rot=-22 + 4 * math.sin(t * 5))
    # ---------------- story
    title(cv, "s1", "انقطعتِ الكهرباءُ…", 92, WHITE, 280, v(2), 7.3, t)
    title(cv, "s2", "عن البنايةِ كلِّها!", 104, YEL, 410, v(2) + 1.2, 7.3, t)
    if v(2) + 0.6 <= t < 7.3:
        put(cv, ("boltx",), bolt((150, 160, 190)), 540, 1150, ob((t - v(2) - 0.6) / 0.35), 1 - cl((t - 7.1) / 0.2), rot=-8)
        put(cv, ("xx",), xdraw(), 540, 1150, ob((t - v(2) - 0.95) / 0.3), 1 - cl((t - 7.1) / 0.2))
    title(cv, "s3", "إلا شقّةَ جدّو!", 110, YEL, 1650, v(3), v(5) - 0.1, t)
    if v(4) <= t < v(5):
        title(cv, "s4", "عنده ألواحٌ شمسيّة", 80, WHITE, 1780, v(4), v(5) - 0.1, t)
        for k in range(6):
            a = k * 1.05 + t * 2
            put(cv, ("spk",), sparkle(), 540 + math.cos(a) * 300, 560 + math.sin(a) * 120, 0.55 * ob((t - v(4) - 0.05 * k) / 0.3), 1)
    if v(5) <= t < v(6) + 0.2:
        cv.alpha_composite(wash((10, 16, 40), int(110 * cl((t - v(5)) / 0.3) * (1 - cl((t - v(6)) / 0.2)))))
        lv = 1 - io((t - v(5) - 0.4) / 2.2); lv10 = max(0, int(lv * 10 + 0.5))
        blink = 1 if lv10 > 1 or int(t * 6) % 2 == 0 else 0.25
        put(cv, ("bat", lv10), battery(lv10), 540, 1000, ob((t - v(5)) / 0.35), blink * (1 - cl((t - v(6)) / 0.2)))
        title(cv, "s5", "البطاريّة تفرغُ بسرعة!", 92, WHITE, 1260, v(5) + 0.3, v(6), t)
    # Jiddo, angry
    if v(6) <= t < v(8) - 0.05:
        o = 1 - cl((t - v(8) + 0.25) / 0.2)
        pose = "jid_shout" if int((t - v(6)) * 2.5) % 2 == 0 else "jid_cross"
        put(cv, ("jid", pose), portrait(pose, RED, 420, 0.58), 540, 1480 + 6 * math.sin(t * 14), ob((t - v(6)) / 0.35) * bump(t, v(7), 0.3, 0.1), o, rot=4 * math.sin(t * 18))
        put(cv, ("grr",), txt("غرررر!", 110, RED), 540, 1210, ob((t - v(6) - 0.2) / 0.3), o, rot=-6 + 3 * math.sin(t * 20))
        title(cv, "j1", "أحدُ الجيرانِ", 90, WHITE, 280, v(7), v(8) - 0.25, t)
        title(cv, "j2", "يسرقُ كهربائي!", 108, YEL, 410, v(7) + 0.5, v(8) - 0.25, t)
        if t >= v(7) + 0.5:
            put(cv, ("bolt",), bolt(), 870, 1400, ob((t - v(7) - 0.5) / 0.3), o, rot=12 * math.sin(t * 10))
    # the three neighbours and their excuses
    for k, (nm, label_, col, ia, ib, lines) in enumerate(SUS):
        a = v(ia) - 0.1; b = v(ia + 2) - 0.15 if k < 2 else v(15) - 0.15
        if a <= t < b + 0.2:
            o = 1 - cl((t - b) / 0.2)
            put(cv, ("por", nm), portrait(nm, col, 400), 680 if nm == "amm" else 540, 1560 if nm == "amm" else 1500, ob((t - a) / 0.35), o)
            put(cv, ("nm", nm), pill(label_, col, 62), 680 if nm == "amm" else 540, 1810 if nm == "amm" else 1765, ob((t - a - 0.15) / 0.3), o)
            put(cv, ("bub", nm), bubble(lines), 760 if nm == "amm" else 540, 1250 if nm == "amm" else 1130, ob((t - v(ib)) / 0.35) if t >= v(ib) else 0, o, rot=2 * math.sin(t * 3))
            if nm == "abu" and t >= v(14):
                title(cv, "abu2", "لا أحتاجُ الكهرباء!", 84, YEL, 330, v(14), b, t)
    # like call
    if v(15) - 0.1 <= t < v(17) - 0.1:
        o = 1 - cl((t - v(17) + 0.3) / 0.2)
        cv.alpha_composite(wash((10, 16, 40), int(90 * o * cl((t - v(15)) / 0.3))))
        title(cv, "l1", "إذا عرفتَ السارق…", 92, WHITE, 300, v(15), v(17) - 0.3, t)
        on = t >= v(16) + 0.15
        put(cv, ("like", on), icon("ic_liked" if on else "ic_like", 330), 540, 900, ob((t - v(15)) / 0.4) * bump(t, v(16) + 0.15, 0.35, 0.25), o)
        title(cv, "l2", "اضغطْ لايك!", 116, YEL, 1200, v(16), v(17) - 0.3, t)
        if on:
            for k in range(7):
                u = (t - v(16) - 0.15 - 0.08 * k) / 1.0
                if 0 < u < 1: put(cv, ("hrt",), heart(), 540 + (k - 3) * 70 + 30 * math.sin(u * 6 + k), 900 - 500 * oc(u), 0.7 + 0.3 * u, 1 - u)
    title(cv, "look", "انظرْ جيداً…", 100, YEL, 300, v(17), 33.0, t)
    # the question + suspects row + countdown
    if v(18) <= t < COMMENT - 0.3:
        o = 1 - cl((t - COMMENT + 0.5) / 0.2)
        cv.alpha_composite(wash((10, 16, 40), int(70 * cl((t - v(18)) / 0.3) * o)))
        title(cv, "q1", "مَن الكاذبُ", 104, WHITE, 270, v(18), COMMENT - 0.5, t)
        title(cv, "q2", "والسارق؟", 120, YEL, 410, v(18) + 0.5, COMMENT - 0.5, t)
        for k, (nm, label_, col, *_r) in enumerate(SUS):
            x = 860 - k * 320
            put(cv, ("por", nm), portrait(nm, col, 400), x, 1560, 0.68 * ob((t - v(18) - 0.15 * k) / 0.35), o)
            put(cv, ("nm2", nm), pill(label_, col, 46), x, 1760, ob((t - v(18) - 0.15 * k - 0.1) / 0.3), o)
        if CD0 <= t < CD1:
            rem = CD1 - t; n = int(math.ceil(rem)); k10 = int(rem / D * 10 + 0.999); ph = (t - CD0) % 1
            put(cv, ("sw", n, k10), stopwatch(n, k10), 540, 930, ob((t - CD0) / 0.3) * 0.75 * (1 + 0.08 * (1 - oc(ph * 3))), o, rot=6 * math.sin(t * 30) * (1 - cl(ph * 4)))
        elif v(19) <= t < CD0:
            title(cv, "five", "معك خمسُ ثوانٍ!", 84, WHITE, 930, v(19), CD0 - 0.05, t)
    # ending: comment + subscribe
    if t >= COMMENT - 0.3:
        title(cv, "c1", "اكتبْ جوابَك…", 96, WHITE, 300, COMMENT, END, t)
        title(cv, "c2", "في التعليقات!", 112, YEL, 430, COMMENT + 0.3, END, t)
        put(cv, ("cbar",), short14.comment_bar(), 540, 640 + 6 * math.sin(t * 3), ob((t - COMMENT - 0.3) / 0.4) * 0.92, 1)
        put(cv, ("icom",), icon("ic_comment", 200), 540, 880 + 10 * math.sin(t * 5), ob((t - COMMENT - 0.5) / 0.4) * bump(t, COMMENT + 1.2, 0.3, 0.15), 1)
        if t >= SUB:
            done = t >= SUB + 0.9; b_ = 1 + 0.15 * math.sin(math.pi * cl((t - SUB - 0.9) / 0.3))
            put(cv, ("sub", done), sub_pill(done), 590, 1130, ob((t - SUB) / 0.35) * b_, 1)
            onb = t >= SUB + 1.2
            put(cv, ("bell",), icon("ic_bell", 170), 945, 1130, ob((t - SUB - 0.15) / 0.4) * bump(t, SUB + 1.2, 0.3, 0.2), 1,
                rot=(16 * math.sin(t * 22) * cl(1 - (t - SUB - 1.2) / 1.2)) if onb else 0)
            tp = Image.open("cut/tops22.png").convert("RGBA")
            put(cv, ("tops",), with_shadow(tp.resize((int(tp.width * 520 / tp.height), 520), Image.LANCZOS), 12, 12, 0.3, 30),
                540, 1640 + (1 - ob((t - SUB - 0.1) / 0.5)) * 600 + 6 * math.sin(t * 3), 1, 1)
    return cv

def render(path):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(int(round(END * 30))):
        im = frame(n / 30).convert("RGB"); assert im.size == (W, H); p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()

sfx = K.sfx
sfx.FX.update(thud=sfx.thud, tick=sfx.FX.get("tick", sfx.lock_tick), chime=sfx.FX.get("chime", sfx.FX["ding"]))
EVENTS = [(0.05, "whooshS", .6), (0.25, "whoosh", .6), (1.55, "popB", .7), (1.6, "ding", .5),
          (v(2), "rumble", .7), (v(2) + 0.12, "click", .9), (v(2) + 0.33, "click", .7), (v(2) + 0.6, "popB", .7), (v(2) + 0.95, "wrong", .7),
          (v(3) - 0.3, "whoosh", .7), (v(3), "ding", .6), (v(4) - 0.2, "whooshS", .6), (v(4) + 0.2, "coin", .5),
          (v(5), "popB", .8), (v(5) + 2.4, "wrong", .6), (v(6), "boing", .7), (v(6) + 0.2, "drum", .8), (v(7) + 0.5, "popB", .7),
          (v(8) - 0.2, "whoosh", .7), (v(8), "popB", .8), (v(9), "pop", .6), (v(10) - 0.2, "whoosh", .7), (v(10), "popB", .8), (v(11), "pop", .6),
          (v(12) - 0.2, "whoosh", .7), (v(12), "popB", .8), (v(13), "pop", .6), (v(14), "popS", .6),
          (v(15), "popB", .8), (v(16) + 0.15, "click", 1.0), (v(16) + 0.2, "chime", .8),
          (v(17), "whooshS", .7), (33.0, "whoosh", .6), (34.45, "whoosh", .6), (v(18), "drum", .9)]
EVENTS += [(CD0 + k, "tick", .9) for k in range(5)] + [(CD1, "ding", .7)]
EVENTS += [(COMMENT, "whooshD", .8), (COMMENT + 0.3, "popB", .8), (COMMENT + 0.5, "pop", .6),
           (SUB, "popB", .8), (SUB + 0.9, "click", .9), (SUB + 1.2, "chime", .9), (SUB + 0.1, "whooshS", .6)]

def voice_edit():
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "audio/voice.mp3", "-filter_complex",
                    f"[0:a]atrim=0:{GAP},asetpts=N/SR/TB[a];anullsrc=r=44100:cl=mono,atrim=0:{D}[s];[0:a]atrim={GAP},asetpts=N/SR/TB[b];[a][s][b]concat=n=3:v=0:a=1[o]",
                    "-map", "[o]", "-ar", "44100", "-ac", "1", "audio/voice_edit.wav"], check=True)

if __name__ == "__main__":
    if len(sys.argv) == 2:
        for tt in map(float, sys.argv[1].split(",")): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    voice_edit(); render("out/raw.mp4"); sfx.build(EVENTS, END, "out/sfx.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/raw.mp4", "-i", "audio/voice_edit.wav", "-i", "out/sfx.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "out/Short23_Kahraba_preview.mp4"], check=True)
