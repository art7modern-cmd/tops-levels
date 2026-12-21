"""Vertical Short 1080x1920 «لغز أبطال الفجر» (Fusha voice, light diacritics).
Scenes: Sami wakes up (B47) → dawn street (B46): heroes come out and walk to the mosque in one line, Sami is 5th from the
front and 5th from the back → how many? (5 s «before the iqama») → inside the mosque (B48): every hero took off his shoes,
how many single shoes? (3 s) → write both answers + your name; Tops with the medal box; logo / like / subscribe.
Answers (never shown): 9 heroes, 18 shoes.  The full line is never on screen at once.
Run from kit_short/short12:  python3 ../tools/short12.py [t1,t2,...]"""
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

# voice2 (corrected «الذين»): times in this file are from the first take; M() maps them onto voice2
_OLD = [0, 1.43, 4.51, 5.17, 6.11, 9.41, 9.67, 12.27, 12.56, 14.70, 14.96, 16.41, 16.74, 18.10, 18.39, 19.70, 20.0, 20.80, 20.93,
        21.10, 22.80, 23.26, 24.24, 24.52, 26.22, 26.60, 28.52, 28.62, 28.80, 31.06, 31.26, 32.47, 35.95, 40]
_NEW = [0, 1.43, 4.71, 5.20, 6.17, 9.40, 9.66, 12.09, 12.38, 14.54, 14.80, 16.26, 16.60, 18.09, 18.38, 19.80, 20.06, 20.92, 21.05,
        21.19, 22.86, 23.34, 24.46, 24.64, 26.46, 26.75, 28.82, 28.97, 29.12, 31.37, 31.58, 32.79, 36.33, 40.38]
def M(x): return float(np.interp(x, _OLD, _NEW))
G1, D1, G2, D2 = 21.05, 5.0, 28.97, 3.0
def T(x):
    y = M(x); return y + (D1 if y > G1 else 0) + (D2 if y > G2 else 0)
S_ST, S_MQ = 5.08, T(21.0)                      # scene switches: bedroom→street, street→mosque
END_V = T(35.95); END = END_V + 4.8

@functools.lru_cache(None)
def pic(n):
    im = Image.open(f"raw/{n}.png").convert("RGB")
    return ImageEnhance.Color(im).enhance(1.08).filter(ImageFilter.UnsharpMask(2, 50, 2))
def view(n, z, cx, cy):
    p = pic(n); hw, hh = W / 2 / z, H / 2 / z
    cx = min(max(cx, hw), p.width - hw); cy = min(max(cy, hh), p.height - hh)
    v = p.crop((int(cx - hw), int(cy - hh), int(cx + hw), int(cy + hh))).resize((W, H), Image.BICUBIC).convert("RGBA")
    def S(x, y): return W / 2 + (x - cx) * z, H / 2 + (y - cy) * z
    return v, S

# ---------------------------------------------------------------- the line of heroes (street)
SP, V0, Y_RD = 118, 58.0, 1052
LINE = ["k_white", "k_lantern", "k_pink", "k_small", "sami", "k_purple", "k_sleepy", "k_white", "k_lantern"]
HGT = {"k_white": 104, "k_lantern": 104, "k_pink": 106, "k_small": 88, "sami": 112, "k_purple": 108, "k_sleepy": 104}
PATH = [(0, Y_RD), (2290, Y_RD), (2395, 905), (2432, 858)]
SEG = [math.dist(a, b) for a, b in zip(PATH, PATH[1:])]
def P(s):
    for (a, b), L in zip(zip(PATH, PATH[1:]), SEG):
        if s <= L: u = s / L; return lerp(a[0], b[0], u), lerp(a[1], b[1], u)
        s -= L
    return PATH[-1]
L_ALL = sum(SEG)
T_LINE = 9.62
S_SAMI0 = 1150
def s_of(k, t): return S_SAMI0 + V0 * (t - T_LINE) + (4 - k) * SP
def kid(name, h, flip=False):
    im = img(name); s = h / im.height
    return with_shadow(im.resize((int(im.width * s), h), Image.LANCZOS), 4, 4, 0.25, 8)
