"""Vertical Short 1080x1920 «أوقف الشاشة… وحُلّ لغزك!» — 20 riddle cards spin fast; the viewer pauses and solves the one he got.
Voice (short, no ending lines): hook, «20 cards», «pause and solve», 3-2-1 go, [SPIN inserted], «write your card number and answer».
Ending (logo, YouTube pill, like, subscribe) is on screen only.  Helpers reused from short9.
Run from kit_short/short11:  python3 ../tools/short11.py [t1,t2,...]"""
import sys, os, math, subprocess, functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import short9 as K
from short9 import (W, H, NAVY, WHITE, YEL, RED, cl, ob, oc, ic, io, lerp, bump, img, with_shadow, font, txt, put,
                    paste_clip, crown, sparkle, like_btn, sub_btn, bell, draw_logo, yt_pill, wash, AR, ar)

import omnes as OM
@functools.lru_cache(None)
def txt(text, size, fill=WHITE, pill=None, padx=30, pady=20, outline=NAVY, shadow=True, weight=None):
    """on-screen text: coloured (key) lines in Omnes Black, white lead-in lines in Omnes Bold, navy stroke"""
    weight = weight or ("bold" if fill == WHITE else "black")
    l = OM.line(text, size, fill, weight)
    im = Image.new("RGBA", (l.width + 2 * padx, l.height + 2 * pady), (0, 0, 0, 0)); im.alpha_composite(l, (padx, pady))
    return with_shadow(im, 9, 9, 0.22, 30) if shadow else im
def tline(d_im, text, size, fill, cx, cy, stroke=0, sfill=NAVY, weight="bold"):
    l = OM.line(text, size, fill, weight, stroke, sfill); d_im.alpha_composite(l, (int(cx - l.width / 2), int(cy - l.height / 2)))

GAP, SPIN = 13.20, 12.0
def T(x): return x + (SPIN if x > GAP else 0.0)
SP0, SP1 = GAP, GAP + SPIN
END = T(16.30) + 7.6

RIDDLES = ["كلّما أخذتَ منه… كَبُر!", "له أسنانٌ ولا يأكل… ويمرّ على شعرك كلّ صباح",
           "تراه في الليل ثلاثَ مرّات… وفي النهار مرّةً واحدة", "أختُ خالك… وليست خالتك!",
           "يمشي بلا قدمين… ويبكي بلا عينين", "أيُّ شهرٍ فيه ٢٨ يوماً؟",
           "له عينٌ واحدة… ولا يرى شيئاً", "شيءٌ لك… لكنّ غيرك يستعمله أكثر منك!",
           "يُكسَر قبل أن تستعمله", "أبو سامي له ٤ أولاد: واحد، اثنان، ثلاثة… فما اسم الرابع؟",
           "له أوراقٌ وليس شجرة… وله جِلدٌ وليس حيواناً", "ماذا يوجد في وسط كلمة مكّة؟",
           "يجري ولا يمشي… وله فمٌ ولا يتكلّم", "كم مرّةً تستطيع أن تطرح ٥ من ٢٥؟",
           "تبتلّ… وهي تُجفّفك!", "يكبر ويصغر كلّ شهر… ويطلع في الليل",
           "ابنُ أمّك وابنُ أبيك… وليس أخاك ولا أختك!", "يتكلّم كلّ اللغات… ولم يتعلّم أيّاً منها",
           "له ظهرٌ وأربعُ أرجل… ولا يمشي أبداً", "يمشي معك في الشمس… ويختفي في الظلام"]
COLS = [(215, 55, 50), (45, 105, 200), (125, 70, 180), (240, 135, 30), (235, 100, 160)]
GOLD = (232, 182, 70); CREAM = (255, 249, 236); PURP = (110, 60, 170)
CW, CH = 600, 930; CX, CY = 540, 885

@functools.lru_cache(None)
def bg():
    b = Image.open("raw/B45.jpg").convert("RGB").resize((W, H), Image.LANCZOS)
    return ImageEnhance.Color(b).enhance(1.08).filter(ImageFilter.UnsharpMask(2, 60, 2)).convert("RGBA")

def star4(d, x, y, r, col):
    d.polygon([(x, y - r), (x + r * 0.28, y - r * 0.28), (x + r, y), (x + r * 0.28, y + r * 0.28), (x, y + r),
               (x - r * 0.28, y + r * 0.28), (x - r, y), (x - r * 0.28, y - r * 0.28)], fill=col, outline=NAVY)
