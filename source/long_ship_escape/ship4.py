# room 4: restaurant, who is in danger right now? trace the cables (Salma is the only one plugged in)
from shipkit import *
if not os.path.exists(M + "ship4_timing_ar.json"): make_timing(4, "k4.txt")
R = Room(4, [(-1, 3.0), (27.45, 9.8)]); v = R.v
C0 = v(27.21) + .3; C1 = C0 + 10; END = v(58.77) + 3.2
REST = load("r_bg"); NM = ["رامي", "سلمى", "كمال"]; COL = [(214, 60, 20, 255), (10, 130, 140, 255), (120, 50, 170, 255)]
SAY = ["حافي القدمينِ في الماء!", "شوكةٌ معدنيةٌ في المحمصة!", "يفكُّ المصباحَ بيدِه!"]
PX = [305, 720, 1038]; FEET = 588; HT = [362, 362, 384]
CHR = [sprite(("c4", n), lambda n=n: cimg(n, 960, False)) for n in ("rami", "salma", "kamal")]
def kamal(img): globals()  # placeholder hook
SOCK = sprite("sock", lambda: cimg("socket", 220)); EVID.append((sprite("rag", lambda: cimg("rag", 380)), .11)); BLUE = sprite("blue", lambda: cimg("blue", 520)); EVID.append((BLUE, .075))
_pl = png("plug").resize((427, 265)); PLUG = npa(_pl); BODY = npa(_pl.crop((0, 0, 350, 265)).rotate(90, expand=True))
SOX = [(535, 427), (905, 427), (1186, 432)]; KL = json.load(open(M + "kamal_lamp.json")) if os.path.exists(M + "kamal_lamp.json") else [1010, 578]
PATHS = [[(130, 560), (92, 625), (190, 712), (400, 706), (560, 636), (720, 700), (872, 706), (938, 640), (905, 588)],
         [(645, 404), (608, 446), (590, 560), (624, 640), (770, 672), (930, 728), (1110, 716), (1196, 630), (1186, 482)],
         [tuple(KL), (1052, 640), (950, 652), (820, 634), (650, 716), (490, 668), (452, 612), (512, 578)]]
DROP = [(645, 404), (608, 446), (590, 560), (624, 640), (770, 672), (930, 728), (1110, 716), (1190, 668), (1176, 606)]
def curve(P, n=26):
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        for u in np.linspace(0, 1, n, endpoint=False): o.append(.5 * ((2 * Q[i]) + (Q[i + 1] - Q[i - 1]) * u + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * u * u + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * u ** 3))
    return np.array(o + [P[-1]])