KID = functools.lru_cache(None)(kid)
def draw_kid(v, S, z, name, x, y, t, ph, alpha=1.0, hgt=None):
    h = hgt or HGT[name]; zz = round(z * 20) / 20
    im = KID(name, int(h * zz)); bob = abs(math.sin(t * 7 + ph)) * 5 * zz
    sx, sy = S(x, y)
    put(v, ("kid", name, zz), im, sx, sy - im.height / 2 - bob, 1, alpha, rot=2.5 * math.sin(t * 7 + ph))
    return sx, sy - im.height

# heroes coming out of their gates (6.1–9.5)
EMERGE = [(1134, 6.25, "k_sleepy"), (1585, 7.05, "k_pink"), (1990, 7.9, "k_lantern")]

# ---------------------------------------------------------------- cameras
def cam_bed(t):
    k = io(t / 5.0); return lerp(1.26, 1.4, k), lerp(1790, 1800, k), lerp(760, 720, k)
def cam_street(t):
    if t < 6.0: return 1.27, lerp(1500, 1420, (t - S_ST) / 1.0), 770
    if t < T_LINE: k = io((t - 6.0) / 3.4); return 2.0, lerp(1180, 1960, k), 900
    sx, sy = P(s_of(4, t)); k = io((t - T_LINE) / 0.9)
    return lerp(2.0, 2.6, k), lerp(1960, sx, k), lerp(900, sy - 190, k)
def cam_mosque(t):
    a = T(31.2)
    if t < a: k = io((t - S_MQ) / 2.0); return lerp(1.2, 1.38, k), lerp(700, 470, k), lerp(900, 960, k)
    k = io((t - a) / 1.0); return 1.38, lerp(470, 1150, k), lerp(960, 1050, k)

