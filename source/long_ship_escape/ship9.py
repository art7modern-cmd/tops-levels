# room 9: deck, count the lighthouse flashes: 3 1 4 2 (sent twice)
from shipkit import *
if not os.path.exists(M + "ship9_timing_ar.json"): make_timing(9, "k9.txt")
FT, PZ = .56, 1.35; CODE = "3142"
SEQ = []; _t = 0
for i, c in enumerate(CODE):
    for j in range(int(c)): SEQ.append((_t, i)); _t += FT
    _t += PZ - FT + .28
SL = SEQ[-1][0] + FT
R = Room(9, [(-1, 3.0), (19.82, SL + 1.0), (22.97, SL + 2.4)]); v = R.v
Q1 = v(19.56) + .75; Q2 = v(22.83) + .6; END = v(36.02) + 3.2
BG = load("k_bg")
for n, h_, s_ in (("rag", 380, .11), ("blue", 520, .075), ("glove", 520, .115), ("bottle", 520, .115)): EVID.append((sprite(n, lambda n=n, h_=h_: cimg(n, h_)), s_))
EVID.append((sprite("letter7", lambda: cimg("letter", 760)), .08)); EVID.append((sprite("needle", lambda: cimg("needle", 560)), .11))
TH = sprite("thief", lambda: cimg("thief", 900, False))
T_B = v(2.84); T_IN = v(7.0); T_LK = v(7.82); T_LH = v(10.32); T_CD = v(23.12); DIG = [v(24.26), v(24.95), v(25.70), v(26.35)]; T_OP = v(27.15); T_H = v(28.38); T_CO = v(30.46); T_8 = v(32.15); T_END = v(34.21)
WIDE = (688, 384, 1340); LHV = (402, 226, 800)
CAM = [(0, *WIDE), (T_IN - .4, *WIDE), (T_IN + .3, 1040, 390, 660), (T_LH - .1, 1044, 390, 640), (T_LH + .7, *LHV), (T_CD - .1, *LHV), (T_CD + .5, 1040, 390, 660), (T_H - .1, 1040, 390, 650), (T_H + .3, *WIDE)]
S.POSES[:] = [(0, "T12"), (T_LH, "T27"), (T_H, "T13"), (T_END, "T46"), (v(36.02) + .4, "T10")]
FL = [T_B, T_B + .35, v(5.2), v(9.0), T_H + .2, v(33.4)]
rn = np.random.RandomState(5); DR = rn.rand(110, 3)
def flash(t): return max([0] + [math.exp(-(t - a) * 6) for a in FL if 0 <= t - a < .8])
def lamp(t):
    """lighthouse brightness 0..1 and current digit index"""
    for q in (Q1, Q2):
        if q - .3 <= t < q + SL + .4:
            cur = 0
            for s, i in SEQ:
                if t >= q + s - .5: cur = i
                if 0 <= t - q - s < FT: u = (t - q - s) / FT; return (ss(u / .12) * (1 - ss((u - .42) / .2))), cur
            return 0, cur
    return 0, -1
bz = [(640, 0), (600, 95), (650, 110), (585, 235), (720, 88), (668, 78), (712, 0)]
DP = np.array([(1172, 184), (1190, 170), (1280, 160), (1280, 700), (1172, 632)], np.int32) * SB; _dr = {}
def door(u):
    q = int(ss(u) * 24)
    if not q: return BG
    if q not in _dr:
        _dr.clear(); b = BG.copy(); m = np.zeros(b.shape[:2], np.uint8); cv2.fillPoly(m, [DP], 255, cv2.LINE_AA); x0, x1 = 1165 * SB, 1284 * SB; reg = b[:, x0:x1].copy(); wd = reg.shape[1]; s = int(wd * q / 24); yy = np.linspace(0, 1, reg.shape[0])[:, None, None]
        g = np.broadcast_to(np.array([255, 248, 200]) * (1 - yy) + np.array([255, 190, 70]) * yy, reg.shape).astype(np.uint8).copy()
        if s < wd: g[:, s:] = reg[:, :wd - s]; g[:, s:s + 6] = (90, 20, 50)
        al = m[:, x0:x1, None] / 255.0; b[:, x0:x1] = (reg * (1 - al) + g * al).astype(np.uint8); _dr[q] = b
    return _dr[q]
