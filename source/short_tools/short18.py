"""Vertical Short 1080x1920 «لغز العروس والثلج» — wedding-night whodunit (Fusha). Hot night, guests gulp juice from the same
pitcher; the bride, busy with photos, drinks her glass an hour later and collapses (never shown). Suspects: sister (poured from
the pitcher and drank too), old friend (never touched the glass), chef (put ice in every glass at the start). Answer (never
shown): the chef — the poison was inside the ice. B59 = hall outside with wedding cars, B60 = top-down hall map (420x768).
Run from kit_short/short18:  python3 ../tools/short18.py [t,…]"""
import sys, os, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import short9 as K
from short9 import (W, H, NAVY, WHITE, YEL, RED, cl, ob, oc, ic, io, lerp, bump, img, with_shadow, put,
                    crown, sparkle, plane, like_btn, sub_btn, bell, draw_logo, yt_pill, wash, countdown_img)
from short14 import txt, bubble, actor, stage, spotlight, comment_bar
from short17 import silhouette, heart

GAP, D = 43.30, 5.0
def T(x): return x + (D if x > GAP else 0)
GEN, COMMENT, YT, SUB = T(44.87), T(46.86), T(48.67), T(55.18)
END = T(56.3) + 1.4

@functools.lru_cache(None)
def pic(n):
    im = Image.open(f"raw/{n}.jpg").convert("RGB")
    return ImageEnhance.Color(im).enhance(1.06).filter(ImageFilter.UnsharpMask(2, 60, 2))
def view(n, z, cx, cy):
    p = pic(n); hw, hh = W / 2 / z, H / 2 / z
    cx = min(max(cx, hw), p.width - hw) if 2 * hw < p.width else p.width / 2
    cy = min(max(cy, hh), p.height - hh) if 2 * hh < p.height else p.height / 2
    cv = Image.new("RGBA", (W, H), (22, 32, 72, 255))
    box = (cx - hw, cy - hh, cx + hw, cy + hh)
    sx0, sy0 = max(0, box[0]), max(0, box[1]); sx1, sy1 = min(p.width, box[2]), min(p.height, box[3])
    part = p.crop((int(sx0), int(sy0), int(sx1), int(sy1))).resize((int((sx1 - sx0) * z), int((sy1 - sy0) * z)), Image.BICUBIC)
    cv.paste(part, (int((sx0 - box[0]) * z), int((sy0 - box[1]) * z)))
    def S(x, y): return W / 2 + (x - cx) * z, H / 2 + (y - cy) * z
    return cv, S
ZM = H / 768

@functools.lru_cache(None)
def prop(name, h):
    im = img(name); return with_shadow(im.resize((int(im.width * h / im.height), h), Image.LANCZOS), 6, 6, 0.3, 12)
@functools.lru_cache(None)
def icon(name, h):
    im = img(name); return with_shadow(im.resize((int(im.width * h / im.height), h), Image.LANCZOS), 12, 12, 0.3, 30)
