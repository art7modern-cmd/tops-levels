"""Vertical Short 1080x1920 — «التحديث الجديد صار جاهز!» promo for the ألغاز توبس app.
Logo pieces drop in, «طلبتم… فلبّينا!» with the requests as chips (no fake names), then a phone showing each game
(real app screenshots from tops-levels/site/shots), then download CTA (Google Play + topstobe.com/app) and subscribe.
Music + SFX only (Tops' voice can be synced later). Run from kit_short/short24."""
import sys, os, math, subprocess, functools, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import short22 as S22
from short22 import (W, H, NAVY, WHITE, YEL, cl, ob, oc, ic, io, lerp, bump, with_shadow, put, sparkle, wash,
                     title, logo_anim, sub_pill, icon, GOOD, RED, ORANGE, PURPLE)
from PIL import ImageFont
# font: Lalezar (his pick), with a softer, thinner navy stroke
LALEZAR = os.path.join(HERE, "..", "fonts", "Lalezar-Regular.ttf")
@functools.lru_cache(None)
def bfont(size, w=None): return ImageFont.truetype(LALEZAR, size, layout_engine=ImageFont.Layout.RAQM)
@functools.lru_cache(None)
def txt(text, size, fill=WHITE, shadow=True, weight=None, stroke=None):
    text = text.replace("…", "..."); stroke = max(3, size // 15) if stroke is None else stroke; f = bfont(size)
    bb = ImageDraw.Draw(Image.new("RGBA", (10, 10))).textbbox((0, 0), text, font=f, stroke_width=stroke)
    w, h = bb[2] - bb[0] + 60, bb[3] - bb[1] + 60
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((w / 2, h / 2 + 2), text, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=NAVY)
    return with_shadow(im, 10, 10, 0.25, 30) if shadow else im
S22.txt = txt; S22.bfont = bfont

FOCUS = {"cases": (0.5, 0.33), "case": (0.45, 0.55), "juice": (0.5, 0.42), "kitchen": (0.5, 0.5), "cards": (0.5, 0.3), "g1": (0.5, 0.35)}
GAMES = [("cases", "قضايا عيلتنا", "اكشفِ الفاعلَ بذكائك!", (70, 150, 240)),
         ("case", "ألغاز عيلتنا", "ابحثْ… واكتشفِ السرّ!", (255, 150, 60)),
         ("juice", "عصائر تيتا", "رتّبِ الألوانَ في القوارير!", (150, 90, 230)),
         ("kitchen", "مطبخ العيلة", "وصفاتٌ من كلِّ العالم!", (232, 90, 90)),
         ("cards", "بطاقات بكلماتك", "اكتبْ جملتَك… وشاركْها!", (40, 170, 120)),
         ("g1", "خمّن البلد", "أعلامٌ وعواصمُ وخرائط!", (30, 140, 200))]
REQ = ["بدنا ألعاب أكتر!", "زيدوا ألغاز العيلة", "حطّوا وصفات طبخ", "لعبة ألوان حلوة"]
T_HOOK, T_TITLE, T_REQ, T_PHONE = 0.3, 3.3, 7.15, 9.0
GSTART = [9.0, 12.3, 15.5, 18.8, 22.1, 25.8]                # each game starts with its name in Tops' voice
T_CTA = 29.55
T_SUB = 33.3
END = 36.4
GL = 3.3
def gidx(t):
    k = max(i for i, g in enumerate(GSTART) if g <= t) if t >= GSTART[0] else 0
    return k, t - GSTART[k]

@functools.lru_cache(None)
def bg():
    y = np.linspace(0, 1, H)[:, None]; a = np.array([40, 120, 235]); b = np.array([20, 50, 140])
    img = (a * (1 - y) + b * y)[:, None, :].repeat(W, 1).reshape(H, W, 3)
    im = Image.fromarray(img.astype(np.uint8)).convert("RGBA"); lay = Image.new("RGBA", (W, H), (255, 255, 255, 0)); d = ImageDraw.Draw(lay)
    rnd = np.random.RandomState(4)
    for _ in range(40):                                     # soft round bokeh
        x, yy, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(20, 90)
        d.ellipse((x - r, yy - r, x + r, yy + r), fill=(255, 255, 255, int(rnd.uniform(12, 30))))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(4))); return im