# ---------------------------------------------------------------- props
@functools.lru_cache(None)
def pill(text, col, size=50):
    t = txt(text, size, WHITE, shadow=False, weight="black"); w, h = t.width + 20, t.height + 4
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((2, 8, w - 3, h - 8), radius=(h - 16) // 2, fill=col, outline=NAVY, width=6)
    im.alpha_composite(t, (10, 2)); return with_shadow(im, 6, 6, 0.25, 14)
@functools.lru_cache(None)
def arrow(direction, col=YEL, L=230):
    im = Image.new("RGBA", (L + 20, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(10, 40), (L - 60, 40), (L - 60, 12), (L + 8, 55), (L - 60, 98), (L - 60, 70), (10, 70)]
    if direction < 0: pts = [(L + 18 - x, y) for x, y in pts]
    d.polygon(pts, fill=NAVY); inner = [(x + (4 if direction > 0 else -4) * (i in (0, 6)), y) for i, (x, y) in enumerate(pts)]
    d.polygon(pts, fill=col, outline=NAVY, width=7); return with_shadow(im, 5, 5, 0.25, 12)
@functools.lru_cache(None)
def shoe():
    """one orange sneaker, side view, toe to the right"""
    im = Image.new("RGBA", (200, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(im); OR = (240, 120, 30)
    d.rounded_rectangle((8, 70, 192, 100), radius=14, fill=WHITE, outline=NAVY, width=6)
    up = [(14, 74), (14, 22), (30, 12), (74, 14), (96, 40), (150, 48), (186, 62), (190, 76)]
    d.polygon(up, fill=OR, outline=NAVY); d.line(up + [up[0]], fill=NAVY, width=6, joint="curve")
    d.pieslice((140, 46, 196, 100), 180, 270, fill=WHITE, outline=NAVY, width=5)
    for k in range(3): d.line([(76 + k * 16, 22 + k * 7), (92 + k * 16, 30 + k * 7)], fill=WHITE, width=6)
    d.line([(24, 30), (24, 66)], fill=(255, 175, 90), width=6)
    return im
@functools.lru_cache(None)
def shoes():
    a = shoe(); im = Image.new("RGBA", (330, 130), (0, 0, 0, 0))
    im.alpha_composite(a, (0, 18)); im.alpha_composite(a, (125, 0))
    return with_shadow(im, 5, 5, 0.25, 10)
@functools.lru_cache(None)
def ring_lines():
    im = Image.new("RGBA", (260, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for s in (-1, 1):
        for k in range(3):
            r = 60 + k * 26; c = 130 + s * 20
            d.arc((c - r, 100 - r, c + r, 100 + r), (-40 if s > 0 else 140), (40 if s > 0 else 220), fill=NAVY, width=7)
    return im
@functools.lru_cache(None)
def answer_box():
    a = txt("جوابي: …  و…", 58, WHITE, shadow=False); b = txt("اسمي: …", 58, YEL, shadow=False)
    w = max(a.width, b.width) + 200; h = a.height + b.height + 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=40, fill=NAVY, outline=WHITE, width=6)
    bx = w - 120; d.rounded_rectangle((bx, h / 2 - 34, bx + 84, h / 2 + 26), radius=14, fill=WHITE)
    d.polygon([(bx + 18, h / 2 + 24), (bx + 40, h / 2 + 24), (bx + 14, h / 2 + 46)], fill=WHITE)
    for k in range(3): d.ellipse((bx + 18 + k * 20, h / 2 - 10, bx + 28 + k * 20, h / 2), fill=NAVY)
    im.alpha_composite(a, (bx - 20 - a.width, 20)); im.alpha_composite(b, (bx - 20 - b.width, 20 + a.height))
    return with_shadow(im)
@functools.lru_cache(None)
def medal_big():
    m = img("medal"); s = 620 / m.height; m = m.resize((int(m.width * s), 620), Image.LANCZOS)
    p = pill("اسمك هنا؟", (40, 110, 210), 56)
    im = Image.new("RGBA", (max(m.width, p.width) + 20, m.height + p.height - 30), (0, 0, 0, 0))
    im.alpha_composite(m, ((im.width - m.width) // 2, 0)); im.alpha_composite(p, ((im.width - p.width) // 2, m.height - 40))
    return with_shadow(im, 12, 12, 0.3, 26)

# ---------------------------------------------------------------- frame
TITLES = [(0.00, 4.85, "أرسِلْ هذا الفيديو…", 88, WHITE, 250), (1.43, 4.85, "لأذكى بطلٍ من أبطال الفجر!", 84, YEL, 370),
          (5.17, 9.40, "قبل الفجر…", 110, WHITE, 250), (6.11, 9.40, "خرج الأبطال من بيوتهم!", 86, YEL, 370),
          (9.67, 12.40, "ومشَوا إلى المسجد…", 96, WHITE, 250), (10.9, 12.40, "في طابورٍ واحد!", 104, YEL, 370),
          (16.74, 18.30, "فكم بطلاً في الطابور؟", 92, YEL, 300),
          (18.39, G1 + D1, "معك خمسُ ثوانٍ…", 92, WHITE, 250), (20.0, G1 + D1, "قبل الإقامة!", 108, YEL, 370),
          (T(21.10), T(23.20), "ولغزٌ للعباقرة فقط!", 96, YEL, 330),
          (T(23.26), T(26.40), "عند باب المسجد…", 92, WHITE, 250), (T(24.52), T(26.40), "خلع كلُّ بطلٍ حذاءه", 84, YEL, 370),
          (T(26.60), T(28.62) + D2, "فكم فردةَ حذاءٍ عند الباب؟", 76, YEL, 300),
          (T(28.80), T(31.10), "اكتب الجوابين واسمك!", 92, YEL, 300),
          (T(31.26), END_V, "أجمل الأسماء…", 92, WHITE, 250), (T(32.47), END_V, "على أوسمة الفيديو القادم!", 82, YEL, 370),
          (END_V, END_V + 2.4, "تابعونا على يوتيوب!", 92, WHITE, 260), (END_V + 2.5, END, "إذا أعجبك التحدي…", 88, YEL, 260)]
LIKE = END_V + 3.0; SUB = LIKE + 0.8

def frame(t):
    if t < S_ST:                                     # ---------------- bedroom
        z, cx, cy = cam_bed(t); cv, S = view("B47", z, cx, cy)
        if t < 3.6:
            x, y = S(2120, 830); o = 1 - cl((t - 3.3) / 0.3)
            put(cv, ("ring",), ring_lines(), x + 3 * math.sin(t * 60), y, z / 1.3 * (1 + 0.06 * math.sin(t * 40)), o)
            put(cv, ("trr",), txt("ترررن!", 70, RED, weight="black"), x - 130, y - 190 * z / 1.3, ob(t / 0.3), o, rot=10 * math.sin(t * 30))
        x, y = S(1640, 470)
        put(cv, ("crown",), crown(), x, y - 40, 0.55 * ob((t - 1.5) / 0.4), 1 - cl((t - 4.7) / 0.3), rot=-6 + 5 * math.sin(t * 4))
        for i in range(6):
            a = i * 1.05 + t * 1.4
            put(cv, ("spk",), sparkle(), x + math.cos(a) * 240, y + 150 + math.sin(a) * 200, 0.45 * ob((t - 1.6 - 0.05 * i) / 0.3), 1 - cl((t - 4.7) / 0.3))
        if t > S_ST - 0.25: cv.alpha_composite(wash((12, 20, 48), int(255 * cl((t - S_ST + 0.25) / 0.25))))
    elif t < S_MQ:                                   # ---------------- street
        z, cx, cy = cam_street(t); cv, S = view("B46", z, cx, cy)
        for i in range(10):                         # twinkling stars
            sx, sy = S(200 + i * 260, 60 + (i * 97) % 240)
            if 0 <= sy < H: put(cv, ("st",), sparkle(), sx, sy, 0.25 * (0.6 + 0.4 * math.sin(t * 3 + i)), 0.9)
        if t < T_LINE + 0.3:
            for gx, a, name in EMERGE:
                if t < a: continue
                u = (t - a); y = lerp(960, Y_RD, cl(u / 0.8)); x = gx + max(0, u - 0.8) * 70
                draw_kid(cv, S, z, name, x, y, t, gx, ob(u / 0.35))
        if t >= T_LINE - 0.1:
            o = cl((t - T_LINE + 0.1) / 0.3); heads = {}
            order = sorted(range(9), key=lambda k: P(s_of(k, t))[1])
            for k in order:
                s = s_of(k, t)
                if s >= L_ALL - 2: continue
                x, y = P(s); sx, _ = S(x, y)
                if not (-200 < sx < W + 200): continue
                fade = 1 - cl((s - (L_ALL - 40)) / 38)
                heads[k] = draw_kid(cv, S, z, LINE[k], x, y, t, k * 1.3, o * fade)
            if 4 in heads and t >= 10.9:
                hx, hy = heads[4]
                put(cv, ("samiP",), pill("سامي", (240, 120, 30), 54), hx, hy - 60 + 6 * math.sin(t * 5), ob((t - 10.9) / 0.35), 1)
                if 12.56 <= t < G1 + D1 + 0.2:
                    o2 = 1 - cl((t - G1 - D1) / 0.2)
                    put(cv, ("arF",), arrow(1), hx + 190, hy - 150, ob((t - 12.56) / 0.35), o2)
                    put(cv, ("tF",), txt("الخامس من الأمام", 58, YEL), 805, hy - 255, ob((t - 12.56) / 0.35), o2)
                    if t >= 14.96:
                        put(cv, ("arB",), arrow(-1, (120, 200, 255)), hx - 190, hy - 150, ob((t - 14.96) / 0.35), o2)
                        put(cv, ("tB",), txt("الخامس من الخلف", 58, (150, 215, 255), weight="black"), 275, hy - 255, ob((t - 14.96) / 0.35), o2)
        if 16.74 <= t < G1 + D1:
            put(cv, ("q?",), txt("؟", 230, YEL), 540, 1720, ob((t - 16.74) / 0.35) * (1 + 0.05 * math.sin(t * 6)), 1 - cl((t - 18.3) / 0.2), rot=8 * math.sin(t * 3))
        if 18.39 <= t < G1 + D1 + 0.2:
            rem = max(0.0, G1 + D1 - max(t, G1)); n = min(5, math.ceil(rem - 1e-6)) if t >= G1 else 5
            put(cv, ("cd", n, int(round(rem / D1 * 60))), countdown_img(n, int(round(rem / D1 * 60))), 540, 1740,
                ob((t - 18.39) / 0.4) * (bump(t, G1 + D1 - n, 0.25, 0.1) if G1 <= t < G1 + D1 else 1), 1 - cl((t - G1 - D1) / 0.2))
        if t > S_MQ - 0.25: cv.alpha_composite(wash((12, 20, 48), int(255 * cl((t - S_MQ + 0.25) / 0.25))))
    else:                                            # ---------------- mosque
        z, cx, cy = cam_mosque(t); cv, S = view("B48", z, cx, cy)
        if t < S_MQ + 0.3: cv.alpha_composite(wash((12, 20, 48), int(255 * (1 - cl((t - S_MQ) / 0.3)))))
        if T(21.10) <= t < T(23.3):
            put(cv, ("crownG",), crown(), 540, 560, 0.8 * ob((t - T(21.1)) / 0.4), 1 - cl((t - T(23.1)) / 0.2), rot=4 * math.sin(t * 4))
        a0 = T(24.52)
        if T(23.26) <= t < T(31.4):                 # Sami at the door, takes off his shoes
            x, y = S(470, 1052); im = img("sami"); s = 360 * z / im.height
            put(cv, ("samiD", round(z, 2)), with_shadow(im, 6, 6, 0.25, 14), x, y - im.height * s / 2, s * ob((t - T(23.26)) / 0.4), 1 - cl((t - T(31.2)) / 0.2))
            if t >= a0:
                u = io((t - a0) / 0.8); sx0, sy0 = S(470, 1040); sx1, sy1 = S(190, 1205)
                put(cv, ("shoes",), shoes(), lerp(sx0, sx1, u), lerp(sy0, sy1, u) - 120 * math.sin(math.pi * u), 0.9 * z / 1.38, 1 - cl((t - T(31.2)) / 0.2))
            if t >= T(26.6):
                sx, sy = S(190, 1150)
                put(cv, ("qs",), txt("؟", 180, YEL), sx + 30, sy - 170, ob((t - T(26.6)) / 0.35) * (1 + 0.06 * math.sin(t * 6)), 1 - cl((t - T(28.8)) / 0.2), rot=10 * math.sin(t * 3))
        if T(26.6) <= t < T(28.62) + D2 + 0.2:
            g = T(28.62); rem = max(0.0, g + D2 - max(t, g)); n = min(3, math.ceil(rem - 1e-6)) if t >= g else 3
            put(cv, ("cd2", n, int(round(rem / D2 * 60))), countdown_img(n, int(round(rem / D2 * 60))), 540, 1560,
                ob((t - T(26.6)) / 0.4) * (bump(t, g + D2 - n, 0.25, 0.1) if g <= t < g + D2 else 1), 1 - cl((t - g - D2) / 0.2))
        if T(28.8) <= t < T(31.3):
            put(cv, ("ans",), answer_box(), 540, 1500 + 6 * math.sin(t * 3), ob((t - T(28.8)) / 0.4), 1 - cl((t - T(31.1)) / 0.2))
        if t >= T(31.26) and t < END_V + 0.3:
            o = 1 - cl((t - END_V) / 0.3)
            x, y = S(1330, 1320); im = img("tops_box"); s = 520 * z / im.height
            put(cv, ("topsB", round(z, 2)), with_shadow(im, 8, 8, 0.25, 18), x, y - im.height * s / 2 - 6 * abs(math.sin(t * 4)), s * ob((t - T(31.26)) / 0.45), o)
            put(cv, ("medal",), medal_big(), 540, 960, ob((t - T(32.47)) / 0.5) * (1 + 0.03 * math.sin(t * 4)), o, rot=6 * math.sin(t * 2.2))
            for i in range(8):
                a = i * 0.785 + t * 1.6
                put(cv, ("spkM",), sparkle(), 540 + math.cos(a) * 330, 960 + math.sin(a) * 380, 0.5 * ob((t - T(32.6) - 0.04 * i) / 0.3), o)
        if t >= END_V:
            cv.alpha_composite(wash((12, 20, 48), int(130 * cl((t - END_V) / 0.4))))
            draw_logo(cv, t, END_V, 540, 640)
            put(cv, ("ytp",), yt_pill(), 540, 950, ob((t - END_V - 0.5) / 0.4), 1)
            im = img("tops_point"); s = 620 / im.height
            put(cv, ("topsP",), with_shadow(im.resize((int(im.width * s), 620), Image.LANCZOS)), 205, 1925 - 310, ob((t - END_V) / 0.45), 1)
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
def alarm():
    n = int(SR * 1.6); tt = np.arange(n) / SR
    x = (np.sin(2 * np.pi * 2300 * tt) + 0.6 * np.sin(2 * np.pi * 3100 * tt)) * (np.sin(2 * np.pi * 22 * tt) > 0)
    return 0.12 * x * np.minimum(1, tt / 0.02) * np.minimum(1, (1.6 - tt) / 0.1)
def birds():
    n = int(SR * 21); out = np.zeros(n); rnd = np.random.RandomState(3)
    for _ in range(26):
        st = rnd.randint(0, n - SR); L = int(SR * rnd.uniform(0.06, 0.14)); tt = np.arange(L) / SR
        f0 = rnd.uniform(2800, 4200); f = f0 + rnd.uniform(-1500, 1500) * tt / tt[-1]
        out[st:st + L] += 0.05 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / tt[-1])
    return out
def steps():
    n = int(SR * 16); out = np.zeros(n); k = 0
    while True:
        st = int(SR * k * 0.29)
        if st + 600 >= n: break
        x = sfx.lowpass(np.random.RandomState(k).normal(0, 1, 600), 700) * np.exp(-np.arange(600) / 120)
        out[st:st + 600] += 0.05 * x / (np.abs(x).max() + 1e-9); k += 1
    return out
sfx.FX.update(thud=sfx.thud, alarm=alarm, birds=birds, steps=steps)
EVENTS = [(0.05, "alarm", .9), (1.5, "ding", .6), (S_ST - 0.2, "whooshD", .8), (S_ST, "birds", 1.0),
          *[(a + 0.05, "popS", .5) for _, a, _ in EMERGE], (T_LINE, "steps", .9), (10.9, "pop", .7),
          (12.56, "whooshS", .6), (14.96, "whooshS", .6), (16.74, "popB", .8), (18.39, "pop", .6),
          *[(G1 + i, "tick", 1.0) for i in range(5)], (G1 + D1, "ding", .7), (S_MQ - 0.2, "whooshD", .8),
          (T(21.10), "coin", .8), (T(23.26), "pop", .7), (T(24.52), "whooshS", .6), (T(25.3), "thud", .5), (T(26.6), "popB", .8),
          *[(T(28.62) + i, "tick", 1.0) for i in range(3)], (T(28.62) + D2, "ding", .7), (T(28.8), "popB", .8),
          (T(31.26), "pop", .7), (T(32.47), "chime", .8), (END_V, "popB", .8), (END_V + 0.5, "pop", .6), (END_V + 2.5, "pop", .7),
          (LIKE + 0.3, "click", .9), (SUB, "popB", .8), (SUB + 0.6, "click", .9), (SUB + 0.9, "chime", .9)]

def voice_edit():
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "audio/voice2.mp3", "-filter_complex",
                    f"[0:a]atrim=0:{G1},asetpts=N/SR/TB[a];anullsrc=r=44100:cl=mono,atrim=0:{D1}[s1];"
                    f"[0:a]atrim={G1}:{G2},asetpts=N/SR/TB[b];anullsrc=r=44100:cl=mono,atrim=0:{D2}[s2];"
                    f"[0:a]atrim={G2},asetpts=N/SR/TB[c];[a][s1][b][s2][c]concat=n=5:v=0:a=1[o]",
                    "-map", "[o]", "-ar", "44100", "-ac", "1", "-b:a", "192k", "audio/voice_edit.mp3"], check=True)

if __name__ == "__main__":
    if len(sys.argv) == 2:
        for tt in map(float, sys.argv[1].split(",")): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    voice_edit()
    render("out/short12_raw.mp4")
    sfx.build(EVENTS, END, "out/Short12_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/short12_raw.mp4", "-i", "audio/voice_edit.mp3",
                    "-i", "out/Short12_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Short12_FajrHeroes_preview.mp4"], check=True)
