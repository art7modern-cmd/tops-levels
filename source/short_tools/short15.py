"""Vertical Short 1080x1920 «مين عم يدقّ الجرس ويهرب؟» — building series × Sami's family (Fusha, light diacritics).
Sami's family lives on floor 6 of Abu Saeed's building; uncle Khaled visits every day at 4; at 4 someone rings and runs.
Dad moves the bell way up above the door — it still rings. Sami & Ziad were inside; Abu Saeed can't even reach button 10.
Answer (never shown): uncle Khaled (tall, there every day at 4).
B51 = facade (1536x2730), B52 = 6th-floor hallway (1536x2730). Run from kit_short/short15:  python3 ../tools/short15.py [t,…]"""
import sys, os, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import short9 as K
from short9 import (panel_img, W, H, NAVY, WHITE, YEL, RED, cl, ob, oc, ic, io, lerp, bump, img, with_shadow, put, paste_clip,
                    crown, sparkle, plane, like_btn, sub_btn, bell, draw_logo, yt_pill, wash, countdown_img, ar)
import omnes as OM

@functools.lru_cache(None)
def txt(text, size, fill=WHITE, shadow=True, weight=None):
    weight = weight or ("bold" if fill == WHITE else "black")
    l = OM.line(text, size, fill, weight)
    im = Image.new("RGBA", (l.width + 60, l.height + 40), (0, 0, 0, 0)); im.alpha_composite(l, (30, 20))
    return with_shadow(im, 9, 9, 0.22, 30) if shadow else im

GAP, D = 36.65, 5.0
def T(x): return x + (D if x > GAP else 0)
GEN, COMMENT, YT = T(38.08), T(39.57), T(41.45)
LIKE = T(48.0); SUB = LIKE + 0.9
END = T(49.9) + 1.3
HALL = 12.0
GREEN = (40, 170, 90)

@functools.lru_cache(None)
def pic(n):
    im = Image.open(f"raw/{n}.png").convert("RGB")
    return ImageEnhance.Color(im).enhance(1.05).filter(ImageFilter.UnsharpMask(2, 50, 2))
BELL_HI = (1085, 714); BELL_LO = (1062, 1430); BELL_BOX = (1050, 660, 1120, 768)
@functools.lru_cache(None)
def hall_clean():
    """the hallway without the high bell (wall patched from the left), so the bell can be moved"""
    im = pic("B52").copy(); x0, y0, x1, y1 = BELL_BOX
    patch = im.crop((x0 - 95, y0, x1 - 95, y1)); im.paste(patch, (x0, y0))
    return im
@functools.lru_cache(None)
def bell_img():
    x0, y0, x1, y1 = BELL_BOX; return pic("B52").crop((x0 + 2, y0 + 2, x1 - 2, y1 - 2)).convert("RGBA")
@functools.lru_cache(None)
def railing():
    """dark railing pixels of the 6th-floor balcony, drawn again over the family so they stand behind it"""
    p = pic("B51"); box = (322, 845, 592, 935); c = p.crop(box)
    a = np.asarray(c).astype(np.float32); lum = a.mean(2)
    m = Image.fromarray(((lum < 95) * 255).astype(np.uint8)); c = c.convert("RGBA"); c.putalpha(m)
    return c, box
def view(n, z, cx, cy, clean=False):
    p = hall_clean() if clean else pic(n); hw, hh = W / 2 / z, H / 2 / z
    cx = min(max(cx, hw), p.width - hw); cy = min(max(cy, hh), p.height - hh)
    v = p.crop((int(cx - hw), int(cy - hh), int(cx + hw), int(cy + hh))).resize((W, H), Image.BICUBIC).convert("RGBA")
    def S(x, y): return W / 2 + (x - cx) * z, H / 2 + (y - cy) * z
    return v, S
Z0 = H / 2730