def frame_card(col, w=CW, h=CH):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = w / CW
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=int(52 * s), fill=NAVY)
    d.rounded_rectangle((int(8 * s), int(8 * s), w - int(9 * s), h - int(9 * s)), radius=int(46 * s), fill=col)
    d.rounded_rectangle((int(16 * s), int(14 * s), w - int(17 * s), int(h * 0.22)), radius=int(40 * s), fill=tuple(min(255, c + 28) for c in col))
    m = int(46 * s); n = int(42 * s)
    d.rectangle((m, m, w - m, h - m), fill=GOLD)
    d.rectangle((m + int(7 * s), m + int(7 * s), w - m - int(7 * s), h - m - int(7 * s)), fill=CREAM)
    for cx_, cy_ in ((m, m), (w - m, m), (m, h - m), (w - m, h - m)):          # notched corners
        d.ellipse((cx_ - n, cy_ - n, cx_ + n, cy_ + n), fill=GOLD)
        d.ellipse((cx_ - n + int(7 * s), cy_ - n + int(7 * s), cx_ + n - int(7 * s), cy_ + n - int(7 * s)), fill=col)
    for cx_, cy_ in ((m - 14 * s, m - 14 * s), (w - m + 14 * s, m - 14 * s), (m - 14 * s, h - m + 14 * s), (w - m + 14 * s, h - m + 14 * s)):
        star4(d, cx_, cy_, 17 * s, GOLD)
    return im, d
def wrap(text, size, maxw):
    if "… " in text:
        a, b = text.split("… ", 1); return wrap(a + "…", size, maxw) + wrap(b, size, maxw)
    def greedy(mw):
        lines, cur = [], ""
        for wd in text.split():
            t2 = (cur + " " + wd).strip()
            if OM.line(t2, size, NAVY, "semi-bold", 0).width <= mw or not cur: cur = t2
            else: lines.append(cur); cur = wd
        return lines + [cur]
    lines = greedy(maxw)
    if len(lines) > 1:                                   # balance: no lonely last word
        tot = OM.line(text, size, NAVY, "semi-bold", 0).width
        for mw in range(int(tot / len(lines)) + 20, maxw + 1, 20):
            l2 = greedy(mw)
            if len(l2) == len(lines): return l2
    return lines
@functools.lru_cache(None)
def card(i):
    """front of riddle card i (0-based): number badge, riddle, small brand line"""
    col = COLS[i % 5]; im, d = frame_card(col)
    bx, by, r = CW / 2, 170, 78
    d.ellipse((bx - r - 8, by - r - 8, bx + r + 8, by + r + 8), fill=NAVY); d.ellipse((bx - r, by - r, bx + r, by + r), fill=col)
    d.ellipse((bx - r + 12, by - r + 10, bx + r - 12, by - 6), fill=tuple(min(255, c + 35) for c in col))
    tline(im, ar(i + 1), 100, WHITE, bx, by + 2, 6, weight="black")
    tline(im, "بطاقة", 44, col, bx, by + r + 44, weight="medium")
    best = None
    for size in range(76, 55, -4):                       # fewer lines beats a bigger size, a little
        lines = wrap(RIDDLES[i], size, CW - 110)
        sc = len(lines) + (76 - size) / 16 + (0.8 if len(lines) == 4 else 0) + (9 if len(lines) > 4 else 0)
        if best is None or sc < best[0]: best = (sc, size, lines)
    _, size, lines = best
    ls = [OM.line(ln, size, NAVY, "semi-bold", 0, tight=False) for ln in lines]
    lh = size * 1.32; y0 = 545 - lh * (len(ls) - 1) / 2
    for k, l in enumerate(ls): im.alpha_composite(l, (int(CW / 2 - l.width / 2), int(y0 + k * lh - l.height / 2)))
    d.line([(CW / 2 - 110, 760), (CW / 2 + 110, 760)], fill=GOLD, width=5)
    tline(im, "ألغاز توبس", 44, col, CW / 2, 810, weight="bold")
    return with_shadow(im, 14, 14, 0.35, 30)
@functools.lru_cache(None)
def card_back(i=None, w=CW, h=CH, col=PURP):
    im, d = frame_card(col, w, h); s = w / CW
    d.text((w / 2, h / 2 - (40 * s if i is not None else 0)), "؟", font=font(int(420 * s)), fill=col, anchor="mm", stroke_width=int(7 * s), stroke_fill=NAVY)
    if i is not None:
        d.text((w / 2, h - 170 * s), ar(i + 1), font=font(int(150 * s)), fill=NAVY, anchor="mm")
    return with_shadow(im, int(10 * s) + 2, int(10 * s) + 2, 0.3, int(24 * s) + 6)

