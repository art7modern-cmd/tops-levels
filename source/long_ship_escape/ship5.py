# room 5: engine room, gears: which pump turns left? (pump 2: right, left, right, left)
from shipkit import *
if not os.path.exists(M + "ship5_timing_ar.json"): make_timing(5, "k5.txt")
R = Room(5, [(-1, 3.0), (29.15, 9.7)]); v = R.v
C0 = v(28.93) + .3; C1 = C0 + 10; END = v(53.18) + 3.2
ENG = load("e_bg"); EVID.append((sprite("rag", lambda: cimg("rag", 380)), .11)); EVID.append((sprite("blue", lambda: cimg("blue", 520)), .075)); GLOVE = sprite("glove", lambda: cimg("glove", 520)); EVID.append((GLOVE, .115))
F1, F2 = sprite("fadi", lambda: cimg("fadi", 960)), sprite("fadi_ok", lambda: cimg("fadi_ok", 980)); PIC = png("pump")
OR, BL = (255, 120, 30), (40, 200, 110)
# ---- gear train: name, teeth, parent, angle from parent
MOD = 3.0; G = {"M": (20, None, None), "a1": (14, "M", 170), "P1": (18, "a1", 156), "a2": (12, "M", 108), "b2": (13, "a2", 66), "P2": (18, "b2", 111),
     "a3": (13, "M", -21), "b3": (12, "a3", 24), "c3": (13, "b3", 49), "P3": (18, "c3", 111)}
POS = {"M": (690, 270)}; TH = {}; ORDER = list(G)
for g in ORDER[1:]:
    n, p, an = G[g]; d = MOD * (n + G[p][0]); a = math.radians(an); POS[g] = (POS[p][0] + d * math.cos(a), POS[p][1] + d * math.sin(a)); TH[g] = a
def angles(m):
    A_ = {"M": m}
    for g in ORDER[1:]:
        n, p, _ = G[g]; ni = G[p][0]; ph = (TH[g] - A_[p]) * ni / (2 * math.pi); A_[g] = TH[g] + math.pi - 2 * math.pi / n * (.5 - ph)
    return A_
CHAIN = [("M", "a1", "P1"), ("M", "a2", "b2", "P2"), ("M", "a3", "b3", "c3", "P3")]
DIR = {g: (1 if sum(1 for c in CHAIN if g in c[:1]) else 0) for g in G}
for c in CHAIN:
    for i, g in enumerate(c): DIR[g] = 1 if i % 2 == 0 else -1           # +1 right (clockwise), -1 left
