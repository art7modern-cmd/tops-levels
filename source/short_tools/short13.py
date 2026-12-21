"""Vertical Short 1080x1920 «يوميات سامي ١: أنا أدفع!» — comedy episode with a riddle (Fusha, light diacritics).
Dinner is over, the waiter brings the bill and the men fight to pay (dad, uncle Khaled, grandpa with his cane), the waiter
runs around the table, mum sips her juice… «the bill is paid!» — who paid? The clue picture: the whole family is there
except Teta, and her prayer beads lie on the cashier counter. Answer (never shown): Teta.
Characters are placed in screen space like actors on a stage, over the restaurant (B49).
Run from kit_short/short13:  python3 ../tools/short13.py [t1,t2,...]"""
import sys, os, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import short9 as K
from short9 import (W, H, NAVY, WHITE, YEL, RED, cl, ob, oc, ic, io, lerp, bump, img, with_shadow, put,
                    crown, sparkle, like_btn, sub_btn, bell, draw_logo, yt_pill, wash, countdown_img, ar)
import omnes as OM

@functools.lru_cache(None)
def txt(text, size, fill=WHITE, shadow=True, weight=None):
    weight = weight or ("bold" if fill == WHITE else "black")
    l = OM.line(text, size, fill, weight)
    im = Image.new("RGBA", (l.width + 60, l.height + 40), (0, 0, 0, 0)); im.alpha_composite(l, (30, 20))
    return with_shadow(im, 9, 9, 0.22, 30) if shadow else im

GAP, D = 44.62, 5.0
def T(x): return x + (D if x > GAP else 0)
END_V = T(50.15); END = END_V + 4.8
ORANGE = (240, 125, 30); BLUE = (45, 110, 210)

@functools.lru_cache(None)
def pic():
    im = Image.open("raw/B49.jpg").convert("RGB")
    return ImageEnhance.Color(im).enhance(1.05).filter(ImageFilter.UnsharpMask(2, 60, 2))
def view(z, cx, cy):
    p = pic(); hw, hh = W / 2 / z, H / 2 / z
    cx = min(max(cx, hw), p.width - hw); cy = min(max(cy, hh), p.height - hh)
    v = p.crop((int(cx - hw), int(cy - hh), int(cx + hw), int(cy + hh))).resize((W, H), Image.BICUBIC).convert("RGBA")
    def S(x, y): return W / 2 + (x - cx) * z, H / 2 + (y - cy) * z
    return v, S
Z0 = H / 756

@functools.lru_cache(None)
def actor(name, h, flip=False):
    im = img(name); s = h / im.height
    im = im.resize((int(im.width * s), h), Image.LANCZOS)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return with_shadow(im, 8, 8, 0.28, 18)
def stage(cv, name, x, feet, h, a=1.0, rot=0.0, flip=False, sc=1.0):
    im = actor(name, h, flip); put(cv, ("A", name, h, flip), im, x, feet - im.height / 2 * sc, sc, a, rot=rot)

