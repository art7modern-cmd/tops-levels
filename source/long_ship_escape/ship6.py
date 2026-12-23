# room 6: storage, find the hidden man (Karim behind the barrel: shoe tip + purple scarf; the cat is looking at him)
from shipkit import *
if not os.path.exists(M + "ship6_timing_ar.json"): make_timing(6, "k6.txt")
R = Room(6, [(-1, 3.0), (14.8, 9.7)]); v = R.v
C0 = v(14.63) + .25; C1 = C0 + 10; END = v(43.99) + 3.2
ST = load("s_bg"); DK = cv2.convertScaleAbs(ST, alpha=.3)
for n, h_, s_ in (("rag", 380, .11), ("blue", 520, .075), ("glove", 520, .115)): EVID.append((sprite(n, lambda n=n, h_=h_: cimg(n, h_)), s_))
BOT = sprite("bottle", lambda: cimg("bottle", 520)); EVID.append((BOT, .115))
OB = {n: sprite(("ob", n), lambda n=n, h=h: cimg(n, h, False)) for n, h in (("crate", 760), ("sacks", 740), ("carpet", 800), ("barrel", 740), ("cat_look", 560), ("cat_jump", 760), ("kar_hide", 860), ("kar_beg", 960))}
SHOE = sprite("shoe", lambda: cimg("shoe", 170, False)); SCARF = sprite("scarf", lambda: cimg("scarf", 200, False))
FY = 722; PL = {"crate": (232, 232), "sacks": (452, 206), "cat_look": (668, 150), "barrel": (905, 238), "carpet": (1108, 262)}   # x, world height
T_CAT = v(5.95); T_SET = v(7.65); T_REV = v(15.05); T_Z = v(17.0); T_UP = v(22.7); T_BEG = v(27.8); T_BOS = v(30.4); T_BOT = v(33.6); T_FLY = v(38.4); T_CMP = v(39.75); T_END = v(43.2)
WIDE = (688, 384, 1340)
CAM = [(0, *WIDE), (v(3.3), *WIDE), (v(5.3), 688, 470, 860), (T_CAT + .02, 688, 470, 840), (T_CAT + .15, 688, 400, 980), (v(7.2), 688, 400, 980), (T_SET, *WIDE), (T_REV + .6, *WIDE), (v(15.85), *WIDE), (v(16.3), 905, 540, 700), (T_Z - .05, 905, 540, 680), (T_Z + .4, 830, 640, 400), (v(18.6), 830, 640, 385), (v(18.95), 985, 600, 400), (v(20.2), 985, 600, 385), (v(20.55), 780, 560, 640), (v(22.6), 780, 560, 620), (T_UP + .3, 905, 520, 760), (v(25.6), 905, 520, 730), (v(25.8), *WIDE), (T_BEG - .1, *WIDE), (T_BEG + .4, 800, 480, 800), (T_BOS - .1, 800, 480, 780), (T_BOS + .3, *WIDE)]
S.POSES[:] = [(0, "T12"), (v(2.72), "T27"), (v(7.75), "T22"), (v(10.37), "T13"), (v(25.77), "T13"), (T_CMP, "T28"), (T_END, "T08"), (v(43.99) + .4, "T10")]
def pt(cam, sx, sy, x, y): X, Y, k = w2s(cam, x, y); return X + sx, Y + sy, k
def standing(fr, cam, sx, sy, n, dy=0, rot=0, a=1, x=None, mul=1):
    x0, h = PL[n]; x0 = x if x is not None else x0; X, Y, k = pt(cam, sx, sy, x0, FY); sp = OB[n]; s = h * k / sp.shape[0] * mul; blit(fr, sp, X, Y - h * k * mul / 2 - dy * k, s, a, rot=rot)