@functools.lru_cache(None)
def rays():
    im = Image.new("RGBA", (2400, 2400), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(16):
        a0 = k * 2 * math.pi / 16; a1 = a0 + math.pi / 16
        d.polygon([(1200, 1200), (1200 + 1700 * math.cos(a0), 1200 + 1700 * math.sin(a0)), (1200 + 1700 * math.cos(a1), 1200 + 1700 * math.sin(a1))], fill=(255, 255, 255, 22))
    return im
@functools.lru_cache(None)
def shot(name): return Image.open(f"shots/{name}.webp").convert("RGBA")
PW, PH = 560, 1211                                          # screen size inside the phone
@functools.lru_cache(None)
def phone_frame():
    m = 22; w, h = PW + 2 * m, PH + 2 * m; S2 = 2
    im = Image.new("RGBA", (w * S2, h * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S2 - 1, h * S2 - 1), radius=70 * S2, fill=(18, 24, 48, 255))
    d.rounded_rectangle((4 * S2, 4 * S2, w * S2 - 5, h * S2 - 5), radius=66 * S2, outline=(90, 110, 170, 255), width=3 * S2)
    d.rounded_rectangle((m * S2, m * S2, (w - m) * S2, (h - m) * S2), radius=50 * S2, fill=(0, 0, 0, 0))
    im = im.resize((w, h), Image.LANCZOS)
    hole = Image.new("L", (w, h), 255); ImageDraw.Draw(hole).rounded_rectangle((m, m, w - m, h - m), radius=50, fill=0)
    im.putalpha(Image.fromarray(np.minimum(np.asarray(im.getchannel("A")), np.asarray(hole))))
    ImageDraw.Draw(im).rounded_rectangle((w // 2 - 70, m + 14, w // 2 + 70, m + 44), radius=15, fill=(18, 24, 48, 255))
    return im
@functools.lru_cache(None)
def screen_mask():
    m = Image.new("L", (PW, PH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, PW - 1, PH - 1), radius=50, fill=255); return m
def phone(t):
    """the phone with the current game sliding in like a swipe"""
    k, f = gidx(t)
    scr = Image.new("RGBA", (PW, PH), (255, 255, 255, 255))
    cur = shot(GAMES[min(k, len(GAMES) - 1)][0]).resize((PW, PH), Image.LANCZOS)
    if k >= 1 and f < 0.35:
        prev = shot(GAMES[k - 1][0]).resize((PW, PH), Image.LANCZOS); s = io(f / 0.35)
        scr.alpha_composite(prev, (int(-PW * s), 0)); scr.alpha_composite(cur, (int(PW * (1 - s)), 0))
    else:
        nm = GAMES[min(k, len(GAMES) - 1)][0]; fx, fy = FOCUS[nm]
        z = 1.0
        cz = cur.resize((int(PW * z), int(PH * z)), Image.BILINEAR)
        ox = int(min(max(fx * cz.width - PW / 2, 0), cz.width - PW)); oy = int(min(max(fy * cz.height - PH / 2, 0), cz.height - PH))
        scr.alpha_composite(cz.crop((ox, oy, ox + PW, oy + PH)), (0, 0))
    scr.putalpha(screen_mask())
    fr = phone_frame().copy(); fr2 = Image.new("RGBA", fr.size, (0, 0, 0, 0)); fr2.alpha_composite(scr, (22, 22)); fr2.alpha_composite(fr)
    return with_shadow(fr2, 22, 22, 0.4, 50), k, f
@functools.lru_cache(None)
def chip(text, col):
    f = bfont(56); bb = ImageDraw.Draw(Image.new("RGBA", (10, 10))).textbbox((0, 0), text, font=f)
    w, h = bb[2] - bb[0] + 80, bb[3] - bb[1] + 46; S2 = 2
    im = Image.new("RGBA", (w * S2, (h + 24) * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S2 - 1, h * S2 - 1), radius=h * S2 // 2, fill=WHITE)
    d.polygon([((w - 70) * S2, (h - 6) * S2), ((w - 30) * S2, (h - 6) * S2), ((w - 20) * S2, (h + 22) * S2)], fill=WHITE)
    im = im.resize((w, h + 24), Image.LANCZOS); ImageDraw.Draw(im).text((w / 2, h / 2 + 2), text, font=f, fill=col, anchor="mm")
    return with_shadow(im, 10, 10, 0.25, 24)
@functools.lru_cache(None)
def pill(text, col, size=64, fg=WHITE):
    f = bfont(size); bb = ImageDraw.Draw(Image.new("RGBA", (10, 10))).textbbox((0, 0), text, font=f)
    w, h = bb[2] - bb[0] + 80, bb[3] - bb[1] + 44; S2 = 2
    im = Image.new("RGBA", (w * S2, h * S2), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, w * S2 - 1, h * S2 - 1), radius=h * S2 // 2, fill=col)
    im = im.resize((w, h), Image.LANCZOS); ImageDraw.Draw(im).text((w / 2, h / 2 + 2), text, font=f, fill=fg, anchor="mm")
    return with_shadow(im, 12, 12, 0.3, 28)
@functools.lru_cache(None)
def tops(name="tops_point", h=600):
    p = {"tops_point": "../short11/cut/tops_point.png", "tops_wow": "../short11/cut/tops_wow.png"}[name]
    im = Image.open(p).convert("RGBA"); im = im.crop(im.getbbox())
    return with_shadow(im.resize((int(im.width * h / im.height), h), Image.LANCZOS), 14, 14, 0.35, 34)
LATIN = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
@functools.lru_cache(None)
def store_badge(kind, w=470, h=150):
    """clean black store-style badges, same size, side by side"""
    S2 = 3; im = Image.new("RGBA", (w * S2, h * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S2 - 1, h * S2 - 1), radius=30 * S2, fill=(12, 12, 16, 255), outline=(170, 170, 180, 255), width=3 * S2)
    cx, cy, r = 78 * S2, h * S2 // 2, 44 * S2
    if kind == "play":                                     # a four-colour play triangle
        A, B, C = (cx - r * 0.75, cy - r), (cx - r * 0.75, cy + r), (cx + r, cy)
        M = ((A[0] + C[0]) / 2, (A[1] + C[1]) / 2); N = ((B[0] + C[0]) / 2, (B[1] + C[1]) / 2); O = (cx - r * 0.75 + r * 0.55, cy)
        d.polygon([A, M, O], fill=(0, 200, 120)); d.polygon([B, N, O], fill=(240, 70, 80)); d.polygon([M, C, N, O], fill=(255, 200, 30)); d.polygon([A, O, B], fill=(40, 150, 255))
        small, big = "متوفر على", "Google Play"
    else:                                                  # a globe for the website (works on iPhone and computers)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=WHITE, width=6 * S2)
        d.ellipse((cx - r * 0.45, cy - r, cx + r * 0.45, cy + r), outline=WHITE, width=5 * S2)
        d.line([(cx - r, cy), (cx + r, cy)], fill=WHITE, width=5 * S2)
        d.arc((cx - r * 0.95, cy - r * 1.35, cx + r * 0.95, cy - r * 0.25), 20, 160, fill=WHITE, width=4 * S2)
        d.arc((cx - r * 0.95, cy + r * 0.25, cx + r * 0.95, cy + r * 1.35), 200, 340, fill=WHITE, width=4 * S2)
        small, big = "للآيفون والكمبيوتر", "topstobe.com"
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    x0 = 140
    d.text((x0, 50), small, font=bfont(34), fill=(220, 220, 225), anchor="lm")
    fb = ImageFont.truetype(LATIN, 46 if kind == "play" else 40); d.text((x0, 102), big, font=fb, fill=WHITE, anchor="lm")
    return with_shadow(im, 12, 12, 0.35, 26)
@functools.lru_cache(None)
def gplay():
    im = Image.open("raw22/gplay.png").convert("RGBA")
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=52, fill=255)
    im.putalpha(m); return with_shadow(im.resize((int(im.width * 1.25), int(im.height * 1.25)), Image.LANCZOS), 12, 12, 0.35, 26)

@functools.lru_cache(None)
def logo_img(name, w):
    im = Image.open(f"raw22/{name}.png").convert("RGBA"); im = im.crop(im.getbbox())
    return with_shadow(im.resize((w, int(im.height * w / im.width)), Image.LANCZOS), 18, 18, 0.35, 40)
def logo_drop(cv, r, name, x, y, w):
    """falls from the top, squashes hard on landing, jelly-wobbles and swings like a cartoon, a shine sweeps, then it bobs"""
    if r < 0: return
    im = logo_img(name, w); fall = 0.42
    if r < fall:
        u = ic(r / fall); yy = lerp(-im.height, y, u); sx, sy = 0.88, 1.16; rot = -10 * (1 - u)
    else:
        u = r - fall; yy = y
        k = math.exp(-u * 3.6) * math.cos(u * 15); sx, sy = 1 + 0.34 * k, 1 - 0.34 * k
        yy += im.height * (1 - sy) / 2 - 60 * max(0, math.sin(min(u, 0.9) * math.pi / 0.9)) * math.exp(-u * 2) * (u > 0.12)
        rot = 9 * math.exp(-u * 2.2) * math.sin(u * 9) + 3 * math.sin(r * 2.2) * cl((u - 1.0) / 0.5)
        breathe = 1 + 0.025 * math.sin(r * 3.2) * cl((u - 1.0) / 0.5); sx *= breathe; sy *= breathe
    sm = im.resize((max(1, int(im.width * sx)), max(1, int(im.height * sy))), Image.BICUBIC)
    if fall + 0.9 < r < fall + 1.6:                                    # shine sweep, only on the logo
        k2 = (r - fall - 0.9) / 0.7; band = Image.new("L", sm.size, 0); d = ImageDraw.Draw(band)
        cx = -sm.width * 0.3 + sm.width * 1.6 * k2
        d.polygon([(cx, 0), (cx + sm.width * 0.12, 0), (cx - sm.width * 0.2, sm.height), (cx - sm.width * 0.32, sm.height)], fill=150)
        band = band.filter(ImageFilter.GaussianBlur(10))
        from PIL import ImageChops
        band = ImageChops.multiply(band, sm.getchannel("A")); sh = Image.new("RGBA", sm.size, (255, 255, 255, 0)); sh.putalpha(band)
        sm = sm.copy(); sm.alpha_composite(sh)
    if abs(rot) > 0.1: sm = sm.rotate(rot, Image.BICUBIC, expand=True)
    S22.paste_clip(cv, sm, int(x - sm.width / 2), int(yy - sm.height / 2))
    if fall <= r < fall + 0.7:                                         # stars pop out on landing
        u = (r - fall) / 0.7
        for j in range(10):
            a_ = j * 0.628 + 0.3; rr = w * 0.62 * oc(u)
            put(cv, ("lspk",), sparkle(), x + math.cos(a_) * rr, y + math.sin(a_) * rr * 0.85, 0.7, 1 - u)

@functools.lru_cache(maxsize=200)
def lmov(n):
    """his animated ProRes logo (alpha), frame n, cropped around the logo and scaled"""
    im = Image.open(f"raw22/lmov/f{n + 1:03d}.png").convert("RGBA").crop((0, 700, 540, 1550))
    return im.resize((int(im.width * 1.4), int(im.height * 1.4)), Image.LANCZOS)
def logo_mov(cv, u, x=540, y=540):
    if u < 0: return
    n = int(u * 30)
    if n <= 128: im = lmov(n); sc = 1.0
    else: im = lmov(128); sc = 1 + 0.025 * math.sin((u - 128 / 30) * 3.2)
    if abs(sc - 1) > 0.002: im = im.resize((int(im.width * sc), int(im.height * sc)), Image.BILINEAR)
    S22.paste_clip(cv, im, int(x - 270 * 1.4 * sc), int(y - 340 * 1.4 * sc))
@functools.lru_cache(None)
def hand(h=180):
    im = Image.open("raw22/hand.png").convert("RGBA"); s_ = h / im.height
    return with_shadow(im.resize((int(im.width * s_), h), Image.LANCZOS), 10, 10, 0.3, 24)
def tap(cv, t, t0, x, y, dur=0.6, x1=None):
    """the white glove: comes in, presses (with a ripple), optionally swipes to x1, goes away"""
    u = (t - t0) / dur
    if not (0 <= u < 1): return
    hx = x if x1 is None else lerp(x, x1, io(cl((u - 0.3) / 0.5)))
    press = 0.86 if 0.25 < u < 0.45 else 1.0
    o = cl(u / 0.15) * (1 - cl((u - 0.85) / 0.15))
    if 0.25 < u < 0.7:
        r = oc((u - 0.25) / 0.45); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse((x - 90 * r, y - 90 * r, x + 90 * r, y + 90 * r), outline=(255, 255, 255, int(220 * (1 - r))), width=10)
        cv.alpha_composite(lay)
    im = hand(); put(cv, ("hand", press), im, hx + im.width * 0.28, y + im.height * 0.34 + (1 - cl(u / 0.2)) * 80, press, o)

CONF_COLS = [(255, 210, 40), (240, 80, 90), (80, 200, 120), (255, 255, 255), (120, 170, 255), (190, 120, 255)]
def confetti(cv, t, t0, x, y, n=40, seed=0):
    u = t - t0
    if not (0 <= u < 1.6): return
    rnd = np.random.RandomState(seed); d = ImageDraw.Draw(cv)
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi); sp = rnd.uniform(500, 1300); col = CONF_COLS[i % len(CONF_COLS)]
        px = x + math.cos(a) * sp * u; py = y + math.sin(a) * sp * u * 0.8 + 900 * u * u
        rr = rnd.uniform(10, 20); ang = rnd.uniform(0, 6) + u * rnd.uniform(6, 14); o = int(255 * (1 - cl((u - 1.0) / 0.6)))
        pts = [(px + math.cos(ang + q) * rr * (1.6 if j % 2 else 0.7), py + math.sin(ang + q) * rr * (1.6 if j % 2 else 0.7)) for j, q in enumerate((0.6, 2.5, 3.7, 5.6))]
        d.polygon(pts, fill=col + (o,))
BEATS = [0.52, T_HOOK + 1.1, 5.55, T_REQ + 0.9] + [g + 0.35 for g in GSTART] + [T_CTA + 0.42, T_CTA + 0.9, T_SUB]
def punch(t):
    z = 1.0
    for b in BEATS:
        if 0 <= t - b < 0.45: z = max(z, 1 + 0.07 * (1 - oc((t - b) / 0.45)))
    return z
def shake(t):
    for b in BEATS:
        if 0 <= t - b < 0.25: k = 1 - (t - b) / 0.25; return 12 * k * math.sin(t * 90), 9 * k * math.cos(t * 80)
    return 0, 0

def frame(t):
    cv = frame0(t); z = punch(t); dx, dy = shake(t)
    if z > 1.001 or dx or dy:
        w, h = W / z, H / z; x0 = (W - w) / 2 - dx; y0 = (H - h) / 2 - dy
        cv = cv.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h))
    return cv