@functools.lru_cache(None)
def actor(name, h, flip=False):
    im = img(name); s = h / im.height
    im = im.resize((int(im.width * s), h), Image.LANCZOS)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return with_shadow(im, 8, 8, 0.28, 18)
def stage(cv, name, x, feet, h, a=1.0, rot=0.0, sc=1.0, flip=False):
    im = actor(name, int(h), flip); put(cv, ("A", name, int(h), flip), im, x, feet - im.height / 2 * sc, sc, a, rot=rot)
@functools.lru_cache(None)
def bubble(text, col, size=60):
    ls = [txt(x, size, WHITE, shadow=False) for x in text.split("\n")]
    tw = max(l.width for l in ls); th = sum(l.height for l in ls) - 28 * (len(ls) - 1)
    t = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); y = 0
    for l in ls: t.alpha_composite(l, ((tw - l.width) // 2, y)); y += l.height - 28
    w, h = t.width + 40, t.height + 24
    im = Image.new("RGBA", (w + 20, h + 56), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    tx = 110; tip = (tx - 40, h + 48)
    d.polygon([(tx - 30, h - 14), (tx + 30, h - 14), tip], fill=NAVY)
    d.rounded_rectangle((4, 4, w - 4, h - 4), radius=38, fill=NAVY)
    d.polygon([(tx - 20, h - 16), (tx + 20, h - 16), (tip[0] + 6, tip[1] - 14)], fill=col)
    d.rounded_rectangle((12, 12, w - 12, h - 12), radius=30, fill=col)
    d.rounded_rectangle((20, 18, w - 20, h // 2 - 2), radius=24, fill=tuple(min(255, c + 30) for c in col))
    im.alpha_composite(t, (20, 12)); return with_shadow(im, 9, 9, 0.25, 24)
@functools.lru_cache(None)
def check(size=120):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((4, 4, size - 4, size - 4), fill=NAVY); d.ellipse((12, 12, size - 12, size - 12), fill=GREEN)
    pts = [(size * 0.27, size * 0.52), (size * 0.44, size * 0.68), (size * 0.74, size * 0.34)]
    d.line(pts, fill=WHITE, width=int(size * 0.12), joint="curve"); return with_shadow(im, 5, 5, 0.25, 10)
@functools.lru_cache(None)
def pill(text, col, size=52):
    t = txt(text, size, WHITE, shadow=False, weight="black"); w, h = t.width + 20, t.height + 4
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((2, 8, w - 3, h - 8), radius=(h - 16) // 2, fill=col, outline=NAVY, width=6)
    im.alpha_composite(t, (10, 2)); return with_shadow(im, 6, 6, 0.25, 14)
@functools.lru_cache(None)
def clock4():
    im = Image.new("RGBA", (260, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((6, 6, 254, 254), fill=NAVY); d.ellipse((20, 20, 240, 240), fill=WHITE)
    for i in range(12):
        a = i * math.pi / 6; d.line([(130 + 95 * math.cos(a), 130 + 95 * math.sin(a)), (130 + 108 * math.cos(a), 130 + 108 * math.sin(a))], fill=NAVY, width=7)
    a = math.radians(4 * 30 - 90); d.line([(130, 130), (130 + 58 * math.cos(a), 130 + 58 * math.sin(a))], fill=NAVY, width=14)
    d.line([(130, 130), (130, 42)], fill=RED, width=9); d.ellipse((116, 116, 144, 144), fill=NAVY)
    return with_shadow(im)
@functools.lru_cache(None)
def ring_lines():
    im = Image.new("RGBA", (300, 240), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for s in (-1, 1):
        for k in range(3):
            r = 50 + k * 28; c = 150
            d.arc((c - r, 120 - r, c + r, 120 + r), (-45 if s > 0 else 135), (45 if s > 0 else 225), fill=YEL, width=9)
    return im
@functools.lru_cache(None)
def streak():
    im = Image.new("RGBA", (700, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(7):
        y = 40 + k * 36; L = 300 + (k * 97) % 320
        d.line([(700 - L, y), (680, y)], fill=(255, 255, 255, 200), width=10)
    for x, y, r in [(80, 230, 60), (150, 250, 45), (40, 260, 40)]:
        d.ellipse((x - r, y - r, x + r, y + r), fill=(230, 220, 205, 230), outline=NAVY, width=5)
    return im
@functools.lru_cache(None)
def inset():
    D_ = 520; im = Image.new("RGBA", (D_, D_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, D_ - 1, D_ - 1), fill=NAVY); d.ellipse((14, 14, D_ - 15, D_ - 15), fill=(255, 236, 200))
    lay = Image.new("RGBA", (D_, D_), (0, 0, 0, 0))
    a = actor("sami", 330); b = actor("ziad_wave", 330)
    lay.alpha_composite(a, (70, 150)); lay.alpha_composite(b, (250, 150))
    m = Image.new("L", (D_, D_), 0); ImageDraw.Draw(m).ellipse((14, 14, D_ - 15, D_ - 15), fill=255)
    lay.putalpha(Image.fromarray((np.asarray(lay.getchannel("A"), np.float32) * np.asarray(m, np.float32) / 255).astype(np.uint8)))
    im.alpha_composite(lay); return with_shadow(im)
@functools.lru_cache(None)
def comment_bar():
    t = txt("اكتب جوابك في التعليقات", 64, WHITE, shadow=False)
    w, h = t.width + 190, 150
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=40, fill=NAVY, outline=WHITE, width=6)
    bx = w - 120; d.rounded_rectangle((bx, 44, bx + 84, 104), radius=14, fill=WHITE)
    d.polygon([(bx + 18, 102), (bx + 40, 102), (bx + 14, 124)], fill=WHITE)
    for k in range(3): d.ellipse((bx + 18 + k * 20, 68, bx + 28 + k * 20, 78), fill=NAVY)
    im.alpha_composite(t, (bx - 20 - t.width, (h - t.height) // 2)); return with_shadow(im)

TITLES = [(0.00, 3.40, "أرسِلْ هذا الفيديو", 92, WHITE, 250), (1.45, 3.40, "لأذكى صديقٍ لديك!", 108, YEL, 375),
          (3.65, 8.05, "في بناية أبو سعيد…", 92, WHITE, 250), (5.25, 8.05, "تسكن عائلة سامي!", 100, YEL, 375),
          (8.17, 11.90, "ويزورهم عمّو خالد…", 90, WHITE, 250), (9.86, 11.90, "كلَّ يومٍ الساعة ٤!", 100, YEL, 375),
          (12.00, 16.40, "وفي الساعة ٤ أيضاً…", 90, WHITE, 250), (15.58, 16.40, "يدقّ الجرس… ويهرب!", 96, RED, 375),
          (16.57, 20.00, "فركّب أبو سامي الجرس…", 84, WHITE, 250), (18.98, 20.00, "فوق الباب!", 116, YEL, 375),
          (20.10, 22.60, "لكنّ الجرس…", 96, WHITE, 250), (21.63, 22.60, "دقَّ من جديد!", 112, RED, 375),
          (31.42, 33.80, "فمَن يدقّ الجرس… ويهرب؟", 84, YEL, 300),
          (33.86, GAP + D, "فكّرْ جيداً…", 100, WHITE, 250), (35.10, GAP + D, "معك خمسُ ثوانٍ!", 100, YEL, 375),
          (T(36.86), T(39.45), "إن عرفت الجواب…", 92, WHITE, 300), (GEN, T(39.45), "فأنت عبقري!", 124, YEL, 430),
          (YT, T(46.30), "تابعونا على يوتيوب!", 92, WHITE, 300), (T(46.39), END, "إذا أعجبك التحدي…", 88, YEL, 300)]

@functools.lru_cache(None)
def lift_bg():
    b = Image.open("raw/B42.jpg").convert("RGB")
    return b.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2)).convert("RGBA")
PSC = 0.86; PX, PY = 905, 1130
def lift_frame(t):
    """Abu Saeed inside the lift, jumping and still not reaching button 10"""
    cv = lift_bg().copy()
    put(cv, ("panel",), panel_img(), PX, PY, PSC, 1)
    top = PY - 1180 * PSC / 2 + 90 * PSC
    g = 0.5 + 0.5 * math.sin(t * 8)
    put(cv, ("b10",), sparkle(), PX + 2, top, 0.35 + 0.1 * g, 0.9)
    jumping = 27.6 <= t < 31.2
    jump = abs(math.sin((t - 27.6) * 5.5)) * 120 if jumping else 0
    stage(cv, "abu", 640, 1880 - jump, 700, 1, rot=(-6 * math.sin(t * 11) if jumping else 0), sc=ob((t - 26.16) / 0.35))
    if jumping:
        hand = 1880 - jump - 640
        d = ImageDraw.Draw(cv)
        for yy in range(int(top + 50), int(hand), 34): d.line([(PX - 70, yy), (PX - 70, yy + 18)], fill=RED, width=8)
        put(cv, ("ex10",), txt("!", 120, RED), PX - 150, top + 40, ob((t - 28.3) / 0.3), 1, rot=12)
    put(cv, ("ab",), bubble("أنا؟! أنا لا أصلُ حتى\nإلى زرِّ الطابق العاشر!", (60, 130, 220), 58), 470, 360, ob((t - 27.6) / 0.3), 1 - cl((t - 31.25) / 0.2))
    if t >= 29.8: put(cv, ("ck2",), check(), 330, 1300, ob((t - 29.8) / 0.3), 1)
    if t < 26.4: cv.alpha_composite(wash((12, 20, 48), int(255 * (1 - cl((t - 26.16) / 0.25)))))
    return cv

def cam_facade(t):
    if t < 3.6: return Z0 * lerp(1.0, 1.05, t / 3.6), 768, 1365
    if t < 8.1: k = io((t - 3.65) / 1.0); return lerp(Z0 * 1.05, 2.0, k), lerp(768, 470, k), lerp(1365, 980, k)
    k = io((t - 8.17) / 1.0); return lerp(2.0, 1.5, k), lerp(470, 763, k), lerp(980, 2110, k)
def ring(cv, S, pos, t, a):
    if 0 <= t - a < 1.4:
        x, y = S(*pos); u = t - a
        put(cv, ("rl",), ring_lines(), x + 4 * math.sin(t * 60), y, 0.8 + 0.1 * math.sin(t * 30), 1 - cl((u - 1.1) / 0.3))
        put(cv, ("dd",), txt("دينغ دونغ!", 76, YEL), x - 230, y + 130, ob(u / 0.25), 1 - cl((u - 1.1) / 0.3), rot=-8)
def run_streak(cv, t, a):
    if 0 <= t - a < 0.9:
        u = (t - a) / 0.9; put(cv, ("stk",), streak(), lerp(300, 1250, oc(u)), 1560, 1, 1 - cl((u - 0.6) / 0.4))

def frame(t):
    if t < HALL:                                             # ---------------- facade
        z, cx, cy = cam_facade(t); cv, S = view("B51", z, cx, cy)
        if t < 3.3:
            p_ = oc((t - 0.25) / 0.7); q = ic((t - 1.4) / 0.5)
            if t >= 0.25: put(cv, ("plane",), plane(), lerp(1000, 640, p_) + 600 * q, lerp(1250, 720, p_) - 700 * q, 0.75, 1, rot=10)
            put(cv, ("crown0",), crown(), 960, 300, 0.42 * ob((t - 1.6) / 0.4), 1 - cl((t - 3.1) / 0.2), rot=-22 + 4 * math.sin(t * 5))
        if 4.4 <= t < 8.3:
            for i, (n, x, h) in enumerate([("dad", 395, 150), ("sami", 470, 112), ("ziad", 540, 112)]):
                sx, sy = S(x, 928); u = ob((t - 4.6 - 0.15 * i) / 0.35)
                stage(cv, n, sx, sy, h * z, 1, rot=3 * math.sin(t * 4 + i), sc=u)
            rl, box = railing(); rx, ry = S(box[0], box[1])
            r2 = rl.resize((int(rl.width * z), int(rl.height * z)), Image.BICUBIC); paste_clip(cv, r2, int(rx), int(ry))
            px, py = S(457, 760)
            put(cv, ("fam",), pill("الطابق ٦", (240, 125, 30), 58), px, py - 90, ob((t - 6.95) / 0.35), 1)
        if 8.17 <= t < HALL:
            u = io((t - 8.4) / 2.4); sx, sy = S(lerp(1350, 800, u), 2590)
            stage(cv, "uncle", sx, sy, 230 * z, 1, rot=2.5 * math.sin(t * 9), flip=True)
            put(cv, ("clk",), clock4(), 820, 560, ob((t - 9.86) / 0.35), 1 - cl((t - 11.7) / 0.25))
        if t > HALL - 0.25: cv.alpha_composite(wash((12, 20, 48), int(255 * cl((t - HALL + 0.25) / 0.25))))
    elif 26.16 <= t < 31.42:                                 # ---------------- inside the lift
        cv = lift_frame(t)
    else:                                                    # ---------------- hallway
        clean = True; z = Z0; cv, S = view("B52", z, 768, 1365, clean)
        if t < HALL + 0.3: cv.alpha_composite(wash((12, 20, 48), int(255 * (1 - cl((t - HALL) / 0.3)))))
        # the bell: low until dad moves it up (17.0–18.5)
        k = io((t - 17.0) / 1.5); bpos = (lerp(BELL_LO[0], BELL_HI[0], k), lerp(BELL_LO[1], BELL_HI[1], k))
        bx, by = S(*bpos); put(cv, ("bell",), bell_img(), bx, by, z * 1.6, 1)
        if 17.0 <= t < 18.6:
            x0, y0 = S(*BELL_LO)
            d = ImageDraw.Draw(cv); d.line([(x0 + 70, y0), (x0 + 70, by + 30)], fill=YEL, width=10)
            d.polygon([(x0 + 50, by + 40), (x0 + 90, by + 40), (x0 + 70, by + 5)], fill=YEL)
        if 12.0 <= t < 13.95:
            put(cv, ("c4",), clock4(), 540, 1100, ob((t - 12.0) / 0.35), 1 - cl((t - 13.7) / 0.25))
        ring(cv, S, BELL_LO, t, 13.90); run_streak(cv, t, 15.58)
        ring(cv, S, BELL_HI, t, 21.63); run_streak(cv, t, 21.85)
        # dad moves the bell, proud, then furious
        if 16.4 <= t < 22.7:
            n = "dad" if t < 18.98 else ("dad_pat" if t < 21.63 else "dad_suck")
            stage(cv, n, 300, 1880, 640, 1 - cl((t - 22.5) / 0.2), rot=(4 * math.sin(t * 25) if t >= 21.63 else 0), sc=ob((t - 16.4) / 0.35))
            if 17.0 <= t < 18.6:
                put(cv, ("tq",), txt("طق! طق!", 70, YEL), 300, 1150, ob((t - 17.0) / 0.2), 1 - cl((t - 18.4) / 0.2), rot=-6)
        # Sami & Ziad were inside
        if 22.71 <= t < 26.1:
            o = 1 - cl((t - 25.9) / 0.2)
            put(cv, ("in",), inset(), 540, 1120, ob((t - 22.71) / 0.4), o)
            put(cv, ("inL",), pill("داخل البيت", (40, 110, 210), 60), 540, 840, ob((t - 22.9) / 0.35), o)
            put(cv, ("ck1",), check(), 760, 1330, ob((t - 24.2) / 0.3), o)
        # the question + countdown
        if 31.42 <= t < T(36.86):
            o = 1 - cl((t - T(36.7)) / 0.2)
            put(cv, ("q",), txt("؟", 200, YEL), 540, 1050, ob((t - 31.6) / 0.35) * (1 + 0.05 * math.sin(t * 6)), o, rot=8 * math.sin(t * 3))
            for i, (n, x, h) in enumerate([("sami", 130, 400), ("ziad", 320, 400), ("abu", 560, 420), ("uncle", 880, 640)]):
                stage(cv, n, x, 1890, h, o, sc=ob((t - 31.8 - 0.1 * i) / 0.35))
                if n != "uncle": put(cv, ("ckq", i), check(90), x + 60, 1890 - h - 10, ob((t - 32.2 - 0.1 * i) / 0.3), o)
                else: put(cv, ("qu",), txt("؟", 130, YEL), x + 90, 1890 - h - 40, ob((t - 32.6) / 0.3) * (1 + 0.06 * math.sin(t * 6)), o, rot=10)
            bx2, by2 = S(*BELL_HI); put(cv, ("glowb",), sparkle(), bx2 + 50, by2 - 40, 0.35 * (1 + 0.2 * math.sin(t * 8)), o)
        if 33.86 <= t < GAP + D + 0.2:
            rem = max(0.0, GAP + D - max(t, GAP)); n = min(5, math.ceil(rem - 1e-6)) if t >= GAP else 5
            put(cv, ("cd", n, int(round(rem / D * 60))), countdown_img(n, int(round(rem / D * 60))), 540, 1080,
                ob((t - 33.86) / 0.4) * (bump(t, GAP + D - n, 0.25, 0.1) if GAP <= t < GAP + D else 1), 1 - cl((t - GAP - D) / 0.2))
        if GEN <= t < COMMENT + 0.2:
            put(cv, ("crown",), crown(), 540, 760, 0.9 * ob((t - GEN) / 0.4) * (1 - ic((t - COMMENT) / 0.25)), 1, rot=4 * math.sin(t * 4))
            for i in range(8):
                a = i * 0.785 + t * 1.5
                put(cv, ("spk2",), sparkle(), 540 + math.cos(a) * 260, 760 + math.sin(a) * 180, 0.5 * ob((t - GEN - 0.04 * i) / 0.3), 1 - cl((t - COMMENT) / 0.2))
        if COMMENT <= t < YT + 0.3:
            put(cv, ("cbar",), comment_bar(), 540, 700 + 6 * math.sin(t * 3), ob((t - COMMENT) / 0.4) * 0.92, 1 - cl((t - YT) / 0.3))
        if t >= YT:
            cv.alpha_composite(wash((12, 20, 48), int(150 * cl((t - YT) / 0.4))))
            draw_logo(cv, t, YT, 540, 700)
            put(cv, ("ytp",), yt_pill(), 540, 1010, ob((t - YT - 0.5) / 0.4) * bump(t, T(43.11), 0.3, 0.08), 1)
            stage(cv, "tops_point", 200, 1900, 620, 1, sc=ob((t - YT) / 0.45))
            if t >= T(46.39):
                on = t >= LIKE + 0.3
                put(cv, ("like", on), like_btn(on), 700, 1240, ob((t - T(46.39)) / 0.35) * bump(t, LIKE + 0.3, 0.3, 0.18), 1)
            if t >= SUB:
                done = t >= SUB + 0.6; b_ = 1 + 0.15 * math.sin(math.pi * cl((t - SUB - 0.6) / 0.3))
                put(cv, ("sub", done), sub_btn(done), 640, 1440, ob((t - SUB) / 0.35) * b_, 1)
                onb = t >= SUB + 0.9
                put(cv, ("bell2", onb), bell(onb), 935, 1435, 0.6 * ob((t - SUB) / 0.4), 1, rot=(14 * math.sin(t * 22) * cl(1 - (t - SUB - 0.9) / 1.2)) if onb else 0)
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
def dingdong():
    n = int(SR * 1.3); tt = np.arange(n) / SR; out = np.zeros(n)
    for st, f in ((0.0, 880), (0.45, 698)):
        m = tt >= st; u = tt[m] - st
        out[m] += 0.35 * (np.sin(2 * np.pi * f * u) + 0.3 * np.sin(2 * np.pi * 2 * f * u)) * np.exp(-u / 0.5)
    return out
def runaway():
    n = int(SR * 0.9); out = np.zeros(n)
    for k in range(7):
        st = int(SR * k * 0.1); L = 400
        if st + L < n: out[st:st + L] += 0.15 * sfx.lowpass(np.random.RandomState(k).normal(0, 1, L), 1200) * np.exp(-np.arange(L) / 80)
    return out
def hammer():
    n = int(SR * 0.25); tt = np.arange(n) / SR
    return 0.5 * np.sin(2 * np.pi * 600 * tt) * np.exp(-tt / 0.03)
sfx.FX.update(thud=sfx.thud, dingdong=dingdong, runaway=runaway, hammer=hammer)
EVENTS = [(0.10, "pop", .9), (0.25, "whoosh", .7), (1.45, "whooshS", .7), (1.7, "ding", .6), (3.65, "whooshD", .6),
          (4.6, "pop", .5), (4.75, "pop", .5), (4.9, "pop", .5), (6.95, "popB", .8), (8.17, "whooshS", .6), (9.86, "tick", .8),
          (HALL - 0.2, "whooshD", .7), (12.0, "tick", .8), (13.90, "dingdong", 1.0), (15.58, "runaway", 1.0), (15.6, "whoosh", .7),
          (17.0, "hammer", .9), (17.6, "hammer", .9), (18.98, "pop", .7), (21.63, "dingdong", 1.0), (21.85, "runaway", 1.0),
          (21.9, "whoosh", .7), (22.71, "popB", .8), (24.2, "ding", .6), (26.0, "whooshD", .7), (27.6, "boing", .7), (28.4, "boing", .6), (29.2, "boing", .6), (29.8, "ding", .6),
          (31.42, "whooshD", .8), *[(GAP + i, "tick", 1.0) for i in range(5)], (GAP + D, "ding", .7),
          (GEN, "coin", .9), (COMMENT, "popB", .9), (YT, "popB", .8), (T(43.11), "pop", .6), (T(46.39), "pop", .7),
          (LIKE + 0.3, "click", .9), (SUB, "popB", .8), (SUB + 0.6, "click", .9), (SUB + 0.9, "chime", .9)]

def voice_edit():
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "audio/voice.mp3", "-filter_complex",
                    f"[0:a]atrim=0:{GAP},asetpts=N/SR/TB[a];anullsrc=r=44100:cl=mono,atrim=0:{D}[s];[0:a]atrim={GAP},asetpts=N/SR/TB[b];[a][s][b]concat=n=3:v=0:a=1[o]",
                    "-map", "[o]", "-ar", "44100", "-ac", "1", "-b:a", "192k", "audio/voice_edit.mp3"], check=True)

if __name__ == "__main__":
    if len(sys.argv) == 2:
        for tt in map(float, sys.argv[1].split(",")): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    voice_edit()
    render("out/short15_raw.mp4")
    sfx.build(EVENTS, END, "out/Short15_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/short15_raw.mp4", "-i", "audio/voice_edit.mp3",
                    "-i", "out/Short15_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Short15_Doorbell_preview.mp4"], check=True)
