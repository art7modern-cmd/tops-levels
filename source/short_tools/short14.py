"""Vertical Short 1080x1920 «مين سرق ساعة جدّو؟» — mystery in the same building as the elevator short (Fusha, light diacritics).
8 pm: the power goes out in the whole building (windows go dark, candles), grandpa's gold watch is stolen on floor 10.
Suspects: Abu Saeed (from the elevator short: «I was climbing the stairs… as usual!»), the sleepy neighbour, the pizza
delivery man («I was in the lift…»). One of them lies — who? Answer (never shown): the delivery man (no power → no lift).
Ending as the elevator short: genius crown, comment bar, logo, «puzzles for you and your family», like + subscribe.
Run from kit_short/short14:  python3 ../tools/short14.py [t1,t2,...]"""
import sys, os, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import short9 as K
from short9 import (W, H, NAVY, WHITE, YEL, RED, cl, ob, oc, ic, io, lerp, bump, img, with_shadow, put, paste_clip,
                    crown, sparkle, plane, like_btn, sub_btn, bell, draw_logo, yt_pill, wash, countdown_img, ar,
                    FY, BW, BH, BUP, SHAFT_X, CAB_W, CAB_H, building, floor_tag, cabin_img, cabin_doors)
import omnes as OM

@functools.lru_cache(None)
def txt(text, size, fill=WHITE, shadow=True, weight=None):
    weight = weight or ("bold" if fill == WHITE else "black")
    l = OM.line(text, size, fill, weight)
    im = Image.new("RGBA", (l.width + 60, l.height + 40), (0, 0, 0, 0)); im.alpha_composite(l, (30, 20))
    return with_shadow(im, 9, 9, 0.22, 30) if shadow else im

GAP, D = 32.45, 5.0
def T(x): return x + (D if x > GAP else 0)
OUT = 5.61                                     # the power cut
GEN, COMMENT, YT = T(33.84), T(35.32), T(37.20)
LIKE = T(43.76); SUB = LIKE + 0.9
END = T(45.70) + 1.3

@functools.lru_cache(None)
def dark_building():
    b = building().convert("RGB")
    a = np.asarray(b).astype(np.float32) * np.array([0.30, 0.33, 0.48]); return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA")
CANDLES = [(10, 205), (9, 150), (8, 250), (7, 190), (6, 120), (5, 240), (4, 170), (3, 210), (2, 140), (1, 260)]
def bview(t, z, cx, cy, dark):
    hw, hh = W / 2 / z, H / 2 / z
    cx = min(max(cx, hw), BW - hw) if 2 * hw < BW else BW / 2
    cy = min(max(cy, hh), BH - hh) if 2 * hh < BH else BH / 2
    box = tuple(int(round(v * BUP)) for v in (cx - hw, cy - hh, cx + hw, cy + hh))
    v = building().crop(box).resize((W, H), Image.BICUBIC)
    if dark > 0:
        dv = dark_building().crop(box).resize((W, H), Image.BICUBIC)
        v = Image.blend(v, dv, dark) if dark < 1 else dv
    def S(px, py): return W / 2 + (px - cx) * z, H / 2 + (py - cy) * z
    for f in range(11):
        x, y = S(104, (FY[f] + FY.get(f + 1, 190)) / 2) if f < 10 else S(104, (FY[10] + 190) / 2)
        put(v, ("ftag", f), floor_tag(f), x, y, 0.34 * z / 1.43, 1)
    zk = int(round(z * 100)); x0, y0 = S(SHAFT_X - CAB_W / 2, FY[0] - CAB_H)
    paste_clip(v, cabin_img(0, zk), int(x0), int(y0)); paste_clip(v, cabin_doors(z, 0), int(x0), int(y0))
    if dark > 0.5:                                       # candle light in the windows
        for i, (f, x) in enumerate(CANDLES):
            sx, sy = S(x, FY[f] - 28); fl = 0.85 + 0.15 * math.sin(t * 11 + i * 2.3)
            put(v, ("glow",), glow(), sx, sy, z / 1.43 * fl, (dark - 0.5) * 2 * 0.9)
            put(v, ("cand",), img("candle"), sx, sy + 6 * z / 1.43, 0.11 * z / 1.43, (dark - 0.5) * 2)
    return v, S