def frame0(t):
    cv = bg().copy()
    r = rays().rotate(t * 8, Image.BILINEAR); cv.alpha_composite(r.crop((660, 240, 660 + W, 240 + H)))
    # ---- 1. logo + «التحديث الجديد صار جاهزاً!»
    if t < T_REQ + 0.2:
        o = 1 - cl((t - T_REQ) / 0.2)
        if o > 0:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); logo_drop(lay, t - 0.1, "logo_new", 540, 720, 760)
            if o < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * o)))
            cv.alpha_composite(lay)
        title(cv, "h1", "أرسِلْ هذا الفيديو…", 100, WHITE, 1230, T_HOOK, T_TITLE - 0.1, t)
        if T_HOOK + 1.1 <= t < T_TITLE:
            put(cv, ("h2",), txt("لأذكى صديقٍ لديك!", 128, YEL), 540, 1400, ob((t - T_HOOK - 1.1) / 0.3) * (1 + 0.04 * math.sin(t * 8)), 1 - cl((t - T_TITLE + 0.15) / 0.15), rot=2 * math.sin(t * 6))
        title(cv, "n1", "ألعابُ توبس صارت محدَّثة…", 100, WHITE, 1230, T_TITLE, T_REQ - 0.1, t)
        if 5.55 <= t < T_REQ + 0.1:
            put(cv, ("n2",), txt("ونزلت في التطبيق!", 140, YEL), 540, 1410, ob((t - 5.55) / 0.3) * (1 + 0.05 * math.sin(t * 8)), 1 - cl((t - T_REQ) / 0.2), rot=3 * math.sin(t * 6))
        confetti(cv, t, 0.5, 540, 720, 70, 1); confetti(cv, t, 5.55, 540, 1400, 50, 3)
        put(cv, ("new",), pill("جديد!", RED, 70), 820, 400, ob((t - T_TITLE - 0.2) / 0.3) * (1 + 0.06 * math.sin(t * 9)), 1 - cl((t - T_REQ + 0.1) / 0.2), rot=-12)
    if t < 0.25: cv.alpha_composite(wash((255, 255, 255), int(255 * (1 - t / 0.25))))
    # ---- 2. «طلبتم… فلبّينا!» + requests
    elif t < T_PHONE:
        title(cv, "r1", "طلبتُم…", 110, WHITE, 300, T_REQ + 0.1, T_PHONE - 0.2, t)
        if T_REQ + 0.9 <= t < T_PHONE:
            put(cv, ("r2",), txt("فلبّينا!", 170, YEL), 540, 470, ob((t - T_REQ - 0.9) / 0.3) * (1 + 0.05 * math.sin(t * 8)), 1 - cl((t - T_PHONE + 0.2) / 0.2), rot=-3 * math.sin(t * 6))
        confetti(cv, t, T_REQ + 0.9, 540, 470, 40, 2)
        for k, rq in enumerate(REQ):
            a = T_REQ + 0.15 + 0.22 * k; x = 540 + (150 if k % 2 == 0 else -150); y = 720 + k * 210
            fly = oc((t - a) / 0.4); sx = (1 - fly) * (700 if k % 2 == 0 else -700)
            put(cv, ("rq", k), chip(rq, (40, 70, 150)), x + sx + 8 * math.sin(t * 2 + k), y, ob((t - a) / 0.4), 1 - cl((t - T_PHONE + 0.3) / 0.25), rot=(-3 if k % 2 else 3) + (1 - fly) * 30 * (1 if k % 2 else -1))
            if a + 0.9 < t < T_PHONE:                       # a green tick on each request: done
                put(cv, ("tk", k), S22.checkmark(80), x + (chip(rq, (0, 0, 0)).width / 2 - 10) * (1 if k % 2 == 0 else -1), y - 30, ob((t - a - 0.9) / 0.25), 1 - cl((t - T_PHONE + 0.2) / 0.2))
    # ---- 3. the phone with the games
    elif t < T_CTA:
        ph, k, f = phone(t)
        y = 1190 + (1 - oc((t - T_PHONE) / 0.5)) * 1200 + 10 * math.sin(t * 2.5)
        sw = math.exp(-f * 4) * math.sin(f * 14)                      # swing after each swipe
        kz = io(cl((f - 0.45) / 0.7)) * (1 - io(cl((f - 1.85) / 0.5)))  # the whole phone comes close, then steps back
        sc = 0.84 * (1 + 0.6 * kz) * (1 + 0.04 * math.exp(-f * 5) * math.cos(f * 18))
        fx, fy = FOCUS[GAMES[k][0]]
        cx = 540 + 40 * sw - (fx - 0.5) * (PW + 44) * sc * kz; cy = y - (fy - 0.5) * (PH + 44) * sc * kz + 120 * kz
        put(cv, ("ph", int(t * 30)), ph, cx, cy, sc, 1, rot=(6 * sw + 1.5 * math.sin(t * 1.3)) * (1 - 0.7 * kz))
        nm, title_, sub, col = GAMES[k]
        drop = oc(f / 0.35)
        put(cv, ("gt", k), pill(title_, col, 100), 540, 240 - (1 - drop) * 300, ob(f / 0.35) * bump(t, GSTART[k] + 0.35, 0.25, 0.1), 1, rot=(1 - drop) * -15 + 2 * math.sin(t * 5))
        put(cv, ("gs", k), txt(sub, 66, WHITE), 540, 395, ob((f - 0.2) / 0.3), 1)
        confetti(cv, t, GSTART[k] + 0.3, 540, 240, 30, 10 + k)
        for j in range(1, len(GAMES)):                                 # the glove swipes to the next game
            tap(cv, t, GSTART[j] - 0.3, 780, 1300, 0.8, 330)
        tap(cv, t, GSTART[0] + 0.5, 620, 1350, 0.6)
        for j in range(5):
            a = j * 1.26 + t * 1.6
            put(cv, ("spk",), sparkle(), 540 + math.cos(a) * 420, 1170 + math.sin(a) * 650, 0.5 * (0.6 + 0.4 * math.sin(t * 5 + j)), 0.9)
        put(cv, ("tp",), tops(), 150, 1880 - 300 + 6 * math.sin(t * 3), ob((t - T_PHONE - 0.3) / 0.4) * 0.75, 1)
    # ---- 4. download CTA + subscribe
    else:
        u = t - T_CTA
        logo_mov(cv, u)
        title(cv, "c1", "حمِّلْه الآن…", 100, WHITE, 900, 0.3, 99, u)
        if u >= 0.6: put(cv, ("c2",), txt("مجاناً!", 170, YEL), 540, 1050, ob((u - 0.6) / 0.3) * (1 + 0.05 * math.sin(t * 8)), 1, rot=3 * math.sin(t * 6))
        confetti(cv, t, T_CTA + 0.6, 540, 1050, 60, 30)
        put(cv, ("gp",), store_badge("play"), 785, 1235, ob((u - 0.9) / 0.35) * bump(u, 1.6, 0.3, 0.08), 1)
        put(cv, ("web",), store_badge("web"), 295, 1235, ob((u - 1.1) / 0.35) * bump(u, 1.8, 0.3, 0.08), 1)
        put(cv, ("url",), pill("الرابط في الوصف", WHITE, 54, (30, 60, 140)), 540, 1400, ob((t - 32.1) / 0.35) * bump(t, 32.45, 0.3, 0.1), 1)
        if t >= T_SUB:
            r = t - T_SUB; done = r >= 0.8; b_ = 1 + 0.15 * math.sin(math.pi * cl((r - 0.8) / 0.3))
            put(cv, ("sub", done), sub_pill(done), 600, 1560, ob(r / 0.35) * b_, 1)
            onb = r >= 1.1
            put(cv, ("bell",), icon("ic_bell", 160), 940, 1560, ob((r - 0.15) / 0.4) * bump(r, 1.1, 0.3, 0.2), 1, rot=(16 * math.sin(r * 22) * cl(1 - (r - 1.1) / 1.2)) if onb else 0)
        tap(cv, t, T_CTA + 1.5, 800, 1250, 0.7)
        tap(cv, t, T_SUB + 0.35, 600, 1570, 0.7)
        put(cv, ("tp2",), tops("tops_wow", 520), 170, 1880 - 260 + 6 * math.sin(t * 3), ob((u - 0.5) / 0.4), 1)
    return cv

