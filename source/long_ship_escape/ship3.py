# room 3: cabin 20, who is the liar? (Saeed: "on deck in the storm", but he is completely dry)
from shipkit import *
if not os.path.exists(M + "ship3_timing_ar.json"): make_timing(3, "k3.txt")
R = Room(3, [(-1, 3.0), (31.2, 9.7)]); v = R.v
C0 = v(30.89) + .3; C1 = C0 + 10; END = v(53.96) + 3.2
CABIN = load("c_bg"); DARK = cv2.convertScaleAbs(CABIN, alpha=.28)
NM = ["ليلى", "سعيد", "هاني"]; SAY = ["كنتُ أقرأُ في الصالة!", "كنتُ على السطح!", "كنتُ أغسلُ الصحون!"]; FULL = ["كنتُ أقرأُ كتاباً في الصالة!", "كنتُ على السطح… أربطُ القوارب!", "كنتُ أغسلُ الصحون!"]
COL = [(200, 40, 130, 255), (30, 100, 200, 255), (214, 60, 20, 255)]; PX = [330, 688, 1046]; FEET = 566; HT = [360, 384, 380]; VC = (688, 610); VS = .44
CHR = [sprite(("c3", n), lambda n=n: cimg(n, 940, False)) for n in ("laila", "saeed", "hani")]; SHK = sprite("saeed_sh", lambda: cimg("saeed_sh", 940, False))
VIC = sprite("victim", lambda: cimg("victim", 309, False)); LAMP = sprite("lamp", lambda: cimg("lamp", 294)); RAG = sprite("rag", lambda: cimg("rag", 380)); EVID.append((RAG, .11))
COOK = [sprite(("ck", n), lambda n=n: cimg(n, 760)) for n in ("salem", "marwan", "nader")]
T_L = v(4.95); T_S = v(12.75); SP = [v(17.18), v(20.30), v(23.82)]; SE = [v(20.15), v(23.6), v(26.35)]
T_REV = v(32.26); T_WIN = v(35.12); T_DRY = v(36.55); T_BED = v(41.2); T_FLY = v(47.6); T_WH = v(48.5)
WIDE = (688, 384, 1340); zc = lambda i: (min(max(PX[i], 506), 870), 338, 1000)
CAM = [(0, *WIDE), (v(3.2), *WIDE), (T_L - .05, *WIDE), (T_L + .5, 688, 592, 570), (v(9.1), 688, 592, 545), (v(9.8), 688, 330, 900), (v(12.4), 688, 330, 900), (T_S + .2, *WIDE), (SP[0] - .1, *WIDE)]
for i in range(3): CAM += [(SP[i] + .4, *zc(i)), (SE[i], *zc(i))]
CAM += [(v(26.9), *WIDE), (v(32.1), *WIDE), (T_REV + .4, 688, 370, 760), (T_WIN - .1, 688, 370, 730), (T_WIN + .4, 688, 235, 560), (T_DRY - .05, 688, 235, 540), (T_DRY + .4, 688, 385, 750), (v(39.1), 688, 385, 720), (v(39.6), *WIDE), (T_BED - .1, *WIDE), (T_BED + .6, 700, 590, 610), (v(43.1), 700, 592, 590), (v(46.4), 700, 592, 580), (T_WH - .2, 700, 592, 590), (T_WH + .3, *WIDE)]
S.POSES[:] = [(0, "T12"), (T_L, "T29"), (v(9.35), "T27"), (v(12.83), "T08"), (v(26.48), "T13"), (v(39.28), "T13"), (v(48.55), "T28"), (v(51.12), "T08"), (v(52.34), "T29")]
rn = np.random.RandomState(8); DR = rn.rand(60, 3); FL = [T_L + .02, v(11.5), v(21.6), C0 + 4.2, T_WIN + .45, v(48.0)]
def rain(fr, cam, t, sx, sy):
    for a, b, c in DR:
        x = 688 + (a * 2 - 1) * 108; y = 120 + ((b + t * (1.7 + c)) % 1) * 220
        if (x - 688) ** 2 + (y - 228) ** 2 > 100 ** 2 or (x - 6 - 688) ** 2 + (y + 16 - 228) ** 2 > 106 ** 2: continue
        X, Y, k = w2s(cam, x, y); cv2.line(fr, (int(X + sx), int(Y + sy)), (int(X - 5 * k + sx), int(Y + 16 * k + sy)), (205, 235, 255), max(2, int(1.8 * k)), cv2.LINE_AA)