# ---------------------------------------------------------------- spin schedule
def schedule():
    rnd = random.Random(11); seq = []
    while len(seq) < 160:
        p = list(range(20)); rnd.shuffle(p)
        if seq and p[0] == seq[-1]: p.reverse()
        seq += p
    out, f, k = [], int(round(SP0 * 30)), 0
    endf = int(round(SP1 * 30))
    slow = [4, 5, 6, 7, 8, 10, 12, 14]
    fast_end = endf - sum(slow)
    while f < fast_end: out.append((f, seq[k])); f += 3; k += 1
    for st in slow: out.append((f, seq[k])); f += st; k += 1
    return out
SCH = schedule()
def current(t):
    fi = int(round(t * 30)); cur = None
    for f, i in SCH:
        if f <= fi: cur = (f, i)
        else: break
    return cur

# ---------------------------------------------------------------- frame
TITLES = [(0.00, 2.75, "هل تستطيع إيقاف الشاشة", 84, WHITE, 230), (0.85, 2.75, "في الوقت المناسب؟", 104, YEL, 372),
          (3.03, 6.30, "عشرون بطاقة…", 104, WHITE, 230), (4.44, 6.30, "في كلِّ واحدةٍ لغز!", 100, YEL, 372),
          (6.49, 8.95, "أوقِفِ الفيديو…", 104, WHITE, 230), (7.65, 8.95, "وحُلَّ لغزك!", 116, YEL, 372),
          (9.02, 13.15, "استعدّ…", 120, WHITE, 260),
          (SP1, T(13.49) + 1.6, "هل أوقفتها؟", 116, YEL, 260),
          (T(16.35), T(16.35) + 2.1, "لم تلحق؟", 104, WHITE, 230), (T(16.35) + 0.4, T(16.35) + 2.1, "أعِدِ الفيديو وجرّب مرّةً أخرى!", 72, YEL, 372)]