@functools.lru_cache(None)
def bubble(text, col, size=62, tail="left"):
    t = txt(text, size, WHITE, shadow=False)
    w, h = t.width + 40, t.height + 24
    im = Image.new("RGBA", (w + 20, h + 56), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    tx = 90 if tail == "left" else w - 70; tip = (tx - 40 if tail == "left" else tx + 40, h + 48)
    d.polygon([(tx - 30, h - 14), (tx + 30, h - 14), tip], fill=NAVY)
    d.rounded_rectangle((4, 4, w - 4, h - 4), radius=38, fill=NAVY)
    d.polygon([(tx - 20, h - 16), (tx + 20, h - 16), (tip[0] + (6 if tail == "left" else -6), tip[1] - 14)], fill=col)
    d.rounded_rectangle((12, 12, w - 12, h - 12), radius=30, fill=col)
    d.rounded_rectangle((20, 18, w - 20, h // 2 - 2), radius=24, fill=tuple(min(255, c + 30) for c in col))
    im.alpha_composite(t, (20, 12)); return with_shadow(im, 9, 9, 0.25, 24)
def say(cv, key, text, col, x, y, a, b, t, tail="left", size=62):
    if a <= t < b + 0.2:
        put(cv, ("B", key), bubble(text, col, size, tail), x, y, ob((t - a) / 0.3), 1 - cl((t - b) / 0.2))

@functools.lru_cache(None)
def banner():
    t = txt("يوميات سامي", 92, WHITE, shadow=False, weight="black"); w, h = t.width + 60, t.height + 30
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 3, w - 4, h - 4), radius=h // 2, fill=NAVY); d.rounded_rectangle((12, 12, w - 13, h - 13), radius=h // 2 - 9, fill=ORANGE)
    d.rounded_rectangle((26, 18, w - 26, h // 2), radius=(h // 2 - 18), fill=(255, 160, 70))
    im.alpha_composite(t, (30, 15)); return with_shadow(im)
@functools.lru_cache(None)
def ep_badge():
    im = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((6, 6, 294, 294), fill=NAVY); d.ellipse((20, 20, 280, 280), fill=YEL)
    l1 = OM.line("الحلقة", 58, NAVY, "bold", 0, tight=False); l2 = OM.line("١", 140, NAVY, "black", 0, tight=False)
    im.alpha_composite(l1, (150 - l1.width // 2, 40)); im.alpha_composite(l2, (150 - l2.width // 2, 70))
    return with_shadow(im)
@functools.lru_cache(None)
def juice():
    im = Image.new("RGBA", (90, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(52, 4), (40, 60)], fill=(240, 60, 80), width=8)
    d.polygon([(10, 40), (80, 40), (70, 146), (20, 146)], fill=(250, 250, 255), outline=NAVY)
    d.polygon([(14, 62), (77, 62), (69, 140), (21, 140)], fill=(255, 160, 40))
    d.line([(10, 40), (80, 40), (70, 146), (20, 146), (10, 40)], fill=NAVY, width=5)
    return with_shadow(im, 4, 4, 0.25, 8)
@functools.lru_cache(None)
def cloud():
    im = Image.new("RGBA", (900, 620), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    B = [(120, 200, 140), (300, 130, 170), (520, 140, 170), (700, 220, 150), (760, 400, 140), (560, 480, 170), (330, 470, 170), (140, 400, 150), (450, 300, 230)]
    for x, y, r in B: d.ellipse((x - r - 8, y - r - 8, x + r + 8, y + r + 8), fill=NAVY)
    for x, y, r in B: d.ellipse((x - r, y - r, x + r, y + r), fill=(235, 232, 225))
    for x, y, r in B[:8]: d.ellipse((x - r * 0.6, y - r * 0.75, x + r * 0.4, y - r * 0.1), fill=(250, 250, 248))
    return im
@functools.lru_cache(None)
def clock(k):
    im = Image.new("RGBA", (240, 240), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((6, 6, 234, 234), fill=NAVY); d.ellipse((18, 18, 222, 222), fill=WHITE)
    for i in range(12):
        a = i * math.pi / 6; d.line([(120 + 88 * math.cos(a), 120 + 88 * math.sin(a)), (120 + 100 * math.cos(a), 120 + 100 * math.sin(a))], fill=NAVY, width=6)
    a1 = k * 0.6; a2 = k * 0.05
    d.line([(120, 120), (120 + 80 * math.sin(a1), 120 - 80 * math.cos(a1))], fill=RED, width=9)
    d.line([(120, 120), (120 + 52 * math.sin(a2), 120 - 52 * math.cos(a2))], fill=NAVY, width=12)
    d.ellipse((108, 108, 132, 132), fill=NAVY); return with_shadow(im)
@functools.lru_cache(None)
def tag_box():
    a = txt("الذي يقول دائماً: أنا أدفع!", 54, WHITE, shadow=False); b = txt("اذكره هنا: @…", 54, YEL, shadow=False)
    w = max(a.width, b.width) + 200; h = a.height + b.height + 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=40, fill=NAVY, outline=WHITE, width=6)
    bx = w - 120; d.rounded_rectangle((bx, h / 2 - 34, bx + 84, h / 2 + 26), radius=14, fill=WHITE)
    d.polygon([(bx + 18, h / 2 + 24), (bx + 40, h / 2 + 24), (bx + 14, h / 2 + 46)], fill=WHITE)
    for k in range(3): d.ellipse((bx + 18 + k * 20, h / 2 - 10, bx + 28 + k * 20, h / 2), fill=NAVY)
    im.alpha_composite(a, (bx - 20 - a.width, 20)); im.alpha_composite(b, (bx - 20 - b.width, 20 + a.height))
    return with_shadow(im)

# ---------------------------------------------------------------- shots
FEET = 1890
TITLES = [(4.42, 8.80, "انتهى العشاء…", 96, WHITE, 250), (5.59, 7.40, "وجاء الجرسون بالفاتورة!", 80, YEL, 370),
          (7.52, 8.80, "وبدأت المعركة!", 120, RED, 370),
          (25.27, 29.30, "والجرسون المسكين…", 90, WHITE, 250), (26.85, 29.30, "دار حول الطاولة!", 96, YEL, 370),
          (29.54, 32.85, "أمّا الماما…", 100, WHITE, 250), (30.52, 32.85, "فشربت العصير… وانتظرت!", 78, YEL, 370),
          (32.87, 35.00, "بعد عشر دقائق من الصراخ…", 74, WHITE, 250),
          (37.79, 40.30, "ماذا؟! مَن دفعها؟!", 104, YEL, 300),
          (40.47, GAP + D, "مَن دفع الفاتورة؟", 92, WHITE, 1020), (41.73, GAP + D, "الجواب في الصورة!", 100, YEL, 1140),
          (T(44.81), T(50.15), "اكتب جوابك!", 104, YEL, 1060),
          (END_V, END_V + 2.4, "تابعونا على يوتيوب!", 92, WHITE, 260), (END_V + 2.5, END, "إذا أعجبك التحدي…", 88, YEL, 260)]
LIKE = END_V + 3.0; SUB = LIKE + 0.8

def cam(t):
    if t < 4.4: return Z0 * 1.05, 640, 380
    if t < 25.2: k = io((t - 4.4) / 1.2); return lerp(Z0 * 1.05, Z0 * 1.25, k), 640, lerp(380, 430, k)
    if t < 29.4: return Z0, 640, 378
    if t < 40.4: return Z0 * 1.2, 640, 430
    return Z0, 640, 378

def frame(t):
    z, cx, cy = cam(t); cv, S = view(z, cx, cy)
    # ---------- A: title card + family line-up
    if t < 4.45:
        o = 1 - cl((t - 4.2) / 0.25)
        cv.alpha_composite(wash((12, 20, 48), int(70 * o)))
        for i, (n, x, h) in enumerate([("dad", 190, 640), ("mom", 400, 610), ("teta", 590, 520), ("lulu", 760, 420), ("sami", 930, 480)]):
            u = ob((t - 0.15 * i) / 0.4)
            if u > 0: stage(cv, n, x, FEET, h, o, rot=2 * math.sin(t * 3 + i), sc=u)
        put(cv, ("ban",), banner(), 540, 330, ob(t / 0.45), o, rot=-3 + 2 * math.sin(t * 2))
        put(cv, ("ep",), ep_badge(), 850, 560, ob((t - 1.6) / 0.4), o, rot=12)
        put(cv, ("ttl",), txt("أنا أدفع!", 150, YEL), 520, 720, ob((t - 2.99) / 0.35), o, rot=-4)
    # ---------- B–E: waiter + the fight
    if 5.4 <= t < 25.2:
        x = lerp(1300, 840, oc((t - 5.59) / 0.8)); shake = 4 * math.sin(t * 30) if t > 7.52 else 0
        stage(cv, "waiter", x + shake, FEET, 640, 1 - cl((t - 25.0) / 0.2))
        if t < 23.74:
            put(cv, ("billT",), img("bill"), x - 120, FEET - 410, 0.55, 1)
        u = io((t - 23.74) / 0.45)
        if 23.74 <= t < 25.2:
            put(cv, ("billF",), img("bill"), lerp(x - 120, 620, u), lerp(FEET - 410, FEET - 610, u) - 200 * math.sin(math.pi * u), 0.55, 1 - cl((t - 25.0) / 0.2), rot=360 * u)
        if 7.52 <= t < 8.9:
            put(cv, ("bang",), txt("دينغ!", 90, YEL), 540, 640, ob((t - 7.52) / 0.25), 1 - cl((t - 8.6) / 0.3), rot=-10)
    if 9.23 <= t < 25.2:
        x = lerp(-300, 330, oc((t - 9.23) / 0.5))
        if t >= 13.49: x = lerp(330, 160, io((t - 13.6) / 0.4))
        if t >= 17.74: x = lerp(160, 60, io((t - 17.9) / 0.4))
        stage(cv, "dad_go", x + 6 * math.sin(t * 9), FEET - 10, 600 if t < 13.49 else 520, 1 - cl((t - 25.0) / 0.2), rot=3 * math.sin(t * 6))
    if 13.49 <= t < 25.2:
        u = cl((t - 13.49) / 0.7); x = lerp(-300, 430, u); jump = 260 * math.sin(math.pi * u)
        if t >= 17.74: x = lerp(430, 330, io((t - 17.9) / 0.4))
        stage(cv, "uncle_go", x, FEET - 30 - jump, 650, 1 - cl((t - 25.0) / 0.2), rot=-6 * math.sin(math.pi * u))
    if 17.74 <= t < 25.2:
        x = lerp(-300, 520, oc((t - 17.74) / 0.6)); hook = 10 * math.sin(math.pi * cl((t - 22.36) / 0.6))
        stage(cv, "jiddo_go", x, FEET + 10, 560, 1 - cl((t - 25.0) / 0.2), rot=-hook + 2 * math.sin(t * 5))
        if t >= 24.5:
            put(cv, ("billJ",), img("bill"), 620, FEET - 610 + 8 * math.sin(t * 6), 0.55, 1 - cl((t - 25.0) / 0.2), rot=-15)
    say(cv, "dad", "أنا أدفع… ولن يدفع أحدٌ غيري!", BLUE, 560, 760, 10.43, 13.3, t, "left", 58)
    say(cv, "unc", "مستحيل! اليوم أنتم ضيوفي!", (215, 50, 50), 560, 720, 14.96, 17.6, t, "left", 62)
    say(cv, "jid", "اجلسوا كلُّكم… أنا الكبير وأنا أدفع!", (130, 90, 190), 540, 760, 18.85, 22.3, t, "left", 54)
    if 22.36 <= t < 25.0:
        put(cv, ("hook",), txt("هوب!", 110, YEL), 820, 860, ob((t - 23.74) / 0.3), 1 - cl((t - 24.8) / 0.2), rot=12)
    # ---------- F: the waiter runs around the table 3 times
    if 25.27 <= t < 29.45:
        u = (t - 25.4) / 3.7; ang = -math.pi / 2 + 2 * math.pi * 3 * io(cl(u))
        wx, wy = 640 + 140 * math.cos(ang), 470 + 95 * math.sin(ang)
        sx, sy = S(wx, wy); h = 400 + 120 * math.sin(ang)
        stage(cv, "waiter", sx, sy + h * 0.5, int(h), 1 - cl((t - 29.25) / 0.2), rot=12 * math.cos(ang), flip=math.sin(ang) < 0)
        laps = min(3, int(cl(u) * 3 + 0.02) + (1 if u > 0.05 else 0))
        put(cv, ("lap", laps), txt("×" + ar(laps), 130, YEL), 880, 1650, bump(t, 25.4 + 3.7 * (laps - 1) / 3, 0.3, 0.2), 1 - cl((t - 29.25) / 0.2))
        for k in range(4):
            put(cv, ("dz",), sparkle(), sx + 70 * math.cos(t * 8 + k * 1.57), sy - h * 0.95 + 25 * math.sin(t * 8 + k * 1.57), 0.3, 0.9)
    # ---------- G: mum sips juice (and Lulu giggles)
    if 29.54 <= t < 32.95:
        o = 1 - cl((t - 32.75) / 0.2)
        stage(cv, "lulu", 820, FEET, 460, o, rot=3 * math.sin(t * 8), sc=ob((t - 29.8) / 0.4))
        stage(cv, "mom", 420, FEET, 900, o, sc=ob((t - 29.54) / 0.4))
        sip = math.sin(math.pi * cl((t - 30.6) / 1.2))
        put(cv, ("juice",), juice(), 545, 1480 - 140 * sip, 1.3, o * cl((t - 30.4) / 0.3), rot=-20 * sip)
        if 31.0 <= t < 32.6:
            put(cv, ("slurp",), txt("شفففط…", 70, (255, 170, 60)), 760, 1080, ob((t - 31.0) / 0.3), o, rot=8)
    # ---------- H: ten minutes of shouting (dust cloud)
    if 32.87 <= t < 35.2:
        o = 1 - cl((t - 35.0) / 0.2); j = lambda k: (14 * math.sin(t * 23 + k), 12 * math.cos(t * 19 + k))
        for n, x, y, h, k in (("dad_go", 300, 1360, 430, 0), ("uncle_go", 760, 1240, 460, 1), ("jiddo_go", 560, 1560, 420, 2)):
            dx, dy = j(k); stage(cv, n, x + dx, y + dy, h, o)
        put(cv, ("cloud",), cloud(), 540 + 6 * math.sin(t * 30), 1330 + 6 * math.cos(t * 27), 0.85, o)
        for k, w in enumerate(("بوم!", "باف!", "طاخ!")):
            ph = (t * 1.8 + k / 3) % 1
            put(cv, ("pow", w), txt(w, 84, (YEL, RED, WHITE)[k]), 540 + 330 * math.cos(k * 2.1 + 0.5), 1250 + 260 * math.sin(k * 2.1 + 0.5), 0.6 + 0.6 * ob(ph / 0.3), 1 - ph, rot=(k - 1) * 14)
        put(cv, ("clk", int(t * 15) % 60), clock(int(t * 15) % 60), 540, 560, ob((t - 32.9) / 0.3), o)
    # ---------- I: «the bill is paid!»
    if 35.15 <= t < 37.75:
        o = 1 - cl((t - 37.55) / 0.2)
        stage(cv, "waiter", 560, FEET, 900, o, sc=ob((t - 35.15) / 0.35))
        say(cv, "paid", "الفاتورة مدفوعة!", (40, 160, 90), 560, 640, 36.21, 37.55, t, "left", 76)
    # ---------- J: «What?! Who paid it?!»
    if 37.79 <= t < 40.45:
        o = 1 - cl((t - 40.25) / 0.2)
        for k, (n, x, h, fl) in enumerate([("dad", 170, 700, False), ("uncle", 910, 760, False)]):
            stage(cv, n, x, FEET, h, o, rot=3 * math.sin(t * 20 + k), sc=ob((t - 37.79) / 0.3))
        stage(cv, "sami_wow", 540, FEET, 720, o, sc=ob((t - 37.9) / 0.35) * (1 + 0.04 * math.sin(t * 14)))
        for k, x in enumerate((170, 540, 910)):
            put(cv, ("qx", k), txt("؟!", 110, YEL), x + 40, 1000 + 20 * math.sin(t * 9 + k), ob((t - 38.58 - 0.1 * k) / 0.3), o, rot=(k - 1) * 12)
    # ---------- K: the clue picture (everyone except Teta; her beads on the cashier counter)
    if t >= 40.47 and t < END_V + 0.3:
        o = cl((t - 40.47) / 0.3) * (1 - cl((t - END_V) / 0.3))
        bx, by = S(588, 234); put(cv, ("beads",), img("beads"), bx, by, 0.42 * z / Z0, o)
        if GAP <= t < GAP + D: put(cv, ("bsp",), sparkle(), bx + 30, by - 20, 0.22 * (0.6 + 0.4 * math.sin(t * 6)), 0.8)
        for n, x, h in [("waiter", 960, 440), ("uncle", 815, 560), ("dad", 650, 520), ("lulu", 470, 330), ("mom_laugh", 330, 500), ("sami_wow", 200, 400), ("jiddo_go", 80, 400)]:
            stage(cv, n, x, FEET, h, o, rot=1.5 * math.sin(t * 2 + x))
    if 43.18 <= t < GAP + D + 0.2:
        rem = max(0.0, GAP + D - max(t, GAP)); n = min(5, math.ceil(rem - 1e-6)) if t >= GAP else 5
        put(cv, ("cd", n, int(round(rem / D * 60))), countdown_img(n, int(round(rem / D * 60))), 540, 760,
            ob((t - 43.18) / 0.4) * (bump(t, GAP + D - n, 0.25, 0.1) if GAP <= t < GAP + D else 1), 1 - cl((t - GAP - D) / 0.2))
    if T(44.81) <= t < END_V + 0.2:
        put(cv, ("tag",), tag_box(), 540, 760 + 6 * math.sin(t * 3), ob((t - T(45.91)) / 0.4), 1 - cl((t - END_V) / 0.2))
    if t >= END_V:
        cv.alpha_composite(wash((12, 20, 48), int(140 * cl((t - END_V) / 0.4))))
        draw_logo(cv, t, END_V, 540, 640)
        put(cv, ("ytp",), yt_pill(), 540, 950, ob((t - END_V - 0.5) / 0.4), 1)
        stage(cv, "sami", 190, FEET, 560, 1, sc=ob((t - END_V) / 0.45))
        if t >= END_V + 2.5:
            on = t >= LIKE + 0.3
            put(cv, ("like", on), like_btn(on), 700, 1190, ob((t - END_V - 2.5) / 0.35) * bump(t, LIKE + 0.3, 0.3, 0.18), 1)
        if t >= SUB:
            done = t >= SUB + 0.6; b_ = 1 + 0.15 * math.sin(math.pi * cl((t - SUB - 0.6) / 0.3))
            put(cv, ("sub", done), sub_btn(done), 640, 1390, ob((t - SUB) / 0.35) * b_, 1)
            onb = t >= SUB + 0.9
            put(cv, ("bell", onb), bell(onb), 935, 1385, 0.6 * ob((t - SUB) / 0.4), 1, rot=(14 * math.sin(t * 22) * cl(1 - (t - SUB - 0.9) / 1.2)) if onb else 0)
    for a, b, text, size, fill, y in TITLES:
        if a <= t <= b + 0.2:
            put(cv, ("T", text, size, fill), txt(text, size, fill), 540, y, ob((t - a) / 0.35), 1 - cl((t - b) / 0.2))
    return cv

def render(path):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-color_primaries", "bt709",
           "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(round(END * 30))): p.stdin.write(frame(i / 30).convert("RGB").tobytes())
    p.stdin.close(); p.wait()

sfx = K.sfx; SR = sfx.SR
def boxbell():
    n = int(SR * 1.5); tt = np.arange(n) / SR
    return 0.3 * (np.sin(2 * np.pi * 1250 * tt) + 0.5 * np.sin(2 * np.pi * 3130 * tt)) * np.exp(-tt / 0.45)
def slurp():
    n = int(SR * 1.2); tt = np.arange(n) / SR; x = np.random.RandomState(6).normal(0, 1, n)
    x = sfx.lowpass(x, 1800) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * tt)) * np.minimum(1, tt / 0.1) * np.minimum(1, (1.2 - tt) / 0.2)
    return 0.3 * x / (np.abs(x).max() + 1e-9)
def ruckus():
    n = int(SR * 2.2); tt = np.arange(n) / SR; x = sfx.lowpass(np.random.RandomState(9).normal(0, 1, n), 900)
    return 0.35 * x / (np.abs(x).max() + 1e-9) * (0.6 + 0.4 * np.sin(2 * np.pi * 6 * tt)) * np.minimum(1, (2.2 - tt) / 0.3)
def zoom_steps():
    n = int(SR * 3.8); out = np.zeros(n)
    for k in range(int(3.8 / 0.12)):
        st = int(SR * k * 0.12); L = 500
        if st + L >= n: break
        out[st:st + L] += 0.06 * sfx.lowpass(np.random.RandomState(k).normal(0, 1, L), 800) * np.exp(-np.arange(L) / 100)
    return out
sfx.FX.update(thud=sfx.thud, boxbell=boxbell, slurp=slurp, ruckus=ruckus, zoom_steps=zoom_steps)
EVENTS = [(0.05, "popB", .9), (0.15, "pop", .5), (0.3, "pop", .5), (0.45, "pop", .5), (0.6, "pop", .5), (1.6, "ding", .6), (2.99, "boing", .8),
          (4.42, "whooshD", .7), (5.59, "whooshS", .6), (7.52, "boxbell", 1.0),
          (9.23, "whoosh", .7), (10.43, "popB", .8), (13.49, "boing", .9), (14.96, "popB", .8), (17.74, "whoosh", .7), (18.85, "popB", .8),
          (23.74, "whooshS", .8), (24.2, "thud", .6), (25.4, "zoom_steps", 1.0), (29.54, "pop", .6), (31.0, "slurp", .9),
          (32.87, "ruckus", 1.0), (35.15, "popB", .8), (36.21, "ding", .7), (37.79, "whooshD", .8), (38.58, "boing", .7),
          (40.47, "whooshS", .6), *[(GAP + i, "tick", 1.0) for i in range(5)], (GAP + D, "ding", .7), (T(45.91), "popB", .8),
          (END_V, "popB", .8), (END_V + 0.5, "pop", .6), (END_V + 2.5, "pop", .7), (LIKE + 0.3, "click", .9),
          (SUB, "popB", .8), (SUB + 0.6, "click", .9), (SUB + 0.9, "chime", .9)]

def voice_edit():
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "audio/voice.mp3", "-filter_complex",
                    f"[0:a]atrim=0:{GAP},asetpts=N/SR/TB[a];anullsrc=r=44100:cl=mono,atrim=0:{D}[s];[0:a]atrim={GAP},asetpts=N/SR/TB[b];[a][s][b]concat=n=3:v=0:a=1[o]",
                    "-map", "[o]", "-ar", "44100", "-ac", "1", "-b:a", "192k", "audio/voice_edit.mp3"], check=True)

if __name__ == "__main__":
    if len(sys.argv) == 2:
        for tt in map(float, sys.argv[1].split(",")): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    voice_edit()
    render("out/short13_raw.mp4")
    sfx.build(EVENTS, END, "out/Short13_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/short13_raw.mp4", "-i", "audio/voice_edit.mp3",
                    "-i", "out/Short13_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Short13_IPay_preview.mp4"], check=True)
