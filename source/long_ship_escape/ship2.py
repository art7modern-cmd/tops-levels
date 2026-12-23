# «اهرب من السفينة!» — room 2: the kitchen, who is the fake cook? (Karim: says his soup boils, his burner is off)
import sys, math, subprocess, wave, time, json, os
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, "/home/claude/museum")
import museum1 as A, ship1 as S
from ship1 import (W, H, FPS, K, M, WHITE, GOLD, RED, GREEN, NAVY, cl, ss, ob, fio, with_shadow, npa, sprite, blit, load, cam_frame, w2s, track, confetti, tile_img, font, SB, L, cimg, HB, HBX, SPK, CLOTH, EV, MAP, MARK, ROOM, COLS, watch, hud, draw_tops)
fancy, txt, panel_txt = A.fancy, A.txt, A.panel_txt
LANG = os.environ.get("LANG_V", "ar"); _tm = json.load(open(M + f"ship2_timing_{LANG}.json")); _R = _tm["ref"] + [90]; _V = _tm["voice"] + [_tm["voice"][-1] + 90 - _tm["ref"][-1]]
CUTS = [(-1, 3.0), (27.5, 9.7)]
def vw(x): return float(np.interp(x, _R, _V))
def v(x): return vw(x) + sum(g for c, g in CUTS if x >= c)
C0 = v(27.03) + .3; C1 = C0 + 10; END = v(50.04) + 3.2; T_K = 2.75
KIT = load("kitchen")
BX = [237, 541, 838, 1139]; CH = ["salem", "marwan", "karim", "nader"]; POT = ["red", "blue", "yellow", "purple"]
NAME = ["سالم", "مروان", "كريم", "نادر"]; SAY = ["أبكي بسببِ البصل!", "المطبخُ حارٌّ جداً!", "حسائي يغلي منذُ ساعة!", "أضعتُ قبّعتي!"]; NCOL = [(214, 40, 50, 255), (30, 100, 200, 255), (130, 60, 170, 255), (232, 120, 10, 255)]
CHS = [sprite(("ch", n), lambda n=n: cimg(n, int(Image.open(M + f"cut/{n}.png").height * 1.45), False)) for n in CH]
POTS = [sprite(("pot", n), lambda n=n: cimg("pot_" + n, 270, False)) for n in POT]
FLAME, ONION, KEY = sprite("flame", cimg("flame", 200, False)), sprite("onion", cimg("onion", 260)), None
RUN = sprite("run", cimg("karim_run", 860).transpose(Image.FLIP_LEFT_RIGHT)); HAT = sprite("hat", cimg("hat", 230)); CSH = S.CSH
def key_img():
    im = cimg("key", 520, False); d = ImageDraw.Draw(im); k = 520 / 334
    from PIL import ImageFont
    d.text((284 * k, 180 * k), "20", font=ImageFont.truetype(K + "fonts/Omnes-black.ttf", int(74 * k)), fill=NAVY + (255,), anchor="mm"); return with_shadow(im, 8, 12, .4, 24)