def shade(fr, cam, sx, sy, x, w): X, Y, k = pt(cam, sx, sy, x, FY - 4); cv2.ellipse(fr, (int(X), int(Y)), (int(w * k), int(13 * k)), 0, 0, 360, (150, 58, 24), -1, cv2.LINE_AA)
def scene(t):
    sx, sy = 4 * math.sin(t * 1.1), 6 * math.sin(t * 1.7)
    for a, m in ((T_CAT, 30), (T_REV, 12), (T_UP + .05, 18), (T_BOT + .5, 8)):
        if a <= t < a + .45: q = 1 - (t - a) / .45; sx += m * q * math.sin(t * 90); sy += m * q * math.cos(t * 77)
    cam = track(CAM, t); dark = t < T_CAT; fr = cam_frame(DK if dark else ST, *cam, sx, sy)
    if not dark: fr = cv2.convertScaleAbs(fr, alpha=1, beta=int(5 * math.sin(t * 2.1)))
    up = ss((t - T_UP) / .55); found = t >= T_UP
    if t >= MAPD:
        for n, w in (("crate", 100), ("sacks", 105), ("barrel", 95), ("carpet", 60)):
            if n != "barrel" or not found: shade(fr, cam, sx, sy, PL[n][0], w)
        if t >= T_SET: shade(fr, cam, sx, sy, PL["cat_look"][0], 62)
        # hidden bits, drawn behind the barrel and present the whole time
        if not found:
            X, Y, k = pt(cam, sx, sy, 822, FY - 14); blit(fr, SHOE, X + 2 * math.sin(t * 2.3) * k * .4, Y, .20 * k)
            X, Y, k = pt(cam, sx, sy, 996, 585); blit(fr, SCARF, X, Y, .24 * k, 1, rot=68 + 4 * math.sin(t * 2.6))
        if found and t < T_BEG:
            X, Y, k = pt(cam, sx, sy, 905, FY); h = 300; sp = OB["kar_hide"]; blit(fr, sp, X + 3 * math.sin(t * 38) * k, Y - h * k / 2, h * k / sp.shape[0] * (1 + .12 * (1 - ob((t - T_UP - .1) / .4))))
        if found and t < T_BEG - .2: 
            if up < 1: standing(fr, cam, sx, sy, "barrel", dy=640 * up, rot=-25 * up)
        elif not found: standing(fr, cam, sx, sy, "barrel", rot=1.6 * math.sin(t * 31) if (v(3.4) <= t < v(4.9)) else 0)
        standing(fr, cam, sx, sy, "crate"); standing(fr, cam, sx, sy, "sacks"); standing(fr, cam, sx, sy, "carpet")
        if dark: fr[:] = cv2.convertScaleAbs(fr, alpha=.62) if t >= MAPD else fr
        if T_CAT - .02 <= t < T_SET - .1:                                       # jump scare
            u = t - T_CAT; X, Y, k = pt(cam, sx, sy, 688, 0); s = ob(u / .28); blit(fr, OB["cat_jump"], W / 2, 560 - 60 * math.sin(math.pi * cl(u / .5)) + 6 * math.sin(t * 14), .98 * s, 1 - ss((t - T_SET + .35) / .25), rot=5 * math.sin(t * 9))
        if t >= T_SET - .1: standing(fr, cam, sx, sy, "cat_look", rot=1.4 * math.sin(t * 2.2), mul=ob((t - T_SET + .1) / .35) * (1 + .01 * math.sin(t * 3)))
        if T_BEG - .05 <= t < T_BOS + .1 or T_BOS + .1 <= t < T_CMP:
            X, Y, k = pt(cam, sx, sy, 905, FY); h = 372; sp = OB["kar_beg"]; e = S.ENV[min(len(S.ENV) - 1, int(t * FPS))]; blit(fr, sp, X + 2 * math.sin(t * 17) * k, Y - h * k / 2 - 6 * e * abs(math.sin(t * 11)) * k, h * k / sp.shape[0] * ob((t - T_BEG + .05) / .35), 1 - ss((t - T_CMP + .25) / .2))
    if v(2.72) <= t < T_CAT: draw_tops(fr, t, 240)
    if T_Z + .35 <= t < v(18.65): X, Y, k = pt(cam, sx, sy, 822, FY - 14); ring(fr, X - 12 * k, Y, 34 * k, 24 * k, (t - T_Z - .35) / .35)
    if v(19.0) <= t < v(20.3): X, Y, k = pt(cam, sx, sy, 1000, 588); ring(fr, X, Y, 30 * k, 28 * k, (t - v(19.0)) / .35)
    if v(21.0) <= t < v(22.6):                                                # the cat's gaze
        X, Y, k = pt(cam, sx, sy, 712, 603); u = ss((t - v(21.0)) / .6); X2 = X + (795 - 712) * k * u
        for j in range(int(9 * u) + 1): q = j / 9; cv2.circle(fr, (int(X + (X2 - X) * q / max(u, .01) if q <= u else X2), int(Y + 9 * k * q)), int(5 * k), (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(fr, (int(X + (X2 - X) * q / max(u, .01) if q <= u else X2), int(Y + 9 * k * q)), int(3.2 * k), (240, 40, 60), -1, cv2.LINE_AA)
    if v(15.85) <= t < T_Z: X, Y, k = pt(cam, sx, sy, 905, 600); ring(fr, X, Y, 135 * k, 145 * k, (t - v(15.9)) / .35)
    if T_UP <= t < T_UP + 1.6: X, Y, k = pt(cam, sx, sy, 905, 560); confetti(fr, t, T_UP + .15, X, Y, 60, 9)
    heart_loss(fr, t, v(25.77), v(26.67), T_BEG - .1, 520)
    if T_BOS <= t < T_BOT - .15:                                              # the boss: nobody saw his face
        a = fio(t, T_BOS, T_BOT - .15, .2); s = ob((t - T_BOS) / .35)
        cv2.circle(fr, (520, 500), int(235 * s), NAVY, -1, cv2.LINE_AA); cv2.circle(fr, (520, 500), int(222 * s), (48, 60, 120), -1, cv2.LINE_AA)
        cv2.circle(fr, (520, 430), int(78 * s), (12, 16, 40), -1, cv2.LINE_AA); cv2.ellipse(fr, (520, 650), (int(150 * s), int(128 * s)), 0, 180, 360, (12, 16, 40), -1, cv2.LINE_AA)
        blit(fr, sprite("qb", lambda: fancy("؟", 230)), 520, 470, s * (1 + .06 * math.sin(t * 7)), a)
        if t < v(32.1): 
            for j in range(3): blit(fr, OB["sacks"], 250 + 0 * j, 760, .0)
    if T_BOT <= t < T_FLY + .75:
        w_ = t - T_BOT
        if t >= T_FLY: fly(fr, t, T_FLY, BOT, 960, 520, 1.12, 6)
        elif w_ < .8: f = cl(w_ / .5); y = -80 + 860 * f * f if w_ < .5 else 780 - 120 * math.sin(math.pi * (w_ - .5) / .3); blit(fr, BOT, 760, y, .45, 1, rot=360 * w_)
        else: u = ss((w_ - .8) / .45); sparkles(fr, t, 960, 520, 340, 280) if u >= 1 else None; blit(fr, BOT, 760 + 200 * u, 780 - 260 * u, .45 + .67 * u, 1, rot=288 + 72 * u + 3 * math.sin(t * 2.4) * u)
    if T_CMP <= t < T_END - .05:
        a = fio(t, T_CMP, T_END - .05, .2); blit(fr, S.COMP, 1130, 540, 1.0 * ob((t - T_CMP) / .35), a, rot=5 * math.sin(t * 3)); sparkles(fr, t, 1130, 540, 330, 270)
        if t >= v(41.91): blit(fr, sprite("t7", lambda: with_shadow(tile_img(7, COLS[0], 260), 8, 10, .4, 20)), 1500, 700, ob((t - v(41.91)) / .3) * (1 + .05 * math.sin(t * 7)), a)
    if MAPD + .3 <= t < v(2.6): draw_tops(fr, t, W - 235)
    elif v(7.75) <= t < v(13.1) and t >= v(7.8): draw_tops(fr, t, 215) if t < v(10.2) else None
    elif v(25.77) <= t < T_BEG - .1 or t >= T_CMP: draw_tops(fr, t, 235)
    top_ui(fr, t, 6, v(16.0), 5, T_FLY + .75, .60 + .06 * cl(t / 65)); watch(fr, t, C0, 10, 1790, 290); banner(fr, t, MAPD + .25, v(1.7), v(2.65), 6, "المخزن"); return fr
CAPS = [(v(2.72), v(3.3), "هسّ!", "big", 330), (v(3.40), v(5.1), "صوتٌ خلفَ الصناديق…", "cap", 1000), (v(6.38), T_SET - .1, "قطّة!", "red", 960), (v(7.75), v(10.2), "لكنَّ أحدَهم يختبئُ هنا أيضاً!", "cap", 190), (v(10.37), v(13.2), "ابحثْ عن شيءٍ غريب… أينَ يختبئ؟", "cap", 190),
        (v(13.34), C0 + .9, "معك 10 ثوانٍ!", "gold", 200), (C0 + 1, C1, "أينَ يختبئ؟", "cap", 190), (v(15.05), v(15.8), "وجدتُه!", "green", 230), (v(15.89), T_Z, "خلفَ البرميل!", "cap", 190), (v(17.14), v(18.65), "طرفُ حذائِه…", "cap", 190), (v(18.74), v(20.25), "ووشاحُه البنفسجي!", "cap", 190), (v(20.31), v(22.6), "والقطّةُ كانت تنظرُ إليه!", "cap", 190),
        (v(22.82), v(25.6), "كريم… الطبّاخُ المزيّف!", "big", 215), (v(25.77), T_BEG - .1, "هل أخطأت؟ احذفْ قلباً!", "cap", 1000), (v(27.92), T_BOS - .05, "كريم: أنا لستُ السارق!", "cap", 1000), (T_BOS, v(32.15), "الرئيسُ دفعَ لي المال!", "cap", 1000), (v(32.24), v(33.45), "لا أعرفُ وجهَه…", "cap", 1000), (v(33.50), v(35.95), "لكنْ سقطتْ منه هذه الزجاجة!", "cap", 1000),
        (v(36.06), v(37.8), "زجاجةُ دواءٍ فارغة!", "cap", 1000), (v(37.92), v(39.55), "هذا دليلُنا السادس!", "cap", 1000), (v(39.67), v(43.2), "سيخفي البوصلةَ في غرفةِ الخرائط!", "cap", 1000), (v(43.34), v(43.99) + .25, "هيّا بنا!", "big", 330), (v(43.99) + .4, END, "التالي: لغزُ الصناديقِ الثلاثة!", "gold", 330)]
frame = lambda t: compose(t, END, lambda q: walk(q, 5, 6, .60), scene, CAPS)
if __name__ == "__main__":
    if sys.argv[1] == "mix":
        ev = [(.1, 'whoosh', .35)] + [(.75 + .2 * i, 'click', .2) for i in range(7)] + [(2.3, 'whoosh', .35), (MAPD + .3, 'hit', .25), (v(1.72), 'card', .45), (v(3.45), 'card', .3), (v(3.75), 'card', .3), (v(4.2), 'chain', .22)]
        ev += [(T_CAT, 'hit', .75), (T_CAT + .02, 'bigw', .45), (T_CAT + .28, 'wow', .5), (T_SET, 'whoosh', .3)] + [(C0 + i, ('tick', 'tock')[i % 2], .7) for i in range(10)]
        ev += [(T_REV, 'flute', .45), (v(16.1), 'whoosh', .28), (T_Z + .2, 'whoosh', .28), (T_Z + .4, 'card', .4), (v(18.8), 'whoosh', .25), (v(19.05), 'card', .4), (v(21.0), 'pop', .4), (T_UP + .1, 'whoosh', .4), (T_UP + .2, 'hit', .5), (T_UP + .7, 'clap', .18), (v(26.67), 'err', .3)]
        ev += [(T_BEG + .1, 'whoosh', .25), (T_BOS + .05, 'hit', .45), (T_BOT + .5, 'bell', .4), (T_BOT + .75, 'card', .3), (T_BOT + 1.1, 'chime', .4), (T_FLY + .3, 'whoosh', .25), (T_FLY + .75, 'bell', .35), (T_CMP + .1, 'chime', .4), (v(41.93), 'card', .45), (v(43.36), 'whoosh', .3), (v(43.99) + .45, 'cine', .4)]
        sound(R, END, ev, [(0, 0), (.3, .22), (MAPD - .3, .22), (MAPD + .4, .12), (T_CAT, .12), (T_SET, .05), (END - .6, .05), (END, 0)], 6)
    else: main(R, frame, END)