def flash(t): return max([0] + [math.exp(-(t - a) * 7) for a in FL if 0 <= t - a < .7])
def scene(t):
    sx, sy = 4 * math.sin(t * 1.1), 6 * math.sin(t * 1.7)
    for a, m in ((T_L, 26), (T_S + .3, 10), (T_REV, 16), (T_WIN + .4, 12), (T_DRY + .5, 14), (v(52.34), 12)):
        if a <= t < a + .45: q = 1 - (t - a) / .45; sx += m * q * math.sin(t * 90); sy += m * q * math.cos(t * 77)
    cam = track(CAM, t); fr = cam_frame(DARK if t < T_L else CABIN, *cam, sx, sy); k = w2s(cam, 0, 0)[2]; e = S.ENV[min(len(S.ENV) - 1, int(t * FPS))]
    if t >= T_L: rain(fr, cam, t, sx, sy)
    P = lambda x, y: (w2s(cam, x, y)[0] + sx, w2s(cam, x, y)[1] + sy)
    out = ss((t - v(41.0)) / .3)
    if t >= T_S and out < 1:
        for i in range(3):
            t0 = T_S + .1 + .22 * i
            if t < t0 or (i == 1 and T_WIN + .05 <= t < T_DRY - .02): continue
            sp = SHK if i == 1 and t >= T_REV else CHR[i]; s = HT[i] * k / 940; talk = SP[i] <= t < SE[i]; X, Y = P(PX[i], FEET); drop = (1 - ob((t - t0) / .4)) * 300 * k
            cv2.ellipse(fr, (int(X), int(Y - 2 * k)), (int(72 * k), int(11 * k)), 0, 0, 360, (165, 70, 25), -1, cv2.LINE_AA)
            if i == 2: cv2.ellipse(fr, (int(X + 6 * k), int(Y + 2 * k)), (int(80 * k), int(13 * k)), 0, 0, 360, (120, 205, 240), -1, cv2.LINE_AA); cv2.ellipse(fr, (int(X - 10 * k), int(Y)), (int(32 * k), int(4 * k)), 0, 0, 360, (225, 246, 255), -1, cv2.LINE_AA)
            dx = 4 * math.sin(t * 40) * k if i == 1 and t >= T_REV else (1.5 * math.sin(t * 16) * k if i == 2 else 0); b = 1 + .006 * math.sin(t * 2.2 + i); sh = sp.shape[0] * s * b
            blit(fr, sp, X + dx, Y - sh / 2 - drop - (9 * e * abs(math.sin(t * 11)) * k if talk else 0), s * b, 1 - out, rot=1.1 * math.sin(t * 1.8 + i * 1.7) + (2.2 * math.sin(t * 9) * e if talk else 0))
            if i == 2 and drop < 1:
                for j in range(5):
                    ph = (t * .9 + j * .23) % 1; X2, Y2 = P(PX[2] + (-52, 50, -20, 34, 60)[j], 440 + 158 * ph * ph + (j % 2) * 8); cv2.circle(fr, (int(X2), int(Y2)), int(4.5 * k), (30, 110, 190), -1, cv2.LINE_AA); cv2.circle(fr, (int(X2), int(Y2)), int(3 * k), (170, 228, 255), -1, cv2.LINE_AA)
    if t >= T_L:                                                          # the victim stays on the floor, in front of everyone
        X, Y = P(VC[0], VC[1] + 42); cv2.ellipse(fr, (int(X), int(Y)), (int(250 * k), int(13 * k)), 0, 0, 360, (160, 66, 22), -1, cv2.LINE_AA); X, Y = P(*VC); blit(fr, VIC, X, Y, VS * k)
        if t < T_S: X, Y = P(985, 640); blit(fr, LAMP, X, Y, .24 * k)
    f = flash(t)
    if f > .02: fr = cv2.addWeighted(fr, 1 - .5 * f, np.full_like(fr, 255), .5 * f, 0)
    if v(3.22) - .2 <= t < T_L + .2:                                       # key opens the cabin
        u = t - v(3.0); blit(fr, KEY, W / 2, 520, 1.0 * ob(u / .4) * (1 + .5 * ss((t - T_L + .1) / .3)), 1 - ss((t - T_L + .1) / .3), rot=-70 * ss((t - v(4.0)) / .35)); sparkles(fr, t, W / 2, 520, 340, 270)
    if t >= SE[2]:
        ta = 1 - ss((t - v(31.7)) / .3)
        for i in range(3):
            tt = v(26.5) + .1 * i
            if t >= tt and ta > 0: X, _ = P(PX[i], 0); blit(fr, sprite(("t3", i), lambda: tag(NM[i], SAY[i], COL[i], 440)), X, 1012, ob((t - tt) / .3) * (1 + .02 * math.sin(t * 4 + i)), ta)
    if T_REV + .1 <= t < T_WIN: X, Y = P(688, 250); ring(fr, X, Y, 128 * k, 85 * k, (t - T_REV - .1) / .35)
    if T_WIN + .4 <= t < T_DRY: X, Y = P(688, 228); ring(fr, X, Y, 158 * k, 122 * k, (t - T_WIN - .4) / .35)
    if T_DRY + .5 <= t < v(39.15): X, Y = P(688, 372); ring(fr, X, Y, 118 * k, 118 * k, (t - T_DRY - .5) / .4, (40, 200, 90))
    heart_loss(fr, t, v(39.28), v(40.19), v(41.1), 520)
    tg = v(42.43)
    if tg <= t < T_FLY + .75:                                              # torn white cloth from his fist
        FX, FY = P(VC[0] + VS * 102, VC[1] + VS * 100); u = ss((t - tg - .25) / .5); s = .3 * ob((t - tg) / .3) * (1 - u) + 1.05 * u; X, Y = FX + (960 - FX) * u, FY + (500 - FY) * u
        if t < T_FLY:
            if u >= 1: sparkles(fr, t, X, Y, 360, 250)
            blit(fr, RAG, X, Y, s * (1 + .02 * math.sin(t * 5)), 1, rot=4 * math.sin(t * 2.4))
        else: fly(fr, t, T_FLY, RAG, 960, 500, 1.05, 3)
    if T_WH + .1 <= t < v(51.0):                                           # who wears white here?
        for i in range(3): blit(fr, COOK[i], 560 + 400 * i, 640 + 420 * (1 - ob((t - T_WH - .1 - .15 * i) / .4)), .98, 1 - ss((t - v(50.8)) / .2), rot=1.5 * math.sin(t * 3 + i))
        blit(fr, sprite("qm3", lambda: fancy("؟", 260)), 1660, 420, ob((t - v(49.2)) / .35), 1 - ss((t - v(50.8)) / .2), rot=8 * math.sin(t * 5))
    if MAPD + .3 <= t < v(3.0) or T_L + .1 <= t < T_S: draw_tops(fr, t, W - 235)
    elif v(39.28) <= t < v(41.1): draw_tops(fr, t, 235)
    elif t >= v(51.05): draw_tops(fr, t, 235)
    top_ui(fr, t, 3, v(32.4), 2, T_FLY + .75, .42 + .08 * cl(t / 65)); watch(fr, t, C0, 10, 1790, 290); banner(fr, t, MAPD + .25, v(1.53), v(2.95), 3, "الكبينة 20"); return fr