def gear_img(n, col, dark, pump=False, motor=False, Z=3.2):
    q = 3; r = MOD * n * Z * q; ad = MOD * 1.0 * Z * q * 1.55; N = int(2 * (r + ad) + 24 * q); c = N / 2; pts = []
    for i in range(n):
        for f, rr in ((-.27, r - ad * .9), (-.17, r + ad * .85), (.17, r + ad * .85), (.27, r - ad * .9)): a = 2 * math.pi * (i + f) / n; pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.line(pts + pts[:2], fill=(40, 20, 60, 255), width=int(7 * q), joint="curve"); d.polygon(pts, fill=col)
    ri = r - ad * 1.2; d.ellipse((c - ri, c - ri, c + ri, c + ri), outline=dark, width=int(5 * q))
    if pump:
        s = int(2 * ri); p = PIC.resize((s, s), Image.LANCZOS); im.alpha_composite(p, (int(c - s / 2), int(c - s / 2)))
    else:
        for i in range(5): a = 2 * math.pi * i / 5; x, y, w = c + ri * .58 * math.cos(a), c + ri * .58 * math.sin(a), ri * .21; d.ellipse((x - w, y - w, x + w, y + w), fill=(24, 50, 92, 255), outline=(40, 20, 60, 255), width=int(3 * q))
        w = ri * .3; d.ellipse((c - w, c - w, c + w, c + w), fill=(255, 214, 80, 255), outline=(40, 20, 60, 255), width=int(4 * q)); w = ri * .1; d.ellipse((c - w, c - w, c + w, c + w), fill=(40, 20, 60, 255))
        hl = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(hl).arc((c - ri * .88, c - ri * .88, c + ri * .88, c + ri * .88), 195, 262, fill=(255, 255, 255, 120), width=int(7 * q)); im.alpha_composite(hl)
    return im.resize((N // q, N // q), Image.LANCZOS)
GCOL = {"M": ((238, 62, 84, 255), (150, 20, 50, 255)), "a1": ((255, 176, 40, 255), (190, 100, 10, 255)), "a2": ((168, 92, 230, 255), (100, 40, 160, 255)), "b2": ((255, 176, 40, 255), (190, 100, 10, 255)), "a3": ((255, 112, 176, 255), (180, 40, 110, 255)), "b3": ((90, 190, 255, 255), (30, 110, 190, 255)), "c3": ((168, 92, 230, 255), (100, 40, 160, 255))}
GS = {g: npa(gear_img(G[g][0], *(GCOL.get(g) or ((255, 205, 70, 255), (180, 110, 10, 255))), pump=g[0] == "P")) for g in G}
def arrow(R_, dirn, col, wd=16):
    q = 3; N = int((2 * R_ + 70) * q); c = N / 2; r = R_ * q; im = Image.new("RGBA", (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im); a0, a1 = 200, 330
    for w_, cc in ((wd + 12, (255, 255, 255, 255)), (wd, col + (255,))):
        d.arc((c - r - w_ * q / 2, c - r - w_ * q / 2, c + r + w_ * q / 2, c + r + w_ * q / 2), a0, a1, fill=cc, width=int(w_ * q)); e = 7 * q if w_ > wd else 0; h = wd * 1.75 * q
        a = math.radians(a1 if dirn > 0 else a0); x, y = c + r * math.cos(a), c + r * math.sin(a); tx, ty = (-math.sin(a), math.cos(a)) if dirn > 0 else (math.sin(a), -math.cos(a)); nx, ny = math.cos(a), math.sin(a)
        d.polygon([(x + tx * (h * 1.25 + e * 1.6), y + ty * (h * 1.25 + e * 1.6)), (x + nx * (h + e) - tx * e, y + ny * (h + e) - ty * e), (x - nx * (h + e) - tx * e, y - ny * (h + e) - ty * e)], fill=cc)
    return with_shadow(im.resize((N // q, N // q), Image.LANCZOS), 4, 6, .35, 12)
AR = {(g, 0): sprite(("ar", G[g][0], DIR[g]), lambda g=g: arrow(int(MOD * G[g][0] * 1.433 * .62), DIR[g], OR if DIR[g] > 0 else BL, 13)) for g in G}
BIGP = sprite("bigp", lambda: PIC.resize((430, 439), Image.LANCZOS)); BIGR = sprite("bigr", lambda: arrow(235, 1, OR, 26)); BIGL = sprite("bigl", lambda: arrow(235, -1, BL, 26))
T_IH = v(3.3); T_F = v(7.4); T_L = v(10.9); T_RR = v(14.2); T_M = v(17.4); T_REV = v(30.2); STP = [v(31.37), v(32.10), v(32.88), v(33.61)]; T_13 = v(34.42); T_OUT = v(37.68); T_GL = v(42.2); T_FLY = v(47.5); T_S = v(49.75)
WIDE = (688, 384, 1340); FX = v(31.2)
CAM = [(0, *WIDE), (T_IH, *WIDE), (T_IH + .5, 1060, 420, 620), (v(5.5), 1060, 420, 600), (v(6.1), *WIDE), (T_M - .1, *WIDE), (T_M + .5, 690, 400, 880), (v(22.9), 690, 404, 870), (v(23.3), *WIDE), (T_REV + .1, *WIDE), (FX, 690, 418, 870), (v(37.4), 690, 418, 860), (T_OUT + .2, *WIDE), (T_GL - .05, *WIDE), (T_GL + .5, 1000, 548, 740), (T_FLY + .6, 1004, 550, 725), (T_S - .1, 1000, 548, 740), (T_S + .3, *WIDE)]
S.POSES[:] = [(0, "T12"), (T_IH, "T29"), (v(40.09), "T13"), (T_S, "T28"), (v(51.49), "T08"), (v(53.18) + .4, "T10")]
def level(t):
    up = 26 + 78 * ss((t - T_IH) / 14) + 34 * cl((t - C0) / 12); return up * (1 - ss((t - T_OUT) / 2.2))
def motor_angle(t):
    a = 0
    if t >= T_M: a = 0.05 * math.sin(t * 5) * (1 - ss((t - FX) / .3))
    if t >= STP[0]: u = t - STP[0]; a += .95 * (u - .5 * (1 - math.exp(-u * 2)))
    return a
def scene(t):
    sx, sy = 4 * math.sin(t * 1.1), 6 * math.sin(t * 1.7)
    for a, m in ((T_IH + .05, 22), (T_REV, 14), (T_OUT, 10), (v(49.95), 14), (v(50.6), 16)):
        if a <= t < a + .5: q = 1 - (t - a) / .5; sx += m * q * math.sin(t * 90); sy += m * q * math.cos(t * 77)
    cam = track(CAM, t); fr = cam_frame(ENG, *cam, sx, sy); k = w2s(cam, 0, 0)[2]; P = lambda x, y: (w2s(cam, x, y)[0] + sx, w2s(cam, x, y)[1] + sy)
    if t < T_OUT + 2: f = .16 * (.5 + .5 * math.sin(t * 6)); red = fr.copy(); red[:] = (255, 40, 60); fr = cv2.addWeighted(fr, 1 - f * .7, red, f * .7, 0)
    # machine
    An = angles(motor_angle(t)); ma = cl((t - T_F - .1) / .3) if t < T_F + .5 else 1
    if t >= T_F - 5:
        for g in ("M", "a2", "a1", "a3", "b2", "b3", "c3", "P1", "P2", "P3"):
            t0 = v(5.9) + .07 * ORDER.index(g)
            if t < t0: continue
            X, Y = P(*POS[g]); blit(fr, GS[g], X, Y, k / 3.2 * ob((t - t0) / .35), 1, rot=-math.degrees(An[g]))
        for i in range(3):
            t0 = v(9.7) + .22 * i; bx, by = POS[f"P{i+1}"]; bx, by = {0: (bx - 62, by + 50), 1: (bx - 78, by + 8), 2: (bx + 66, by + 34)}[i]
            if t >= t0: X, Y = P(bx, by); say = v((25.22, 26.0, 26.76)[i]); blit(fr, sprite(("np", i), lambda: S.num_badge(i + 1, 60)), X, Y, .34 * k * ob((t - t0) / .3) * (1 + .5 * fio(t, say, say + .5, .12)))
        def arr(g, t0, t1=1e9):
            if t0 <= t < t1: X, Y = P(*POS[g]); blit(fr, AR[(g, 0)], X, Y, k / 1.433 * ob((t - t0) / .3) * (1 + .05 * math.sin(t * 7)))
        arr("M", v(18.6), STP[0]); arr("M", STP[0], T_OUT + 2.2)
        for g, t0 in zip(("a2", "b2", "P2"), STP[1:]): arr(g, t0, T_OUT + 2.2)
        for g, d in (("a1", .1), ("P1", .5), ("a3", .1), ("b3", .3), ("c3", .5), ("P3", .7)): arr(g, T_13 + d, T_OUT + 2.2)
        if v(20.2) <= t < v(23.1):                                             # neighbours turn the other way: demo on the first pair
            arr("a2", v(22.3), v(23.1))
        if T_REV + .5 <= t < T_13 or T_OUT <= t < T_OUT + 2: X, Y = P(*POS["P2"]); ring(fr, X, Y, 82 * k, 78 * k, (t - T_REV - .5) / .35, BL if t >= STP[3] else (240, 30, 40))
        if v(36.6) <= t < T_OUT + .1:
            for g in ("P1", "P3"): X, Y = P(*POS[g]); blit(fr, sprite("icx", lambda: Image.open(K + "short21/raw22/ic_x.png").convert("RGBA")), X, Y, 1.0 * k * ob((t - v(36.6)) / .3))
    pw = 1 if t < T_OUT else 1 - ss((t - T_OUT) / 1.2); X, Y = P(1246, 404)
    if T_IH - .2 <= t and pw > .02: S.jet(fr, X, Y, .52 * k / 1.43, t, pw, yb=min(H + 60, P(0, 764 - level(t))[1] + 8))
    # glove on the floor (seen after the water is gone)
    if T_OUT + 1.6 <= t < T_FLY and t >= T_GL - .4:
        X, Y = P(1105, 678); blit(fr, GLOVE, X, Y, .2 * k * ob((t - T_GL + .4) / .4), 1, rot=-70 + 3 * math.sin(t * 2)); sparkles(fr, t, X, Y, 90 * k, 60 * k)
        if t >= v(44.3): X, Y = P(1246, 404); ring(fr, X, Y, 62 * k, 82 * k, (t - v(44.3)) / .35)
    # engineer
    if T_F <= t < T_M - .1: u = ob((t - T_F) / .45) * (1 - ss((t - T_M + .4) / .3)); blit(fr, F1, 40 + 210 * u - 330 * (1 - u), H - 400 + 5 * math.sin(t * 12), .9, 1, rot=1.5 * math.sin(t * 5))
    if T_OUT <= t < v(40.0): u = ob((t - T_OUT) / .45) * (1 - ss((t - v(39.7)) / .3)); blit(fr, F2, 300 * u - 330 * (1 - u), H - 420 - abs(math.sin(t * 8)) * 40, .9)
    # rule cards
    if T_L - .1 <= t < T_M - .05:
        a = fio(t, T_L - .1, T_M - .05, .25); fr = cv2.addWeighted(fr, 1 - .45 * a, np.zeros_like(fr), 0, 0) if False else cv2.convertScaleAbs(fr, alpha=1 - .5 * a)
        if t < T_M - .4: blit(fr, F1, 250, H - 400 + 5 * math.sin(t * 12), .9, 1, rot=1.5 * math.sin(t * 5))
        for i, (cx, t0, t2, d, sp, ic) in enumerate(((880, T_L, v(13.22), -1, BIGL, "short24/raw22/ic_check.png"), (1480, T_RR, v(16.14), 1, BIGR, "short21/raw22/ic_x.png"))):
            if t >= t0:
                s = ob((t - t0) / .35); blit(fr, BIGP, cx, 520, s, a, rot=-d * (t - t0) * 150); blit(fr, sp, cx, 520, s, a)
                if t >= t2: blit(fr, sprite(("ri", i), lambda: Image.open(K + ic).convert("RGBA")), cx + 170, 700, 2.0 * ob((t - t2) / .3), a); blit(fr, sprite(("rt", i), lambda: panel_txt(("تُخرجُ الماء", "تُدخلُ الماء")[i], 66, bg=((20, 140, 70, 240), (200, 40, 40, 240))[i])), cx, 835, ob((t - t2) / .3), a)
    S.water(fr, t, (H - P(0, 764 - level(t))[1]) if level(t) > 1 else 0)
    if T_OUT <= t < T_OUT + 1.6: confetti(fr, t, T_OUT + .1, W / 2, 480, 70, 6)
    heart_loss(fr, t, v(40.09), v(41.06), v(42.1), 540)
    if T_FLY <= t < T_FLY + .75: X, Y, _ = w2s(track(CAM, T_FLY), 1105, 678); fly(fr, t, T_FLY, GLOVE, X, Y, .2 * w2s(track(CAM, T_FLY), 0, 0)[2], 5)
    if MAPD + .3 <= t < T_IH: draw_tops(fr, t, W - 235)
    elif T_IH + .1 <= t < T_F - .1 or v(40.09) <= t < v(42.1) or t >= T_S: draw_tops(fr, t, 235)
    top_ui(fr, t, 5, T_REV + .3, 4, T_FLY + .75, .58 + .14 * ss((t - T_IH) / 25) * (1 - ss((t - T_OUT) / 2)) - .10 * ss((t - T_OUT) / 2)); watch(fr, t, C0, 10, 1790, 290); banner(fr, t, MAPD + .25, v(1.58), v(3.2), 5, "غرفةُ المحرّكات"); return fr
CAPS = [(v(3.36), v(4.25), "يا إلهي!", "red", 300), (v(4.40), v(5.6), "الأنبوبُ مكسور!", "cap", 1000), (v(5.74), T_F, "الماءُ يملأُ السفينة!", "cap", 1000), (v(7.50), v(10.8), "المهندس فادي: عندنا 3 مضخّات!", "cap", 1000),
        (T_L, v(14.1), "تدورُ إلى اليسار… تُخرجُ الماء!", "cap", 200), (T_RR, T_M - .1, "تدورُ إلى اليمين… تُدخلُ المزيد!", "cap", 200), (v(17.52), v(20.0), "المحرّكُ يدورُ إلى اليمين", "cap", 1000), (v(20.17), v(23.15), "وكلُّ مسنّنٍ يديرُ جارَه… بالعكس!", "cap", 1000),
        (v(23.28), v(27.5), "أيُّ مضخّةٍ تُخرجُ الماء؟", "cap", 185), (v(27.66), C0 + .9, "معك 10 ثوانٍ!", "gold", 190), (C0 + 1, C1, "أيُّ مضخّةٍ تدورُ إلى اليسار؟", "cap", 185), (v(29.41), STP[0] - .05, "المضخّةُ رقم 2!", "red", 200),
        (STP[0], STP[1], "يمين", "gold", 1005), (STP[1], STP[2], "يسار", "gold", 1005), (STP[2], STP[3], "يمين", "gold", 1005), (STP[3], T_13, "يسار!", "green", 1005), (T_13, T_OUT - .05, "الأولى والثالثة… إلى اليمين!", "cap", 1000),
        (T_OUT, v(38.7), "خرجَ الماء!", "green", 960), (v(38.74), v(40.0), "ونجتِ السفينة!", "green", 960), (v(40.09), v(42.1), "هل أخطأت؟ احذفْ قلباً!", "cap", 1000), (v(42.27), v(44.15), "انظرْ! قفّازٌ أبيض!", "cap", 1000), (v(44.24), v(45.7), "قربَ الأنبوبِ المكسور!", "cap", 1000),
        (v(45.82), v(47.5), "هذا دليلُنا الخامس!", "cap", 1000), (v(47.59), T_S - .1, "المخرّبُ يلبسُ قفّازاً!", "cap", 1000), (v(49.82), v(51.35), "صوتٌ في المخزن!", "big", 330), (v(51.49), v(53.18) + .3, "أحدُهم يختبئُ هناك!", "red", 330), (v(53.18) + .5, END, "التالي: مَن يختبئُ في المخزن؟", "gold", 330)]
frame = lambda t: compose(t, END, lambda q: walk(q, 4, 5, .58), scene, CAPS)
if __name__ == "__main__":
    if sys.argv[1] == "mix":
        ev = [(.1, 'whoosh', .35)] + [(.75 + .2 * i, 'click', .2) for i in range(7)] + [(2.3, 'whoosh', .35), (MAPD + .3, 'hit', .25), (v(1.6), 'card', .45), (T_IH + .05, 'hit', .6), (T_IH + .3, 'splash', .6), (v(6.2), 'splash', .35)]
        ev += [(v(5.95) + .07 * i, 'click', .18) for i in range(10)] + [(T_F + .1, 'whoosh', .3)] + [(v(9.7) + .22 * i, 'pop', .4) for i in range(3)] + [(T_L + .05, 'whoosh', .3), (v(13.25), 'flute', .35), (T_RR + .05, 'whoosh', .3), (v(16.16), 'err', .28), (T_M + .2, 'whoosh', .25), (v(18.65), 'card', .45), (v(22.35), 'card', .45)]
        ev += [(v(x), 'pop', .4) for x in (25.22, 26.0, 26.76)] + [(C0 + i, ('tick', 'tock')[i % 2], .7) for i in range(10)] + [(T_REV + .1, 'hit', .5), (T_REV + .5, 'card', .4)] + [(x, 'bell', .35) for x in STP] + [(STP[0] + .22 * i, 'click', .13) for i in range(26)] + [(v(36.62), 'err', .28)]
        ev += [(T_OUT + .05, 'flute', .5), (T_OUT + .2, 'splash', .4), (T_OUT + .5, 'clap', .25), (v(41.06), 'err', .3), (T_GL + .1, 'whoosh', .3), (v(42.95), 'chime', .4), (v(44.35), 'card', .4), (T_FLY + .3, 'whoosh', .25), (T_FLY + .75, 'bell', .35), (v(49.95), 'hit', .6), (v(50.6), 'hit', .7), (v(51.5), 'bigw', .35), (v(53.18) + .55, 'cine', .4)]
        sound(R, END, ev, [(0, 0), (.3, .22), (MAPD - .3, .22), (MAPD + .4, .12), (T_IH, .15), (T_IH + .4, .42), (v(6.5), .42), (v(7.6), .20), (T_OUT, .20), (T_OUT + 1.5, .05), (END - .6, .05), (END, 0)], 30)
    else: main(R, frame, END)
