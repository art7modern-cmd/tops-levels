# room 7: map room, three chests, only ONE sentence is true -> blue
from shipkit import *
if not os.path.exists(M + "ship7_timing_ar.json"): make_timing(7, "k7.txt")
R = Room(7, [(-1, 3.0), (27.1, 9.7)]); v = R.v
C0 = v(26.88) + .25; C1 = C0 + 10; END = v(54.71) + 3.2
BG = load("m_bg")
for n, h_, s_ in (("rag", 380, .11), ("blue", 520, .075), ("glove", 520, .115), ("bottle", 520, .115)): EVID.append((sprite(n, lambda n=n, h_=h_: cimg(n, h_)), s_))
def letter():
    im = cimg("letter", 760, False); d = ImageDraw.Draw(im); f = font(62); d.text((im.width * .49, 128), L("نلتقي في العيادة"), font=f, fill=(110, 40, 20, 255), anchor="mm"); d.text((im.width * .49, 214), L("منتصفَ الليل!"), font=font(56), fill=(190, 40, 40, 255), anchor="mm"); return with_shadow(im, 8, 12, .4, 24)
LET = sprite("letter7", letter); EVID.append((LET, .08))
CO = ["red", "blue", "yellow"]; SAY = [("السرُّ", "هنا!"), ("السرُّ", "ليسَ هنا!"), ("السرُّ ليسَ", "في الأحمر!")]; LINE = ["السرُّ هنا!", "السرُّ ليسَ هنا!", "السرُّ ليسَ في الأحمر!"]; NM = ["الأحمر", "الأزرق", "الأصفر"]
def chest(i, text=True):
    im = cimg("ch_" + CO[i], 760, False)
    if text:
        for j, s in enumerate(SAY[i]):
            z = 118
            while ImageDraw.Draw(im).textlength(L(s), font=font(z)) > im.width * .68: z -= 4
            ImageDraw.Draw(im).text((im.width * .5, im.height * (.605 + .185 * j)), L(s), font=font(z), fill=WHITE if i < 2 else NAVY + (255,), anchor="mm", stroke_width=7, stroke_fill=((90, 10, 20, 255), (10, 40, 100, 255), (255, 244, 190, 255))[i])
    return im
