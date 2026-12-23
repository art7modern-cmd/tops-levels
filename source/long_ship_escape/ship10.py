# room 10: finale in the grand hall, the thief is Dr Nabil; ranks, vote, logo + app
from shipkit import *
if not os.path.exists(M + "ship10_timing_ar.json"): make_timing(10, "k10.txt")
R = Room(10, [(-1, 3.0), (19.13, 9.7), (62.2, 2.8)]); v = R.v
C0 = v(18.90) + .22; C1 = C0 + 10; END = v(64.59) + 3.0
BG = load("hall"); BL = cv2.convertScaleAbs(cv2.GaussianBlur(BG, (0, 0), 14), alpha=.55); SHP = load("ship")
g_ = np.linspace(1, 0, SHP.shape[0])[:, None, None]; CALM = np.clip(SHP * .72 + np.array([255, 170, 120]) * (.18 + .30 * g_), 0, 255).astype(np.uint8)
for n, h_, s_ in (("rag", 380, .11), ("blue", 520, .075), ("glove", 520, .115), ("bottle", 520, .115)): EVID.append((sprite(n, lambda n=n, h_=h_: cimg(n, h_)), s_))
EVID.append((sprite("letter7", lambda: cimg("letter", 760)), .08)); EVID.append((sprite("needle", lambda: cimg("needle", 560)), .11))
NM = ["سالم", "سعيد", "هاني", "الطبيب نبيل"]; COL = [(214, 40, 50, 255), (30, 100, 200, 255), (224, 96, 16, 255), (120, 60, 170, 255)]; PX = [236, 462, 908, 1138]; HT = [372, 372, 372, 384]; FY = 698
CH = [sprite(("f", n), lambda n=n: cimg(n, 960, False)) for n in ("salem", "saeed", "hani", "doc_in")]; MAD = sprite("doc_mad", lambda: cimg("doc_mad", 900)); CW = sprite("cap_win", lambda: cimg("cap_win", 900))
MED = [sprite(("med", i), lambda i=i: cimg(f"med{i}", 470)) for i in (1, 2, 3)]; OKI = sprite("ick", lambda: Image.open(K + "short24/raw22/ic_check.png").convert("RGBA"))
T_LK = v(3.3); TP = [v(7.5), v(8.9), v(10.25), v(11.4)]; T_8 = v(12.87); T_REV = v(20.83); PR = [v(22.13), v(26.79), v(29.45), v(31.90)]; T_SAY = v(35.0); T_WIN = v(39.0); T_CALM = v(41.0); T_SC = v(43.7); RK = [v(45.45), v(47.99), v(50.61), v(53.19)]; T_CM = v(56.4); T_NX = v(58.5); T_LG = v(62.25)
WIDE = (688, 384, 1340)
CAM = [(0, *WIDE), (T_REV - .05, *WIDE), (T_REV + .3, 1050, 446, 690), (PR[0], 1050, 446, 670), (T_WIN - .1, *WIDE), (T_WIN + 2, 688, 400, 1240), (T_CALM, 688, 400, 1230)]
S.POSES[:] = [(0, "T12"), (T_SAY, "T46"), (T_SC, "T22"), (RK[3], "T13"), (T_CM, "T08"), (T_NX, "T27"), (T_LG, "T55"), (v(63.75), "T10")]
def rank(i):
    q = 2; w, h = 560, 780; im = Image.new("RGBA", (w * q, h * q), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = [(255, 205, 60), (200, 215, 235), (240, 150, 80)][i]
    d.rounded_rectangle((4, 4, w * q - 5, h * q - 5), radius=46 * q, fill=(24, 40, 96, 245), outline=c + (255,), width=8 * q); m = cimg(f"med{i+1}", 440 * q, False); im.alpha_composite(m, (int(w * q / 2 - m.width / 2), 28 * q))
    t = L(["أنتَ عبقريّ!", "محقّقٌ بارع!", "نجوتَ بصعوبة!"][i]); z = 88 * q
    while d.textlength(t, font=font(z)) > (w - 50) * q: z -= 4
    d.text((w * q / 2, 530 * q), t, font=font(z), fill=c + (255,), anchor="mm")
    for j in range(3): hh = S.heart_img(128 * q, 0 if j < 3 - i else 1); im.alpha_composite(hh, (int((w / 2 + (1 - j) * 145 - 64) * q), 610 * q))
    return with_shadow(im.resize((w, h), Image.LANCZOS), 8, 12, .4, 24)
RKI = [sprite(("rk", i), lambda i=i: rank(i)) for i in range(3)]
def comment():
    q = 2; w, h = 1180, 420; im = Image.new("RGBA", (w * q, h * q), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((4, 4, w * q - 5, h * q - 5), radius=60 * q, fill=(255, 255, 255, 255), outline=(22, 36, 84, 255), width=8 * q)
    cx, cy, r = (w - 170) * q, 210 * q, 112 * q; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 205, 70, 255)); t = png_t("T08"); s = 2.0 * r / 300; t = t.resize((int(t.width * s * .8), int(t.height * s * .8)), Image.LANCZOS)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255); ly = Image.new("RGBA", im.size, (0, 0, 0, 0)); ly.alpha_composite(t, (int(cx - t.width * .44), int(cy - r * .92))); im.paste(ly, (0, 0), Image.composite(ly.getchannel("A"), Image.new("L", im.size, 0), m))
    d.text(((w - 330) * q, 130 * q), L("بقيَ معي:"), font=font(104 * q), fill=(22, 36, 84, 255), anchor="rm")
    for j in range(3): hh = S.heart_img(140 * q, 0); im.alpha_composite(hh, (int((w - 330 - 140 - j * 160) * q), 215 * q))
    return with_shadow(im.resize((w, h), Image.LANCZOS), 8, 14, .4, 26)
