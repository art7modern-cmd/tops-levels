# «اهرب من المتحف!» — hall 3: space (spot the mistake: the Sun is at the wrong end of the planets row)
import sys, math, subprocess, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, "/home/claude/museum")
import museum1 as A
import museum2 as B
from museum1 import (W, H, FPS, K, M, WHITE, GOLD, RED, GREEN, cl, ss, ob, fio, with_shadow, txt, panel_txt, fancy, npa,
                     sprite, blit, load, cam_frame, w2s, track, tops, stopwatch, confetti, SB, _sc)
import sfx

CUT = 12.75; G = 10.3
def v(x): return x if x < CUT else x + G
CD0 = 12.75; CD1 = CD0 + 10
END = v(33.57) + 1.3
B75 = load("B75")
DOORC = (1258, 467); DOORR = (94, 174); CLOTH_W = (1172, 505)

# ---------------- planets board ----------------
PL = [("عطارد", 9, (160, 158, 155)), ("الزهرة", 13, (232, 190, 115)), ("الأرض", 14, (60, 130, 225)), ("المريخ", 11, (215, 95, 60)),
      ("المشتري", 21, (215, 168, 120)), ("زحل", 15, (232, 205, 135)), ("أورانوس", 16, (140, 215, 228)), ("نبتون", 16, (60, 95, 215)),
      ("الشمس", 22, (255, 200, 40))]