CAPS = [(v(3.22), T_L - .1, "فتحنا البابَ بالمفتاح…", "cap", 1000), (v(5.08), v(6.2), "ويا للهول!", "red", 250), (v(6.31), v(8.0), "رجلٌ ملقى على الأرض!", "cap", 1000), (v(8.13), v(9.2), "فاقدُ الوعي!", "red", 250), (v(9.35), v(12.6), "أحدُهم ضربَه قبلَ ساعة… وسطَ العاصفة!", "cap", 1000),
        (v(12.83), v(14.9), "3 مشتبهٍ بهم!", "big", 215), (v(15.02), SP[0] - .1, "واحدٌ منهم كذّاب!", "red", 215), (v(26.48), v(29.4), "انظرْ إلى كلِّ التفاصيل… مَن الكذّاب؟", "cap", 215), (v(29.54), C0 + .9, "معك 10 ثوانٍ!", "gold", 215), (C0 + 1, C1, "مَن الكذّاب؟", "cap", 215),
        (v(31.53), v(32.2), "إنّه…", "big", 215), (T_REV, v(33.0), "سعيد!", "red", 930), (v(33.05), T_WIN, "يقول: كنتُ على السطح!", "cap", 1000), (v(35.20), T_DRY, "والمطرُ غزير!", "big", 930), (v(36.9), v(39.1), "ثيابُه جافّةٌ تماماً!", "red", 930),
        (v(39.28), v(41.1), "هل أخطأت؟ احذفْ قلباً!", "cap", 1000), (v(41.30), v(42.4), "وفي يدِ الرجل…", "cap", 1000), (v(42.43), v(44.05), "قطعةُ قماشٍ بيضاء!", "cap", 1010), (v(44.15), v(46.7), "رأى السارق… ومزّقَ ثوبَه!", "cap", 1000), (v(46.78), v(48.3), "هذا دليلُنا الثالث!", "cap", 1000),
        (T_WH + .1, v(51.0), "مَن يلبسُ الأبيضَ على هذه السفينة؟", "cap", 1000), (v(51.12), v(52.25), "هيّا إلى المطعم!", "big", 330), (v(52.34), v(53.96) + .3, "هناك شخصٌ في خطر!", "red", 330), (v(53.96) + .5, END, "التالي: مَن في خطر؟", "gold", 330)]