KEY = sprite("key", key_img())
def bar(cur, done, n_ev=0):
    im = Image.new("RGBA", (W, 130), (0, 0, 0, 0)); Q = 2; sty = dict(fill=(18, 30, 70, 215), outline=(255, 210, 90, 230), width=3 * Q)
    p = Image.new("RGBA", (860 * Q, 96 * Q), (0, 0, 0, 0)); ImageDraw.Draw(p).rounded_rectangle((0, 0, 860 * Q - 1, 96 * Q - 1), radius=36 * Q, **sty); p = p.resize((860, 96), Image.LANCZOS)
    for i in range(1, 11): p.alpha_composite(tile_img(i, COLS[(i - 1) % 6] if i == cur or i in done else "grey", 66, i in done), (int(860 - 108 - (i - 1) * 76), 14))
    im.alpha_composite(p, (W - 890, 18)); q = Image.new("RGBA", (856 * Q, 96 * Q), (0, 0, 0, 0)); d = ImageDraw.Draw(q); d.rounded_rectangle((0, 0, 856 * Q - 1, 96 * Q - 1), radius=48 * Q, **sty)
    for i in range(8): x0 = (36 + i * 84) * Q; d.rounded_rectangle((x0, 16 * Q, x0 + 66 * Q, 80 * Q), radius=14 * Q, outline=(255, 255, 255, 150), width=3 * Q, fill=(255, 255, 255, 25))
    q = q.resize((856, 96), Image.LANCZOS); t_ = txt("الأدلّة", 46, GOLD, stroke=0, shadow=False); q.alpha_composite(t_, (856 - t_.width - 18, (96 - t_.height) // 2 + 2)); im.alpha_composite(q, (30, 18)); return im
BA, BB = sprite("ba", bar(2, {1})), sprite("bb", bar(2, {1, 2})); EV2 = (EV[0] + 84, EV[1])
def tag(i, hl=0):
    Q = 2; w, h = 366, 128; im = Image.new("RGBA", (w * Q, h * Q), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 3, w * Q - 4, h * Q - 4), radius=28 * Q, fill=(255, 255, 255, 250) if not hl else (255, 232, 120, 255), outline=NAVY + (255,), width=5 * Q)
    d.text((w * Q / 2, 38 * Q), L(NAME[i]), font=font(54 * Q), fill=NCOL[i], anchor="mm")
    z = 38 * Q
    while d.textlength(L(SAY[i]), font=font(z)) > (w - 36) * Q: z -= 2
    d.text((w * Q / 2, 92 * Q), L(SAY[i]), font=font(z), fill=NAVY + (255,), anchor="mm"); return with_shadow(im.resize((w, h), Image.LANCZOS), 5, 8, .35, 16)
WIDE = (688, 384, 1340)
def zc(i): return (min(max(BX[i], 456), 920), 392, 900)
SP = [v(10.88), v(13.84), v(17.03), v(20.20)]; SE = [v(13.7), v(16.8), v(20.05), v(22.55)]
T_REV = v(28.16); T_OFF = v(31.85); T_RUN = v(39.44); T_KEY = v(40.60)
CAM = [(0, *WIDE), (v(4.4), *WIDE), (v(5.0), 740, 384, 1240), (v(8.0), 740, 384, 1240), (v(8.5), *WIDE), (SP[0] - .1, *WIDE)]
for i in range(4): CAM += [(SP[i] + .4, *zc(i)), (SE[i], *zc(i))]
CAM += [(v(23.1), *WIDE), (v(28.9), *WIDE), (v(29.35), 838, 400, 760), (T_OFF - .1, 838, 400, 720), (T_OFF + .5, 838, 560, 470), (v(34.1), 838, 560, 440), (v(34.6), *WIDE), (v(36.3), *WIDE), (v(36.8), 838, 400, 800), (v(39.2), 838, 400, 780), (v(39.6), *WIDE)]
S.POSES[:] = [(0, "T12"), (v(2.57), "T08"), (v(8.16), "T27"), (v(22.76), "T13"), (v(34.34), "T13"), (v(40.60), "T22"), (v(44.56), "T46"), (v(46.23), "T08"), (v(48.06), "T29")]
DP = np.array([(1258, 230), (1270, 195), (1300, 176), (1376, 170), (1376, 551), (1258, 551)], np.int32) * SB
_door = {}
def door(u):
    q = int(ss(u) * 24)
    if not q: return KIT
    if q not in _door:
        _door.clear(); b = KIT.copy(); m = np.zeros(b.shape[:2], np.uint8); cv2.fillPoly(m, [DP], 255, cv2.LINE_AA); x0 = 1250 * SB; reg = b[:, x0:].copy(); wd = reg.shape[1]; s = int(wd * q / 24)
        yy = np.linspace(0, 1, reg.shape[0])[:, None, None]; g = np.broadcast_to(np.array([255, 248, 200]) * (1 - yy) + np.array([255, 196, 70]) * yy, reg.shape).astype(np.uint8).copy()
        if s < wd: g[:, s:] = reg[:, :wd - s]; g[:, s:s + 6] = (90, 20, 50)
        al = m[:, x0:, None] / 255.0; b[:, x0:] = (reg * (1 - al) + g * al).astype(np.uint8); _door[q] = b
    return _door[q]
# ---- map walk 1 -> 2
PATH = [(1130, 262), (1085, 345), (1075, 386), (690, 386), (686, 345), (683, 300)]
def along(p):
    seg = [math.dist(a, b) for a, b in zip(PATH, PATH[1:])]; d = p * sum(seg)
    for i, s in enumerate(seg):
        if d <= s or i == len(seg) - 1: u = min(1, d / s); return PATH[i][0] + (PATH[i + 1][0] - PATH[i][0]) * u, PATH[i][1] + (PATH[i + 1][1] - PATH[i][1]) * u, i
        d -= s
def walk(t):
    z = ss((t - 2.25) / .7); cam = (688 + (683 - 688) * z, 384 + (235 - 384) * z, 1376 - 940 * z); sy = 6 * math.sin(t * 1.6); fr = cam_frame(MAP, *cam, 0, sy); p = ss((t - .7) / 1.4); k = w2s(cam, 0, 0)[2]; mx, my, si = along(p); Sx = lambda q: tuple(int(c) for c in w2s(cam, *q)[:2])
    q = [Sx(PATH[i]) for i in range(si + 1)] + [Sx((mx, my))]
    for a, b in zip(q, q[1:]): cv2.line(fr, a, b, (233, 50, 110), int(9 * k / 1.4), cv2.LINE_AA)
    for n in range(1, 11):
        X, Y, _ = w2s(cam, *ROOM[n]); s = .72 * k / 1.4 * (1 + (.1 * math.sin(t * 9) if n == 2 else 0)); blit(fr, sprite(("m2", n), lambda: with_shadow(tile_img(n, COLS[(n - 1) % 6] if n < 3 else "grey", 120, n == 1), 5, 7, .45, 14)), X, Y - 10 + sy, s)
    w_ = 0 < p < 1; X, Y, _ = w2s(cam, mx, my); blit(fr, MARK, X, Y - 62 * k / 1.4 + sy - (abs(math.sin(t * 14)) * 12 if w_ else 0), k / 1.4 * .85, 1, rot=5 * math.sin(t * 14) if w_ else 0)
    hud(fr, t, 1, .34); return fr
def ring(fr, X, Y, rx, ry, u, col=(240, 30, 40)):
    if u <= 0: return
    n = max(2, int(60 * min(1, u))); p = np.array([(X + rx * (1 + .03 * math.sin(3 * a)) * math.cos(a), Y + ry * (1 + .04 * math.cos(2 * a)) * math.sin(a)) for a in np.linspace(-1.9, -1.9 + 6.6 * min(1, u), n)], np.int32)
    cv2.polylines(fr, [p], False, (255, 255, 255), 22, cv2.LINE_AA); cv2.polylines(fr, [p], False, col, 13, cv2.LINE_AA)
def steam(fr, X, Y, k, t, i):
    ov = None
    for j in range(4):
        ph = (t * .45 + j / 4 + i * .13) % 1; r = (13 + 24 * ph) * k; x = X + (math.sin(t * 1.3 + j * 2.1 + i) * 16 + (j - 1.5) * 15) * k; y = Y - 80 * ph * k; a = .5 * math.sin(math.pi * ph)
        x0, x1, y0, y1 = int(max(0, x - r - 2)), int(min(W, x + r + 2)), int(max(0, y - r - 2)), int(min(H, y + r + 2))
        if x1 <= x0 or y1 <= y0: continue
        s = fr[y0:y1, x0:x1]; o = s.copy(); cv2.circle(o, (int(x - x0), int(y - y0)), int(r), (255, 255, 255), -1, cv2.LINE_AA); s[:] = cv2.addWeighted(o, a, s, 1 - a, 0)
def kitchen(t):
    sx, sy = 4 * math.sin(t * 1.1), 6 * math.sin(t * 1.7)
    for a, m in ((v(8.83), 10), (v(29.09), 16), (T_OFF + .55, 14), (T_RUN, 22), (T_KEY + .75, 8)):
        if a <= t < a + .45: q = 1 - (t - a) / .45; sx += m * q * math.sin(t * 90); sy += m * q * math.cos(t * 77)
    cam = track(CAM, t); base = door((t - T_RUN - .15) / .5); fr = cam_frame(base, *cam, sx, sy); pr = fr.copy(); e = S.ENV[min(len(S.ENV) - 1, int(t * FPS))]
    k = w2s(cam, 0, 0)[2]; cy = int(w2s(cam, 0, 551)[1] + sy)
    for i in range(4):
        t0 = v(3.17) + .22 * i
        if t < t0 or (i == 2 and t >= T_RUN): continue
        X, _, _ = w2s(cam, BX[i], 0); X += sx; h = CHS[i].shape[0]; s = .72 * k / 1.45; rise = 1 - ob((t - t0) / .4); talk = SP[i] <= t < SE[i]
        by = 551 + (150 if i != 0 else 122); Yb = w2s(cam, 0, by)[1] + sy; amp = (9 * e if talk else 0) * abs(math.sin(t * 11)); breathe = 1 + .006 * math.sin(t * 2.2 + i)
        dx = 0
        if i == 0: dx = 2.5 * math.sin(t * 13) * k                     # sobbing
        if i == 2 and t >= v(29.09): dx = 4 * math.sin(t * 40) * k
        blit(fr, CHS[i], X + dx, Yb - h * s * breathe / 2 - amp * k + rise * 420 * k, s * breathe, 1, rot=1.2 * math.sin(t * 1.9 + i * 1.7) + (2.5 * math.sin(t * 9) * e if talk else 0))
    if 0 < cy < H: fr[cy:] = pr[cy:]                                    # counter in front of the cooks
    for i in range(4):
        X, Y, _ = w2s(cam, BX[i], 598); X += sx; Y += sy
        if i != 2:
            f = 1 + .05 * math.sin(t * 17 + i * 2); blit(fr, S.blit_sq_np(FLAME, .36 * k * (1 + .02 * math.sin(t * 23 + i)), .34 * k * f), X, Y + 6 * k)
        px, py = X, Y - 62 * k; blit(fr, POTS[i], px, py + (1.2 * math.sin(t * 30 + i) * k if i != 2 else 0), .42 * k)
        if i != 2: steam(fr, px, py - 50 * k, k, t, i)
    X, Y, _ = w2s(cam, 392, 628); blit(fr, ONION, X + sx, Y + sy, .27 * k)
    if v(4.64) <= t < v(8.35):
        u = ob((t - v(4.64)) / .45) * (1 - ss((t - v(7.95)) / .35)); blit(fr, CSH, -300 + 620 * u, H - 330 + 5 * math.sin(t * 11), 1.05)
        if t >= v(6.24): blit(fr, sprite("only3", lambda: fancy("3 فقط!", 200)), 1130, 290, ob((t - v(6.24)) / .35) * (1 + .03 * math.sin(t * 8)), fio(t, v(6.24), v(8.2), .2), rot=-4)
    # name + statement tags stay for the countdown
    ta = 1 - ss((t - v(28.4)) / .3); allw = cl((t - v(22.6)) / .3)
    if ta > 0 and t >= SE[3]:
        for i in range(4):
            tt = v(22.62) + .1 * i
            if t >= tt: X = w2s(cam, BX[i], 0)[0] + sx; blit(fr, sprite(("tag", i), lambda: tag(i)), X, 975, ob((t - tt) / .3) * (1 + .02 * math.sin(t * 4 + i)), ta)
    if v(29.09) <= t < T_OFF: X, Y, _ = w2s(cam, 838, 322); ring(fr, X + sx, Y + sy, 128 * k, 118 * k, (t - v(29.15)) / .35)
    if T_OFF + .5 <= t < v(34.2): X, Y, _ = w2s(cam, 838, 606); ring(fr, X + sx, Y + sy, 118 * k, 44 * k, (t - T_OFF - .6) / .4)
    if v(34.34) <= t < v(36.25):
        c0 = v(35.26); lost = t >= c0; blit(fr, HBX if lost else HB, W / 2, 500, 1.9 * ob((t - v(34.34)) / .35) * (1 + .3 * math.exp(-(t - c0) * 8) * lost + .04 * math.sin(t * 8)), fio(t, v(34.34), v(36.25), .2), rot=12 * math.exp(-(t - c0) * 5) * math.sin((t - c0) * 40) if lost else 0)
    if v(36.5) <= t < v(39.35):                                         # the cloth is his
        u = ss((t - v(36.5)) / .6); X, Y = EV[0] + (610 - EV[0]) * u, EV[1] + (500 - EV[1]) * u; blit(fr, CLOTH, X, Y, .14 + .56 * u, 1 - ss((t - v(39.1)) / .25), rot=360 * u + 5 * math.sin(t * 3))
        if t >= v(38.13): blit(fr, sprite("ick", lambda: Image.open(K + "short24/raw22/ic_check.png").convert("RGBA")), X + 110, Y + 110, 1.8 * ob((t - v(38.13)) / .3), 1 - ss((t - v(39.1)) / .25))
    # Karim runs to the door, hat flies, key drops
    if T_RUN <= t < T_RUN + 1.35:
        u = (t - T_RUN) / 1.25; x = 1130 + 1100 * (u ** 1.25); blit(fr, RUN, x, 560 - abs(math.sin(t * 13)) * 42, .95, 1, rot=3 * math.sin(t * 13)); w_ = t - T_RUN
        blit(fr, HAT, 1130 - 260 * w_, 300 - 520 * w_ + 900 * w_ * w_, .9, 1, rot=300 * w_)
    if T_KEY - .1 <= t < v(46.1):
        w_ = t - T_KEY + .1; fly = v(44.9)
        if w_ < .85: f = cl(w_ / .55); y = 60 + 760 * f * f; y = y if w_ < .55 else 820 - 150 * math.sin(math.pi * (w_ - .55) / .3); blit(fr, KEY, 1250, y, .5, 1, rot=420 * w_)
        else:
            u = ss((w_ - .85) / .5); x, y, s = 1250 + (960 - 1250) * u, 820 + (540 - 820) * u, .5 + .65 * u
            if t >= fly: z = ss((t - fly) / .75); x += (EV2[0] - x) * z; y += (EV2[1] - y) * z - 200 * math.sin(math.pi * z); s += (.13 - s) * z
            if t < fly + .75:
                if t < fly: 
                    for j in range(6): ph = (t * 1.2 + j / 6) % 1; an = j * 1.05; blit(fr, SPK, x + math.cos(an) * 330, y + math.sin(an) * 270, .9 * math.sin(math.pi * ph), math.sin(math.pi * ph))
                s *= 1 + .22 * fio(t, v(43.69), v(43.69) + .5, .15); blit(fr, KEY, x, y, s, 1, rot=420 * .85 * (1 - u) + 3 * math.sin(t * 2.5) + (360 * ss((t - fly) / .75) if t >= fly else 0))
    got = t >= v(44.9) + .75
    if (T_K + .3 <= t < v(4.55)) or v(8.3) <= t < SP[0] - .1: draw_tops(fr, t, W - 235)
    if v(22.7) <= t < C0 - .2 and False: pass
    if v(34.34) <= t < v(36.25) or t >= T_RUN + 1.0: draw_tops(fr, t, 235)
    a = 1; blit(fr, BB if t >= v(29.4) else BA, W / 2, 65); 
    if not v(36.5) <= t < v(39.3): blit(fr, CLOTH, *EV, .14)
    if got: blit(fr, KEY, *EV2, .13 * ob((t - v(44.9) - .75) / .3))
    hud(fr, t, 1, .34 + .08 * cl(t / 60)); watch(fr, t, C0, 10, 1790, 290)
    b0, b1 = T_K + .25, v(2.5)
    if b0 <= t < b1:
        a = fio(t, b0, b1, .22); blit(fr, sprite("b2a", lambda: fancy("الغرفة 2", 150)), W / 2, 400, ob((t - b0) / .4), a)
        if t >= v(1.57): blit(fr, sprite("b2b", lambda: panel_txt("المطبخ", 92)), W / 2, 585, ob((t - v(1.57)) / .35), a)
    return fr
CAPS = [(v(2.57), v(4.5), "هنا 4 طبّاخين!", "cap", 1000), (v(4.64), v(8.1), "القبطان: عندي 3 طبّاخين فقط!", "cap", 1000), (v(8.83), SP[0] - .1, "واحدٌ منهم مزيّف!", "red", 250),
        (v(22.76), v(25.5), "انظرْ جيداً… مَن الطبّاخُ المزيّف؟", "cap", 215), (v(25.63), C0 + .9, "معك 10 ثوانٍ!", "gold", 225), (C0 + 1, C1, "مَن الطبّاخُ المزيّف؟", "cap", 215),
        (v(28.16), v(29.0), "إنّه…", "big", 230), (v(29.09), v(29.85), "كريم!", "red", 940), (v(29.90), T_OFF, "يقول: حسائي يغلي!", "cap", 1000), (T_OFF + .55, v(34.2), "النارُ مطفأة!", "red", 330),
        (v(34.34), v(36.25), "هل أخطأت؟ احذفْ قلباً!", "cap", 1000), (v(36.38), v(38.1), "والمنديلُ الذي وجدناه…", "cap", 1000), (v(38.13), v(39.3), "منديلُه هو!", "green", 950),
        (T_RUN, v(40.5), "هربَ كريم!", "big", 230), (v(40.60), v(42.1), "وسقطَ منه مفتاح!", "cap", 1000), (v(42.18), v(44.4), "رقمُ الكبينة… 20!", "cap", 1000), (v(44.56), v(46.0), "هذا دليلُنا الثاني!", "cap", 1000),
        (v(46.23), v(47.95), "هيّا إلى الكبينة 20!", "big", 330), (v(48.06), v(50.04) + .3, "هناك حدثَ شيءٌ خطير…", "red", 330), (v(50.04) + .5, END, "التالي: جريمةٌ في الكبينة 20!", "gold", 330)]
CAPS += [(SP[i] + .1, SE[i], f"{NAME[i]}: {SAY[i]}", "cap", 200) for i in range(4)]
for s_ in NAME + SAY: L(s_)
def _sq(spr, sx, sy): return cv2.resize(spr, (max(2, int(spr.shape[1] * sx)), max(2, int(spr.shape[0] * sy))), interpolation=cv2.INTER_AREA if sx < 1 else cv2.INTER_LINEAR)
S.blit_sq_np = _sq
def frame(t):
    fr = walk(t) if t < T_K else kitchen(t)
    if T_K <= t < T_K + .3: fr = S.sq(fr, walk(t), ss((t - T_K) / .3))
    for t0, t1, s_, kind, y in CAPS:
        if t0 <= t < t1:
            u = ob((t - t0) / .35) if kind != "cap" else .9 + .1 * ob((t - t0) / .3)
            if kind == "red": u *= 1 + .5 * (1 - ss((t - t0) / .2))
            spr = sprite(("cap", s_, kind), lambda: A.cap_sprite(s_, kind)); blit(fr, spr, W / 2, y, u * min(1, 1500 / spr.shape[1]), fio(t, t0, t1, .2), rot=-4 if kind == "red" else 0)
    if t < .3 or t > END - .5: u = cl(t / .3) if t < 1 else cl((END - t) / .5); fr = cv2.addWeighted(fr, u, np.full_like(fr, 255), 1 - u, 0)
    return fr
def build_audio():
    a = M + "audio/"; subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a + "ship2.mp3", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100", "-ac", "1", "-ar", "44100", a + "v2n.wav"], check=True)
    with wave.open(a + "v2n.wav") as w: r = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    SRR = 44100; x = np.zeros(int(END * SRR), np.float32); cs = [0.0] + [vw(c) for c, _ in CUTS if c > 0] + [len(r) / SRR]; g = 0
    for n, (p, q) in enumerate(zip(cs, cs[1:])):                      # place the pieces sample by sample
        g += CUTS[n][1]; y = r[int(p * SRR):int(q * SRR)]; o = int((p + g) * SRR); x[o:o + len(y)] = y[:len(x) - o]
    with wave.open(a + "sv2.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SRR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    h = 1470; env = np.array([np.sqrt(np.mean(x[i * h:(i + 1) * h] ** 2) + 1e-9) if i * h < len(x) else 0 for i in range(int(END * FPS) + 2)]); return np.convolve(env / env.max(), np.ones(3) / 3, "same")
if __name__ == "__main__":
    S.ENV = build_audio()
    if sys.argv[1] == "still":
        for s in sys.argv[2:]: cv2.imwrite(f"/tmp/s_{s}.jpg", cv2.cvtColor(cv2.resize(frame(float(s)), (960, 540), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2BGR))
    else:
        i0, i1 = int(sys.argv[2]), int(sys.argv[3]); t0 = time.time()
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-threads", "1", "-pix_fmt", "yuv420p", "-vf", "scale=out_color_matrix=bt709", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", M + f"out/k_{sys.argv[4]}.mp4"], stdin=subprocess.PIPE)
        for i in range(i0, i1): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); p.wait(); print("done", i0, i1, round(time.time() - t0))