def png_t(n): im = Image.open(K + f"tops/{n}.png").convert("RGBA"); im = im.crop(im.getbbox()); return im.resize((int(im.width * 700 / im.height), 700), Image.LANCZOS)
CMT = sprite("cmt", comment)
def adv(i):
    q = 2; w, h = 700, 620; im = Image.new("RGBA", (w * q, h * q), (0, 0, 0, 0)); d = ImageDraw.Draw(im); sky = [(255, 176, 90), (92, 70, 190)][i]; d.rounded_rectangle((4, 4, w * q - 5, h * q - 5), radius=54 * q, fill=sky + (255,), outline=(255, 255, 255, 255), width=10 * q)
    P_ = lambda *a: [(x * q, y * q) for x, y in a]; nv = (40, 20, 60, 255)
    if i == 0:
        d.ellipse((90 * q, 60 * q, 210 * q, 180 * q), fill=(255, 240, 140, 255)); d.rectangle((14 * q, 410 * q, (w - 15) * q, 470 * q), fill=(250, 205, 110, 255))
        for a, b, c in (((470, 180), (330, 440), (640, 440)), ((290, 110), (90, 440), (490, 440))): d.polygon(P_(a, b, c), fill=(255, 206, 84, 255), outline=nv, width=6 * q); d.polygon(P_(a, (a[0] + (c[0] - a[0]) * .25, c[1]), c), fill=(224, 150, 50, 255), outline=nv, width=6 * q)
        d.rounded_rectangle((262 * q, 370 * q, 318 * q, 440 * q), radius=24 * q, fill=nv)
    else:
        for k in range(26): x, y = (k * 97) % 640 + 30, (k * 53) % 300 + 30; d.ellipse((x * q, y * q, (x + 6) * q, (y + 6) * q), fill=(255, 255, 255, 220))
        d.polygon(P_((350, 240), (235, 460), (260, 460), (350, 285), (440, 460), (465, 460)), fill=(255, 205, 70, 255), outline=nv, width=5 * q); d.rectangle((14 * q, 445 * q, (w - 15) * q, 470 * q), fill=(70, 200, 120, 255))
    d.rectangle((14 * q, 470 * q, (w - 15) * q, 590 * q), fill=(22, 36, 84, 255)); d.rounded_rectangle((14 * q, 520 * q, (w - 15) * q, (h - 14) * q), radius=46 * q, fill=(22, 36, 84, 255)); d.text((w * q / 2, 542 * q), L(["الهرم", "مدينةُ الألعاب"][i]), font=font(108 * q), fill=(255, 255, 255, 255), anchor="mm")
    return with_shadow(im.resize((w, h), Image.LANCZOS), 8, 14, .4, 26)