CAPS += [(SP[i] + .1, SE[i], f"{NM[i]}: {FULL[i]}", "cap", 192) for i in range(3)]
frame = lambda t: compose(t, END, lambda q: walk(q, 2, 3, .42), scene, CAPS)
if __name__ == "__main__":
    if sys.argv[1] == "mix":
        ev = [(.1, 'whoosh', .35)] + [(.75 + .2 * i, 'click', .2) for i in range(7)] + [(2.3, 'whoosh', .35), (MAPD + .3, 'hit', .25), (v(1.55), 'card', .45), (v(3.1), 'chime', .35), (v(4.1), 'chain', .4), (T_L, 'hit', .7), (T_L + .02, 'bigw', .45), (v(8.15), 'hit', .3)]
        ev += [(T_S + .1, 'whoosh', .35)] + [(T_S + .2 + .22 * i, 'pop', .4) for i in range(3)] + [(v(15.05), 'hit', .35)] + [(x + .1, 'whoosh', .22) for x in SP] + [(v(26.5) + .1 * i, 'card', .35) for i in range(3)] + [(C0 + i, ('tick', 'tock')[i % 2], .7) for i in range(10)]
        ev += [(T_REV, 'hit', .5), (T_REV + .1, 'flute', .35), (v(32.95), 'wow', .45), (T_WIN + .15, 'whoosh', .35), (T_WIN + .45, 'hit', .3), (T_DRY + .1, 'whoosh', .3), (T_DRY + .55, 'card', .45), (v(40.19), 'err', .3), (T_BED + .3, 'whoosh', .3), (v(42.43), 'paper', .4), (v(42.95), 'chime', .4), (v(45.5), 'paper', .35), (T_FLY + .3, 'whoosh', .25), (T_FLY + .75, 'bell', .35)]
        ev += [(T_WH + .2 + .15 * i, 'pop', .4) for i in range(3)] + [(v(49.2), 'card', .4), (v(51.12), 'whoosh', .3), (v(52.34), 'hit', .45), (v(53.96) + .55, 'cine', .4)]
        sound(R, END, ev, [(0, 0), (.3, .22), (MAPD - .3, .22), (MAPD + .4, .10), (T_L, .13), (T_WIN - .1, .13), (T_WIN + .3, .5), (T_DRY - .1, .5), (T_DRY + .3, .1), (END - .6, .1), (END, 0)], 48)
    else: main(R, frame, END)