YT = T(16.35) + 2.2
TITLES += [(YT, YT + 2.6, "تابعونا على يوتيوب!", 92, WHITE, 260), (YT + 2.7, END, "إذا أعجبك التحدي…", 88, YEL, 260)]
LIKE = YT + 3.4; SUB = LIKE + 0.9
CD = [(9.97, "٣"), (10.85, "٢"), (11.75, "١"), (12.59, "انطلق!")]
@functools.lru_cache(None)
def cd_badge(s):
    if len(s) == 1:
        im = Image.new("RGBA", (420, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((6, 6, 414, 414), fill=NAVY); d.ellipse((24, 24, 396, 396), fill=YEL)
        d.ellipse((50, 40, 370, 200), fill=(255, 235, 120))
        d.text((210, 222), s, font=font(270), fill=NAVY, anchor="mm"); return with_shadow(im)
    return txt(s, 170, YEL)
@functools.lru_cache(None)
def comment_box():
    t1 = txt("رقم بطاقتي… والجواب هو…", 56, WHITE, None, 6, 4, shadow=False)
    w, h = t1.width + 230, 160
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=36, fill=NAVY, outline=WHITE, width=6)
    bx = w - 120
    d.rounded_rectangle((bx, 44, bx + 84, 104), radius=14, fill=WHITE); d.polygon([(bx + 18, 102), (bx + 40, 102), (bx + 14, 124)], fill=WHITE)
    for k in range(3): d.ellipse((bx + 18 + k * 20, 68, bx + 28 + k * 20, 78), fill=NAVY)
    im.alpha_composite(t1, (bx - 30 - t1.width, (h - t1.height) // 2)); return with_shadow(im)
@functools.lru_cache(None)
def replay_icon(D=230):
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((4, 4, D - 4, D - 4), fill=WHITE, outline=NAVY, width=10)
    d.arc((48, 48, D - 48, D - 48), 40, 330, fill=NAVY, width=24)
    a = math.radians(330); cx, cy, r = D / 2, D / 2, D / 2 - 60
    px, py = cx + r * math.cos(a), cy + r * math.sin(a)
    d.polygon([(px - 34, py - 4), (px + 26, py - 30), (px + 14, py + 34)], fill=NAVY)
    return with_shadow(im)
def tops(name, h):
    im = img(name); return with_shadow(im.resize((int(im.width * h / im.height), h), Image.LANCZOS), 10, 10, 0.3, 24)
TP = functools.lru_cache(None)(tops)

def grid_pos(i):
    c, r = i % 4, i // 4
    return 285 + c * 170, 545 + r * 182
def frame(t):
    cv = bg().copy()
    spinning = SP0 <= t < SP1
    if spinning:
        f, i = current(t)
        cv.alpha_composite(wash(COLS[i % 5], 34))
    # ---- hook: big pause button
    if t < 3.25:
        o = 1 - cl((t - 3.03) / 0.22)
        put(cv, ("pb",), img("pause_btn"), CX, CY, 2.1 * ob(t / 0.45) * (1 + 0.05 * math.sin(t * 7)) * (1 - 0.5 * ic((t - 3.03) / 0.22)), o)
        for k in range(8):
            a = k * 0.785 + t * 1.3
            put(cv, ("spk",), sparkle(), CX + math.cos(a) * 330, CY + math.sin(a) * 330, 0.5 * ob((t - 0.3 - 0.05 * k) / 0.3), o)
    # ---- 20 numbered card backs fly in to a grid, then gather into one stack
    if 3.03 <= t < 9.1:
        for i in range(20):
            gx, gy = grid_pos(i); a = 3.05 + 0.06 * i
            u = oc((t - a) / 0.45)
            if u <= 0: continue
            x, y = lerp(CX, gx, u), lerp(1900, gy, u)
            g = io((t - 6.45 - 0.02 * (19 - i)) / 0.5)
            x, y = lerp(x, CX, g), lerp(y, CY, g)
            s = (bump(t, 4.44 + 0.03 * i, 0.3, 0.12) if t >= 4.44 else 1)
            if g < 0.5: put(cv, ("back", i), card_back(i, 120, 180, COLS[i % 5]), x, y, s * lerp(1, 2.0, g), 1, rot=lerp((i % 5 - 2) * 4, 0, g))
            else: put(cv, ("backB",), card_back(None), x, y, lerp(0.45, 1.0, (g - 0.5) * 2), 1)
    # ---- the stack with the pause button pressing it, then 3-2-1
    if 6.95 <= t < SP0 + 0.05:
        put(cv, ("stack",), card_back(None), CX, CY, 1 + 0.03 * math.sin(t * 5) * cl((t - 9.0) / 0.3), 1)
    if 6.70 <= t < 9.0:
        press = 1 - 0.18 * math.sin(math.pi * cl((t - 7.0) / 0.25)) - 0.18 * math.sin(math.pi * cl((t - 7.75) / 0.25))
        put(cv, ("pb2",), img("pause_btn"), 800, 1260, 1.35 * ob((t - 6.7) / 0.35) * press, 1 - cl((t - 8.8) / 0.2))
    for k, (a, s) in enumerate(CD):
        b = CD[k + 1][0] if k + 1 < len(CD) else SP0
        if a <= t < b:
            put(cv, ("cd", s), cd_badge(s), CX, CY, ob((t - a) / 0.3), 1 - cl((t - b + 0.08) / 0.08))
    # ---- spinning cards
    if spinning:
        f, i = current(t); age = int(round(t * 30)) - f
        rot = ((i * 7) % 5 - 2) * 0.8
        put(cv, ("card", i), card(i), CX, CY, 1.035 if age == 0 else 1.0, 1, rot=rot)
        put(cv, ("now",), txt("أوقِفِ الآن!", 96, YEL if (int(t * 4) % 2) else WHITE, weight="black"), 540, 245, 1 + 0.05 * math.sin(t * 9), 1)
        put(cv, ("pb3",), img("pause_btn"), 900, 1560, 0.95 * (1 + 0.08 * math.sin(t * 8)), 1)
        for k in range(6):
            a = k * 1.047 + t * 2.2
            put(cv, ("spk",), sparkle(), CX + math.cos(a) * 370, CY + math.sin(a) * 540, 0.45, 0.85)
    # ---- end of the spin: «?» card, then the comment box and «replay»
    if SP1 <= t < YT + 0.3:
        o = 1 - cl((t - YT) / 0.3)
        put(cv, ("endq",), card_back(None), CX, CY, ob((t - SP1) / 0.4) * (1 + 0.02 * math.sin(t * 4)), o, rot=4 * math.sin(t * 2) * cl((t - SP1) / 0.5))
    if T(16.35) <= t < YT + 0.3:
        put(cv, ("replay",), replay_icon(), CX, CY, ob((t - T(16.35)) / 0.4), 1 - cl((t - YT) / 0.3), rot=-(t - T(16.35)) * 160)
    # ---- Tops
    if t < SP0:
        name, hh = ("tops_point", 640) if t < 9.02 else ("tops_wow", 620)
        x = lerp(-200, 205, ob(t / 0.5)); put(cv, ("tops", name), TP(name, hh), x, 1925 - hh / 2 - 10 * abs(math.sin(t * 3)), 1, 1)
    elif t < YT:
        put(cv, ("tops", "w2"), TP("tops_wow", 560), 175, 1925 - 280 + 4 * math.sin(t * 9), 1, 1)
    else:
        cv.alpha_composite(wash((12, 20, 48), int(110 * cl((t - YT) / 0.4))))
        draw_logo(cv, t, YT, 540, 640)
        put(cv, ("ytp",), yt_pill(), 540, 950, ob((t - YT - 0.5) / 0.4), 1)
        im = TP("tops_point", 620); put(cv, ("topsP",), im, 205, 1925 - 310, ob((t - YT) / 0.45), 1)
        if t >= YT + 2.7:
            on = t >= LIKE + 0.3
            put(cv, ("like", on), like_btn(on), 700, 1190, ob((t - YT - 2.7) / 0.35) * bump(t, LIKE + 0.3, 0.3, 0.18), 1)
        if t >= SUB:
            done = t >= SUB + 0.6; b_ = 1 + 0.15 * math.sin(math.pi * cl((t - SUB - 0.6) / 0.3))
            put(cv, ("sub", done), sub_btn(done), 640, 1390, ob((t - SUB) / 0.35) * b_, 1)
            onb = t >= SUB + 0.9
            put(cv, ("bell", onb), bell(onb), 935, 1385, 0.6 * ob((t - SUB) / 0.4), 1, rot=(14 * math.sin(t * 22) * cl(1 - (t - SUB - 0.9) / 1.2)) if onb else 0)
    if T(13.49) <= t < T(16.35) + 0.25:
        put(cv, ("cbox",), comment_box(), 560, 1450 + 6 * math.sin(t * 3), ob((t - T(13.49)) / 0.4), 1 - cl((t - T(16.35)) / 0.25))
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
def drumroll():
    n = int(SR * SPIN); tt = np.arange(n) / SR; x = np.random.RandomState(4).normal(0, 1, n)
    x = sfx.lowpass(x, 900) * (0.55 + 0.45 * (np.sin(2 * np.pi * 14 * tt) > 0))
    env = np.minimum(1, tt / 0.3) * (0.6 + 0.4 * tt / SPIN) * np.minimum(1, (SPIN - tt) / 0.15)
    return 0.32 * x / (np.abs(x).max() + 1e-9) * env
sfx.FX.update(thud=sfx.thud, drumroll=drumroll)
EVENTS = [(0.05, "popB", .9), (0.3, "ding", .5), (3.05, "whoosh", .7), *[(3.05 + 0.06 * i, "popS", .35) for i in range(0, 20, 2)],
          (4.44, "chime", .6), (6.45, "whooshS", .7), (7.0, "click", 1.0), (7.75, "click", 1.0), (9.02, "whooshD", .6),
          *[(a, "tick", 1.0) for a, _ in CD[:3]], (12.59, "ding", .8), (SP0, "drumroll", 1.0),
          *[(f / 30, "tick", 0.45 if f / 30 < SP1 - 2.6 else 0.9) for f, _ in SCH], (SP1, "thud", .9), (SP1, "coin", .9),
          (T(13.49), "popB", .9), (T(16.35), "whoosh", .7), (YT, "popB", .8), (YT + 0.5, "pop", .6), (YT + 2.7, "pop", .7),
          (LIKE + 0.3, "click", .9), (SUB, "popB", .8), (SUB + 0.6, "click", .9), (SUB + 0.9, "chime", .9)]

def voice_edit():
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "audio/voice.mp3", "-filter_complex",
                    f"[0:a]atrim=0:{GAP},asetpts=N/SR/TB[a];anullsrc=r=44100:cl=mono,atrim=0:{SPIN}[s];[0:a]atrim={GAP},asetpts=N/SR/TB[b];[a][s][b]concat=n=3:v=0:a=1[o]",
                    "-map", "[o]", "-ar", "44100", "-ac", "1", "-b:a", "192k", "audio/voice_edit.mp3"], check=True)

if __name__ == "__main__":
    if len(sys.argv) == 2:
        for tt in map(float, sys.argv[1].split(",")): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    voice_edit()
    render("out/short11_raw.mp4")
    sfx.build(EVENTS, END, "out/Short11_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/short11_raw.mp4", "-i", "audio/voice_edit.mp3",
                    "-i", "out/Short11_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Short11_PauseRiddles_preview.mp4"], check=True)
