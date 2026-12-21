"""Vertical Short 1080x1920 «سرقة بالقطار» — whodunit (Fusha). Sami's family takes the train to the mountains; in the long
tunnel the train lights go out; when they come out grandpa's bag is gone. Suspects: sleeping man, lady on the phone,
young man «reading the newspaper the whole time». Answer (never shown): the newspaper reader (no light in the tunnel).
Mid-video like call. Backgrounds B53 (station), B56 (hall), B53b (platform), B54 (bridge+tunnel), B55 (carriage).
Run from kit_short/short17:  python3 ../tools/short17.py [t,…]"""
import sys, os, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import short9 as K
from short9 import (W, H, NAVY, WHITE, YEL, RED, cl, ob, oc, ic, io, lerp, bump, img, with_shadow, put,
                    crown, sparkle, plane, like_btn, sub_btn, bell, draw_logo, yt_pill, wash, countdown_img)
from short14 import txt, bubble, actor, stage, spotlight, comment_bar

GAP, D = 42.62, 5.0
def T(x): return x + (D if x > GAP else 0)
GEN, COMMENT, YT, SUB = T(44.20), T(46.32), T(48.16), T(54.80)
END = T(56.1) + 1.4

@functools.lru_cache(None)
def pic(n):
    im = Image.open(f"raw/{n}.jpg").convert("RGB")
    return ImageEnhance.Color(im).enhance(1.05).filter(ImageFilter.UnsharpMask(2, 60, 2))
@functools.lru_cache(None)
def pic_dark(n):
    a = np.asarray(pic(n)).astype(np.float32) * np.array([0.16, 0.18, 0.28]); return Image.fromarray(a.clip(0, 255).astype(np.uint8))
def view(n, z, cx, cy, dark=0.0):
    p = pic(n); hw, hh = W / 2 / z, H / 2 / z
    cx = min(max(cx, hw), p.width - hw); cy = min(max(cy, hh), p.height - hh)
    box = (int(cx - hw), int(cy - hh), int(cx + hw), int(cy + hh))
    v = p.crop(box).resize((W, H), Image.BICUBIC)
    if dark > 0:
        dv = pic_dark(n).crop(box).resize((W, H), Image.BICUBIC); v = Image.blend(v, dv, min(1, dark))
    def S(x, y): return W / 2 + (x - cx) * z, H / 2 + (y - cy) * z
    return v.convert("RGBA"), S
ZV = H / 1344; ZW = H / 756

@functools.lru_cache(None)
def silhouette(name, h):
    im = actor(name, h).copy(); a = im.getchannel("A").point(lambda v: 255 if v > 120 else 0)
    rim = a.filter(ImageFilter.MaxFilter(13))
    out = Image.new("RGBA", im.size, (255, 255, 255, 0)); out.putalpha(rim)
    sil = Image.new("RGBA", im.size, (14, 18, 40, 255)); sil.putalpha(a); out.alpha_composite(sil); return out
@functools.lru_cache(None)
def prop(name, h):
    im = img(name); return with_shadow(im.resize((int(im.width * h / im.height), h), Image.LANCZOS), 6, 6, 0.3, 12)
