# «اهرب من المتحف!» — hall 10: the grand hall. The thief hides among 4 staff; 8 clues; the director; crown back;
# detective rank; recap of the theft on the map; logo + app; theme music.
import sys, math, json, subprocess, wave
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, "/home/claude/museum")
import museum1 as A
import museum2 as B
import museum3 as C
import museum4 as D
import museum5 as E
import museum6 as F
import museum7 as G7
import museum8 as H8
import museum9 as N9
from museum1 import (W, H, FPS, K, M, WHITE, GOLD, RED, GREEN, cl, ss, ob, fio, with_shadow, txt, panel_txt, fancy, npa,
                     sprite, blit, load, cam_frame, w2s, track, tops, stopwatch, confetti, SB, _sc)
import sfx

CUT = 30.66; G = 10.3
def v(x): return x if x < CUT else x + G
CD0 = CUT; CD1 = CD0 + 10
T_RE = v(69.49) + 0.4; RE_D = 10.5; T_OUT = T_RE + RE_D; END = T_OUT + 7.5
WIDE = (688, 384, 1376)

SX = [430, 810, 1190, 1570]; NAMES = ["الحارس", "عاملةُ التنظيف", "المرشد", "المدير"]
SPR = {n: sprite(("c10", n), D.char(n, 560)) for n in ("guard_a", "cleaner", "guide", "director_a", "director_b")}
SPRD = {n: sprite(("c10d", n), D.char(n, 560, True)) for n in ("guard_a", "cleaner", "guide", "director_a")}
THIEF = sprite("thief_wave", D.char("thief_wave", 600))
CT = [8.89, 9.65, 10.35, 11.29]                                   # suspects appear
CLUE_T = [15.54, 16.88, 18.55, 19.97, 21.65, 23.28, 24.56, 25.99]
ICONS = [A.BTN, B.FOOTI, C.CLOTHI, D.KR, E.GL, F.PEN, G7.BADGE, H8.PQI]
ICS = [0.42, 0.9, 1.4, 0.45, 0.42, 0.75, 0.55, 0.75]            # icon scales for ~100 px
CLUE_N = ["زرٌّ ذهبي", "حذاءٌ رسمي", "قماشٌ كحلي", "المفاتيح", "نظّارةٌ مربّعة", "قلمٌ ذهبي", "بطاقةُ الإدارة", "حبرٌ ذهبي"]
def clue_x(i): return W / 2 + 630 - i * 180
NO_T = [(30.93, 32.45, 34.8), (35.13, 36.99, 37.88), (38.19, 39.61, 40.86)]
# clue -> spot on the director (screen), time it lands (voice time)
DIR_HIT = [(0, (1570, 800), 43.6), (2, (1530, 760), 44.6), (1, (1600, 1060), 46.46), (4, (1570, 600), 47.82), (5, (1600, 700), 49.34), (7, (1660, 700), 49.9),
           (6, (1610, 730), 50.8), (3, (1540, 880), 52.6)]