CV = [curve(p) for p in PATHS]; CD = curve(DROP)
T_W = v(2.45); T_P = v(5.1); SP = [v(11.82), v(16.42), v(20.16)]; SE = [v(16.3), v(20.05), v(22.6)]
T_REV = v(28.38); TR = [(v(29.3), v(31.4)), (v(34.7), v(35.8)), (v(32.0), v(34.1))]; T_CUT = v(36.95); T_PAP = v(46.6); T_BIG = v(49.0); T_FLY = v(54.0); T_END = v(55.0)
WIDE = (688, 384, 1340); zc = lambda i: (min(max(PX[i], 506), 870), 348, 1000)
CAM = [(0, *WIDE), (T_W + .1, *WIDE), (T_W + .7, 420, 520, 820), (v(4.9), 420, 520, 800), (T_P + .2, *WIDE), (SP[0] - .1, *WIDE)]
for i in range(3): CAM += [(SP[i] + .4, *zc(i)), (SE[i], *zc(i))]
CAM += [(v(23.0), *WIDE), (T_REV - .1, *WIDE), (T_REV + .35, 720, 370, 820), (v(28.95), 720, 370, 800), (v(29.3), *WIDE), (v(35.6), *WIDE), (v(35.9), 1010, 470, 720), (v(37.6), 1010, 470, 700), (v(38.0), 720, 384, 900), (v(39.0), 720, 384, 880), (v(39.4), *WIDE), (v(45.3), *WIDE), (v(45.7), 720, 370, 860), (v(48.7), 720, 370, 840), (v(49.1), *WIDE)]
S.POSES[:] = [(0, "T12"), (T_W, "T13"), (v(5.0), "T27"), (v(39.27), "T13"), (v(43.21), "T13"), (v(55.07), "T08"), (v(56.7), "T29")]
def cable(fr, C, cam, sx, sy, t, col=(38, 34, 62), upto=1.0, glow=None):
    k = w2s(cam, 0, 0)[2]; pts = np.stack([(C[:, 0] - (cam[0] - cam[2] / 2)) * k + sx, (C[:, 1] - (cam[1] - cam[2] * H / W / 2)) * k + sy], 1); n = max(2, int(len(pts) * upto)); p = pts[:n].astype(np.int32)
    if glow: cv2.polylines(fr, [p], False, (255, 255, 255), int(15 * k), cv2.LINE_AA); cv2.polylines(fr, [p], False, glow, int(10 * k), cv2.LINE_AA)
    else:
        cv2.polylines(fr, [p + np.array([3, 6])], False, (120, 150, 200), int(9 * k), cv2.LINE_AA); cv2.polylines(fr, [p], False, col, int(8 * k), cv2.LINE_AA); cv2.polylines(fr, [p - np.array([1, 2])], False, (105, 100, 150), max(2, int(2 * k)), cv2.LINE_AA)
    return pts
def plug_at(fr, pts, k, s=.155):
    d = pts[-1] - pts[-7]; a = math.atan2(d[1], d[0]); L_ = 427 * s * k / 2; X, Y = pts[-1][0] + math.cos(a) * (L_ - 3 * k), pts[-1][1] + math.sin(a) * (L_ - 3 * k); blit(fr, PLUG, X, Y, s * k, 1, rot=-math.degrees(a))