CH0 = [sprite(("c7", i), lambda i=i: chest(i, False)) for i in range(3)]; CHT = [sprite(("c7t", i), lambda i=i: chest(i)) for i in range(3)]
OPEN = sprite("ch_open", lambda: cimg("ch_open", 1200, False)); PY, PW = sprite("pyell", lambda: cimg("par_yell", 760)), sprite("pwise", lambda: cimg("par_wise", 720))
OKI = sprite("ick", lambda: Image.open(K + "short24/raw22/ic_check.png").convert("RGBA")); NOI = sprite("icx", lambda: Image.open(K + "short21/raw22/ic_x.png").convert("RGBA"))
PX = [352, 688, 1024]; FY = 716; CHH = 278
T_CH = v(3.1); T_P = v(7.2); T_W = v(9.5); SP = [v(12.51), v(15.47), v(18.88)]; TX = [v(14.2), v(17.2), v(20.6)]; SE = [v(15.3), v(18.75), v(22.35)]
T_REV = v(28.10); TESTS = [(v(29.6), v(30.9), 0, (1, 1, 0)), (v(33.1), v(34.5), 2, (0, 1, 1)), (v(37.1), v(38.3), 1, (0, 0, 1))]; TE = [v(33.0), v(37.0), v(40.6)]
T_OP = v(42.9); T_LET = v(46.6); T_FLY = v(52.6); T_END = v(53.6)
WIDE = (688, 384, 1340); zc = lambda i: (min(max(PX[i], 430), 946), 560, 720)
CAM = [(0, *WIDE), (T_CH, *WIDE), (T_CH + .5, 688, 470, 1100), (v(6.9), 688, 470, 1080), (T_P + .1, *WIDE), (SP[0] - .1, *WIDE)]
for i in range(3): CAM += [(SP[i] + .4, *zc(i)), (SE[i], *zc(i))]
CAM += [(v(22.8), *WIDE), (T_REV - .05, *WIDE), (T_REV + .3, 688, 520, 860), (v(29.3), 688, 520, 840), (v(29.6), 688, 470, 1120), (v(40.6), 688, 470, 1100), (v(40.8), *WIDE), (T_OP - .1, *WIDE), (T_OP + .4, 688, 500, 860), (T_LET - .1, 688, 500, 830), (T_LET + .4, *WIDE)]
S.POSES[:] = [(0, "T12"), (T_CH, "T08"), (v(22.55), "T27"), (v(40.73), "T13"), (T_END, "T08"), (v(54.71) + .4, "T10")]
def scene(t):
    sx, sy = 4 * math.sin(t * 1.1), 6 * math.sin(t * 1.7)
    for a, m in ((T_P, 16), (v(8.66), 20), (T_REV, 14), (T_OP + .05, 18), (v(44.2), 8)):
        if a <= t < a + .45: q = 1 - (t - a) / .45; sx += m * q * math.sin(t * 90); sy += m * q * math.cos(t * 77)
    cam = track(CAM, t); fr = cam_frame(BG, *cam, sx, sy); e = S.ENV[min(len(S.ENV) - 1, int(t * FPS))]; k = w2s(cam, 0, 0)[2]; P = lambda x, y: (w2s(cam, x, y)[0] + sx, w2s(cam, x, y)[1] + sy)
    test = next((x for x, te in zip(TESTS, TE) if x[0] <= t < te), None)
    for i in range(3):
        t0 = T_CH + .1 + .22 * i
        if t < t0: continue
        opened = i == 1 and t >= T_OP; X, Y = P(PX[i], FY); cv2.ellipse(fr, (int(X), int(Y - 3 * k)), (int(150 * k), int(13 * k)), 0, 0, 360, (74, 20, 84), -1, cv2.LINE_AA)
        talk = SP[i] <= t < SE[i]; drop = (1 - ob((t - t0) / .4)) * 330 * k; hop = 9 * e * abs(math.sin(t * 11)) * k if talk else 0
        fade = 1.0
        if opened: sp = OPEN; h = 278 * 577 / 363 * .8; s = h * k / sp.shape[0] * (1 + .12 * (1 - ob((t - T_OP) / .4)))
        else: sp = CHT[i] if t >= TX[i] else CH0[i]; s = CHH * k / sp.shape[0]
        pulse = 1 + (.04 * math.sin(t * 9) if (T_REV <= t < v(29.4) and i == 1) or (test and test[2] == i) else 0)
        blit(fr, sp, X, Y - sp.shape[0] * s * pulse / 2 - drop - hop, s * pulse, fade, rot=1.8 * math.sin(t * 9) * e if talk else 0)
    if T_OP <= t < T_OP + 1.4: X, Y = P(688, 520); confetti(fr, t, T_OP + .05, X, Y, 50, 3)
    if T_REV + .15 <= t < v(29.5): X, Y = P(688, 572); ring(fr, X, Y, 178 * k, 160 * k, (t - T_REV - .15) / .35)
    if test:                                                                  # try each chest: which sentences come true?
        t0, t1, w_, mk = test; X, Y = P(PX[w_], FY - CHH - 62); blit(fr, S.COMP, X, Y + 8 * math.sin(t * 6), .27 * k * ob((t - t0) / .35), 1, rot=8 * math.sin(t * 4))
        for i in range(3):
            ti = t1 + .22 * i
            if t >= ti: X, Y = P(PX[i] + 118, FY - CHH + 14); blit(fr, OKI if mk[i] else NOI, X, Y, .95 * k * ob((t - ti) / .3))
        t2 = t1 + .85
        if t >= t2: n = sum(mk); blit(fr, sprite(("vd", n), lambda: fancy("جملتانِ صحيحتان ✗".replace(" ✗", "!") if n == 2 else "جملةٌ واحدةٌ صحيحة!", 105)), W / 2, 215, ob((t - t2) / .3) * (1 + (.03 * math.sin(t * 8) if n == 1 else 0)))
    # parrot
    if T_P <= t < T_W: u = ob((t - T_P) / .35); blit(fr, PY, W / 2, 470 + 14 * math.sin(t * 13), 1.12 * u * (1 + .05 * e), 1 - ss((t - T_W + .2) / .2), rot=5 * math.sin(t * 15))
    elif T_W <= t < T_OP:
        z = 1 - ss((t - SP[0] + .3) / .5); z = max(z, 0)
        if t < SP[0] + .3: X, Y = P(1188, 172); x = X + (W / 2 - X) * z; y = Y + (520 - Y) * z; s = .27 * k + (1.0 - .27 * k) * z; blit(fr, PW, x, y, s * ob((t - T_W + .05) / .3), 1, rot=2.5 * math.sin(t * 7))
        else: X, Y = P(1190, 172); blit(fr, PW, X, Y - 5 * abs(math.sin(t * 2.2)) * k, .27 * k, 1, rot=2.5 * math.sin(t * 2.6))
    if t >= T_OP: X, Y = P(1190, 172); blit(fr, PW, X, Y - 5 * abs(math.sin(t * 2.2)) * k, .27 * k, 1, rot=2.5 * math.sin(t * 2.6))
    heart_loss(fr, t, v(40.73), v(41.71), T_OP - .1, 470)
    if T_LET <= t < T_FLY + .75:
        X, Y = P(688, 560); u = ss((t - T_LET - .15) / .5)
        if t < T_FLY:
            if u >= 1: sparkles(fr, t, 960, 510, 430, 330)
            blit(fr, LET, X + (960 - X) * u, Y + (510 - Y) * u, .25 * ob((t - T_LET) / .25) * (1 - u) + 1.05 * u, 1, rot=2.5 * math.sin(t * 2.2) * u)
        else: fly(fr, t, T_FLY, LET, 960, 510, 1.05, 7)
    if MAPD + .3 <= t < v(6.9): draw_tops(fr, t, W - 235)
    elif v(40.73) <= t < T_OP - .1 or t >= T_END: draw_tops(fr, t, 235)
    top_ui(fr, t, 7, T_REV + .3, 6, T_FLY + .75, .66 + .06 * cl(t / 70)); watch(fr, t, C0, 10, 210, 430); banner(fr, t, MAPD + .25, v(1.58), v(3.0), 7, "غرفةُ الخرائط"); return fr