def rank_card():
    S = 2; w, h = 900, 560; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=40 * S, fill=(18, 30, 70, 240), outline=(255, 210, 90, 255), width=6 * S)
    im = im.resize((w, h), Image.LANCZOS)
    t = fancy("تصنيفُك كمحقّق", 70); im.alpha_composite(t, ((w - t.width) // 2, -10))
    rows = [("10 قاعات: محقّقٌ أسطوري", 4, (255, 210, 60)), ("7 – 9: محقّقٌ ذكي", 3, (120, 200, 255)), ("4 – 6: محقّقٌ مبتدئ", 2, (130, 220, 130)), ("1 – 3: تحتَ التدريب", 1, (220, 190, 160))]
    for i, (tx, ns, col) in enumerate(rows):
        y = 140 + i * 100; r = txt(tx, 48, col + (255,), stroke=0, shadow=False); im.alpha_composite(r, (w - r.width - 60, y))
        for j in range(ns): im.alpha_composite(C.planet_img(8).resize((52, 52)) if False else star_img(52), (60 + j * 58, y + 10))
    return with_shadow(im, 8, 10, 0.4, 22)
def star_img(s):
    im = Image.new("RGBA", (s * 3, s * 3), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = s * 1.5
    pts = [(c + math.cos(-math.pi / 2 + j * math.pi / 5) * s * (1.4 if j % 2 == 0 else .6), c + math.sin(-math.pi / 2 + j * math.pi / 5) * s * (1.4 if j % 2 == 0 else .6)) for j in range(10)]
    d.polygon(pts, fill=(255, 205, 40, 255), outline=(150, 90, 10, 255)); return im.resize((s, s), Image.LANCZOS)
RANK = sprite("rank", rank_card())
def sub_pill():
    S = 2; w, h = 420, 130; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=h * S // 2, fill=(230, 30, 40, 255)); im = im.resize((w, h), Image.LANCZOS)
    t = txt("اشترك", 72, WHITE, stroke=0, shadow=False); im.alpha_composite(t, (w - t.width - 40, (h - t.height) // 2 + 2))
    b = Image.open(K + "short23/cut/ic_bell.png").convert("RGBA"); b = b.resize((int(b.width * 96 / b.height), 96), Image.LANCZOS); im.alpha_composite(b, (30, 17))
    return with_shadow(im, 6, 8, 0.4, 18)
SUB = sprite("sub10", sub_pill())

# recap on the map
B74 = load("B74"); RM = {k: tuple(v_) for k, v_ in json.load(open(M + "in/B74_rooms.json")).items() if k != "note"}
ROUTE = [10, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
DMARK = sprite("dmark", D.char("director_a", 190)); CAT = sprite("cat_boo_s", D.char("cat_boo", 150)); CATS = sprite("cat_sit_s", D.char("cat_sit", 260))
def recap(t):
    u = t - T_RE; fr = cam_frame(B74, *WIDE); k = W / 1376
    pts = [RM[str(r)] for r in ROUTE]; segT = 0.85; p = cl((u - 1.0) / (segT * (len(pts) - 1)))
    f = p * (len(pts) - 1); i = min(len(pts) - 2, int(f)); w_ = f - i
    for a_, b_ in zip(pts[:i + 1], pts[1:i + 2]):
        q = b_ if a_ is not pts[i] else (a_[0] + (b_[0] - a_[0]) * w_, a_[1] + (b_[1] - a_[1]) * w_)
        cv2.line(fr, (int(a_[0] * k), int(a_[1] * k)), (int(q[0] * k), int(q[1] * k)), (230, 60, 60), 9, cv2.LINE_AA)
    for j in range(8):                                  # the clue he dropped in each hall
        tj = 1.0 + segT * (j + 1)
        if u >= tj: x, y = RM[str(j + 1)]; blit(fr, ICONS[j], x * k, y * k - 70, ICS[j] * 0.8 * ob((u - tj) / 0.3))
    mx = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * w_; my = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * w_
    blit(fr, DMARK, mx * k, my * k - 70 - abs(math.sin(u * 14)) * 10, 1)
    blit(fr, CROWN_S, mx * k + 30, my * k - 120, 0.35)
    t5 = 1.0 + segT * 5                                 # the mummy cat scares him in hall 5
    if t5 - 0.3 <= u < t5 + 0.9: x, y = RM["5"]; blit(fr, CAT, x * k + 60, y * k - 60, ob((u - t5 + 0.3) / 0.3), 1, rot=-8 * math.sin(u * 20))
    blit(fr, sprite("rect", lambda: fancy("كيف حدثتِ السرقة؟", 100)), W / 2, 990, ob(u / 0.4), fio(u, 0, RE_D - 0.2, 0.3))
    if u < 0.4: fr = cv2.addWeighted(fr, ss(u / 0.4), np.full_like(fr, 255), 1 - ss(u / 0.4), 0)
    if u > RE_D - 0.4: fr = cv2.addWeighted(fr, 1 - ss((u - RE_D + 0.4) / 0.4), np.full_like(fr, 255), ss((u - RE_D + 0.4) / 0.4), 0)
    return fr
CROWN_S = N9.CROWN

def outro(t):
    u = t - T_OUT; fr = cam_frame(A.B70, 688, 384, 1376); fr = cv2.GaussianBlur(cv2.resize(fr, (480, 270)), (0, 0), 3); fr = (cv2.resize(fr, (W, H)) * 0.5).astype(np.uint8)
    A.logo_drop(fr, u - 0.1, W / 2, 330); confetti(fr, u, 0.52, W / 2, 330, 70, 4)
    if u >= 1.4: blit(fr, sprite("app1", lambda: fancy("حمّلْ ألعابَ توبس مجاناً!", 96)), W / 2, 640, ob((u - 1.4) / 0.35))
    if u >= 2.0: blit(fr, sprite("app2", lambda: panel_txt("Google Play  •  topstobe.com", 56)), W / 2, 780, ob((u - 2.0) / 0.35))
    if u >= 2.8: blit(fr, SUB, W / 2, 920, ob((u - 2.8) / 0.35) * (1 + 0.05 * math.sin(u * 6)))
    blit(fr, CATS, 330, 700 - 8 * abs(math.sin(u * 3)), ob((u - 1.0) / 0.35), 1, rot=5 * math.sin(u * 2.5))
    spr = sprite(("tops", "T46"), lambda: tops("T46")); blit(fr, spr, W - 280, H - spr.shape[0] / 2 + 30, ob((u - 0.8) / 0.35))
    if u > 7.0: fr = (fr * cl((7.5 - u) / 0.5)).astype(np.uint8)
    return fr

POSES = [(0.0, "T12"), (3.19, "T13"), (6.85, "T20"), (12.25, "T27"), (27.55, "T28"), (v(30.93), "T20"), (v(41.18), "T28"), (v(42.53), "T10"),
         (v(54.46), "T46"), (v(58.68), "T14"), (v(65.75), "T46")]
CAPS = [(3.19, 6.6, "ها هو السارق!… لكنَّه اختفى بينَ الموظفين!", "cap"), (6.85, 12.1, "أمامَنا 4 أشخاص… الحارس، العاملة، المرشد… والمدير", "cap"),
        (12.25, 15.3, "لنتذكّرْ أدلّتَنا الثمانية!", "cap"), (27.55, CD0 + 3.0, "فمَن سرقَ التاج؟", "cap"), (CD0 + 3.0, CD1, "تلميح: مَن تنطبقُ عليه كلُّ الأدلّة؟", "hint"),
        (29.08, CD0 + 1.4, "معك 10 ثوانٍ!", "gold"), (v(30.93), v(35.0), "الحارس؟ لا… أزرارُه فضيّة، وحذاؤه جزمة", "cap"),
        (v(35.13), v(38.05), "عاملةُ التنظيف؟ لا… لا تلبسُ بدلة", "cap"), (v(38.19), v(41.0), "المرشد؟ لا… نظارتُه مدوّرة", "cap"),
        (v(41.18), v(43.45), "السارقُ هو… المدير!", "red"), (v(43.6), v(50.6), "بدلةٌ كحلية بأزرارٍ ذهبية… حذاءٌ رسمي… نظارةٌ مربّعة… قلمٌ ذهبي", "cap"),
        (v(50.8), v(54.3), "يعملُ في الإدارة… ويملكُ المفاتيحَ الرئيسية!", "cap"), (v(54.46), v(58.4), "عادَ التاجُ إلى مكانِه… وانفتحتْ أبوابُ المتحف!", "cap"),
        (v(58.68), v(65.6), "كم قاعةً حللتَ معي؟ اكتبْ رقمَك في التعليقات!", "cap"), (v(65.75), T_RE - 0.2, "لا تنسَ الاشتراك… للمغامرةِ القادمة!", "cap")]

def build_audio():
    a = M + "audio/"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a + "voice10.mp3", "-filter_complex",
                    f"[0]atrim=0:{CUT},asetpts=PTS-STARTPTS[x];[0]atrim={CUT},asetpts=PTS-STARTPTS,adelay={int((CUT + G) * 1000)}:all=1[y];"
                    f"[x][y]amix=inputs=2:duration=longest:normalize=0,apad=whole_dur={END},atrim=0:{END}[o]",
                    "-map", "[o]", "-ar", "44100", "-ac", "1", a + "voice10_tl.wav"], check=True)
    with wave.open(a + "voice10_tl.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    hop = 44100 // FPS; env = np.nan_to_num(np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-9) if i * hop < len(x) else 0 for i in range(int(END * FPS) + 2)]))
    env = np.convolve(env / (env.max() + 1e-9), np.ones(3) / 3, "same")
    sfx.FX.update(thud=sfx.thud, tick=sfx.lock_tick, chime=sfx.FX["ding"])
    ev = [(0.0, "whooshD", .7), (0.25, "popB", .8), (0.3, "chime", .6), (3.2, "drum", .8), (3.3, "boing", .5), (4.6, "whooshD", .8), (4.8, "popB", .8),
          (6.85, "thud", .8), (6.9, "rise", .5)] + [(t_, "popB", .7) for t_ in CT] + [(t_, "whooshS", .5) for t_ in CLUE_T] + [(t_ + 0.4, "coin", .6) for t_ in CLUE_T]
    ev += [(27.6, "drum", .8), (29.1, "popB", .7), (29.15, "whooshS", .6), (CD0 + 3.0, "ding", .5)] + [(CD0 + k, "tick", .9) for k in range(10)] + [(CD1, "ding", .7)]
    ev += [(v(b_), "wrong", .7) for a_, b_, c_ in NO_T] + [(v(41.2), "drum", .9), (v(41.9), "rise", .7), (v(42.53), "thud", 1.0), (v(42.55), "boing", .9), (v(42.6), "chime", .7)]
    ev += [(v(t_), "whooshS", .5) for _, _, t_ in DIR_HIT] + [(v(t_) + 0.45, "right", .6) for _, _, t_ in DIR_HIT]
    ev += [(v(54.5), "whoosh", .7), (v(55.4), "chime", .9), (v(56.4), "rise", .6), (v(56.9), "popB", .8), (v(58.7), "whooshS", .6), (v(58.8), "popB", .7),
           (v(62.4), "ding", .8), (v(62.45), "coin", .7), (v(65.8), "popB", .7), (T_RE, "whooshD", .7)]
    ev += [(T_RE + 1.0 + 0.85 * (j + 1), "popS", .6) for j in range(8)] + [(T_RE + 1.0 + 0.85 * 5 - 0.3, "boing", .8)]
    ev += [(T_OUT + 0.05, "whooshS", .8), (T_OUT + 0.52, "thud", .9), (T_OUT + 0.55, "boing", .8), (T_OUT + 1.0, "chime", .7), (T_OUT + 1.4, "popB", .7), (T_OUT + 2.0, "popB", .6), (T_OUT + 2.8, "click", .9), (T_OUT + 2.9, "chime", .8)]
    sfx.build(ev, END, a + "sfx10.wav")
    # his theme: quiet under the voice, up in the recap and the outro
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", a + "theme.mp3", "-t", str(END), "-af",
                    f"volume='if(lt(t,{T_RE - 0.5}),0.32,1.0)':eval=frame,afade=t=out:st={END - 1.2}:d=1.2", "-ar", "44100", "-ac", "1", a + "music10.wav"], check=True)
    return env

def pose_at(t):
    p = POSES[0]
    for q in POSES:
        if t >= q[0]: p = q
    return p

def frame(t, env):
    if t >= T_OUT: return outro(t)
    if t >= T_RE: return recap(t)
    cam = WIDE if t < v(54.3) else track([(v(54.3), *WIDE), (v(55.6), 690, 430, 640), (v(57.0), 690, 430, 660), (v(58.5), *WIDE)], t)
    lit = ss((t - 6.85) / 0.5)
    fr = cam_frame(A.B71, *cam) if lit >= 1 else (cam_frame(A.B71D, *cam) if lit <= 0 else cv2.addWeighted(cam_frame(A.B71D, *cam), 1 - lit, cam_frame(A.B71, *cam), lit, 0))
    if 6.85 <= t < 7.2: fr = cv2.addWeighted(fr, 1, np.full_like(fr, 255), 0.6 * (1 - (t - 6.85) / 0.35), 0)
    if t < 0.45: fr = cv2.addWeighted(fr, ss(t / 0.45), np.full_like(fr, 255), 1 - ss(t / 0.45), 0)
    # the thief taunts, spins and vanishes in a puff
    if 3.19 <= t < 5.3:
        u = t - 3.19; spin = cl((t - 4.6) / 0.6); s = ob(u / 0.35) * (1 - spin)
        blit(fr, THIEF, 1000, H - 300 + 30 - 20 * abs(math.sin(u * 6)), s, 1, rot=720 * spin * spin)
    if 4.9 <= t < 6.0:
        u = (t - 4.9) / 1.1
        for j in range(9):
            a_ = j * 0.7; r = 60 + 160 * u; cv2.circle(fr, (int(1000 + math.cos(a_) * r), int(700 + math.sin(a_) * r * .6)), int(70 * (1 - u) + 10), (235, 235, 245), -1, cv2.LINE_AA)
    # the four staff
    if t >= 8.8 and t < v(58.6):
        for j, nm in enumerate(["guard_a", "cleaner", "guide", "director"]):
            if t < CT[j]: continue
            name = nm
            if nm == "director": name = "director_b" if v(42.53) <= t < v(54.6) else "director_a"
            out = any(t >= v(c_) for c_ in [NO_T[j][2]] if j < 3) if j < 3 else False
            spr = SPRD[name] if (out or (j < 3 and t >= v(42.53))) else SPR[name]
            s = ob((t - CT[j]) / 0.35) * (1.08 if name == "director_b" else 1)
            x = SX[j] + (8 * math.sin(t * 30) if name == "director_b" and t < v(43.5) else 0)
            blit(fr, spr, x, H - spr.shape[0] * s / 2 + 30, s)
            blit(fr, sprite(("nm", j), lambda: panel_txt(NAMES[j], 40)), SX[j], 505, ob((t - CT[j] - 0.1) / 0.3) * 0.95)
            if 27.55 <= t < v(41.0):
                blit(fr, sprite(("tl10", j), lambda: with_shadow(A.tile_img(j + 1, A.TILE_COL[j], 90), 4, 6, 0.4, 10)), SX[j], 430, ob((t - 27.6 - 0.12 * j) / 0.3))
            if j < 3 and t >= v(NO_T[j][1]):
                blit(fr, D.ICX, SX[j] + 90, 640, 0.9 * ob((t - v(NO_T[j][1])) / 0.3))
        if v(42.53) <= t < v(54.4):
            rr = int(320 * (1 + 0.15 * (1 - ob((t - v(42.53)) / 0.35)))); cv2.ellipse(fr, (SX[3], 800), (int(rr * .62), rr), 0, 0, 360, (90, 220, 110), 9, cv2.LINE_AA)
            confetti(fr, t, v(42.6), SX[3], 600, 60, 11)
    # clue review row, then the clues fly onto the director
    for i in range(8):
        t0 = CLUE_T[i]
        if t < t0: continue
        hit = next(h for h in DIR_HIT if h[0] == i); th = v(hit[2])
        if t < th:
            u = ss((t - t0) / 0.5); ex, ey = B.ev_slot(i); X = ex + (clue_x(i) - ex) * u; Y = ey + (290 - ey) * u
            a = fio(t, t0, v(43.0), 0.3) if t < v(43.0) else 0.0
            if t >= v(43.0): a = 1.0
            sc = ICS[i] * (0.45 + 0.55 * u)
            blit(fr, ICONS[i], X, Y, sc, 1, rot=-360 * (1 - u))
            if u >= 0.99 and t < v(41.0): blit(fr, sprite(("cn", i), lambda: txt(CLUE_N[i], 34, WHITE, stroke=4)), clue_x(i), 372, 1)
        elif t < th + 1.6:
            u = ss((t - th) / 0.45); X = clue_x(i) + (hit[1][0] - clue_x(i)) * u; Y = 290 + (hit[1][1] - 290) * u - 120 * math.sin(math.pi * u)
            blit(fr, ICONS[i], X, Y, ICS[i] * (1 - 0.35 * u), 1 - cl((t - th - 0.9) / 0.5))
            if u >= 1: blit(fr, D.ICK, hit[1][0] + 45, hit[1][1] - 30, 0.4 * ob((t - th - 0.45) / 0.3), 1 - cl((t - th - 1.1) / 0.5))
    # the crown flies home
    if v(54.6) <= t < v(58.6):
        u = ss((t - v(54.6)) / 0.9); X1, Y1, k = w2s(cam, 690, 440); X0, Y0 = SX[3] - 60, 760
        X = X0 + (X1 - X0) * u; Y = Y0 + (Y1 - Y0) * u - 260 * math.sin(math.pi * u)
        blit(fr, CROWN_S, X, Y, (1.1 + 0.5 * math.sin(math.pi * u)) * (k / 1.4 if u > 0.9 else 1), 1, rot=360 * u)
        if t >= v(55.4):
            for j in range(10):
                ph = ((t - v(55.4)) * 1.2 + j / 10) % 1; blit(fr, A.SPK, X1 + math.cos(j) * 140 * ph, Y1 + math.sin(j * 1.7) * 90 * ph, 0.5 * (1 - ph), 1 - ph)
        if t >= v(56.37): fr[:] = cv2.addWeighted(fr, 1, np.full_like(fr, (255, 240, 200)), 0.25 * fio(t, v(56.37), v(58.6), 0.4), 0); confetti(fr, t, v(56.5), W / 2, 300, 80, 12)
    if v(58.68) <= t < T_RE:
        blit(fr, RANK, W / 2 + 120, 520, ob((t - v(58.68)) / 0.4) * (0.95 if t < v(65.75) else 0.8), fio(t, v(58.68), T_RE, 0.3))
        if v(62.39) <= t < v(65.6):
            cv2.rectangle(fr, (int(W / 2 + 120 - 440), 375), (int(W / 2 + 120 + 440), 470), (255, 210, 60), 6, cv2.LINE_AA)
            for j in range(6):
                ph = (t * 1.3 + j / 6) % 1; blit(fr, A.SPK, W / 2 + 120 - 400 + 160 * j, 420 - 60 * math.sin(math.pi * ph), 0.4 * math.sin(math.pi * ph), 1)
        if t >= v(65.75): blit(fr, SUB, W / 2 + 120, 880, ob((t - v(65.75)) / 0.35) * (1 + 0.06 * math.sin(t * 7)))
    blit(fr, H8.BAR_C if t < v(54.46) else sprite("bar10", lambda: H8.bar8([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 11, 8)), W / 2, 65)
    if 0.2 <= t < 2.9:
        a = fio(t, 0.2, 2.9, 0.25); s = ob((t - 0.2) / 0.4)
        blit(fr, sprite("b10a", lambda: fancy("القاعة 10", 120)), W / 2, 400, s, a)
        blit(fr, sprite("b10b", lambda: panel_txt("القاعةُ الكبرى", 80)), W / 2, 560, s, a)
    if 29.1 <= t < CD1 + 0.4:
        k10 = 10 if t < CD0 else max(0, 10 - (t - CD0)); n = math.ceil(k10) if t >= CD0 else 10; key = ("sw", n, round(k10 * 4) / 4)
        if key not in _sc: _sc[key] = npa(stopwatch(n, round(k10 * 4) / 4))
        ph = (t - CD0) % 1 if t >= CD0 else 0
        blit(fr, _sc[key], W / 2, 215, 0.85 * ob((t - 29.1) / 0.35) * (1 + 0.07 * (1 - ss(ph * 3))), fio(t, 29.1, CD1 + 0.4, 0.2), rot=5 * math.sin(t * 25) if k10 < 3.5 else 0)
    pt, pn = pose_at(t); spr = sprite(("tops", pn), lambda: tops(pn))
    e = env[min(len(env) - 1, int(t * FPS))]; bob = -14 * e * abs(math.sin(t * 9)); pop = ob((t - pt) / 0.3)
    small = t >= 8.6; hs = 0.62 if small else 1.0; xs = 120 if small else 230
    blit(fr, spr, xs, H - spr.shape[0] * hs * (0.92 + 0.08 * pop) / 2 + 30 + bob, hs * (0.92 + 0.08 * pop))
    for t0, t1, text, kind in CAPS:
        if t0 <= t < t1:
            if kind == "hint":
                blit(fr, sprite(("hint", text), lambda: panel_txt(text, 56, GOLD, bg=(60, 30, 90, 225))), W / 2, 1000, ob((t - t0) / 0.35) * (1 + 0.03 * math.sin(t * 6)), fio(t, t0, t1, 0.2)); continue
            if kind == "gold" and t >= 29.4: continue
            s = ob((t - t0) / 0.35) if kind != "cap" else 0.9 + 0.1 * ob((t - t0) / 0.3)
            y = A.CAP_Y[kind] if kind != "red" else 300
            blit(fr, sprite(("cap", text, kind), lambda: A.cap_sprite(text, kind) if kind != "cap" else panel_txt(text, 50)), W / 2, y, s, fio(t, t0, t1, 0.2))
    return fr

if __name__ == "__main__":
    import time
    env = build_audio()
    if len(sys.argv) > 1:
        for s in sys.argv[1:]: cv2.imwrite(f"/tmp/q10_{s}.jpg", cv2.cvtColor(frame(float(s), env), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 80])
        sys.exit()
    a = M + "audio/"; out = M + "out/Museum_Hall10.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", a + "voice10_tl.wav", "-i", a + "sfx10.wav", "-i", a + "music10.wav", "-filter_complex",
                          "[1]volume=1.0[v];[2]volume=0.8[s];[3]volume=0.6[m];[v][s][m]amix=inputs=3:normalize=0,alimiter=limit=0.95[au]",
                          "-map", "0:v", "-map", "[au]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-maxrate", "6M", "-bufsize", "12M",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "160k", "-shortest", out], stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(int(END * FPS)): p.stdin.write(frame(i / FPS, env).tobytes())
    p.stdin.close(); p.wait(); print("done", out, round(time.time() - t0, 1))