def bolt(R_=120):
    q = 3; im = Image.new("RGBA", (2 * R_ * q, 2 * R_ * q), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = R_ * q
    tri = [(r, r * .12), (r * 1.92, r * 1.75), (r * .08, r * 1.75)]; d.line(tri + tri[:2], fill=NAVY + (255,), width=int(r * .2), joint="curve"); d.polygon(tri, fill=(255, 214, 50, 255))
    b = [(1.12, .55), (.72, 1.18), (.98, 1.18), (.84, 1.62), (1.3, .98), (1.03, .98)]; d.polygon([(x * r, y * r) for x, y in b], fill=NAVY + (255,)); return with_shadow(im.resize((2 * R_, 2 * R_), Image.LANCZOS), 8, 10, .35, 20)
BOLT = sprite("bolt", bolt(210))
def wet(fr, cam, t, sx, sy, g):
    if g <= 0: return
    k = w2s(cam, 0, 0)[2]; X, Y, _ = w2s(cam, 270, 606); X += sx; Y += sy; a = np.linspace(0, 2 * np.pi, 60); w_ = 1 + .05 * np.sin(5 * a + 1) + .04 * np.sin(8 * a + t * 1.2)
    p = np.stack([X + 265 * k * g * w_ * np.cos(a), Y + 47 * k * g * w_ * np.sin(a)], 1).astype(np.int32); o = fr.copy(); cv2.fillPoly(o, [p], (40, 150, 225), cv2.LINE_AA); fr[:] = cv2.addWeighted(o, .72, fr, .28, 0); cv2.polylines(fr, [p], True, (225, 248, 255), int(4 * k), cv2.LINE_AA)
    for j in range(3): ph = (t * .5 + j / 3) % 1; cv2.ellipse(fr, (int(X + (j - 1) * 90 * k * g), int(Y + (j % 2) * 10 * k)), (int(70 * k * ph * g) + 1, int(12 * k * ph * g) + 1), 0, 0, 360, (225, 248, 255), 2, cv2.LINE_AA)
def scene(t):
    sx, sy = 4 * math.sin(t * 1.1), 6 * math.sin(t * 1.7)
    for a, m in ((T_W, 20), (v(9.6), 10), (T_REV, 14), (v(35.8), 16), (T_CUT, 10), (v(39.27), 8), (v(56.7), 24)):
        if a <= t < a + .5: q = 1 - (t - a) / .5; sx += m * q * math.sin(t * 90); sy += m * q * math.cos(t * 77)
    cam = track(CAM, t); fr = cam_frame(REST, *cam, sx, sy); k = w2s(cam, 0, 0)[2]; e = S.ENV[min(len(S.ENV) - 1, int(t * FPS))]; P = lambda x, y: (w2s(cam, x, y)[0] + sx, w2s(cam, x, y)[1] + sy)
    for x, y in SOX: X, Y = P(x, y); blit(fr, SOCK, X, Y, .31 * k)
    wet(fr, cam, t, sx, sy, ob((t - T_W - .3) / 1.4) * .5 + .5 * ss((t - T_W - .3) / 1.6))
    for i in range(3):
        t0 = T_P + .22 * i
        if t < t0: continue
        s = HT[i] * k / 960; X, Y = P(PX[i], FEET); talk = SP[i] <= t < SE[i]; drop = (1 - ob((t - t0) / .4)) * 300 * k; b = 1 + .006 * math.sin(t * 2.2 + i); sh = CHR[i].shape[0] * s * b
        if i: cv2.ellipse(fr, (int(X), int(Y - 3 * k)), (int(105 * k), int(11 * k)), 0, 0, 360, (110, 140, 205), -1, cv2.LINE_AA)
        dx = {0: 3 * math.sin(t * 3.2), 1: .8 * math.sin(t * 21), 2: 0}[i] * k
        blit(fr, CHR[i], X + dx, Y - sh / 2 - drop, s * b, 1, rot=.7 * math.sin(t * 1.8 + i * 1.7) + (1.6 * math.sin(t * 9) * e if talk else 0))
    cut_ = t >= T_CUT; ca = cl((t - T_P - .75) / .3)
    if ca > 0:
        base = fr.copy() if ca < 1 else None; C = [CV[0], CD if cut_ else CV[1], CV[2]]
        if cut_ and t < T_CUT + .35: u = ss((t - T_CUT) / .35); C[1] = CV[1] * (1 - u) + CD * u
        for i in (0, 2, 1): pts = cable(fr, C[i], cam, sx, sy, t); C[i] = (C[i], pts)
        hint = fio(t, v(24.59), v(25.8), .2)
        for i, col in ((0, (240, 50, 50)), (2, (240, 50, 50)), (1, (255, 200, 30))):
            a, b = TR[i]
            if a <= t < v(38.9): cable(fr, C[i][0], cam, sx, sy, t, upto=cl((t - a) / (b - a - .25)), glow=col if not (i == 1 and cut_) else (60, 205, 100))
            elif hint > 0: u = ((t * .9) % 1); q = C[i][1][int(u * (len(C[i][1]) - 1))]; cv2.circle(fr, (int(q[0]), int(q[1])), int(13 * k), (255, 230, 60), -1, cv2.LINE_AA)
        plug_at(fr, C[0][1], k); plug_at(fr, C[2][1], k)
        if cut_: plug_at(fr, C[1][1], k)
        else: X, Y = P(1186, 456); blit(fr, BODY, X, Y, .165 * k)
        if base is not None: fr[:] = cv2.addWeighted(fr, ca, base, 1 - ca, 0)
        X_ = sprite("icx", lambda: Image.open(K + "short21/raw22/ic_x.png").convert("RGBA"))
        for i, tx in ((0, TR[0][1] - .3), (2, TR[2][1] - .3)):
            if tx <= t < v(38.9): q = C[i][1][-1]; blit(fr, X_, q[0] + (30 if i == 0 else 40) * k, q[1] - 32 * k, 1.3 * ob((t - tx) / .3))
        if v(35.7) <= t < T_CUT + .2: X, Y = P(1186, 440); ring(fr, X, Y, 62 * k, 62 * k, (t - v(35.7)) / .3)
    for i in range(3):                                                        # name pills
        t0 = T_P + .5 + .22 * i
        t0 = v(22.75) + .1 * i
        if t0 <= t < T_REV - .1 or v(29.4) <= t < v(35.5): X, Y = P(PX[i] + (10, 40, 0)[i], FEET - HT[i] - 26); blit(fr, sprite(("n4", i), lambda: panel_txt(NM[i], 50, bg=COL[i])), X, max(Y + 14, 170), .86 * ob((t - t0) / .3))
    if T_REV + .1 <= t < v(29.0): X, Y = P(700, 370); ring(fr, X, Y, 150 * k, 165 * k, (t - T_REV - .1) / .35)
    if v(38.0) <= t < v(39.2): X, Y = P(730, 330); confetti(fr, t, v(38.05), X, Y, 60, 4)
    if v(39.27) <= t < v(43.1): blit(fr, BOLT, W / 2, 480, ob((t - v(39.27)) / .35) * (1 + .03 * math.sin(t * 7)), fio(t, v(39.27), v(43.1), .2))
    heart_loss(fr, t, v(43.21), v(44.13), v(45.3), 520)
    if T_PAP <= t < T_FLY + .75:
        u = ss((t - T_BIG + .1) / .5); X0, Y0 = P(850, 420); s0 = .16 * k * ob((t - T_PAP) / .35)
        x, y, s = X0 + (960 - X0) * u, Y0 + (540 - Y0) * u, s0 + (1.35 - s0) * u
        if t < T_FLY:
            blit(fr, BLUE, x, y, s, 1, rot=5 * math.sin(t * 3) * (1 - .6 * u))
            if v(51.38) <= t < v(53.3): ring(fr, x + 0, y + 6, 175, 160, (t - v(51.45)) / .4)
        else: fly(fr, t, T_FLY, BLUE, 960, 540, 1.35, 4)
    if MAPD + .3 <= t < v(5.0): draw_tops(fr, t, W - 235)
    elif v(39.27) <= t < v(45.3) or t >= T_END: draw_tops(fr, t, 235)
    top_ui(fr, t, 4, T_REV + .3, 3, T_FLY + .75, .50 + .08 * cl(t / 70)); watch(fr, t, C0, 10, 1790, 290); banner(fr, t, MAPD + .25, v(1.6), v(2.4), 4, "المطعم"); return fr
CAPS = [(v(2.52), v(3.3), "توقّفْ!", "red", 330), (v(3.37), v(5.05), "الماءُ وصلَ إلى هنا!", "cap", 1000), (v(5.19), v(6.5), "3 أشخاص…", "cap", 1000), (v(6.59), v(7.9), "كلُّهم يخطئون!", "cap", 1000), (v(7.99), v(9.5), "لكنَّ واحداً فقط…", "cap", 1000), (v(9.6), SP[0] - .1, "في خطرٍ حقيقيٍّ الآن!", "red", 225),
        (v(22.71), v(24.5), "مَن منهم في خطرٍ الآن؟", "cap", 168), (v(24.59), v(25.8), "تتبّعِ الأسلاك!", "gold", 175), (v(25.87), C0 + .9, "معك 10 ثوانٍ!", "gold", 175), (C0 + 1, C1, "مَن في خطر؟ تتبّعِ الأسلاك!", "cap", 168),
        (v(27.7), v(28.35), "إنّها…", "big", 205), (T_REV, v(29.1), "سلمى!", "red", 940), (v(29.17), v(31.8), "سلكُ رامي: غيرُ موصول!", "cap", 168), (v(31.91), v(34.45), "سلكُ كمال: غيرُ موصول!", "cap", 168), (v(34.57), v(35.7), "سلكُ سلمى…", "cap", 168), (v(35.79), v(36.65), "موصول!", "red", 940),
        (v(36.72), v(37.95), "فصلنا الكهرباء!", "cap", 1000), (v(38.0), v(39.2), "ونجتْ سلمى!", "green", 940), (v(39.27), v(41.1), "لا تجرّبْ هذا أبداً!", "red", 860), (v(41.19), v(43.1), "الكهرباءُ ليستْ لعبة!", "big", 860), (v(43.21), v(45.3), "هل أخطأت؟ احذفْ قلباً!", "cap", 1000),
        (v(45.39), v(48.9), "سلمى: رجلٌ غريبٌ نسيَ هذه الورقة!", "cap", 1000), (v(49.01), v(51.3), "خريطةُ غرفةِ المحرّكات!", "cap", 1000), (v(51.38), v(53.3), "وعليها علامةٌ حمراء!", "cap", 1000), (v(53.41), v(54.95), "هذا دليلُنا الرابع!", "cap", 1000),
        (v(55.07), v(56.6), "أسرعوا إلى المحرّكات!", "big", 330), (v(56.7), v(58.77) + .3, "أحدُهم يريدُ إغراقَ السفينة!", "red", 330), (v(58.77) + .5, END, "التالي: أيُّ أنبوبٍ يوقفُ الماء؟", "gold", 330)]
CAPS += [(SP[i] + .1, SE[i], f"{NM[i]}: {SAY[i]}", "cap", 195) for i in range(3)]
frame = lambda t: compose(t, END, lambda q: walk(q, 3, 4, .5), scene, CAPS)
if __name__ == "__main__":
    if sys.argv[1] == "mix":
        ev = [(.1, 'whoosh', .35)] + [(.75 + .2 * i, 'click', .2) for i in range(7)] + [(2.3, 'whoosh', .35), (MAPD + .3, 'hit', .25), (v(1.62), 'card', .45), (T_W + .02, 'hit', .5), (T_W + .5, 'splash', .5)]
        ev += [(T_P + .1 + .22 * i, 'pop', .4) for i in range(3)] + [(v(9.6), 'hit', .4)] + [(x + .1, 'whoosh', .22) for x in SP] + [(v(12.6), 'splash', .2), (v(24.6), 'chime', .35)] + [(C0 + i, ('tick', 'tock')[i % 2], .7) for i in range(10)]
        ev += [(T_REV, 'hit', .5), (T_REV + .1, 'flute', .35)] + [(TR[i][0] + .2, 'whoosh', .28) for i in range(3)] + [(TR[0][1] - .3, 'err', .25), (TR[2][1] - .3, 'err', .25), (v(35.8), 'hit', .55), (T_CUT, 'chain', .4), (T_CUT + .3, 'card', .4), (v(38.05), 'flute', .45), (v(38.1), 'clap', .2), (v(39.27), 'hit', .35), (v(44.13), 'err', .3)]
        ev += [(T_PAP, 'paper', .4), (T_BIG + .1, 'whoosh', .3), (v(51.45), 'card', .45), (T_FLY + .3, 'whoosh', .25), (T_FLY + .75, 'bell', .35), (v(55.07), 'whoosh', .3), (v(56.7), 'bigw', .5), (v(56.72), 'hit', .55), (v(58.77) + .55, 'cine', .4)]
        sound(R, END, ev, [(0, 0), (.3, .22), (MAPD - .3, .22), (MAPD + .4, .10), (T_W, .10), (T_W + .5, .28), (v(5), .28), (v(5.6), .09), (END - .6, .1), (END, 0)], 12)
    else: main(R, frame, END)