@functools.lru_cache(None)
def eyes():
    im = Image.new("RGBA", (120, 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for x in (10, 70): d.ellipse((x, 8, x + 40, 42), fill=(255, 255, 255)); d.ellipse((x + 14, 16, x + 30, 34), fill=(20, 20, 30))
    return im
@functools.lru_cache(None)
def ghost_bag():
    im = Image.new("RGBA", (260, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(0, 360, 20):
        d.arc((10, 40, 250, 220), k, k + 11, fill=YEL, width=12)
    for k in range(180, 360, 30): d.arc((80, 0, 180, 90), k, k + 16, fill=YEL, width=12)
    return im
@functools.lru_cache(None)
def heart():
    im = Image.new("RGBA", (90, 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((4, 4, 48, 48), fill=RED, outline=NAVY, width=5); d.ellipse((42, 4, 86, 48), fill=RED, outline=NAVY, width=5)
    d.polygon([(8, 34), (82, 34), (45, 76)], fill=RED); d.line([(8, 34), (45, 76), (82, 34)], fill=NAVY, width=5)
    d.ellipse((16, 12, 30, 24), fill=(255, 160, 160)); return im

PAX = [("p2", 590, 560, 360), ("p3", 755, 560, 340), ("p1", 545, 700, 520), ("p4", 800, 700, 520)]
def passengers(cv, S, t, panic):
    for n, x, y, h in PAX:
        sx, sy = S(x, y); nm = n + ("f" if panic else "")
        sh = 6 * math.sin(t * 40 + x) * cl(1 - (t - 12.61) / 0.8) if panic else 0
        stage(cv, nm, sx + sh, sy, h, 1, rot=(3 * math.sin(t * 25 + x) if panic else 1.5 * math.sin(t * 2 + x)))
@functools.lru_cache(None)
def jid_ring(pose, D=250):
    c = D // 2 + 12; im = Image.new("RGBA", (2 * c, 2 * c), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, 2 * c - 1, 2 * c - 1), fill=NAVY); d.ellipse((8, 8, 2 * c - 9, 2 * c - 9), fill=WHITE)
    d.ellipse((c - D // 2, c - D // 2, c + D // 2, c + D // 2), fill=(230, 70, 60))
    d.ellipse((c - D // 2 + 14, c - D // 2 + 12, c + D // 2 - 14, c - 8), fill=(245, 110, 95))
    p = img(pose); sc = D * 1.3 / p.height; p = p.resize((int(p.width * sc), int(p.height * sc)), Image.LANCZOS)
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); lay.alpha_composite(p, (c - p.width // 2 + (30 if pose == "jid_cane" else 0), c - D // 2 + 6))
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).ellipse((c - D // 2, c - D // 2, c + D // 2, c + D // 2), fill=255)
    lay.putalpha(Image.fromarray((np.asarray(lay.getchannel("A"), np.float32) * np.asarray(m, np.float32) / 255).astype(np.uint8)))
    im.alpha_composite(lay); return with_shadow(im, 8, 8, 0.3, 20)
POSES = [(15.44, "jid_shout"), (18.2, "jid_cross"), (23.42, "jid_cane"), (24.6, "jid_cross"), (27.48, "jid_cane"), (28.7, "jid_cross"),
         (31.45, "jid_cane"), (32.6, "jid_cross"), (36.36, "jid_shout"), (40.0, "jid_cross")]
def angry_jiddo(cv, t):
    if not (15.6 <= t < T(43.2)): return
    k = max(i for i, (a, _) in enumerate(POSES) if a <= t); a, pose = POSES[k]
    pounce = bump(t, a, 0.3, 0.18) if t - a < 0.4 else 1
    sh = 8 * math.sin(t * 50) * cl(1 - (t - a) / 0.5)
    put(cv, ("jr", pose), jid_ring(pose), 900 + sh, 560, ob((t - 15.6) / 0.4) * pounce * (1 - cl((t - T(43.0)) / 0.2)), 1, rot=-6 + 3 * math.sin(t * 3))
    if t - a < 0.8 and pose != "jid_cross":
        put(cv, ("grr",), txt("غرررر!", 54, RED), 900, 720, ob((t - a) / 0.2), 1 - cl((t - a - 0.6) / 0.2), rot=-8)

SUS = [("s_sleep", 210, 560, (70, 120, 210), "الرجل ذو النظّارة"), ("s_phone", 540, 620, (165, 80, 195), "السيّدة"),
       ("s_paper", 870, 560, (230, 120, 40), "الشاب")]
INTRO = [23.42, 27.48, 31.45]
SAY = [(25.09, 28.3, "كنتُ نائماً… طوالَ الطريق!", 0), (28.79, 31.25, "كنتُ أتحدّثُ مع ابنتي\nعلى الهاتف!", 1),
       (32.55, 36.15, "كنتُ أقرأُ الجريدة…\nولم أرفعْ عينيَّ عنها لحظة!", 2)]
TITLES = [(0.00, 3.40, "أرسِلْ هذا الفيديو", 92, WHITE, 250), (1.50, 3.40, "لأذكى صديقٍ لديك!", 108, YEL, 375),
          (3.76, 7.20, "سافرت عائلة سامي بالقطار…", 80, WHITE, 250), (6.18, 7.20, "إلى الجبال!", 116, YEL, 375),
          (7.36, 8.75, "وفي النفق الطويل…", 92, WHITE, 250), (8.80, 10.60, "انطفأت الأضواء!", 112, RED, 375),
          (10.80, 12.45, "وعندما خرجوا إلى النور…", 82, WHITE, 250), (13.75, 15.30, "حقيبتي سُرِقت!", 116, RED, 640),
          (15.44, 18.10, "وفي القطار…", 96, WHITE, 250), (16.47, 18.10, "ثلاثةُ مشتبهين!", 108, YEL, 375),
          (18.24, 23.20, "قبل أن نسمعهم…", 90, WHITE, 250), (21.11, 23.20, "كم محقّقاً معنا؟", 100, YEL, 375),
          (36.36, 40.00, "أحدُهم كذب!", 108, WHITE, 230), (37.73, 40.00, "مَن الكاذب؟ ومَن السارق؟", 80, YEL, 350),
          (40.10, GAP + D, "فكّرْ جيداً…", 100, WHITE, 230), (41.22, GAP + D, "معك خمسُ ثوانٍ!", 100, YEL, 350),
          (T(42.98), T(46.10), "إن عرفت الجواب…", 92, WHITE, 300), (GEN, T(46.10), "فأنت محقّقٌ عبقري!", 100, YEL, 430),
          (YT, T(52.97), "تابعونا على يوتيوب!", 92, WHITE, 300), (T(53.18), END, "إذا أعجبك التحدي… اشترك!", 80, YEL, 300)]

def fade_black(cv, t, a, b):
    """black fade-out ending at a, fade-in starting at a, lasting b"""
    if a - 0.22 <= t < a: cv.alpha_composite(wash((8, 10, 24), int(255 * cl((t - a + 0.22) / 0.22))))
    if a <= t < a + b: cv.alpha_composite(wash((8, 10, 24), int(255 * (1 - cl((t - a) / b)))))

def frame(t):
    if t < 3.70:                                                    # station outside (hook)
        k = io(t / 3.7); cv, S = view("B53", ZV * lerp(1.0, 1.18, k), 378, lerp(560, 760, k))
        p_ = oc((t - 0.25) / 0.7); q = ic((t - 1.5) / 0.5)
        if t >= 0.25: put(cv, ("plane",), plane(), lerp(1000, 640, p_) + 600 * q, lerp(1250, 720, p_) - 700 * q, 0.75, 1, rot=10)
        put(cv, ("crown0",), crown(), 960, 300, 0.42 * ob((t - 1.7) / 0.4), 1 - cl((t - 3.2) / 0.2), rot=-22 + 4 * math.sin(t * 5))
        fade_black(cv, t, 3.70, 0.0)
    elif t < 5.95:                                                  # inside the hall: the family walks
        k = io((t - 3.7) / 2.25); cv, S = view("B56", ZV * 1.05, lerp(330, 430, k), 760)
        fam = [("dad", 640), ("mom", 610), ("sami", 470), ("lulu", 400), ("jiddo_box", 560)]
        for i, (n, h) in enumerate(fam):
            x = lerp(-150 - i * 170, 1150 - i * 190, (t - 3.7) / 2.6) ; bob = abs(math.sin(t * 9 + i)) * 10
            stage(cv, n, x, 1880 - bob, h, 1, rot=2 * math.sin(t * 9 + i))
            if n == "jiddo_box": put(cv, ("bagJ",), prop("bag", 150), x + 120, 1880 - bob - 150, 1, 1)
        if t < 3.95: cv.alpha_composite(wash((8, 10, 24), int(255 * (1 - cl((t - 3.7) / 0.25)))))
    elif t < 7.36:                                                  # platform: the family boards
        cv, S = view("B53b", ZV, 378, 672)
        for i, (n, h, x0) in enumerate([("sami", 300, 240), ("lulu", 250, 120), ("dad", 380, 380)]):
            x, y = S(x0 + 260 * cl((t - 6.2) / 1.1), 1010)
            stage(cv, n, x, y, h, 1 - cl((t - 7.0) / 0.3), rot=2 * math.sin(t * 9 + i), sc=ob((t - 5.95 - 0.12 * i) / 0.35))
        put(cv, ("toot",), txt("توووت!", 90, YEL), 760, 1200, ob((t - 6.4) / 0.25), 1 - cl((t - 7.2) / 0.2), rot=-8)
    elif t < 8.80:                                                  # bridge → tunnel
        u = io((t - 7.36) / 1.44); z = ZW * lerp(1.0, 2.6, u ** 1.6)
        cv, S = view("B54", z, lerp(420, 1188, u), lerp(420, 395, u))
        if t > 8.55: cv.alpha_composite(wash((8, 10, 24), int(255 * cl((t - 8.55) / 0.25))))
    elif t < 15.44:                                                 # carriage: lights out, lights on, bag gone
        lights = 1.0
        if t < 10.6:
            u = t - 8.8; lights = (1.0 if int(u * 12) % 2 else 0.2) if u < 0.7 else 0.0
        elif t < 10.95: lights = cl((t - 10.6) / 0.35)
        cx = 672 if t < 14.0 else lerp(672, 330, io((t - 14.0) / 0.5))
        cv, S = view("B55", ZW, cx, 378)
        passengers(cv, S, t, t >= 12.61)
        if lights < 1: cv.alpha_composite(wash((6, 8, 22), int(235 * (1 - lights))))
        if lights < 0.05 and 9.4 <= t < 10.6:
            for k, (ex, ey) in enumerate([(300, 1150), (700, 1050), (520, 1350)]):
                if t > 9.4 + 0.25 * k: put(cv, ("eyes",), eyes(), ex, ey, 1, 0.9 if int(t * 3 + k) % 4 else 0.0)
            put(cv, ("steps",), txt("تك… تك… تك…", 70, (180, 190, 220)), 540, 1600, ob((t - 9.6) / 0.3), 1)
        if t >= 12.38:
            stage(cv, "jiddo_box", 300 if t < 14.0 else lerp(300, 760, io((t - 14.0) / 0.5)), 1890, 760, 1, rot=4 * math.sin(t * 22) * cl(1 - (t - 12.6) / 1.0), sc=ob((t - 12.38) / 0.3))
            put(cv, ("ex",), txt("!", 160, YEL), 560, 980, ob((t - 12.6) / 0.3), 1, rot=12)
        if t >= 13.75:
            rx, ry = S(250, 150)
            put(cv, ("gb",), ghost_bag(), rx, ry + 60, 0.9 * ob((t - 13.8) / 0.3), 0.6 + 0.4 * math.sin(t * 8))
            put(cv, ("gq",), txt("؟", 140, YEL), rx + 170, ry + 70, ob((t - 14.0) / 0.3), 1, rot=10)
    else:                                                           # suspects in the dark carriage
        cv, S = view("B55", ZW, 672, 378, dark=0.55 * cl((t - 15.44) / 0.16))
        lit = [i for i, a in enumerate(INTRO) if t >= a]
        if t >= 36.36: lit = [0, 1, 2]
        cur = max(lit) if lit and t < 36.36 else None
        if lit and t < T(48.2):
            xs = [(SUS[i][1], 360 if cur == i else 290) for i in lit]
            if 36.36 <= t < GAP + D: xs = [(540 + 330 * math.sin(t * 2.2), 330)] + [(SUS[i][1], 230) for i in range(3)]
            spotlight(cv, xs, 0.9)
        for i, (n, x, h, col, nm) in enumerate(SUS):
            if t >= YT: break
            if i in lit:
                talk = any(s0 <= t < s1 and k == i for s0, s1, _, k in SAY)
                dim = cur is not None and cur != i
                stage(cv, n, x, 1880, h, 0.55 if dim else 1, rot=(2.5 * math.sin(t * 14) if talk else 0), sc=ob((t - INTRO[i]) / 0.4) if t < INTRO[i] + 0.4 else 1)
                put(cv, ("nm", i), txt(nm, 50, col if not dim else (150, 155, 175), weight="black"), x, 1880 - h - 40, ob((t - INTRO[i] - 0.1) / 0.35), 1)
            elif t < INTRO[i]:
                sil = silhouette(n, h); put(cv, ("sil", n), sil, x, 1880 - h / 2, ob((t - 16.47 - 0.12 * i) / 0.35) if t >= 16.47 else 0, 1)
                if t >= 16.6: put(cv, ("sq", i), txt("؟", 120, YEL), x, 1880 - h - 50 + 10 * math.sin(t * 5 + i), ob((t - 16.8 - 0.12 * i) / 0.3), 1)
            if 36.36 <= t < T(42.98):
                put(cv, ("q", i), txt("؟", 140, YEL), x + 80, 1880 - h - 120 + 15 * math.sin(t * 5 + i), ob((t - 36.5 - 0.15 * i) / 0.3), 1 - cl((t - T(42.8)) / 0.2), rot=10 * math.sin(t * 3 + i))
        angry_jiddo(cv, t)
        for s0, s1, text, k in SAY:
            if s0 <= t < s1 + 0.2: put(cv, ("say", k), bubble(text, SUS[k][3], 62), 540, 820, ob((t - s0) / 0.3), 1 - cl((t - s1) / 0.2))
        if 18.24 <= t < 23.3:                                       # like call
            o = 1 - cl((t - 23.05) / 0.25); on = t >= 19.95
            put(cv, ("likeM", on), like_btn(on), 540, 820, 1.6 * ob((t - 18.4) / 0.4) * bump(t, 19.95, 0.35, 0.25), o)
            if on:
                for k in range(10):
                    ph = ((t - 19.95) * 0.9 + k / 10) % 1
                    put(cv, ("ht",), heart(), 540 + 260 * math.sin(k * 2.4 + t), 760 - 600 * ph, 0.8 + 0.3 * math.sin(k), (1 - ph) * o)
        if 40.10 <= t < GAP + D + 0.2:
            rem = max(0.0, GAP + D - max(t, GAP)); n = min(5, math.ceil(rem - 1e-6)) if t >= GAP else 5
            put(cv, ("cd", n, int(round(rem / D * 60))), countdown_img(n, int(round(rem / D * 60))), 540, 760,
                ob((t - 40.10) / 0.4) * (bump(t, GAP + D - n, 0.25, 0.1) if GAP <= t < GAP + D else 1), 1 - cl((t - GAP - D) / 0.2))
        if GEN <= t < COMMENT + 0.2:
            put(cv, ("crown",), crown(), 540, 700, 0.9 * ob((t - GEN) / 0.4) * (1 - ic((t - COMMENT) / 0.25)), 1, rot=4 * math.sin(t * 4))
            for i in range(8):
                a = i * 0.785 + t * 1.5
                put(cv, ("spk2",), sparkle(), 540 + math.cos(a) * 260, 700 + math.sin(a) * 180, 0.5 * ob((t - GEN - 0.04 * i) / 0.3), 1 - cl((t - COMMENT) / 0.2))
        if COMMENT <= t < YT + 0.3:
            put(cv, ("cbar",), comment_bar(), 540, 640 + 6 * math.sin(t * 3), ob((t - COMMENT) / 0.4) * 0.92, 1 - cl((t - YT) / 0.3))
        if t >= YT:
            cv.alpha_composite(wash((12, 20, 48), int(150 * cl((t - YT) / 0.4))))
            draw_logo(cv, t, YT, 540, 700)
            put(cv, ("ytp",), yt_pill(), 540, 1010, ob((t - YT - 0.5) / 0.4) * bump(t, T(49.83), 0.3, 0.08), 1)
            stage(cv, "tops_point", 200, 1900, 620, 1, sc=ob((t - YT) / 0.45))
            if t >= SUB:
                done = t >= SUB + 0.6; b_ = 1 + 0.15 * math.sin(math.pi * cl((t - SUB - 0.6) / 0.3))
                put(cv, ("sub", done), sub_btn(done), 640, 1320, ob((t - SUB) / 0.35) * b_, 1)
                onb = t >= SUB + 0.9
                put(cv, ("bell2", onb), bell(onb), 935, 1315, 0.6 * ob((t - SUB) / 0.4), 1, rot=(14 * math.sin(t * 22) * cl(1 - (t - SUB - 0.9) / 1.2)) if onb else 0)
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
def train_horn():
    n = int(SR * 1.1); tt = np.arange(n) / SR
    x = sum(np.sign(np.sin(2 * np.pi * f * tt)) for f in (311, 370, 466)) / 3
    return 0.18 * sfx.lowpass(x, 2500) * np.minimum(1, tt / 0.05) * np.minimum(1, (1.1 - tt) / 0.2)
def rumble():
    n = int(SR * 1.6); tt = np.arange(n) / SR; x = sfx.lowpass(np.random.RandomState(4).normal(0, 1, n), 300)
    return 0.4 * x / (np.abs(x).max() + 1e-9) * (0.6 + 0.4 * (np.sin(2 * np.pi * 6 * tt) > 0)) * np.minimum(1, tt / 0.3) * np.minimum(1, (1.6 - tt) / 0.3)
def powerdown():
    n = int(SR * 0.9); tt = np.arange(n) / SR
    return 0.3 * np.sin(2 * np.pi * np.cumsum(220 * np.exp(-tt * 3)) / SR) * np.exp(-tt / 0.4)
def tiptoe():
    n = int(SR * 1.4); out = np.zeros(n)
    for k in range(7):
        st = int(SR * k * 0.2); L = 300
        if st + L < n: out[st:st + L] += 0.12 * np.sin(2 * np.pi * 900 * np.arange(L) / SR) * np.exp(-np.arange(L) / 50)
    return out
def suspense():
    n = int(SR * (D + 2.6)); tt = np.arange(n) / SR
    return 0.07 * np.sin(2 * np.pi * 55 * tt) * (0.6 + 0.4 * np.sin(2 * np.pi * 1.5 * tt)) * np.minimum(1, tt / 0.5) * np.minimum(1, (n / SR - tt) / 0.3)
sfx.FX.update(thud=sfx.thud, train_horn=train_horn, rumble=rumble, powerdown=powerdown, tiptoe=tiptoe, suspense=suspense)
EVENTS = [(0.10, "pop", .9), (0.25, "whoosh", .7), (1.50, "whooshS", .7), (1.9, "ding", .6), (3.6, "whooshD", .7),
          (6.4, "train_horn", 1.0), (7.36, "rumble", 1.0), (8.8, "click", 1.0), (8.85, "powerdown", 1.0), (9.5, "tiptoe", 1.0),
          (10.6, "click", .9), (12.38, "boing", .8), (12.6, "popB", .8), (12.61, "whooshD", .8), (12.65, "boing", .6), (13.8, "drum", .6), (15.6, "popB", .7), (16.47, "whooshD", .7),
          (18.4, "popB", .8), (19.95, "click", 1.0), (20.0, "chime", .8), (23.42, "pop", .7), (27.48, "pop", .7), (31.45, "pop", .7),
          (36.36, "drum", .7), (40.10, "suspense", 1.0), *[(GAP + i, "tick", 1.0) for i in range(5)], (GAP + D, "ding", .7),
          (GEN, "coin", .9), (COMMENT, "popB", .9), (YT, "popB", .8), (T(49.83), "pop", .6),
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
    render("out/short17_raw.mp4")
    sfx.build(EVENTS, END, "out/Short17_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/short17_raw.mp4", "-i", "audio/voice_edit.mp3",
                    "-i", "out/Short17_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Short17_TrainTheft_preview.mp4"], check=True)