CAPS = [(v(3.14), v(4.45), "3 صناديق…", "cap", 1010), (v(4.54), T_P - .05, "في واحدٍ منها سرُّ البوصلة!", "cap", 1010), (v(8.66), T_W - .05, "انتبه!", "red", 900), (v(9.56), SP[0] - .1, "جملةٌ واحدةٌ فقط… صحيحة!", "big", 950),
        (v(22.55), v(25.45), "في أيِّ صندوقٍ السرّ؟", "cap", 195), (v(25.53), C0 + .9, "معك 10 ثوانٍ!", "gold", 200), (C0 + 1, C1, "جملةٌ واحدةٌ فقط صحيحة!", "cap", 195), (T_REV, v(29.5), "الأزرق!", "red", 220),
        (TESTS[0][0], TE[0], "لو كانَ في الأحمر…", "cap", 1010), (TESTS[1][0], TE[1], "لو كانَ في الأصفر…", "cap", 1010), (TESTS[2][0], TE[2], "أمّا في الأزرق…", "cap", 1010), (v(40.73), T_OP - .1, "هل أخطأت؟ احذفْ قلباً!", "cap", 1010),
        (v(42.91), v(44.05), "فتحنا الصندوق!", "cap", 1010), (v(44.13), v(45.8), "البوصلةُ ليستْ هنا!", "red", 960), (v(45.9), v(47.65), "لكنْ… هناك رسالة!", "cap", 1010), (v(47.77), v(51.8), "نلتقي في العيادة… عندَ منتصفِ الليل!", "cap", 1010), (v(51.96), T_END - .05, "هذا دليلُنا السابع!", "cap", 1010),
        (v(53.66), v(54.71) + .25, "هيّا إلى العيادة!", "big", 330), (v(54.71) + .4, END, "التالي: ماذا تغيّر؟", "gold", 330)]
CAPS += [(SP[i] + .1, SE[i], f"{NM[i]}: {LINE[i]}", "cap", 195) for i in range(3)]
frame = lambda t: compose(t, END, lambda q: walk(q, 6, 7, .66), scene, CAPS)
if __name__ == "__main__":
    if sys.argv[1] == "mix":
        ev = [(.1, 'whoosh', .35)] + [(.75 + .2 * i, 'click', .2) for i in range(7)] + [(2.3, 'whoosh', .35), (MAPD + .3, 'hit', .25), (v(1.6), 'card', .45)] + [(T_CH + .3 + .22 * i, 'pop', .5) for i in range(3)] + [(v(6.0), 'chime', .35)]
        ev += [(T_P, 'whoosh', .4), (v(8.66), 'hit', .5), (v(9.6), 'card', .4)] + [(x + .1, 'whoosh', .22) for x in SP] + [(x, 'card', .45) for x in TX] + [(C0 + i, ('tick', 'tock')[i % 2], .7) for i in range(10)] + [(T_REV, 'hit', .5), (T_REV + .1, 'flute', .35)]
        for t0, t1, w_, mk in TESTS: ev += [(t0 + .05, 'chime', .3)] + [(t1 + .22 * i, 'bell' if mk[i] else 'card', .28 if mk[i] else .4) for i in range(3)] + [(t1 + .88, 'flute' if sum(mk) == 1 else 'err', .45 if sum(mk) == 1 else .26)]
        ev += [(v(41.71), 'err', .3), (T_OP, 'chain', .4), (T_OP + .05, 'hit', .4), (v(44.2), 'err', .25), (T_LET, 'paper', .45), (T_LET + .4, 'chime', .4), (T_FLY + .3, 'whoosh', .25), (T_FLY + .75, 'bell', .35), (v(53.66), 'whoosh', .3), (v(54.71) + .45, 'cine', .4)]
        sound(R, END, ev, [(0, 0), (.3, .22), (MAPD - .3, .22), (MAPD + .4, .06), (END - .6, .06), (END, 0)], 40)
    else: main(R, frame, END)