SUN = 8
def slot_x(i): return 890 - i * 52
PY, LY = 330, 386
def planet_img(i, S=4):
    name, r, col = PL[i]; R_ = r * S * 3; pad = int(R_ * (0.9 if i in (5, 8) else 0.25)) + 8
    im = Image.new("RGBA", (2 * (R_ + pad), 2 * (R_ + pad)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = R_ + pad
    if i == SUN:
        for k in range(16):
            a = k * math.pi / 8; d.polygon([(c + math.cos(a - 0.12) * R_ * .95, c + math.sin(a - 0.12) * R_ * .95), (c + math.cos(a) * R_ * 1.45, c + math.sin(a) * R_ * 1.45),
                                            (c + math.cos(a + 0.12) * R_ * .95, c + math.sin(a + 0.12) * R_ * .95)], fill=(255, 170, 30, 255))
    if i == 5: d.ellipse((c - R_ * 1.9, c - R_ * .5, c + R_ * 1.9, c + R_ * .5), outline=(205, 180, 120, 255), width=int(R_ * .22))
    d.ellipse((c - R_, c - R_, c + R_, c + R_), fill=col + (255,), outline=(25, 25, 45, 255), width=max(3, R_ // 14))
    if i == 2:
        for bx, by, br in ((-.35, -.2, .35), (.3, .25, .3), (.1, -.5, .2)): d.ellipse((c + (bx - br) * R_, c + (by - br) * R_, c + (bx + br) * R_, c + (by + br) * R_), fill=(70, 170, 80, 255))
    if i == 4:
        for yy, cc in ((-.45, (180, 120, 80)), (-.1, (235, 200, 160)), (.25, (185, 125, 85)), (.55, (230, 190, 150))):
            d.chord((c - R_ * .97, c + (yy - .09) * R_, c + R_ * .97, c + (yy + .09) * R_), 0, 360, fill=cc + (255,))
        d.ellipse((c + R_ * .2, c + R_ * .15, c + R_ * .5, c + R_ * .35), fill=(200, 90, 60, 255))
    if i in (0, 3):
        for bx, by, br in ((-.3, -.3, .18), (.35, .1, .14), (-.05, .45, .12)): d.ellipse((c + (bx - br) * R_, c + (by - br) * R_, c + (bx + br) * R_, c + (by + br) * R_), fill=tuple(int(x * .75) for x in col) + (255,))
    if i == 5: d.arc((c - R_ * 1.9, c - R_ * .5, c + R_ * 1.9, c + R_ * .5), 0, 180, fill=(205, 180, 120, 255), width=int(R_ * .22))
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).ellipse((c - R_ * .55, c - R_ * .55, c + R_ * 1.5, c + R_ * 1.5), fill=70)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).ellipse((c - R_ + 4, c - R_ + 4, c + R_ - 4, c + R_ - 4), fill=255)
    from PIL import ImageChops
    dark = Image.new("RGBA", im.size, (0, 0, 30, 255)); dark.putalpha(ImageChops.multiply(sh.filter(ImageFilter.GaussianBlur(R_ * .2)), m)); im.alpha_composite(dark)
    d.ellipse((c - R_ * .62, c - R_ * .62, c - R_ * .22, c - R_ * .3), fill=(255, 255, 255, 110))
    im = im.resize((im.width // 3, im.height // 3), Image.LANCZOS)
    return with_shadow(im, 4, 6, 0.4, 10) if i != SUN else im
PLS = [sprite(("pl", i), planet_img(i)) for i in range(9)]
LBL = [sprite(("lb", i), txt(PL[i][0], 44, WHITE if i != SUN else GOLD, stroke=0)) for i in range(9)]
def cloth_img(w=150):
    S = 3; h = int(w * 0.75); W_, H_ = w * S, h * S; o = 12 * S
    im = Image.new("RGBA", (W_ + 2 * o, H_ + 2 * o), (0, 0, 0, 0)); d = ImageDraw.Draw(im); rnd = np.random.RandomState(4)
    pts = [(o, o), (o + W_ * 0.7, o)]
    for k in range(1, 8): pts.append((o + W_ * (0.72 + 0.28 * (k / 7)) + (rnd.uniform(-1, 1) * 10 * S), o + H_ * 0.08 * k + (14 * S if k % 2 else 0)))
    for k in range(8, -1, -1): pts.append((o + W_ * k / 8 * 0.95, o + H_ - (16 * S if k % 2 else 0) - rnd.uniform(0, 8) * S))
    d.polygon(pts, fill=(32, 48, 105, 255), outline=(10, 16, 42, 255))
    d.line([(o + W_ * .08, o + H_ * .3), (o + W_ * .75, o + H_ * .42)], fill=(58, 80, 150, 255), width=5 * S)
    d.line([(o + W_ * .1, o + H_ * .62), (o + W_ * .6, o + H_ * .7)], fill=(20, 30, 70, 255), width=4 * S)
    for k in range(7): x = o + 10 * S + k * W_ * 0.1; d.line([(x, o + 10 * S), (x + 7 * S, o + 10 * S)], fill=(225, 185, 80, 255), width=3 * S)
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)
CLOTH = sprite("cloth", with_shadow(cloth_img(), 4, 6, 0.45, 10)); CLOTHI = sprite("clothi", cloth_img(70))
ICX = sprite("icx", Image.open(K + "short21/raw22/ic_x.png").convert("RGBA")); ICK = sprite("ick", Image.open(K + "short24/raw22/ic_check.png").convert("RGBA"))
def bar3(done, cur, ev):
    im = B.bar2(done, cur, min(ev, 2))
    if ev >= 3: c = cloth_img(56); im.alpha_composite(c, (30 + 36 + 168 + 33 - c.width // 2, 18 + 48 - c.height // 2))
    return im
BAR_A = sprite("bar3a", bar3([1, 2], 3, 2)); BAR_B = sprite("bar3b", bar3([1, 2], 3, 3)); BAR_C = sprite("bar3c", bar3([1, 2, 3], 4, 3))

PANEL = (685, 342, 760)
CAM = [(0.0, 688, 400, 1200), (2.9, 688, 384, 1376), (3.9, *PANEL), (7.1, *PANEL), (8.0, 1250, 450, 720), (9.7, 1250, 450, 700),
       (10.6, *PANEL), (v(22.6), *PANEL), (v(23.4), 1250, 450, 760), (v(24.1), 1250, 450, 740), (v(25.0), 1185, 500, 420),
       (v(28.0), 1185, 500, 440), (v(29.0), 1100, 420, 1100), (v(31.4), 1150, 430, 1000), (v(32.5), 1258, 467, 420), (v(33.57) + 1.3, 1258, 467, 240)]
POSES = [(0.0, "T12"), (2.95, "T20"), (7.26, "T08"), (9.87, "T27"), (11.18, "T28"), (v(13.01), "T10"), (v(15.17), "T13"), (v(18.07), "T20"),
         (v(22.82), "T46"), (v(24.19), "T22"), (v(28.06), "T29"), (v(29.9), "T14"), (v(31.57), "T08")]
CAPS = [(2.95, 6.95, "هنا لوحةٌ للكواكب… لكنَّ فيها خطأً واحداً!", "cap"), (7.26, 9.7, "إذا وجدتَ الخطأ… ينفتحُ الباب!", "cap"),
        (9.87, CD0 + 3.0, "ركّزْ جيداً… ما هو الخطأ؟", "cap"), (CD0 + 3.0, CD1, "تلميح: الكواكبُ مرتّبةٌ حسبَ قُربِها من الشمس!", "hint"), (11.18, CD0 + 1.4, "معك 10 ثوانٍ!", "gold"),
        (v(13.01), v(15.0), "الخطأُ هو… الشمس!", "cap"), (v(15.17), v(17.95), "الشمسُ في آخرِ الصفّ… بجانبِ نبتون!", "cap"),
        (v(18.07), v(20.55), "والصحيحُ أن تكونَ بجانبِ عطارد…", "cap"), (v(20.69), v(22.7), "فهو أقربُ كوكبٍ إليها!", "cap"),
        (v(22.82), v(24.1), "انفتحَ الباب!", "green"), (v(24.19), v(27.95), "قطعةُ قماشٍ كحليّة… عالقةٌ في الباب!", "cap"),
        (v(28.06), v(31.3), "السارقُ مرَّ من هنا… هذا دليلُنا الثالث!", "cap"), (v(31.57), END - 0.5, "هيّا… إلى القاعةِ الرابعة!", "big")]

def build_audio():
    a = M + "audio/"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a + "voice3.mp3", "-filter_complex",
                    f"[0]atrim=0:{CUT},asetpts=PTS-STARTPTS[x];[0]atrim={CUT},asetpts=PTS-STARTPTS,adelay={int((CUT + G) * 1000)}:all=1[y];"
                    f"[x][y]amix=inputs=2:duration=longest:normalize=0,apad=whole_dur={END},atrim=0:{END}[o]",
                    "-map", "[o]", "-ar", "44100", "-ac", "1", a + "voice3_tl.wav"], check=True)
    with wave.open(a + "voice3_tl.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    hop = 44100 // FPS; env = np.nan_to_num(np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-9) if i * hop < len(x) else 0 for i in range(int(END * FPS) + 2)]))
    env = np.convolve(env / (env.max() + 1e-9), np.ones(3) / 3, "same")
    sfx.FX.update(thud=sfx.thud, tick=sfx.lock_tick, chime=sfx.FX["ding"])
    ev = [(0.0, "whooshD", .7), (0.25, "popB", .8), (0.3, "chime", .6), (2.95, "whooshS", .6)] + [(3.0 + 0.17 * i, "popS", .5) for i in range(9)]
    ev += [(5.0, "drum", .6), (7.3, "whoosh", .6), (7.45, "popB", .7), (7.6, "lock", .7), (9.9, "whooshS", .6), (11.2, "popB", .7), (11.25, "whooshS", .6)]
    ev += [(CD0 + k, "tick", .9) for k in range(10)] + [(CD1, "ding", .7)]
    ev += [(v(14.18), "wrong", .8), (v(14.2), "boing", .5), (v(16.83), "pop", .6), (v(18.1), "whoosh", .7), (v(19.0), "popB", .7), (v(19.6), "pop", .6),
           (v(20.8), "right", .9), (v(20.85), "chime", .6), (v(22.82), "lock", .8), (v(22.84), "rattle", .7), (v(22.86), "popB", .7), (v(23.0), "rise", .6),
           (v(24.3), "whooshS", .6), (v(25.0), "ding", .6), (v(29.2), "whoosh", .6), (v(29.9), "coin", .9), (v(31.6), "whooshD", .7), (END - 0.6, "whoosh", .6)]
    ev += [(v(20.85) + 0.2 * j, "popS", .45) for j in range(9)]
    sfx.build(ev, END, a + "sfx3.wav"); B.music(a + "music3.wav", END, CD0, CD1)
    return env

def pose_at(t):
    p = POSES[0]
    for q in POSES:
        if t >= q[0]: p = q
    return p
def slot_of(i, t):
    """current (fractional) slot of body i: the Sun jumps from the far end to slot 0, the others slide one along"""
    u = ss((t - v(18.15)) / 1.2)
    if i == SUN: return 8 + (0 - 8) * u, -60 * math.sin(math.pi * u)
    return i + u, 0

def frame(t, env):
    cam = track(CAM, t); base = B75
    op = ss((t - v(22.85)) / 0.9)
    if op > 0:                                  # round vault door swings open (hinge on the right)
        base = B75.copy(); (cx, cy), (rx, ry) = DOORC, DOORR
        x0, y0, x1, y1 = (cx - rx) * SB, (cy - ry) * SB, (cx + rx) * SB, (cy + ry) * SB
        reg = B75[y0:y1, x0:x1].astype(np.float32); hh, ww = reg.shape[:2]
        yy, xx = np.mgrid[0:hh, 0:ww]; msk = ((((xx - ww / 2) / (ww / 2)) ** 2 + ((yy - hh / 2) / (hh / 2)) ** 2) <= 1).astype(np.float32)
        msk = cv2.GaussianBlur(msk, (0, 0), 2)[..., None]
        light = np.exp(-(((xx - ww / 2) / (ww * .45)) ** 2 + ((yy - hh * .55) / (hh * .55)) ** 2))[..., None]
        dd = np.zeros_like(reg) + np.clip(np.array([30, 60, 85], np.float32) + light * np.array([190, 190, 160], np.float32), 0, 255)
        nw = max(2, int(ww * (1 - 0.8 * op))); dd[:, ww - nw:] = cv2.resize(B75[y0:y1, x0:x1], (nw, hh)).astype(np.float32) * (1 - 0.4 * op)
        base[y0:y1, x0:x1] = (reg * (1 - msk) + dd * msk).astype(np.uint8)
    fr = cam_frame(base, *cam)
    if t < 0.45: fr = cv2.addWeighted(fr, ss(t / 0.45), np.full_like(fr, 255), 1 - ss(t / 0.45), 0)
    k = w2s(cam, 0, 0)[2]
    # planets board
    for i in range(9):
        tp = 3.0 + 0.17 * i
        if t < tp: continue
        sl, dy = slot_of(i, t); X, Y, _ = w2s(cam, slot_x(sl), PY + dy); s = ob((t - tp) / 0.3)
        pul = 0
        if i == SUN: pul = fio(t, v(14.18), v(18.1), 0.15)
        if i == 7: pul = max(pul, fio(t, v(16.83), v(18.0), 0.15))
        if i == 0: pul = max(pul, fio(t, v(19.4), v(20.6), 0.15))
        j = 0 if i == SUN else i + 1; tsw = v(20.85) + 0.2 * j      # sweep in the right order: Sun, Mercury … Neptune
        if t >= v(20.7): pul = max(pul, fio(t, tsw, tsw + 0.4, 0.1))
        blit(fr, PLS[i], X, Y, s * k / 4 * (1 + 0.18 * pul * (0.6 + 0.4 * math.sin(t * 10))))
        LX, LY_, _ = w2s(cam, slot_x(sl), LY + dy); la = 1 - fio(t, v(18.15), v(19.35), 0.2) if i == SUN else 1
        blit(fr, LBL[i], LX, LY_, s * k * 0.27, la)
    if v(14.18) <= t < v(18.1):                  # red ring + ✗ on the Sun
        X, Y, _ = w2s(cam, slot_x(8), PY); rr = int(38 * k * (1 + 0.25 * (1 - ob((t - v(14.18)) / 0.35))))
        cv2.circle(fr, (int(X), int(Y)), rr, (235, 70, 70), max(4, int(1.6 * k)), cv2.LINE_AA)
        blit(fr, ICX, X + 30 * k, Y + 30 * k, 0.55 * ob((t - v(14.25)) / 0.3))
    if v(16.83) <= t < v(18.0):
        X, Y, _ = w2s(cam, slot_x(7), PY); cv2.circle(fr, (int(X), int(Y)), int(26 * k), (255, 220, 80), max(3, int(1.3 * k)), cv2.LINE_AA)
    if v(19.4) <= t < v(20.6):
        X, Y, _ = w2s(cam, slot_x(1), PY); cv2.circle(fr, (int(X), int(Y)), int(22 * k), (255, 220, 80), max(3, int(1.3 * k)), cv2.LINE_AA)
    if v(20.69) <= t < v(22.75):
        X, Y, _ = w2s(cam, slot_x(0), PY); cv2.circle(fr, (int(X), int(Y)), int(40 * k), (90, 220, 120), max(4, int(1.6 * k)), cv2.LINE_AA)
        blit(fr, ICK, X + 30 * k, Y + 30 * k, 0.55 * ob((t - v(20.8)) / 0.3)); confetti(fr, t, v(20.8), X, Y, 40, 9)
    # cloth stuck in the door (until it flies away)
    if t < v(29.2):
        X, Y, _ = w2s(cam, *CLOTH_W); flap = 5 * math.sin(t * 4.5)
        blit(fr, CLOTH, X, Y, k * 46 / CLOTH.shape[1] * (1 + 0.12 * fio(t, v(24.94), v(27.9), 0.15)), 1, rot=-18 + flap)
    if v(24.94) <= t < v(27.95):
        X, Y, _ = w2s(cam, *CLOTH_W); a2 = fio(t, v(24.94), v(27.95), 0.3)
        m = np.full((H // 4, W // 4), 1.0 - 0.6 * a2, np.float32); cv2.circle(m, (int(X / 4), int(Y / 4)), int(28 * k / 4), 1.0, -1, cv2.LINE_AA)
        m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 6), (W, H))[..., None]; fr[:] = (fr * m).astype(np.uint8)
        cv2.circle(fr, (int(X), int(Y)), int(26 * k), (255, 220, 70), max(4, int(1.4 * k)), cv2.LINE_AA)
    if v(29.2) <= t < v(29.9):
        u = ss((t - v(29.2)) / 0.7); X0, Y0, kk = w2s(track(CAM, v(29.2)), *CLOTH_W); ex, ey = B.ev_slot(2)
        blit(fr, CLOTHI, X0 + (ex - X0) * u, Y0 + (ey - Y0) * u - 240 * math.sin(math.pi * u), 0.9 + 0.5 * math.sin(math.pi * u), 1, rot=300 * u)
    bar = BAR_A if t < v(29.9) else BAR_B
    if t >= v(31.0): bar = BAR_C
    blit(fr, bar, W / 2, 65, 1 + 0.03 * fio(t, v(29.9), v(30.2), 0.1))
    if 0.2 <= t < 2.9:
        a = fio(t, 0.2, 2.9, 0.25); s = ob((t - 0.2) / 0.4)
        blit(fr, sprite("b3a", lambda: fancy("القاعة 3", 120)), W / 2, 400, s, a)
        blit(fr, sprite("b3b", lambda: panel_txt("قاعةُ الفضاء", 80)), W / 2, 560, s, a)
    A.padlock(fr, t, 7.45, 9.75, 880, 560); A.padlock(fr, t, v(22.85), v(24.0), 900, 560, True)
    if 11.2 <= t < CD1 + 0.4:
        k10 = 10 if t < CD0 else max(0, 10 - (t - CD0)); n = math.ceil(k10) if t >= CD0 else 10; key = ("sw", n, round(k10 * 4) / 4)
        if key not in _sc: _sc[key] = npa(stopwatch(n, round(k10 * 4) / 4))
        ph = (t - CD0) % 1 if t >= CD0 else 0
        blit(fr, _sc[key], 205, 430, ob((t - 11.2) / 0.35) * (1 + 0.07 * (1 - ss(ph * 3))), fio(t, 11.2, CD1 + 0.4, 0.2), rot=5 * math.sin(t * 25) if k10 < 3.5 else 0)
    pt, pn = pose_at(t); spr = sprite(("tops", pn), lambda: tops(pn))
    e = env[min(len(env) - 1, int(t * FPS))]; bob = -14 * e * abs(math.sin(t * 9)); pop = ob((t - pt) / 0.3)
    small = 9.87 <= t < v(13.01); hs = 0.78 if small else 1.0; xs = 165 if small else 230
    if t < v(33.3): blit(fr, spr, xs, H - spr.shape[0] * hs * (0.92 + 0.08 * pop) / 2 + 30 + bob, hs * (0.92 + 0.08 * pop))
    for t0, t1, text, kind in CAPS:
        if t0 <= t < t1:
            s = ob((t - t0) / 0.35) if kind != "cap" else 0.9 + 0.1 * ob((t - t0) / 0.3)
            if kind == "hint":
                blit(fr, sprite(("hint", text), lambda: panel_txt(text, 56, GOLD, bg=(60, 30, 90, 225))), W / 2, 1000, ob((t - t0) / 0.35) * (1 + 0.03 * math.sin(t * 6)), fio(t, t0, t1, 0.2))
                continue
            blit(fr, sprite(("cap", text, kind), lambda: A.cap_sprite(text, kind)), W / 2, A.CAP_Y[kind], s, fio(t, t0, t1, 0.2))
    if t > END - 0.5: fr = cv2.addWeighted(fr, cl((END - t) / 0.5), np.full_like(fr, 255), 1 - cl((END - t) / 0.5), 0)
    return fr

if __name__ == "__main__":
    env = build_audio()
    for s in sys.argv[1:]:
        cv2.imwrite(f"/tmp/q_{s}.jpg", cv2.cvtColor(frame(float(s), env), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 80])
