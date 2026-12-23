# mid-video wheel segment (after room 6)
from wheel import *
if not os.path.exists(M + "ship11_timing_ar.json"): make_timing(11, "k11.txt")
R = Room(11, [(-1, .5), (10.12, 6.2)]); v = R.v
T_Q = v(2.22); T_SP = v(4.06); T_GO = v(9.25); T_ASK = v(10.39); T_C = v(14.45); T_L = v(18.0); T_S = v(19.45); T_N = v(20.8); END = v(22.61) + .7
def ang(t):
    if t < T_SP: return 6 * math.sin(t * 2)
    u = t - T_SP; a = 6 * math.sin(T_SP * 2); w = 390
    return a + w * (u - .8 * (1 - math.exp(-u / .8)))
S.POSES[:] = [(0, "T13"), (T_Q, "T28"), (T_C, "T22"), (T_L, "T46"), (T_N, "T08")]
def frame(t):
    if t < T_ASK + 1.0 and not t >= v(11.55):
        fr = rays(t); a = ob((t - .55) / .45) if t >= .55 else 0
        if a > 0: draw(fr, t, ang(t), ob((t - T_SP - .1) / .35) if t >= T_SP + .1 else 0, a)
        if t < T_SP: draw_tops(fr, t, 1480)
        if T_GO <= t < T_ASK: pass
    elif t < T_C:
        fr = rays(t, (110, 40, 150), (136, 56, 184))
        for j, (i, tt) in enumerate(((0, v(11.63)), (1, v(12.40)), (3, v(13.75)))):
            if t >= tt: blit(fr, CD[i], 1530 - 570 * j, 600, .84 * ob((t - tt) / .35), 1, rot=1.5 * math.sin(t * 2 + j))
    elif t < T_N:
        fr = rays(t, (233, 60, 110), (246, 92, 138)) if t < v(16.3) else rays(t, (20, 140, 150), (34, 168, 176))
        for p, y, tt in ((P_COM, 330, T_C + .05), (P_LIKE, 570, T_L), (P_SUB, 810, T_S)):
            if t >= tt: act = t - tt < 1.3; blit(fr, p, 900, y, 1.15 * ob((t - tt) / .35) * (1 + (.05 * math.sin(t * 11) if act else 0)))
        draw_tops(fr, t, W - 250)
    else:
        fr = rays(t); draw_tops(fr, t, W / 2)
    captions(fr, t, CAPS)
    if t < .3 or t > END - .4: u = cl(t / .3) if t < 1 else cl((END - t) / .4); fr = cv2.addWeighted(fr, u, np.full_like(fr, 255), 1 - u, 0)
    return fr
CAPS = [(.5, v(1.0), "توقّفْ لحظة!", "red", 200) if False else (.5, v(1.95), "توقّفْ لحظة!", "gold", 150), (T_Q, T_SP - .05, "ما هو دورُك على السفينة؟", "gold", 1000), (v(5.34), v(8.1), "أوقفِ الفيديو في أيِّ لحظة!", "cap", 1010), (v(8.27), T_GO - .05, "استعدّ…", "gold", 990), (T_GO, T_ASK - .05, "أوقفِ الآن!", "red", 960), (T_ASK, v(11.55), "ماذا ظهرَ لك؟", "gold", 990), (v(11.6), T_C - .05, "ماذا ظهرَ لك؟", "gold", 150), (T_N, END - .1, "نُكملُ الطريق!", "gold", 230)]
if __name__ == "__main__":
    if sys.argv[1] == "mix":
        ev = [(.55, 'whoosh', .35), (.6, 'pop', .5), (T_Q, 'card', .4), (T_SP, 'whoosh', .4)]; t = T_SP; last = 0
        while t < v(11.55):
            n = int(ang(t) // 45)
            if n != last: ev.append((t, 'click', .16)); last = n
            t += 1 / 60
        ev += [(T_GO, 'hit', .4)] + [(x, 'pop', .5) for x in (v(11.63), v(12.4), v(13.75))] + [(v(13.8), 'wow', .4), (T_C + .05, 'bell', .4), (T_L, 'bell', .4), (T_S, 'bell', .45), (T_S + .1, 'flute', .3), (T_N, 'whoosh', .35)]
        sound(R, END, ev, [(0, 0), (END, 0)], 14)
    else: main(R, frame, END)
