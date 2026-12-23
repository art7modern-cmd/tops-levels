# room 8: infirmary, memory puzzle: lights go out, Wael's sling moves to the other arm
from shipkit import *
if not os.path.exists(M + "ship8_timing_ar.json"): make_timing(8, "k8.txt")
R = Room(8, [(-1, 3.0), (25.55, 9.7)]); v = R.v
C0 = v(25.28) + .25; C1 = C0 + 10; END = v(51.15) + 3.2
BG = load("d_bg"); DK = cv2.convertScaleAbs(BG, alpha=.07)
for n, h_, s_ in (("rag", 380, .11), ("blue", 520, .075), ("glove", 520, .115), ("bottle", 520, .115)): EVID.append((sprite(n, lambda n=n, h_=h_: cimg(n, h_)), s_))
def letter():
    im = cimg("letter", 760, False); d = ImageDraw.Draw(im); d.text((im.width * .49, 128), L("نلتقي في العيادة"), font=font(62), fill=(110, 40, 20, 255), anchor="mm"); return with_shadow(im, 8, 12, .4, 24)
EVID.append((sprite("letter7", letter), .08)); NEED = sprite("needle", lambda: cimg("needle", 560)); EVID.append((NEED, .11))
NM = ["سعاد", "منير", "وائل"]; SAY = ["رأسُها يؤلمُها!", "ساقُه مكسورة!", "يدُه مكسورة!"]; COL = [(30, 90, 190, 255), (224, 96, 16, 255), (130, 50, 180, 255)]
SPR = [sprite(("p8", n), lambda n=n: cimg(n, 980, False)) for n in ("suad", "mounir", "wael")]; W2 = sprite("wael2", lambda: cimg("wael2", 980, False)); HI, SH = sprite("doc_hi", lambda: cimg("doc_hi", 1000, False)), sprite("doc_shrug", lambda: cimg("doc_shrug", 1000, False))
PX = [290, 612, 922]; HT = [432, 412, 442]; FY = 706; DX8 = 1205
T_D = v(2.65); T_P = v(5.1); SP = [v(7.28), v(9.67), v(11.92)]; SE = [v(9.5), v(11.8), v(13.9)]; T_OFF = v(17.4); T_ON = v(19.61); T_REV = v(26.67); T_CMP = v(27.4); T_SRY = v(30.9); T_BED = v(36.7); T_N = v(39.0); T_FLY = v(43.3); T_DOC = v(46.1); T_ST = v(48.5)
WIDE = (688, 384, 1340); zc = lambda i: (min(max(PX[i], 420), 956), 480, 800)
CAM = [(0, *WIDE), (T_D, *WIDE), (T_D + .5, 700, 430, 900), (T_P - .1, 700, 430, 880), (T_P + .3, *WIDE), (SP[0] - .1, *WIDE)]
for i in range(3): CAM += [(SP[i] + .35, *zc(i)), (SE[i], *zc(i))]
CAM += [(v(14.3), *WIDE), (T_REV - .05, *WIDE), (T_REV + .3, 900, 470, 800), (T_CMP - .05, 900, 470, 790), (T_CMP + .3, *WIDE), (T_SRY - .05, *WIDE), (T_SRY + .35, 900, 470, 780), (v(34.4), 900, 470, 760), (v(34.6), *WIDE), (T_BED, *WIDE), (T_BED + .7, 706, 480, 470), (v(38.9), 706, 484, 420), (T_FLY + .5, 706, 484, 420), (T_DOC - .25, 706, 470, 520), (T_DOC + .25, 960, 440, 760), (v(48.3), 966, 440, 740), (T_ST + .1, *WIDE)]
S.POSES[:] = [(0, "T12"), (v(14.0), "T22"), (T_OFF, "T29"), (v(34.63), "T13"), (T_ST, "T27"), (v(49.13), "T08"), (v(51.15) + .4, "T10")]
def wcard(orig):
    q = 2; w, h = 520, 640; im = Image.new("RGBA", (w * q, h * q), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((4, 4, w * q - 5, h * q - 5), radius=40 * q, fill=(228, 246, 252, 255), outline=(255, 205, 70, 255), width=9 * q)
    p = png("wael" if orig else "wael2").crop((0, 0, 223, 430)); s = (h - 130) * q / 430; p = p.resize((int(223 * s), int(430 * s)), Image.LANCZOS); im.alpha_composite(p, (int(w * q / 2 - p.width / 2), 18 * q))
    d.rounded_rectangle((10 * q, (h - 118) * q, (w - 10) * q, (h - 10) * q), radius=34 * q, fill=(18, 30, 70, 255)); d.text((w * q / 2, (h - 62) * q), L("قبل" if orig else "الآن"), font=font(78 * q), fill=(255, 214, 80, 255), anchor="mm"); return with_shadow(im.resize((w, h), Image.LANCZOS), 10, 14, .45, 26)
K1, K2 = sprite("kc1", lambda: wcard(True)), sprite("kc2", lambda: wcard(False))
def scene(t):
    dark = T_OFF <= t < T_ON; sx, sy = 4 * math.sin(t * 1.1), 6 * math.sin(t * 1.7)
    for a, m in ((T_OFF, 22), (T_REV, 14), (T_ON, 8), (v(49.2), 12), (v(49.8), 13), (v(50.4), 14)):
        if a <= t < a + .4: q = 1 - (t - a) / .4; sx += m * q * math.sin(t * 90); sy += m * q * math.cos(t * 77)
    fl = T_OFF - .5 <= t < T_OFF and int(t * 20) % 3 == 0
    cam = track(CAM, t); fr = cam_frame(DK if dark else BG, *cam, sx, sy); e = S.ENV[min(len(S.ENV) - 1, int(t * FPS))]; k = w2s(cam, 0, 0)[2]; P = lambda x, y: (w2s(cam, x, y)[0] + sx, w2s(cam, x, y)[1] + sy)
    if T_N - 1.3 <= t < v(40.31): X, Y = P(712, 508); blit(fr, NEED, X, Y, .072 * k, 1, rot=-58); sparkles(fr, t, X, Y, 42 * k, 24 * k)
    if not dark:
        def person(sp, x, h, t0, i, talk=False, a=1.0):
            X, Y = P(x, FY); s = h * k / sp.shape[0]; drop = (1 - ob((t - t0) / .4)) * 420 * k; b = 1 + .006 * math.sin(t * 2.1 + i); cv2.ellipse(fr, (int(X), int(Y - 2 * k)), (int(88 * k), int(11 * k)), 0, 0, 360, (150, 190, 222), -1, cv2.LINE_AA) if a > .9 else None
            blit(fr, sp, X, Y - sp.shape[0] * s * b / 2 - drop - (9 * e * abs(math.sin(t * 11)) * k if talk else 0), s * b, a, rot=.9 * math.sin(t * 1.7 + i) + (1.8 * math.sin(t * 9) * e if talk else 0))
        hide = ss((t - T_BED - .25) / .3) if t < T_DOC - .15 else 1
        if t >= T_P and hide < 1:
            for i in range(3):
                t0 = T_P + .15 + .22 * i
                if t >= t0: person(W2 if i == 2 and t >= T_ON else SPR[i], PX[i], HT[i], t0, i, SP[i] <= t < SE[i] or (i == 2 and T_SRY <= t < v(34.4)), 1 - hide)
        if T_D <= t < T_P: person(HI, 700, 452, T_D, 5, True)
        elif T_P <= t and hide < 1: person(HI, DX8, 446, -9, 5, False, 1 - hide)
        if T_DOC - .1 <= t < T_ST + .05: person(SH, 960, 452, T_DOC - .1, 5, t < v(48.3))
    else:                                                                       # only eyes in the dark
        for i, (x, y) in enumerate(((286, 332), (612, 340), (922, 345), (1199, 338))):
            X, Y = P(x, y); bl = 0.12 if (t * 1.3 + i * .37) % 1.1 < .1 else 1
            for s_ in (-1, 1): cv2.ellipse(fr, (int(X + s_ * 17 * k), int(Y)), (int(12 * k), max(1, int(13 * k * bl))), 0, 0, 360, (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(fr, (int(X + s_ * 17 * k + 5 * k * math.sin(t * 5 + i)), int(Y)), int(5 * k * bl), (10, 12, 30), -1, cv2.LINE_AA)
    if fl: fr = cv2.convertScaleAbs(fr, alpha=.35)
    if T_ON <= t < T_ON + .3: u = 1 - (t - T_ON) / .3; fr = cv2.addWeighted(fr, 1 - .7 * u, np.full_like(fr, 255), .7 * u, 0)
    for i in range(3):
        t0 = v(20.6) + .1 * i
        if (t0 <= t < T_REV - .1) or (v(14.1) + .1 * i <= t < T_OFF - .55): X, Y = P(PX[i], 724); blit(fr, sprite(("n8", i), lambda: panel_txt(NM[i], 52, bg=COL[i])), X, Y, .9 * ob((t - (t0 if t > T_ON else v(14.1) + .1 * i)) / .3))
    if T_REV + .15 <= t < T_CMP: X, Y = P(930, 496); ring(fr, X, Y, 96 * k, 62 * k, (t - T_REV - .15) / .35)
    if T_CMP <= t < T_SRY:                                                       # before / now
        a = fio(t, T_CMP, T_SRY, .2); fr = cv2.convertScaleAbs(fr, alpha=1 - .5 * a); t2 = v(28.98)
        for sp, x, t0, rx in ((K1, 1290, T_CMP + .05, -34), (K2, 640, t2, 34)):
            if t >= t0: blit(fr, sp, x, 560, ob((t - t0) / .35), a, rot=(1.5 if x > 960 else -1.5)); ring(fr, x + rx, 662, 128, 74, (t - t0 - .4) / .35)
    heart_loss(fr, t, v(34.63), v(35.58), T_BED - .1, 500)
    if T_N <= t < T_N + 0: pass
    if v(40.31) <= t < T_FLY + .75:
        u = ss((t - v(40.31)) / .5); X, Y = P(712, 508)
        if t < T_FLY:
            sparkles(fr, t, 960, 500, 330, 300) if u >= 1 else None; blit(fr, NEED, X + (960 - X) * u, Y + (500 - Y) * u, .072 * k * (1 - u) + 1.05 * u, 1, rot=-58 * (1 - u) + 5 * math.sin(t * 2.4) * u)
        else: fly(fr, t, T_FLY, NEED, 960, 500, 1.05, 8)
    if MAPD + .3 <= t < T_D - .1: draw_tops(fr, t, W - 235)
    elif v(34.63) <= t < T_BED - .1 or t >= T_ST: draw_tops(fr, t, 235)
    top_ui(fr, t, 8, T_REV + .3, 7, T_FLY + .75, .72 + .06 * cl(t / 70)); watch(fr, t, C0, 10, 1790, 290); banner(fr, t, MAPD + .25, v(1.62), T_D - .05, 8, "العيادة"); return fr
CAPS = [(v(2.71), v(5.0), "الطبيب نبيل: أهلاً!", "cap", 1010), (v(5.14), SP[0] - .1, "عندي 3 مرضى فقط!", "cap", 1010), (v(14.03), v(15.45), "انظرْ إليهم جيداً…", "cap", 190), (v(15.59), T_OFF - .1, "واحفظْ كلَّ شيء!", "gold", 200), (v(18.15), T_ON, "انطفأتِ الأنوار!", "big", 230),
        (T_ON, v(20.45), "عادَ الضوء!", "cap", 190), (v(20.55), v(22.25), "لكنَّ شيئاً تغيّر!", "red", 215), (v(22.34), v(23.9), "مَن المريضُ المزيّف؟", "cap", 190), (v(23.98), C0 + .9, "معك 10 ثوانٍ!", "gold", 200), (C0 + 1, C1, "ماذا تغيّر؟ مَن المزيّف؟", "cap", 190),
        (v(25.86), T_REV, "إنّه…", "big", 215), (T_REV, T_CMP, "وائل!", "red", 960), (T_CMP + .1, T_SRY, "الرباطُ انتقلَ إلى اليدِ الأخرى!", "cap", 1010), (v(30.95), v(34.4), "وائل: آسف! أردتُ أن أرتاحَ من العمل!", "cap", 1010), (v(34.63), T_BED - .1, "هل أخطأت؟ احذفْ قلباً!", "cap", 1010),
        (v(37.48), v(38.9), "ما هذا تحتَ السرير؟", "cap", 1010), (v(39.05), v(40.2), "إبرةٌ حمراء!", "cap", 1010), (v(40.31), v(42.55), "إبرةُ البوصلةِ الذهبية!", "red", 950), (v(42.64), v(44.1), "هذا دليلُنا الثامن!", "cap", 1010), (v(44.35), v(45.95), "السارقُ كانَ هنا!", "big", 930), (v(46.13), v(48.35), "الطبيب: لم أرَ شيئاً!", "cap", 1010),
        (v(48.55), v(49.05), "اسمعْ!", "big", 330), (v(49.13), v(51.15) + .25, "خطواتٌ تركضُ نحوَ السطح!", "red", 330), (v(51.15) + .4, END, "التالي: سرُّ المنارة!", "gold", 330)]
CAPS += [(SP[i] + .1, SE[i], f"{NM[i]}: {SAY[i]}", "cap", 1010) for i in range(3)]
frame = lambda t: compose(t, END, lambda q: walk(q, 7, 8, .72), scene, CAPS)
if __name__ == "__main__":
    if sys.argv[1] == "mix":
        ev = [(.1, 'whoosh', .35)] + [(.75 + .2 * i, 'click', .2) for i in range(7)] + [(2.3, 'whoosh', .35), (MAPD + .3, 'hit', .25), (v(1.64), 'card', .45), (T_D + .1, 'pop', .5)] + [(T_P + .3 + .22 * i, 'pop', .4) for i in range(3)] + [(x + .1, 'whoosh', .22) for x in SP]
        ev += [(T_OFF - .4, 'click', .4), (T_OFF - .2, 'click', .4), (T_OFF, 'hit', .75), (T_ON, 'click', .5), (T_ON + .05, 'flute', .3), (v(20.6), 'hit', .35)] + [(C0 + i, ('tick', 'tock')[i % 2], .7) for i in range(10)]
        ev += [(T_REV, 'hit', .5), (T_REV + .1, 'flute', .35), (T_CMP + .1, 'whoosh', .3), (v(28.98) + .05, 'whoosh', .3), (v(29.4), 'card', .4), (v(35.58), 'err', .3), (T_BED + .3, 'whoosh', .3), (T_N, 'chime', .45), (v(40.35), 'whoosh', .3), (v(40.8), 'bell', .35), (T_FLY + .3, 'whoosh', .25), (T_FLY + .75, 'bell', .35), (T_DOC, 'whoosh', .28), (v(47.3), 'pop', .4)]
        ev += [(v(49.2) + .3 * i, 'hit', .45) for i in range(5)] + [(v(51.15) + .45, 'cine', .4)]
        sound(R, END, ev, [(0, 0), (.3, .22), (MAPD - .3, .22), (MAPD + .4, .05), (T_OFF, .05), (T_OFF + .2, .25), (T_ON, .25), (T_ON + .3, .05), (END - .6, .05), (END, 0)], 20)
    else: main(R, frame, END)