@functools.lru_cache(None)
def sub_pill(done, h=190):
    """his red game pill (ic_sub) stretched through its middle, play icon left, «اشترك» on the right"""
    src = img("ic_sub"); k = h / src.height; src = src.resize((int(src.width * k), h), Image.LANCZOS)
    t = txt("مشترك" if done else "اشترك", 74, WHITE, shadow=False, weight="black")
    L, R = int(src.width * 0.42), int(src.width * 0.22); w = L + t.width + R - 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); im.paste(src.crop((0, 0, L, h)), (0, 0))
    mid = src.crop((L, 0, L + 1, h)).resize((w - L - R, h)); im.paste(mid, (L, 0)); im.paste(src.crop((src.width - R, 0, src.width, h)), (w - R, 0))
    if done:
        a = im.getchannel("A"); g = ImageEnhance.Color(im.convert("RGB")).enhance(0.0); g = ImageEnhance.Brightness(g).enhance(0.9).convert("RGBA"); g.putalpha(a); im = g
    im.alpha_composite(t, (L - 30, (h - t.height) // 2 - 4)); return with_shadow(im, 12, 12, 0.3, 30)
@functools.lru_cache(None)
def ko_bride(name, w):
    im = img(name); return with_shadow(im.resize((w, int(im.height * w / im.width)), Image.LANCZOS), 14, 14, 0.35, 40)
@functools.lru_cache(None)
def thermo(level):
    im = Image.new("RGBA", (130, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 8, 90, 330), radius=25, fill=WHITE, outline=NAVY, width=8)
    d.ellipse((15, 290, 115, 390), fill=RED, outline=NAVY, width=8)
    top = 320 - 290 * level / 10; d.rounded_rectangle((52, top, 78, 330), radius=10, fill=RED); d.ellipse((27, 302, 103, 378), fill=RED)
    for k in range(6): d.line([(90, 60 + k * 45), (105, 60 + k * 45)], fill=NAVY, width=5)
    return with_shadow(im)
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
def flash():
    im = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for r in range(150, 0, -6): d.ellipse((150 - r, 150 - r, 150 + r, 150 + r), fill=(255, 255, 255, int(200 * (1 - r / 150))))
    pts = [(150 + (140 if k % 2 == 0 else 50) * math.cos(k * math.pi / 4), 150 + (140 if k % 2 == 0 else 50) * math.sin(k * math.pi / 4)) for k in range(8)]
    d.polygon(pts, fill=(255, 255, 255, 230)); return im
@functools.lru_cache(None)
def shards():
    im = Image.new("RGBA", (420, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(11):
        x = 30 + k * 35; y = 120 + 50 * math.sin(k * 1.7); s = 18 + (k * 7) % 16
        d.polygon([(x, y - s), (x + s * 0.8, y + s * 0.3), (x - s * 0.5, y + s * 0.6)], fill=(230, 245, 255), outline=NAVY)
    d.ellipse((90, 150, 330, 210), fill=(255, 160, 40, 200)); return im
@functools.lru_cache(None)
def pin(col):
    im = Image.new("RGBA", (110, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((8, 4, 102, 98), fill=NAVY); d.polygon([(25, 70), (85, 70), (55, 136)], fill=NAVY)
    d.ellipse((16, 12, 94, 90), fill=col); d.ellipse((38, 34, 72, 68), fill=WHITE); return with_shadow(im, 4, 4, 0.3, 8)

SUS = [("sister", 210, 600, (225, 90, 150), "الأخت", (395, 225)), ("friend", 540, 620, (150, 40, 50), "الصديقة", (75, 300)),
       ("chef", 870, 640, (60, 120, 210), "الطبّاخ", (395, 478))]
INTRO = [23.40, 28.98, 33.25]
SAY = [(24.45, 28.75, "صببتُ العصيرَ للجميع من الإبريق نفسه…\nوشربتُ منه أيضاً!", 0), (30.38, 33.10, "لم ألمسْ كأسَها أبداً…\nكنتُ بعيدة!", 1),
       (34.57, 39.30, "أنا فقط وضعتُ مكعّبات الثلج\nفي كلّ الكؤوس… في بداية الحفلة!", 2)]
TITLES = [(0.00, 3.40, "أرسِلْ هذا الفيديو", 92, WHITE, 250), (1.49, 3.40, "لأذكى صديقٍ لديك!", 108, YEL, 375),
          (3.59, 6.90, "في ليلة العرس…", 100, WHITE, 250), (4.83, 6.90, "كان الجوُّ حارّاً جداً!", 92, RED, 375),
          (7.09, 10.45, "شرب الضيوف العصير بسرعة…", 80, WHITE, 250), (9.08, 10.45, "من الإبريق نفسه!", 100, YEL, 375),
          (10.59, 16.10, "أمّا العروس…", 100, WHITE, 250), (13.42, 16.10, "لم تشرب كأسها إلّا بعد ساعة!", 74, YEL, 375),
          (16.25, 19.50, "وفجأة…", 120, WHITE, 250), (17.02, 19.50, "سقطت العروس… ولم تستيقظ!", 78, RED, 375),
          (19.84, 23.20, "قبل أن نسمع المشتبهين…", 82, WHITE, 250),
          (39.47, GAP + D, "فمَن القاتل؟", 120, YEL, 250), (40.81, GAP + D, "فكّرْ جيداً… معك خمسُ ثوانٍ!", 72, WHITE, 375),
          (T(43.68), T(46.70), "إن عرفت الجواب…", 92, WHITE, 300), (GEN, T(46.70), "فأنت محقّقٌ عبقري!", 100, YEL, 430),
          (YT, T(53.37), "تابعونا على يوتيوب!", 92, WHITE, 300), (T(53.58), END, "إذا أعجبك التحدي… اشترك!", 80, YEL, 300)]

def map_view(t, zoom=1.0, cx=210, cy=384, dim=0.0):
    cv, S = view("B60", ZM * zoom, cx, cy)
    if dim: cv.alpha_composite(wash((10, 14, 36), int(255 * dim)))
    return cv, S

def frame(t):
    if t < 3.59:                                                    # hall outside, wedding cars
        k = io(t / 3.6); cv, S = view("B59", ZM * lerp(1.0, 1.08, k), lerp(330, 760, k), 400)
        for i in range(3):
            if int(t * 3 + i) % 3 == 0: put(cv, ("hk", i), txt("بيب بيب!", 60, YEL), 220 + i * 300, 1500 - i * 60, 1, 0.9, rot=-8 + i * 6)
        put(cv, ("ishare",), icon("ic_share", 250), 540, 720, ob((t - 0.15) / 0.35) * bump(t, 1.05, 0.3, -0.18), 1 - cl((t - 3.1) / 0.25))
        if t >= 1.15:
            q = oc((t - 1.15) / 0.9)
            put(cv, ("plane",), plane(), lerp(560, 1250, q), lerp(700, 120, q), 0.4 + 0.5 * cl((t - 1.15) / 0.3), 1 - cl((t - 1.9) / 0.2), rot=10)
        put(cv, ("crown0",), crown(), 960, 300, 0.42 * ob((t - 1.7) / 0.4), 1 - cl((t - 3.2) / 0.2), rot=-22 + 4 * math.sin(t * 5))
        if t > 3.3: cv.alpha_composite(wash((255, 255, 255), int(255 * cl((t - 3.3) / 0.29))))
    elif t < 10.59:                                                 # the map; heat; guests gulp
        cv, S = map_view(t)
        if t < 3.9: cv.alpha_composite(wash((255, 255, 255), int(255 * (1 - cl((t - 3.59) / 0.3)))))
        if t >= 4.83:
            lv = 4 + 6 * oc((t - 4.83) / 1.4)
            put(cv, ("th", int(lv * 4)), thermo(lv), 920, 760, ob((t - 4.83) / 0.3), 1 - cl((t - 7.0) / 0.2), rot=6 * math.sin(t * 20) * cl((t - 6.0) / 0.3))
            if t < 7.0:
                for k in range(5):
                    ph = (t * 1.2 + k / 5) % 1
                    put(cv, ("hw", k), txt("~", 120, (255, 120, 60)), 150 + k * 190, 1300 - 400 * ph, 1, (1 - ph) * 0.8)
        if t >= 7.09:
            o = 1 - cl((t - 10.35) / 0.25)
            cv.alpha_composite(wash((10, 14, 36), int(110 * cl((t - 7.09) / 0.3) * o)))
            for i, (n, x, h) in enumerate([("g1", 220, 560), ("g2", 540, 600), ("g3", 860, 480)]):
                gulp = 0.03 * math.sin(t * 18 + i)
                stage(cv, n, x, 1880, h, o, rot=3 * math.sin(t * 9 + i), sc=ob((t - 7.2 - 0.15 * i) / 0.35) * (1 + gulp))
                if t > 7.6: put(cv, ("gl", i), txt("غلغ!", 54, (255, 170, 60)), x + 80, 1880 - h - 20, ob((t - 7.8 - 0.2 * i) / 0.3), o, rot=10)
            if t >= 9.08: put(cv, ("pit",), prop("pitcher", 300), 540, 1050, ob((t - 9.08) / 0.35) * (1 + 0.04 * math.sin(t * 6)), o)
    elif t < 16.25:                                                 # the bride at the kosha
        u = io((t - 10.59) / 0.8); cv, S = map_view(t, lerp(1.0, 2.2, u), lerp(210, 210, u), lerp(384, 150, u))
        if t < 13.42:
            stage(cv, "bride_photo", 540, 1820, 1000, 1, rot=2 * math.sin(t * 3), sc=ob((t - 10.8) / 0.4))
            for k, a in enumerate((11.7, 12.3, 12.9)):
                if 0 <= t - a < 0.35: put(cv, ("fl",), flash(), (300, 800, 420)[k], (700, 900, 1250)[k], 1 + (t - a), 1 - (t - a) / 0.35)
        else:
            cv.alpha_composite(wash((10, 14, 36), int(120 * cl((t - 13.42) / 0.3))))
            put(cv, ("gi",), prop("glass_ice", 420), 540, 1350, ob((t - 13.5) / 0.35), 1)
            if t >= 14.84:
                k = int((t - 14.84) * 40); put(cv, ("ck", k % 60), clock(k), 820, 900, ob((t - 14.84) / 0.3), 1)
                put(cv, ("hr",), txt("بعد ساعة…", 70, WHITE), 820, 1080, ob((t - 15.0) / 0.3), 1)
    elif t < 19.84:                                                 # suddenly…
        cv, S = map_view(t, 2.2, 210, 150, dim=0.55)
        cv.alpha_composite(wash((150, 0, 0), int(50 + 30 * math.sin(t * 10))))
        if t >= 16.25 and t < 17.4:
            put(cv, ("scr",), txt("تششش!", 90, WHITE), 540, 760, ob((t - 16.3) / 0.2), 1 - cl((t - 17.2) / 0.2), rot=-6)
        if t >= 17.02:
            u = cl((t - 17.02) / 0.35)
            if u < 1: put(cv, ("gf",), prop("glass_ice", 260), 170, lerp(800, 1600, u * u), 1, 1, rot=200 * u)
            else: put(cv, ("sh",), shards(), 170, 1640, ob((t - 17.4) / 0.2), 1)
            v = t - 17.02; fall = cl(v / 0.3)                       # she plops down flat, squashes, wobbles dizzy
            sq = 1 + 0.12 * math.sin(math.pi * cl((v - 0.3) / 0.25)) if v > 0.3 else 1.0
            nm = "bride_ko_x" if int(v * 2.4) % 2 == 0 else "bride_ko_sp"
            put(cv, ("ko", nm), ko_bride(nm, 860), 500, lerp(-500, 1060, fall * fall), lerp(1.5, 1.0, fall) * sq, 1, rot=(3 * math.sin(t * 7)) if fall >= 1 else -25 * (1 - fall))
        if t >= 18.47:
            stage(cv, "groom", 880, 1890, 620, 1, rot=4 * math.sin(t * 25) * cl(1 - (t - 18.5) / 1.0), sc=ob((t - 18.47) / 0.3))
            put(cv, ("ex",), txt("!!", 120, YEL), 960, 1180, ob((t - 18.55) / 0.25), 1, rot=12)
    else:                                                           # suspects over the dimmed map
        cv, S = map_view(t, 1.0, dim=0.62)
        lit = [i for i, a in enumerate(INTRO) if t >= a]
        if t >= 39.47: lit = [0, 1, 2]
        cur = max(lit) if lit and t < 39.47 else None
        for i, (n, x, h, col, nm, mp) in enumerate(SUS):
            if t >= YT: break
            a = INTRO[i]
            if a <= t < a + 1.6:                                    # pin where this suspect was
                px, py = S(*mp); put(cv, ("pin", i), pin(col), px, py - 60 - 10 * abs(math.sin(t * 8)), ob((t - a) / 0.3), 1 - cl((t - a - 1.4) / 0.2))
            if i in lit:
                talk = any(s0 <= t < s1 and k == i for s0, s1, _, k in SAY); dim = cur is not None and cur != i
                stage(cv, n, x, 1890, h, 0.55 if dim else 1, rot=(2.5 * math.sin(t * 14) if talk else 0), sc=ob((t - a - 0.3) / 0.4) if t < a + 0.7 else 1)
                put(cv, ("nm", i), txt(nm, 52, col if not dim else (150, 155, 175), weight="black"), x, 1890 - h - 40, ob((t - a - 0.4) / 0.35), 1)
            elif t >= 19.84:
                sil = silhouette(n, h); put(cv, ("sil", n), sil, x, 1890 - h / 2, ob((t - 19.95 - 0.12 * i) / 0.35), 1)
                put(cv, ("sq", i), txt("؟", 120, YEL), x, 1890 - h - 50 + 10 * math.sin(t * 5 + i), ob((t - 20.1 - 0.12 * i) / 0.3), 1)
            if 39.47 <= t < T(43.68):
                put(cv, ("q", i), txt("؟", 140, YEL), x + 80, 1890 - h - 120 + 15 * math.sin(t * 5 + i), ob((t - 39.6 - 0.15 * i) / 0.3), 1 - cl((t - T(43.5)) / 0.2), rot=10 * math.sin(t * 3 + i))
        for s0, s1, text, k in SAY:
            if s0 <= t < s1 + 0.2: put(cv, ("say", k), bubble(text, SUS[k][3], 58), 540, 820, ob((t - s0) / 0.3), 1 - cl((t - s1) / 0.2))
        if 19.84 <= t < 23.3:                                       # like call
            o = 1 - cl((t - 23.05) / 0.25); on = t >= 21.95
            put(cv, ("likeM", on), icon("ic_liked" if on else "ic_like", 330), 540, 820, ob((t - 20.0) / 0.4) * bump(t, 21.95, 0.35, 0.25), o, rot=(-12 * math.sin(math.pi * cl((t - 21.95) / 0.4))) if on else 0)
            if on:
                for k in range(10):
                    ph = ((t - 21.95) * 0.9 + k / 10) % 1
                    put(cv, ("ht",), heart(), 540 + 260 * math.sin(k * 2.4 + t), 760 - 600 * ph, 0.8 + 0.3 * math.sin(k), (1 - ph) * o)
        if 40.81 <= t < GAP + D + 0.2:
            rem = max(0.0, GAP + D - max(t, GAP)); n = min(5, math.ceil(rem - 1e-6)) if t >= GAP else 5
            put(cv, ("cd", n, int(round(rem / D * 60))), countdown_img(n, int(round(rem / D * 60))), 540, 760,
                ob((t - 40.81) / 0.4) * (bump(t, GAP + D - n, 0.25, 0.1) if GAP <= t < GAP + D else 1), 1 - cl((t - GAP - D) / 0.2))
        if GEN <= t < COMMENT + 0.2:
            put(cv, ("crown",), crown(), 540, 700, 0.9 * ob((t - GEN) / 0.4) * (1 - ic((t - COMMENT) / 0.25)), 1, rot=4 * math.sin(t * 4))
            for i in range(8):
                a = i * 0.785 + t * 1.5
                put(cv, ("spk2",), sparkle(), 540 + math.cos(a) * 260, 700 + math.sin(a) * 180, 0.5 * ob((t - GEN - 0.04 * i) / 0.3), 1 - cl((t - COMMENT) / 0.2))
        if COMMENT <= t < YT + 0.3:
            put(cv, ("cbar",), comment_bar(), 540, 640 + 6 * math.sin(t * 3), ob((t - COMMENT) / 0.4) * 0.92, 1 - cl((t - YT) / 0.3))
            put(cv, ("icom",), icon("ic_comment", 230), 540, 900 + 12 * math.sin(t * 5), ob((t - COMMENT - 0.2) / 0.4) * bump(t, COMMENT + 0.9, 0.3, 0.15), 1 - cl((t - YT) / 0.3))
        if t >= YT:
            cv.alpha_composite(wash((12, 20, 48), int(150 * cl((t - YT) / 0.4))))
            draw_logo(cv, t, YT, 540, 700)
            put(cv, ("ytp",), yt_pill(), 540, 1010, ob((t - YT - 0.5) / 0.4) * bump(t, T(50.31), 0.3, 0.08), 1)
            stage(cv, "tops_point", 200, 1900, 620, 1, sc=ob((t - YT) / 0.45))
            if t >= SUB:
                done = t >= SUB + 0.6; b_ = 1 + 0.15 * math.sin(math.pi * cl((t - SUB - 0.6) / 0.3))
                put(cv, ("sub", done), sub_pill(done), 585, 1320, ob((t - SUB) / 0.35) * b_, 1)
                onb = t >= SUB + 0.9
                put(cv, ("bell2",), icon("ic_bell", 180), 950, 1320, ob((t - SUB - 0.15) / 0.4) * bump(t, SUB + 0.9, 0.3, 0.2), 1, rot=(16 * math.sin(t * 22) * cl(1 - (t - SUB - 0.9) / 1.2)) if onb else 0)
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
def horns():
    n = int(SR * 3.2); tt = np.arange(n) / SR; out = np.zeros(n)
    for st, f in ((0.0, 440), (0.35, 520), (1.1, 440), (1.45, 520), (2.2, 392)):
        m = (tt >= st) & (tt < st + 0.28); u = tt[m] - st
        out[m] += 0.12 * (np.sign(np.sin(2 * np.pi * f * u)) + 0.5 * np.sign(np.sin(2 * np.pi * f * 1.26 * u))) * np.minimum(1, (0.28 - u) / 0.04)
    return out
def scratch():
    n = int(SR * 0.6); tt = np.arange(n) / SR; x = np.random.RandomState(3).normal(0, 1, n)
    return 0.4 * sfx.lowpass(x, 3000) * np.sin(2 * np.pi * (6 - 8 * tt) * tt) * np.exp(-tt / 0.3)
def glassbreak():
    n = int(SR * 0.9); tt = np.arange(n) / SR; out = np.zeros(n); rnd = np.random.RandomState(7)
    for k in range(14):
        st = int(rnd.uniform(0, 0.25) * SR); f = rnd.uniform(2500, 6000); L = n - st
        out[st:] += 0.06 * np.sin(2 * np.pi * f * tt[:L]) * np.exp(-tt[:L] / rnd.uniform(0.05, 0.2))
    x = rnd.normal(0, 1, n) - sfx.lowpass(rnd.normal(0, 1, n), 2000)
    return out + 0.25 * x * np.exp(-tt / 0.08)
def gulps():
    n = int(SR * 2.6); out = np.zeros(n)
    for k in range(9):
        st = int(SR * k * 0.28); L = 2200
        if st + L < n:
            u = np.arange(L) / SR; out[st:st + L] += 0.25 * np.sin(2 * np.pi * (180 - 600 * u) * u) * np.exp(-u / 0.04)
    return out
def suspense():
    n = int(SR * (D + 2.6)); tt = np.arange(n) / SR
    return 0.07 * np.sin(2 * np.pi * 55 * tt) * (0.6 + 0.4 * np.sin(2 * np.pi * 1.5 * tt)) * np.minimum(1, tt / 0.5) * np.minimum(1, (n / SR - tt) / 0.3)
def camera():
    n = int(SR * 0.25); tt = np.arange(n) / SR; x = np.random.RandomState(2).normal(0, 1, n)
    return 0.35 * x * np.exp(-tt / 0.02) + 0.2 * np.sin(2 * np.pi * 1800 * tt) * np.exp(-tt / 0.05)
sfx.FX.update(thud=sfx.thud, horns=horns, scratch=scratch, glassbreak=glassbreak, gulps=gulps, suspense=suspense, camera=camera)
EVENTS = [(0.05, "horns", 1.0), (0.25, "whoosh", .7), (1.49, "whooshS", .7), (1.9, "ding", .6), (3.3, "whooshD", .7),
          (4.83, "boing", .5), (7.2, "gulps", 1.0), (9.08, "popB", .7), (10.59, "whooshS", .7), (11.7, "camera", .9), (12.3, "camera", .9),
          (12.9, "camera", .9), (13.5, "pop", .6), (14.84, "tick", .8), (15.3, "tick", .8), (16.25, "scratch", 1.0), (17.35, "glassbreak", 1.0),
          (18.47, "boing", .6), (19.84, "whooshD", .7), (20.0, "popB", .8), (21.95, "click", 1.0), (22.0, "chime", .8),
          (23.40, "pop", .7), (28.98, "pop", .7), (33.25, "pop", .7), (39.47, "drum", .7), (40.81, "suspense", 1.0),
          *[(GAP + i, "tick", 1.0) for i in range(5)], (GAP + D, "ding", .7), (GEN, "coin", .9), (COMMENT, "popB", .9),
          (YT, "popB", .8), (T(50.31), "pop", .6), (SUB, "popB", .8), (SUB + 0.6, "click", .9), (SUB + 0.9, "chime", .9)]

def voice_edit():
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "audio/voice.mp3", "-filter_complex",
                    f"[0:a]atrim=0:{GAP},asetpts=N/SR/TB[a];anullsrc=r=44100:cl=mono,atrim=0:{D}[s];[0:a]atrim={GAP},asetpts=N/SR/TB[b];[a][s][b]concat=n=3:v=0:a=1[o]",
                    "-map", "[o]", "-ar", "44100", "-ac", "1", "-b:a", "192k", "audio/voice_edit.mp3"], check=True)

if __name__ == "__main__":
    if len(sys.argv) == 2:
        for tt in map(float, sys.argv[1].split(",")): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    voice_edit()
    render("out/short18_raw.mp4")
    sfx.build(EVENTS, END, "out/Short18_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/short18_raw.mp4", "-i", "audio/voice_edit.mp3",
                    "-i", "out/Short18_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Short18_BrideIce_preview.mp4"], check=True)