@functools.lru_cache(None)
def glow():
    im = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for r in range(100, 0, -4): d.ellipse((110 - r, 110 - r, 110 + r, 110 + r), fill=(255, 190, 90, int(70 * (1 - r / 100) ** 1.5)))
    return im

def cam(t):
    if t < 3.5: return 1.43, BW / 2, BH / 2
    if t < 8.4: k = io((t - 3.5) / 1.5); return lerp(1.43, 1.55, k), BW / 2, lerp(BH / 2, 700, k)
    k = io((t - 8.45) / 0.9); return lerp(1.55, 3.2, k), lerp(BW / 2, 250, k), lerp(700, FY[10] - 60, k)
def darkness(t):
    if t < OUT: return 0.0
    u = t - OUT
    if u < 0.5: return 1.0 if int(u * 14) % 2 else 0.0          # flicker
    return 1.0

@functools.lru_cache(None)
def bubble(text, col, size=62):
    ls = [txt(x, size, WHITE, shadow=False) for x in text.split("\n")]
    tw = max(l.width for l in ls); th = sum(l.height for l in ls) - 30 * (len(ls) - 1)
    t = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); y = 0
    for l in ls: t.alpha_composite(l, ((tw - l.width) // 2, y)); y += l.height - 30
    w, h = t.width + 40, t.height + 24
    im = Image.new("RGBA", (w + 20, h + 56), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    tx = w // 2; tip = (tx, h + 48)
    d.polygon([(tx - 30, h - 14), (tx + 30, h - 14), tip], fill=NAVY)
    d.rounded_rectangle((4, 4, w - 4, h - 4), radius=38, fill=NAVY)
    d.polygon([(tx - 20, h - 16), (tx + 20, h - 16), (tip[0], tip[1] - 14)], fill=col)
    d.rounded_rectangle((12, 12, w - 12, h - 12), radius=30, fill=col)
    d.rounded_rectangle((20, 18, w - 20, h // 2 - 2), radius=24, fill=tuple(min(255, c + 30) for c in col))
    im.alpha_composite(t, (20, 12)); return with_shadow(im, 9, 9, 0.25, 24)
@functools.lru_cache(None)
def actor(name, h):
    im = img(name); s = h / im.height
    return with_shadow(im.resize((int(im.width * s), h), Image.LANCZOS), 8, 8, 0.3, 18)
@functools.lru_cache(None)
def actor_dim(name, h):
    im = actor(name, h).copy(); a = im.getchannel("A")
    im = Image.fromarray((np.asarray(im.convert("RGB")).astype(np.float32) * np.array([0.42, 0.45, 0.6])).astype(np.uint8)).convert("RGBA"); im.putalpha(a)
    return im
def stage(cv, name, x, feet, h, a=1.0, rot=0.0, sc=1.0, dim=False):
    im = actor_dim(name, h) if dim else actor(name, h)
    put(cv, ("A", name, h, dim), im, x, feet - im.height / 2 * sc, sc, a, rot=rot)
def spotlight(cv, xs, strength):
    """dark room with soft light circles at the given screen x positions"""
    m = Image.new("L", (W // 4, H // 4), int(205 * strength)); d = ImageDraw.Draw(m)
    for x, r in xs:
        d.ellipse((x / 4 - r / 4, (1560 - 1.25 * r) / 4, x / 4 + r / 4, (1560 + 0.95 * r) / 4), fill=0)
    m = m.filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.BILINEAR)
    lay = Image.new("RGBA", (W, H), (8, 12, 30, 255)); lay.putalpha(m); cv.alpha_composite(lay)
@functools.lru_cache(None)
def clock8():
    im = Image.new("RGBA", (260, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((6, 6, 254, 254), fill=NAVY); d.ellipse((20, 20, 240, 240), fill=WHITE)
    for i in range(12):
        a = i * math.pi / 6; d.line([(130 + 95 * math.cos(a), 130 + 95 * math.sin(a)), (130 + 108 * math.cos(a), 130 + 108 * math.sin(a))], fill=NAVY, width=7)
    a = math.radians(8 * 30 - 90); d.line([(130, 130), (130 + 58 * math.cos(a), 130 + 58 * math.sin(a))], fill=NAVY, width=14)
    d.line([(130, 130), (130, 42)], fill=RED, width=9); d.ellipse((116, 116, 144, 144), fill=NAVY)
    return with_shadow(im)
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

SUS = [("abu", 220, 560, (60, 130, 220)), ("neighbor_w", 540, 600, (170, 90, 200)), ("delivery", 860, 620, (215, 55, 50))]
SAY = [(15.27, 17.30, "كنتُ أصعدُ الدرج… كالعادة!", 0), (18.70, 21.50, "كنتُ نائمة…\nفلا شيءَ أفعله في العتمة!", 1),
       (23.34, 26.70, "كنتُ في المصعد…\nأوصلُ البيتزا للطابق العاشر!", 2)]
INTRO = [(14.06, 0, "أبو سعيد"), (17.50, 1, "الجارة"), (21.75, 2, "عامل التوصيل")]
TITLES = [(0.00, 3.35, "أرسِلْ هذا الفيديو", 92, WHITE, 250), (1.72, 3.35, "لأذكى صديقٍ لديك!", 108, YEL, 375),
          (3.66, 5.55, "الساعة الثامنة مساءً…", 92, WHITE, 250), (5.61, 8.40, "انقطعت الكهرباء!", 112, RED, 250),
          (8.54, 12.70, "سُرِقت ساعةُ جدّو الذهبية!", 84, YEL, 250), (10.67, 12.70, "من الطابق العاشر!", 92, WHITE, 375),
          (12.98, 14.00, "وفي التحقيق…", 110, YEL, 300),
          (26.93, 29.60, "واحدٌ منهم يكذب!", 104, YEL, 250), (28.70, 29.60, "فمَن هو؟", 110, WHITE, 375),
          (29.68, GAP + D, "فكّرْ جيداً…", 100, WHITE, 250), (30.86, GAP + D, "معك خمسُ ثوانٍ!", 100, YEL, 375),
          (T(32.64), T(35.20), "إن عرفت الجواب…", 92, WHITE, 300), (T(33.84), T(35.20), "فأنت عبقري!", 124, YEL, 430),
          (YT, T(41.95), "تابعونا على يوتيوب!", 92, WHITE, 300), (T(42.15), END, "إذا أعجبك التحدي…", 88, YEL, 300)]

def frame(t):
    if t < 12.98:                                              # ---------------- building
        z, cx, cy = cam(t); cv, S = bview(t, z, cx, cy, darkness(t))
        if t < 3.3:
            p_ = oc((t - 0.25) / 0.7); q = ic((t - 1.6) / 0.5)
            if t >= 0.25: put(cv, ("plane",), plane(), lerp(1000, 640, p_) + 600 * q, lerp(1250, 720, p_) - 700 * q, 0.75, 1, rot=10)
            put(cv, ("crown0",), crown(), 960, 300, 0.42 * ob((t - 1.8) / 0.4), 1 - cl((t - 3.1) / 0.2), rot=-22 + 4 * math.sin(t * 5))
        if 3.66 <= t < 5.7:
            put(cv, ("clk",), clock8(), 540, 1500, ob((t - 3.66) / 0.4), 1 - cl((t - 5.5) / 0.2))
        if OUT <= t < 6.4:
            put(cv, ("tk",), txt("تَك!", 120, WHITE), 540, 1450, ob((t - OUT) / 0.2), 1 - cl((t - 6.1) / 0.3), rot=-8)
        if 8.6 <= t < 12.98:                                   # floor 10: the thief, then grandpa with the empty box
            u = cl((t - 8.9) / 1.6); x, y = S(lerp(90, 330, u), FY[10])
            if t < 10.6:
                im = img("thief"); s = 88 * z / im.height
                put(cv, ("thief", round(z, 2)), with_shadow(im, 4, 4, 0.3, 8), x, y - im.height * s / 2 - abs(math.sin(t * 10)) * 4, s, (1 - cl((t - 10.3) / 0.3)) * cl((t - 8.6) / 0.3))
            if t >= 10.5:
                gx, gy = S(200, FY[10]); im = img("jiddo_box"); s = 90 * z / im.height
                put(cv, ("jid", round(z, 2)), with_shadow(im, 4, 4, 0.3, 8), gx, gy - im.height * s / 2, s * ob((t - 10.5) / 0.35), 1, rot=3 * math.sin(t * 18) * cl((t - 11.0) / 0.2))
                put(cv, ("ex",), txt("!", 120, YEL), gx + 70, gy - 75 * z, ob((t - 11.0) / 0.3), 1, rot=10)
        if t > 12.7: cv.alpha_composite(wash((8, 12, 30), int(255 * cl((t - 12.7) / 0.28))))
    else:                                                      # ---------------- investigation
        cv, _ = bview(t, 1.43, BW / 2, 1100, 1.0)
        lit = []
        for a, i, _n in INTRO:
            if t >= a: lit.append(i)
        if t >= 26.93: lit = [0, 1, 2]
        cur = max([i for a, i, _ in INTRO if t >= a], default=None) if t < 26.93 else None
        xs = []
        for i in lit:
            x = SUS[i][1]; r = 360 if (cur == i) else 300; xs.append((x, r))
        sweep = (26.93 <= t < GAP + D)
        if sweep:
            xs = [(540 + 330 * math.sin(t * 2.2), 330)] + [(SUS[i][1], 220) for i in range(3)]
        spotlight(cv, xs, 1.0 if t > 13.3 else cl((t - 12.98) / 0.3))
        for i, (n, x, h, col) in enumerate(SUS):
            if i not in lit: continue
            a = [a for a, j, _ in INTRO if j == i][0]
            dim = 1.0 if (cur is None or cur == i) else 0.55
            talk = any(s0 <= t < s1 and k == i for s0, s1, _, k in SAY)
            stage(cv, n, x, 1880, h, 1, rot=(2.5 * math.sin(t * 14) if talk else 0), sc=ob((t - a) / 0.4), dim=dim < 0.9)
            put(cv, ("nm", i), txt(_n_of(i), 54, col if dim > 0.9 else (170, 170, 190), weight="black"), x, 1880 - h - 40, ob((t - a - 0.1) / 0.35), dim)
            if 26.93 <= t < T(32.64):
                put(cv, ("q", i), txt("؟", 150, YEL), x + 90, 1880 - h - 120 + 15 * math.sin(t * 5 + i), ob((t - 27.0 - 0.15 * i) / 0.3), 1 - cl((t - T(32.5)) / 0.2), rot=10 * math.sin(t * 3 + i))
        for s0, s1, text, k in SAY:
            if s0 <= t < s1 + 0.2:
                put(cv, ("say", k), bubble(text, SUS[k][3], 64), 540, 780, ob((t - s0) / 0.3), 1 - cl((t - s1) / 0.2))
        if 29.68 <= t < GAP + D + 0.2:
            rem = max(0.0, GAP + D - max(t, GAP)); n = min(5, math.ceil(rem - 1e-6)) if t >= GAP else 5
            put(cv, ("cd", n, int(round(rem / D * 60))), countdown_img(n, int(round(rem / D * 60))), 540, 760,
                ob((t - 29.68) / 0.4) * (bump(t, GAP + D - n, 0.25, 0.1) if GAP <= t < GAP + D else 1), 1 - cl((t - GAP - D) / 0.2))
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
            put(cv, ("ytp",), yt_pill(), 540, 1010, ob((t - YT - 0.5) / 0.4) * bump(t, T(38.9), 0.3, 0.08), 1)
            if t >= T(42.15):
                on = t >= LIKE + 0.3
                put(cv, ("like", on), like_btn(on), 700, 1240, ob((t - T(42.15)) / 0.35) * bump(t, LIKE + 0.3, 0.3, 0.18), 1)
            if t >= SUB:
                done = t >= SUB + 0.6; b_ = 1 + 0.15 * math.sin(math.pi * cl((t - SUB - 0.6) / 0.3))
                put(cv, ("sub", done), sub_btn(done), 640, 1440, ob((t - SUB) / 0.35) * b_, 1)
                onb = t >= SUB + 0.9
                put(cv, ("bell", onb), bell(onb), 935, 1435, 0.6 * ob((t - SUB) / 0.4), 1, rot=(14 * math.sin(t * 22) * cl(1 - (t - SUB - 0.9) / 1.2)) if onb else 0)
    for a, b, text, size, fill, y in TITLES:
        if a <= t <= b + 0.2:
            put(cv, ("T", text, size, fill), txt(text, size, fill), 540, y, ob((t - a) / 0.35), 1 - cl((t - b) / 0.2))
    return cv
def _n_of(i): return [n for _, j, n in INTRO if j == i][0]

def render(path):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-color_primaries", "bt709",
           "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(round(END * 30))): p.stdin.write(frame(i / 30).convert("RGB").tobytes())
    p.stdin.close(); p.wait()

sfx = K.sfx; SR = sfx.SR
def powerdown():
    n = int(SR * 0.9); tt = np.arange(n) / SR
    return 0.3 * np.sin(2 * np.pi * np.cumsum(220 * np.exp(-tt * 3)) / SR) * np.exp(-tt / 0.4)
def tiptoe():
    n = int(SR * 1.6); out = np.zeros(n)
    for k in range(8):
        st = int(SR * k * 0.2); L = 300
        if st + L < n: out[st:st + L] += 0.12 * np.sin(2 * np.pi * 900 * np.arange(L) / SR) * np.exp(-np.arange(L) / 50)
    return out
def suspense():
    n = int(SR * (D + 2.8)); tt = np.arange(n) / SR
    return 0.07 * np.sin(2 * np.pi * 55 * tt) * (0.6 + 0.4 * np.sin(2 * np.pi * 1.5 * tt)) * np.minimum(1, tt / 0.5) * np.minimum(1, (n / SR - tt) / 0.3)
sfx.FX.update(thud=sfx.thud, powerdown=powerdown, tiptoe=tiptoe, suspense=suspense)
EVENTS = [(0.10, "pop", .9), (0.25, "whoosh", .7), (1.72, "whooshS", .7), (1.9, "ding", .6), (3.66, "tick", .8),
          (OUT, "click", 1.0), (OUT + 0.05, "powerdown", 1.0), (8.6, "tiptoe", 1.0), (10.5, "boing", .7), (11.0, "popB", .8),
          (12.9, "whooshD", .8), (14.06, "pop", .7), (17.50, "pop", .7), (21.75, "pop", .7),
          (26.93, "drum", .7), (29.68, "suspense", 1.0), *[(GAP + i, "tick", 1.0) for i in range(5)], (GAP + D, "ding", .7),
          (GEN, "coin", .9), (COMMENT, "popB", .9), (YT, "popB", .8), (T(38.9), "pop", .6), (T(42.15), "pop", .7),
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
    render("out/short14_raw.mp4")
    sfx.build(EVENTS, END, "out/Short14_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/short14_raw.mp4", "-i", "audio/voice_edit.mp3",
                    "-i", "out/Short14_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Short14_WatchTheft_preview.mp4"], check=True)