AD = [sprite(("adv", i), lambda i=i: adv(i)) for i in range(2)]
def wheel_f():
    q = 2; n = 420 * q; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = n / 2; r = 165 * q; cs = [(240, 70, 90), (255, 200, 50), (70, 200, 230), (120, 220, 110), (255, 130, 60), (230, 100, 200), (255, 255, 255), (90, 140, 255)]
    for w_, cc in ((14, (40, 20, 60, 255)), (7, (255, 255, 255, 255))):
        d.ellipse((c - r, c - r, c + r, c + r), outline=cc, width=w_ * q)
        for i in range(8): a = i * math.pi / 4; d.line((c, c, c + r * math.cos(a), c + r * math.sin(a)), fill=cc, width=w_ * q)
    for i in range(8): a = i * math.pi / 4; x, y = c + r * math.cos(a), c + r * math.sin(a); e = 30 * q; d.ellipse((x - e, y - e, x + e, y + e), fill=cs[i] + (255,), outline=(40, 20, 60, 255), width=5 * q)
    e = 26 * q; d.ellipse((c - e, c - e, c + e, c + e), fill=(255, 205, 70, 255), outline=(40, 20, 60, 255), width=5 * q); return im.resize((n // q, n // q), Image.LANCZOS)
VOTE = [load('pyr'), load('park')]; SPM = np.zeros((H, W), np.uint8); cv2.fillPoly(SPM, [np.array([(W // 2 + 70, 0), (W, 0), (W, H), (W // 2 - 70, H)], np.int32)], 1); SPM = SPM[..., None].astype(bool)
FW = sprite("fw", wheel_f)
RAYC = None
def rays(t, c1=(255, 176, 40), c2=(255, 205, 80)):
    fr = np.empty((H // 2, W // 2, 3), np.uint8); fr[:] = c1
    for i in range(12): a = i * math.pi / 6 + t * .15; cv2.fillPoly(fr, [np.array([(W / 4, 200), (W / 4 + 1400 * math.cos(a), 200 + 1400 * math.sin(a)), (W / 4 + 1400 * math.cos(a + .26), 200 + 1400 * math.sin(a + .26))], np.int32)], c2, cv2.LINE_AA)
    return cv2.resize(fr, (W, H))
def scene(t):
    sx, sy = 4 * math.sin(t * 1.1), 6 * math.sin(t * 1.7)
    for a, m in ((T_LK, 12), (T_REV, 26), (T_SAY, 10)):
        if a <= t < a + .5: q = 1 - (t - a) / .5; sx += m * q * math.sin(t * 90); sy += m * q * math.cos(t * 77)
    e = S.ENV[min(len(S.ENV) - 1, int(t * FPS))]
    if t < T_CALM: cam = track(CAM, t); fr = cam_frame(BG, *cam, sx, sy); k = w2s(cam, 0, 0)[2]; P = lambda x, y: (w2s(cam, x, y)[0] + sx, w2s(cam, x, y)[1] + sy)
    if t < PR[0]:                                                               # the four suspects
        for i in range(4):
            if t < TP[i]: continue
            sp = MAD if i == 3 and t >= T_REV else CH[i]; h = HT[i] * (900 / 900); X, Y = P(PX[i] + (14 if sp is MAD else 0), FY); s = h * k / (sp.shape[0] - (96 if sp is MAD else 0)); drop = (1 - ob((t - TP[i]) / .4)) * 400 * k; cv2.ellipse(fr, (int(X), int(Y - 2 * k)), (int(85 * k), int(11 * k)), 0, 0, 360, (90, 20, 90), -1, cv2.LINE_AA)
            dx = 4 * math.sin(t * 40) * k if sp is MAD else (2 * math.sin(t * 13) * k if i == 0 else 0); blit(fr, sp, X + dx, Y - (sp.shape[0] - (96 if sp is MAD else 0)) * s / 2 - drop, s * (1 + .006 * math.sin(t * 2 + i)), 1, rot=1.0 * math.sin(t * 1.7 + i))
            nxt = TP[i + 1] if i < 3 else T_8
            if TP[i] + .1 <= t < nxt or T_8 + .3 <= t < T_REV - .1: X, Y = P(PX[i], 719); blit(fr, sprite(("nf", i), lambda: panel_txt(NM[i], 58, bg=COL[i])), X, Y, .86 * ob((t - (TP[i] + .1 if t < nxt else T_8 + .3 + .08 * i)) / .3))
        if t < TP[0] - .1: A.padlock(fr, t, T_LK, v(5.0), W / 2, 520); 
        if v(5.07) <= t < TP[0]:
            for j in range(4): blit(fr, sprite("qf", lambda: fancy("؟", 260)), 340 + 413 * j, 620, ob((t - v(5.1) - .12 * j) / .3), 1, rot=7 * math.sin(t * 4 + j))
        if T_8 <= t < T_REV - .1:
            for i in range(8):
                t0 = T_8 + .1 + .1 * i
                if t >= t0: sp, _ = EVID[i]; x = 365 + 170 * i; s = 118 / max(sp.shape[:2]); q = ob((t - t0) / .3); blit(fr, sprite("dsc", lambda: S.panel(150, 150, 30, (30, 60, 130, 240))), x, 335, q); blit(fr, sp, x, 335, s * q * (1 + .03 * math.sin(t * 5 + i)))
        if T_REV + .15 <= t: X, Y = P(1138, 400); ring(fr, X, Y, 130 * k, 120 * k, (t - T_REV - .15) / .35)
    elif t < T_WIN:                                                             # proofs fly onto the doctor
        fr = rays(t, (70, 30, 110), (96, 44, 140)); s = 1.02; x0, y0 = 640, 610; shk = 5 * math.sin(t * 38) if t >= T_SAY else 2 * math.sin(t * 30); blit(fr, MAD, x0 + shk, y0, s, 1, rot=(3 * math.sin(t * 9) * e if t >= T_SAY else 0)); zz = 900 / 681 * s; D_ = lambda x, y: (x0 + (x - 199.5) * zz + shk, y0 + (y - 340.5) * zz)
        if v(23.77) <= t < v(24.9): X, Y = D_(294, 498); ring(fr, X, Y, 78, 62, (t - v(23.8)) / .3)
        if v(25.0) <= t < PR[1]: X, Y = D_(262, 375); ring(fr, X, Y, 52, 46, (t - v(25.0)) / .3)
        for i, (j, lab) in enumerate(((2, "من معطفِه!"), (4, "قفّازُ طبيب!"), (5, "من عيادتِه!"), (7, "تحتَ السريرِ عندَه!"))):
            t0 = PR[i]; t1 = PR[i + 1] if i < 3 else T_SAY
            if t0 <= t < t1: sp, _ = EVID[j]; q = ob((t - t0) / .35); a = 1 - ss((t - t1 + .2) / .2); blit(fr, sprite("crd", lambda: S.panel(640, 640, 60, (24, 44, 110, 245))), 1400, 520, q, a); blit(fr, sp, 1400, 480, 420 / max(sp.shape[:2]) * q, a, rot=4 * math.sin(t * 2.5)); tl = [v(23.77), v(28.14), v(30.5), v(33.24)][i]; blit(fr, sprite(("lb", i), lambda: txt(lab, 84, GOLD)), 1400, 775, ob((t - tl) / .3), a) if t >= tl else None; blit(fr, OKI, 1660, 270, 2.0 * ob((t - tl) / .3), a) if t >= tl else None
        if t >= T_SAY: draw_tops(fr, t, W - 330)
    elif t < T_CALM:
        X, Y = P(684, 400); blit(fr, S.COMP, X, Y + 6 * math.sin(t * 3), .29 * k * ob((t - T_WIN - .1) / .4)); sparkles(fr, t, X, Y, 75 * k, 60 * k); u = ob((t - T_WIN) / .45); blit(fr, CW, 430, H - 400 + (1 - u) * 700 - abs(math.sin(t * 7)) * 30, .98); draw_tops(fr, t, W - 300) if False else None; confetti(fr, t, T_WIN + .1, W / 2, 420, 90, 2)
    elif t < T_SC:
        u = ss((t - T_CALM - .1) / 1.4); cam = (688, 400, 1300 - 60 * (t - T_CALM)); fr = cv2.addWeighted(cam_frame(SHP, *cam, 0, 8 * math.sin(t * 1.4)), 1 - u, cam_frame(CALM, *cam, 0, 8 * math.sin(t * 1.4)), u, 0); confetti(fr, t, v(42.31), W / 2, 420, 90, 12)
    elif t < T_CM:
        fr = rays(t, (30, 90, 180), (44, 112, 206))
        for i in range(3):
            if t >= RK[i]: act = RK[i] <= t < RK[i + 1]; blit(fr, RKI[i], 1510 - 550 * i, 600, .88 * ob((t - RK[i]) / .4) * (1.05 + .015 * math.sin(t * 8) if act else 1), 1, rot=1.2 * math.sin(t * 2 + i))
        if RK[0] <= t < RK[0] + 1.5: confetti(fr, t, RK[0] + .1, 1510, 420, 60, 3)
        if t >= RK[3]: a = fio(t, RK[3], T_CM, .2); fr = cv2.convertScaleAbs(fr, alpha=1 - .55 * a); blit(fr, HBX, W / 2, 440, 2.0 * ob((t - RK[3]) / .35), a, rot=5 * math.sin(t * 5))
    elif t < T_NX:
        fr = rays(t, (233, 60, 110), (246, 92, 138)); blit(fr, CMT, W / 2, 600, 1.08 * ob((t - T_CM) / .4) * (1 + .012 * math.sin(t * 7)), 1, rot=-1.5)
    elif t < T_LG:                                                              # split-screen vote
        u = t - T_NX; fr = np.zeros((H, W, 3), np.uint8); lay = []
        for i in range(2):
            t0 = (v(60.2), v(60.95))[i]; on = ss((t - t0) / .25); z = 1376 * (1 - .035 * max(0, t - t0)) * (1 - .06 * math.exp(-max(0, t - t0) * 5) * (t >= t0)); im = cam_frame(VOTE[i], 688, 768 / 2 + (768 - z * H / W) * .1, z); lay.append(cv2.convertScaleAbs(im, alpha=.22 + .78 * on))
        for i, sg in ((0, 1), (1, -1)):                                          # right half = 1, left half = 2
            Mx = np.float32([[1, 0, sg * 490], [0, 1, 0]]); lay[i] = cv2.warpAffine(lay[i], Mx, (W, H), borderMode=cv2.BORDER_REFLECT)
        fr = np.where(SPM, lay[0], lay[1]); cv2.line(fr, (W // 2 + 70, -10), (W // 2 - 70, H + 10), (255, 255, 255), 22, cv2.LINE_AA); cv2.line(fr, (W // 2 + 70, -10), (W // 2 - 70, H + 10), (255, 205, 60), 10, cv2.LINE_AA)
        for i in range(2):
            t0 = (v(60.2), v(60.95))[i]; x = (1440, 470)[i]
            if t < t0: blit(fr, sprite("qv", lambda: fancy("؟", 420)), x, 560, ob((t - T_NX) / .35), 1, rot=6 * math.sin(t * 4 + i))
            else: q = ob((t - t0) / .35); blit(fr, sprite(("vl", i), lambda: fancy(["الهرم", "مدينةُ الألعاب"][i], (190, 150)[i])), x, 905, q * (1 + .02 * math.sin(t * 6 + i * 2))); blit(fr, sprite(("nb", i), lambda: with_shadow(S.num_badge(i + 1, 92), 4, 8, .4, 16)), x + (370, -350)[i], 330, q * (1 + .04 * math.sin(t * 6 + i * 2)))
        if u < .25: fr = cv2.addWeighted(fr, u / .25, np.full_like(fr, 255), 1 - u / .25, 0)
    else:
        u = t - T_LG; fr = rays(t); A.logo_drop(fr, u - .1, W / 2, 320); confetti(fr, u, .52, W / 2, 330, 70, 4)
        if u >= .75: blit(fr, sprite("ap1", lambda: fancy("حمّلْ ألعابَ توبس!", 130)), W / 2 + 150, 660, ob((u - .75) / .35) * (1 + .02 * math.sin(t * 6)))
        if t >= v(63.75): blit(fr, sprite("ap2", lambda: panel_txt("إلى اللقاءِ في المغامرةِ القادمة!", 74)), W / 2 + 150, 850, ob((t - v(63.75)) / .35))
        draw_tops(fr, t, 250)
    if t < T_SC and t >= MAPD: top_ui(fr, t, 10, T_REV, 8, None, .84 - .8 * ss((t - T_CALM) / 1.5))
    if MAPD + .3 <= t < TP[0] - .1 and t < T_LK: draw_tops(fr, t, W - 235)
    watch(fr, t, C0, 10, 1790, 330); banner(fr, t, MAPD + .25, v(1.65), T_LK - .05, 10, "الصالةُ الكبيرة"); return fr
CAPS = [(T_LK + .05, v(5.0), "أغلقَ القبطانُ الأبواب!", "cap", 1010), (v(5.07), TP[0] - .05, "السارقُ بينَ هؤلاءِ الـ 4!", "big", 330), (T_8, v(14.8), "معنا 8 أدلّة!", "cap", 190), (v(14.91), v(17.4), "مَن سرقَ البوصلة؟", "cap", 190), (v(17.52), C0 + .9, "معك 10 ثوانٍ!", "gold", 195), (C0 + 1, C1, "مَن سرقَ البوصلة؟", "cap", 190),
        (v(19.36), T_REV, "السارقُ هو…", "big", 220), (T_REV, PR[0] - .05, "الطبيبُ نبيل!", "red", 950), (v(35.10), T_WIN - .05, "كنتُ سأنجو… لولا هذا الذكيّ!", "cap", 1010), (T_WIN, T_CALM - .05, "عادتِ البوصلةُ الذهبية!", "gold", 960), (v(41.04), v(42.25), "هدأتِ العاصفة!", "big", 260), (v(42.31), T_SC - .05, "ونجتِ السفينة!", "green", 260),
        (v(43.78), RK[3], "كم قلباً بقيَ معك؟", "gold", 130), (RK[3] + .05, T_CM - .05, "أعدِ الفيديو… وحاولْ من جديد!", "big", 760), (T_CM, T_NX - .05, "اكتبْ نتيجتَك في التعليقات!", "gold", 250), (T_NX, T_LG - .05, "أينَ المغامرةُ القادمة؟", "gold", 130), (v(60.99) + .3, T_LG - .05, "اكتبْ 1 أو 2 في التعليقات!", "cap", 1028)]
frame = lambda t: compose(t, END, lambda q: walk(q, 9, 10, .84), scene, CAPS)
if __name__ == "__main__":
    if sys.argv[1] == "mix":
        ev = [(.1, 'whoosh', .35)] + [(.75 + .2 * i, 'click', .2) for i in range(7)] + [(2.3, 'whoosh', .35), (MAPD + .3, 'hit', .25), (v(1.67), 'card', .45), (T_LK + .05, 'chain', .45), (v(5.1), 'hit', .5)] + [(x + .1, 'pop', .5) for x in TP] + [(T_8 + .1 + .1 * i, 'pop', .3) for i in range(8)] + [(C0 + i, ('tick', 'tock')[i % 2], .7) for i in range(10)]
        ev += [(T_REV, 'hit', .85), (T_REV + .05, 'bigw', .5), (T_REV + .4, 'wow', .5)] + [(x + .1, 'whoosh', .3) for x in PR] + [(x, 'bell', .4) for x in (v(23.77), v(28.14), v(30.5), v(33.24))] + [(v(25.0), 'card', .4), (T_SAY, 'hit', .4), (T_WIN + .05, 'flute', .5), (T_WIN + .1, 'clap', .45), (T_CALM + .1, 'chime', .4)]
        ev += [(T_SC + .05, 'whoosh', .35)] + [(x + .05, 'bell', .45) for x in RK[:3]] + [(RK[0] + .1, 'flute', .4), (RK[3], 'err', .3), (T_CM, 'whoosh', .3), (T_CM + .15, 'pop', .5), (T_NX, 'whoosh', .3), (v(60.2), 'card', .5), (v(60.95), 'card', .5), (T_LG + .1, 'whoosh', .4), (T_LG + .52, 'hit', .6), (T_LG + .8, 'pop', .5), (T_LG + .6, 'clap', .3), (v(63.75), 'chime', .4)]
        sound(R, END, ev, [(0, 0), (.3, .22), (MAPD - .3, .22), (MAPD + .4, .05), (T_CALM - .1, .05), (T_CALM + .1, .4), (T_SC, .1), (T_SC + .3, 0), (END, 0)], 46)
    else: main(R, frame, END)