def render(path):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(int(round(END * 30))):
        im = frame(n / 30).convert("RGB"); p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()

sfx = S22.sfx; SR = sfx.SR
EV = [(0.05, "whooshS", .8), (0.52, "thud", .9), (0.55, "boing", .8), (1.0, "chime", .7),
      (T_HOOK, "popB", .7), (T_HOOK + 0.6, "ding", .6), (T_TITLE, "whooshS", .7), (5.55, "popB", .8), (5.6, "chime", .6), (T_REQ, "whooshS", .7), (T_REQ + 0.7, "popB", .8)]
EV += [(T_REQ + 0.15 + 0.22 * k, "popS", .7) for k in range(4)] + [(T_REQ + 1.05 + 0.22 * k, "right", .3) for k in range(4)]
EV += [(T_PHONE - 0.2, "whooshD", .8)] + [(g, "whooshS", .7) for g in GSTART] + [(g + 0.3, "popB", .6) for g in GSTART]
EV += [(T_CTA, "whooshS", .8), (T_CTA + 0.3, "popB", .8), (T_CTA + 1.0, "pop", .7), (T_CTA + 1.7, "click", .9), (T_SUB + 0.55, "click", .9), (T_CTA + 0.9, "popB", .8), (T_CTA + 1.6, "coin", .8), (T_CTA + 1.2, "pop", .6),
       (T_SUB, "popB", .8), (T_SUB + 0.8, "click", .9), (T_SUB + 1.1, "chime", .9)]

if __name__ == "__main__":
    if len(sys.argv) == 2:
        for tt in map(float, sys.argv[1].split(",")): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    render("out/raw.mp4")
    fx = sfx.build(EV, END, "out/fx.wav")
    S22.END, S22.HOOK, S22.FOLLOW = END, 0.0, END + 10
    m = S22.music()[:len(fx)]; mix = 0.5 * fx[:len(m)] + 0.6 * m; mix *= 0.95 / max(1e-6, np.abs(mix).max())
    with wave.open("out/fxm.wav", "wb") as w_:
        w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes((mix * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/raw.mp4", "-i", "audio/voice.mp3", "-i", "out/fxm.wav", "-filter_complex",
                    "[1:a]aresample=44100,apad[v];[2:a]volume=0.32[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "out/Short24_Update_preview.mp4"], check=True)