def beam(fr, X, Y, k, a, t):
    if a < .02: return
    o = np.zeros((H // 4, W // 4, 3), np.uint8); x, y = X / 4, Y / 4; k4 = k / 4
    for d, sp in ((1, .10), (-1, .10)): L_ = 620; cv2.fillPoly(o, [np.array([(x, y - 3 * k4), (x + d * L_, y - L_ * sp - 40), (x + d * L_, y + L_ * sp - 10), (x, y + 3 * k4)], np.int32)], (120, 110, 60), cv2.LINE_AA)
    for r, c in ((95, (90, 80, 40)), (58, (150, 130, 60)), (30, (255, 240, 170))): cv2.circle(o, (int(x), int(y)), int(r * k4), c, -1, cv2.LINE_AA)
    o = cv2.GaussianBlur(o, (0, 0), 5); o = cv2.resize(cv2.convertScaleAbs(o, alpha=a), (W, H)); fr[:] = cv2.add(fr, o); cv2.circle(fr, (int(X), int(Y)), int(13 * k * a), (255, 255, 235), -1, cv2.LINE_AA)
def slots(fr, y, digits, cur, a=1, st=0, s=1.15):
    blit(fr, sprite(("kp9", digits, st), lambda: S.kp_img(digits, st)), W / 2, y, s, a)
    if cur >= 0: x0 = W / 2 + (188 + cur * 108 - 320) * s; cv2.rectangle(fr, (int(x0 - 7), int(y - 65 * s)), (int(x0 + 99 * s), int(y + 65 * s)), (255, 90, 30), 9, cv2.LINE_AA)
def scene(t):
    sx, sy = 5 * math.sin(t * 1.1), 11 * math.sin(t * 1.5)
    for a, m in ((T_B, 24), (T_LK, 14), (T_OP, 12), (T_8, 8)):
        if a <= t < a + .45: q = 1 - (t - a) / .45; sx += m * q * math.sin(t * 90); sy += m * q * math.cos(t * 77)
    cam = track(CAM, t); fr = cam_frame(door((t - T_OP) / .7), *cam, sx, sy); k = w2s(cam, 0, 0)[2]; P = lambda x, y: (w2s(cam, x, y)[0] + sx, w2s(cam, x, y)[1] + sy); f = flash(t); lp, cur = lamp(t)
    if cur >= 0: fr = cv2.convertScaleAbs(fr, alpha=.72 + .28 * lp)
    if T_B <= t < T_B + .5:
        p = np.array([P(x, y) for x, y in bz], np.int32); cv2.fillPoly(fr, [p], (255, 246, 150), cv2.LINE_AA); cv2.polylines(fr, [p], True, (255, 255, 255), 6, cv2.LINE_AA)
    if T_B + .1 <= t < T_IN + .15:                                             # the thief runs into the hall
        u = (t - T_B - .1) / (T_IN - T_B); x = -260 + 1470 * u; X, Y = P(x, 668); s = 320 * k / TH.shape[0]; b = 1 - ss((x - 1090) / 110); cv2.ellipse(fr, (int(X + 30 * k), int(Y)), (int(120 * k), int(10 * k)), 0, 0, 360, (150, 60, 24), -1, cv2.LINE_AA) if b > .9 else None
        blit(fr, TH, X, Y - 160 * k - abs(math.sin(t * 11)) * 16 * k, s, b, rot=2.5 * math.sin(t * 11))
    for a, b, c in DR:
        x = a * (W + 300); y = ((b + t * (1.5 + c)) % 1) * (H + 120) - 60; L_ = 34 + 26 * c; cv2.line(fr, (int(x), int(y)), (int(x - L_ * .35), int(y + L_)), (180, 205, 250), 2, cv2.LINE_AA)
    if f > .02: fr = cv2.addWeighted(fr, 1 - .6 * f, np.full_like(fr, 255), .6 * f, 0)
    X, Y = P(237, 108); beam(fr, X, Y, k, lp, t)
    if T_LK <= t < T_LH: blit(fr, sprite(("kp9", "", 0), lambda: S.kp_img("", 0)), 640, 640, 1.1 * ob((t - T_LK) / .35), fio(t, T_LK, T_LH, .2)); A.padlock(fr, t, T_LK, T_LH - .05, 640, 400)
    if T_LH + .5 <= t < Q1 - .3: X, Y = P(237, 180); ring(fr, X, Y, 62 * k, 116 * k, (t - T_LH - .6) / .4) if t < v(13.3) else None
    if v(13.46) <= t < T_CD: slots(fr, 905, "", cur, ob((t - v(13.46)) / .3) if t < v(13.46) + .4 else 1)
    if T_CD <= t < T_H - .1:
        n = sum(t >= x for x in DIG); st = int(t >= T_OP); s = 1.2 * (1 + (.08 * fio(t, DIG[n - 1], DIG[n - 1] + .3, .1) if n else 0)); slots(fr, 760, CODE[:n], -1, fio(t, T_CD, T_H - .1, .2), st, s)
    A.padlock(fr, t, T_OP, T_H - .15, W / 2 - 60, 460, True); confetti(fr, t, T_OP + .05, W / 2, 480, 60, 8)
    heart_loss(fr, t, T_H, v(29.31), T_CO - .1, 520)
    if T_CO <= t < T_8:                                                        # long coat
        a = fio(t, T_CO, T_8, .2); fr = cv2.convertScaleAbs(fr, alpha=1 - .45 * a); blit(fr, TH, W / 2 - 80, 560, 1.0 * ob((t - T_CO) / .35), a, rot=1.5 * math.sin(t * 6)); ring(fr, 800, 540, 330, 200, (t - v(31.0)) / .4)
    if T_8 <= t < T_END:
        a = fio(t, T_8, T_END, .2); fr = cv2.convertScaleAbs(fr, alpha=1 - .5 * a)
        for i in range(8):
            t0 = T_8 + .1 + .13 * i
            if t >= t0: sp, _ = EVID[i]; x, y = 540 + (i % 4) * 280, 400 + (i // 4) * 280; s = 190 / max(sp.shape[:2]); q = ob((t - t0) / .3); blit(fr, sprite("disc", lambda: S.panel(236, 236, 40, (30, 60, 130, 240))), x, y, q, a); blit(fr, sp, x, y, s * q * (1 + .03 * math.sin(t * 5 + i)), a)
    if MAPD + .3 <= t < T_B - .05: draw_tops(fr, t, W - 700)
    elif T_LH + .6 <= t < T_CD - .05: draw_tops(fr, t, W - 235)
    elif T_H <= t < T_CO - .1 or t >= T_END: draw_tops(fr, t, 235)
    top_ui(fr, t, 9, T_OP, 8, None, .78 + .06 * cl(t / 70)); banner(fr, t, MAPD + .25, v(1.5), T_B - .02, 9, "سطحُ السفينة"); return fr
CAPS = [(T_B, v(3.6), "برق!", "red", 250), (v(3.66), v(6.1), "انظرْ… السارقُ يحملُ البوصلة!", "cap", 1010), (v(6.19), T_LK - .05, "دخلَ الصالةَ الكبيرة!", "cap", 1010), (T_LK, v(10.2), "وأقفلَ البابَ بأربعةِ أرقام!", "cap", 1010), (T_LH, v(13.35), "المنارةُ ترسلُ لنا الكود!", "cap", 1025), (v(13.46), v(14.7), "عُدَّ الومضات!", "gold", 720), (v(14.76), v(18.0), "بعدَ كلِّ توقّف… رقمٌ جديد!", "cap", 722),
        (v(18.08), Q1 - .15, "استعدّ… ابدأِ العدّ!", "gold", 720), (v(20.09), v(21.2), "هل عرفتَ الكود؟", "big", 720), (v(21.27), Q2 - .15, "مرّةٌ أخيرة!", "gold", 720), (T_CD, DIG[0], "الكودُ هو…", "cap", 1010), (T_OP, T_H - .1, "انفتحَ الباب!", "green", 960), (T_H, T_CO - .1, "هل أخطأت؟ احذفْ قلباً!", "cap", 1010),
        (T_CO, T_8 - .05, "معطفٌ طويل!", "big", 960), (T_8, T_END - .05, "ومعنا 8 أدلّة!", "gold", 960), (T_END, v(36.02) + .25, "حانَ الوقتُ لنكشفَ السارق!", "big", 330), (v(36.02) + .4, END, "التالي: مَن هو السارق؟", "gold", 330)]
frame = lambda t: compose(t, END, lambda q: walk(q, 8, 9, .78), scene, CAPS)
if __name__ == "__main__":
    if sys.argv[1] == "mix":
        ev = [(.1, 'whoosh', .35)] + [(.75 + .2 * i, 'click', .2) for i in range(7)] + [(2.3, 'whoosh', .35), (MAPD + .3, 'hit', .25), (v(1.52), 'card', .45), (T_B, 'hit', .8), (T_B + .05, 'bigw', .5)] + [(v(3.7) + .29 * i, 'pop', .28) for i in range(10)]
        ev += [(T_LK + .05, 'chain', .45), (T_LK + .1, 'hit', .4), (T_LH + .3, 'whoosh', .35), (v(13.48), 'card', .45), (v(18.1), 'card', .35)] + [(q + s + .05, 'bell', .5) for q in (Q1, Q2) for s, _ in SEQ] + [(T_CD + .2, 'whoosh', .3)] + [(x, 'bell', .4) for x in DIG]
        ev += [(T_OP, 'chain', .45), (T_OP + .05, 'flute', .5), (T_OP + .3, 'clap', .22), (v(29.31), 'err', .3), (T_CO, 'hit', .5), (v(31.05), 'card', .4)] + [(T_8 + .1 + .13 * i, 'pop', .35) for i in range(8)] + [(T_END + .05, 'whoosh', .35), (v(36.02) + .45, 'cine', .5)]
        sound(R, END, ev, [(0, 0), (.3, .22), (MAPD - .3, .22), (MAPD + .4, .30), (T_LK, .28), (T_LH, .16), (T_CD, .16), (T_H, .2), (END - .6, .2), (END, 0)], 0)
    else: main(R, frame, END)
