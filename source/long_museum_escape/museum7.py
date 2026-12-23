# «اهرب من المتحف!» — hall 7: library (books fall on Tops; logic: green red blue yellow; the shelf turns; clue: «الإدارة» badge)
import sys, math, subprocess, wave
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, "/home/claude/museum")
import museum1 as A
import museum2 as B
import museum6 as F
from museum1 import (W, H, FPS, K, M, WHITE, GOLD, RED, GREEN, cl, ss, ob, fio, with_shadow, txt, panel_txt, fancy, npa,
                     sprite, blit, load, cam_frame, w2s, track, tops, stopwatch, confetti, SB, _sc)
import sfx

G1 = 1.2; CUT = 20.55; G = 10.3
def v(x): return x if x < 2.45 else (x + G1 if x < CUT else x + G1 + G)
CD0 = CUT + G1; CD1 = CD0 + 10
END = v(38.9) + 1.3
B79 = load("B79"); B79B = load("B79b")
SHELF = (633, 107, 983, 593); GAP = (763, 347, 873, 400)
BOOKC = [("green", (60, 160, 80)), ("red", (215, 60, 55)), ("blue", (60, 110, 210)), ("yellow", (240, 195, 50))]
def slot_x(i): return GAP[0] + 15 + i * 27            # i = 0 leftmost

def book(col, w=60, h=130):
    S = 3; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); dk = tuple(int(c * .6) for c in col)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=6 * S, fill=col + (255,), outline=(30, 20, 15, 255), width=3 * S)
    for y in (0.12, 0.2, 0.8, 0.88): d.rectangle((3 * S, h * S * y, w * S - 3 * S, h * S * y + 4 * S), fill=(235, 195, 80, 255))
    d.rectangle((w * S * .25, h * S * .4, w * S * .75, h * S * .55), fill=dk + (255,))
    d.line((w * S * .12, 6 * S, w * S * .12, h * S - 6 * S), fill=(255, 255, 255, 90), width=3 * S)
    return im.resize((w, h), Image.LANCZOS)
BK = [sprite(("bk", n), with_shadow(book(c), 3, 4, 0.4, 6)) for n, c in BOOKC]
def note():
    S = 2; w, h = 640, 470; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=26 * S, fill=(250, 240, 210, 250), outline=(150, 110, 60, 255), width=4 * S)
    im = im.resize((w, h), Image.LANCZOS); t = txt("الأدلّةُ الثلاثة", 58, (120, 70, 20, 255), stroke=0, shadow=False); im.alpha_composite(t, ((w - t.width) // 2, 8))
    return im
def note_line(text, cols):
    t = txt(text, 46, (40, 30, 30, 255), stroke=0, shadow=False); im = Image.new("RGBA", (600, 110), (0, 0, 0, 0))
    im.alpha_composite(t, (600 - t.width - 10 - 0, (110 - t.height) // 2))
    for j, c in enumerate(cols): im.alpha_composite(book(dict(BOOKC)[c], 30, 64), (14 + j * 36, 22))
    return im
NOTE = sprite("note7", note())
LINES = [sprite(("nl", i), note_line(*x)) for i, x in enumerate([("الأخضرُ في أقصى اليسار", ["green"]), ("الأصفرُ في أقصى اليمين", ["yellow"]),
                                                                  ("الأزرقُ على يمينِ الأحمرِ مباشرةً", ["red", "blue"])])]
def badge(w=200):
    im = Image.open(M + "cut/badge_raw.png").convert("RGBA")
    t = txt("الإدارة", 150, (40, 70, 150, 255), stroke=0, shadow=False); im.alpha_composite(t, (int(500 - t.width / 2), int(300 - t.height / 2)))
    return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
BADGE = sprite("badge", with_shadow(badge(), 4, 6, 0.4, 10))
def bar7(done, cur, ev):
    im = F.bar6(done, cur, min(ev, 6))
    if ev >= 7: b_ = badge(56); im.alpha_composite(b_, (30 + 36 + 504 + 33 - b_.width // 2, 18 + 48 - b_.height // 2))
    return im
BAR_A = sprite("bar7a", bar7([1, 2, 3, 4, 5, 6], 7, 6)); BAR_B = sprite("bar7b", bar7([1, 2, 3, 4, 5, 6], 7, 7)); BAR_C = sprite("bar7c", bar7([1, 2, 3, 4, 5, 6, 7], 8, 7))
SHELFS = sprite("shelfpng", Image.open(M + "cut/shelf.png").convert("RGBA"))
SH_BACK = None
def shelf_back():
    im = Image.open(M + "cut/shelf.png").convert("RGBA").transpose(Image.FLIP_LEFT_RIGHT)
    a = np.array(im).astype(np.float32); a[..., :3] *= 0.7; return np.clip(a, 0, 255).astype(np.uint8)

WIDE = (688, 384, 1376); PUZ = (815, 380, 760)
CAM = [(0.0, 300, 420, 900), (2.3, 450, 420, 1000), (v(4.97), 520, 420, 1100), (v(10.4), *PUZ), (v(24.9), *PUZ), (v(25.6), 760, 370, 1000),
       (v(28.2), 810, 380, 860), (v(29.0), 905, 540, 420), (v(33.3), 905, 540, 440), (v(34.2), 810, 380, 900), (v(37.1), 860, 390, 900),
       (v(38.9) + 1.3, 915, 420, 260)]
POSES = [(0.0, "T12"), (2.5, "T18"), (v(2.63), "T29"), (v(4.97), "T20"), (v(10.66), "T13"), (v(17.42), "T28"), (v(20.78), "T10"),
         (v(25.14), "T18"), (v(28.32), "T22"), (v(33.49), "T29"), (v(35.47), "T14"), (v(37.22), "T08")]
CAPS = [(v(2.63), v(4.75), "آخ! كتابٌ على رأسي!", "cap"), (v(4.97), v(10.45), "ورقةٌ فيها 3 أدلّة… لترتيبِ 4 كتبٍ على الرفّ", "cap"),
        (v(17.42), CD0 + 3.0, "ما هو الترتيبُ الصحيح؟", "cap"), (CD0 + 3.0, CD1, "تلميح: ابدأْ بالأخضرِ والأصفر… ثمَّ الباقي!", "hint"),
        (v(19.06), CD0 + 1.4, "معك 10 ثوانٍ!", "gold"), (v(20.78), v(24.95), "الترتيبُ هو… أخضر، أحمر، أزرق، أصفر!", "cap"),
        (v(25.14), v(28.1), "انظرْ! الرفُّ يدور… بابٌ سرّي!", "green"), (v(28.32), v(33.3), "قطعةٌ من بطاقةِ موظف… مكتوبٌ عليها: الإدارة!", "cap"),
        (v(33.49), v(37.0), "السارقُ يعملُ في الإدارة… هذا دليلُنا السابع!", "cap"), (v(37.22), END - 0.5, "هيّا… إلى القاعةِ الثامنة!", "big")]
TB = [v(21.98), v(22.77), v(23.58), v(24.34)]

def build_audio():
    a = M + "audio/"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a + "voice7.mp3", "-filter_complex",
                    f"[0]atrim=0:2.45,asetpts=PTS-STARTPTS[x];[0]atrim=2.45:{CUT},asetpts=PTS-STARTPTS,adelay={int((2.45 + G1) * 1000)}:all=1[y];"
                    f"[0]atrim={CUT},asetpts=PTS-STARTPTS,adelay={int((CUT + G1 + G) * 1000)}:all=1[z];"
                    f"[x][y][z]amix=inputs=3:duration=longest:normalize=0,apad=whole_dur={END},atrim=0:{END}[o]",
                    "-map", "[o]", "-ar", "44100", "-ac", "1", a + "voice7_tl.wav"], check=True)
    with wave.open(a + "voice7_tl.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    hop = 44100 // FPS; env = np.nan_to_num(np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-9) if i * hop < len(x) else 0 for i in range(int(END * FPS) + 2)]))
    env = np.convolve(env / (env.max() + 1e-9), np.ones(3) / 3, "same")
    sfx.FX.update(thud=sfx.thud, tick=sfx.lock_tick, chime=sfx.FX["ding"])
    ev = [(0.0, "whooshD", .7), (0.25, "popB", .8), (0.3, "chime", .6), (2.3, "whooshS", .5), (2.9, "thud", .8), (3.05, "thud", .7), (3.25, "boing", .9), (3.5, "thud", .6),
          (v(4.97), "whooshS", .6), (v(5.1), "popB", .7)] + [(v(t_), "popS", .7) for t_ in (10.66, 12.54, 14.43)]
    ev += [(v(17.42), "drum", .6), (v(19.06), "popB", .7), (v(19.1), "whooshS", .6), (CD0 + 3.0, "ding", .5)] + [(CD0 + k, "tick", .9) for k in range(10)] + [(CD1, "ding", .7)]
    ev += [(t_, "whooshS", .5) for t_ in TB] + [(t_ + 0.35, "click", .8) for t_ in TB]
    ev += [(v(24.9), "right", .9), (v(25.3), "rumble", 1.0), (v(25.4), "rattle", .6), (v(25.8), "rise", .6), (v(27.1), "chime", .7), (v(29.3), "ding", .7),
           (v(34.3), "whoosh", .6), (v(35.0), "coin", .9), (v(37.3), "whooshD", .7), (END - 0.6, "whoosh", .6)]
    sfx.build(ev, END, a + "sfx7.wav"); B.music(a + "music7.wav", END, CD0, CD1)
    return env

def pose_at(t):
    p = POSES[0]
    for q in POSES:
        if t >= q[0]: p = q
    return p

def frame(t, env):
    global SH_BACK
    cam = track(CAM, t); base = B79
    sl = ss((t - v(25.3)) / 1.7); dxs = -330 * sl              # the bookcase slides left, the secret door appears
    sx = 6 * math.sin(t * 55) * fio(t, v(25.3), v(27.0), 0.2)
    if sl > 0: base = B79B
    fr = cam_frame(base, *cam, sx, 0)
    if sl > 0:
        X, Y, k = w2s(cam, (SHELF[0] + SHELF[2]) / 2 + dxs, (SHELF[1] + SHELF[3]) / 2); blit(fr, SHELFS, X + sx, Y, k * (SHELF[2] - SHELF[0]) / SHELFS.shape[1])
        if sl < 1:
            for j in range(10):
                ph = ((t - v(25.3)) * 1.3 + j / 10) % 1; X2, Y2, _ = w2s(cam, SHELF[2] + dxs + 10 - 40 * ph, SHELF[3] - 10 - 60 * ph - j * 8)
                cv2.circle(fr, (int(X2), int(Y2)), int((4 + 10 * ph) * k / 2.5), (190, 170, 140), -1, cv2.LINE_AA)
    if t < 0.45: fr = cv2.addWeighted(fr, ss(t / 0.45), np.full_like(fr, 255), 1 - ss(t / 0.45), 0)
    # books: in the gap after the reveal (until the shelf turns), «?» slots during the puzzle
    if v(10.4) <= t < v(25.3):
        for i in range(4):
            X, Y, k = w2s(cam, slot_x(i), (GAP[1] + GAP[3]) / 2 + 2)
            if t < TB[i]: cv2.rectangle(fr, (int(X - 11 * k), int(Y - 25 * k)), (int(X + 11 * k), int(Y + 25 * k)), (255, 230, 150), max(2, int(k)), cv2.LINE_AA)
        for lab, gx in (("يسار", GAP[0] - 2), ("يمين", GAP[2] + 2)):
            X, Y, k = w2s(cam, gx, GAP[3] + 26); blit(fr, sprite(("lr", lab), lambda: panel_txt(lab, 38)), X, Y, 0.9, fio(t, v(10.5), v(25.0), 0.2))
    for i in range(4):
        if TB[i] - 0.05 <= t:
            u = ss((t - TB[i]) / 0.4); X1, Y1, k = w2s(cam, slot_x(i) + (dxs if sl > 0 else 0) + (4 if sl > 0 else 0), (GAP[1] + GAP[3]) / 2 + 2 - (10 if sl > 0 else 0)); X0, Y0 = -100, 700
            blit(fr, BK[i], X0 + (X1 - X0) * u, Y0 + (Y1 - Y0) * u - 200 * math.sin(math.pi * u), (k * 50 / 130) * (0.6 + 0.4 * u), 1, rot=360 * (1 - u))
    # the badge on the floor of the secret passage, then it flies to evidence slot 7
    if v(28.32) <= t < v(34.3):
        X, Y, k = w2s(cam, 905, 575); blit(fr, BADGE, X, Y, k * 46 / BADGE.shape[1] * (1 + 0.12 * fio(t, v(29.25), v(33.2), 0.15)) * ob((t - v(28.32)) / 0.3), 1, rot=-10)
        if v(29.25) <= t < v(33.25): cv2.circle(fr, (int(X), int(Y)), int(36 * k), (255, 220, 70), max(4, int(1.4 * k)), cv2.LINE_AA)
    if v(34.3) <= t < v(35.0):
        u = ss((t - v(34.3)) / 0.7); X0, Y0, k = w2s(track(CAM, v(34.3)), 905, 575); ex, ey = B.ev_slot(6)
        blit(fr, BADGE, X0 + (ex - X0) * u, Y0 + (ey - Y0) * u - 220 * math.sin(math.pi * u), (k * 46 / BADGE.shape[1]) * (1 - u) + 0.28 * u + 0.3 * math.sin(math.pi * u), 1, rot=-10 + 360 * u)
    # falling books on Tops' head
    if 2.45 <= t < 4.2:
        for j, (dt, dx) in enumerate(((0.0, -40), (0.18, 50), (0.4, 0))):
            u = (t - 2.45 - dt) / 0.45
            if 0 <= u < 1: blit(fr, BK[j], 230 + dx + 30 * u, -150 + 760 * u * u, 1.0, 1, rot=200 * u)
            elif u >= 1 and j < 2:
                w_ = t - 2.45 - dt - 0.45; blit(fr, BK[j], 230 + dx + 30 + 120 * w_ * (1 if j else -1), 610 + 380 * w_ * w_ * 4, 1.0, cl(1 - w_ / 0.6), rot=200 + 300 * w_)
        if t >= 3.25:
            for j in range(5):
                a_ = t * 5 + j * 1.256; blit(fr, A.SPK, 230 + math.cos(a_) * 90, 560 + math.sin(a_) * 25, 0.35, fio(t, 3.25, 4.2, 0.2))
    # the note with the 3 clues
    if v(4.97) <= t < CD1 + 0.3:
        a = fio(t, v(4.97), CD1 + 0.3, 0.3); nx, ny = (1585, 600) if t >= v(10.4) else (W / 2 + 120, 560)
        ns = 0.82 if t >= v(10.4) else 1.0; blit(fr, NOTE, nx, ny, ob((t - v(4.97)) / 0.4) * ns, a, rot=-2)
        for i, ts_ in enumerate((v(10.66), v(12.54), v(14.43))):
            if t >= ts_: blit(fr, LINES[i], nx, ny + (-105 + 125 * i) * ns, ob((t - ts_) / 0.3) * ns, a, rot=-2)
    bar = BAR_A if t < v(35.0) else BAR_B
    if t >= v(37.3): bar = BAR_C
    blit(fr, bar, W / 2, 65, 1 + 0.03 * fio(t, v(35.0), v(35.3), 0.1))
    if 0.2 <= t < 2.4:
        a = fio(t, 0.2, 2.4, 0.25); s = ob((t - 0.2) / 0.4)
        blit(fr, sprite("b7a", lambda: fancy("القاعة 7", 120)), W / 2, 400, s, a)
        blit(fr, sprite("b7b", lambda: panel_txt("المكتبة", 80)), W / 2, 560, s, a)
    if v(19.06) <= t < CD1 + 0.4:
        k10 = 10 if t < CD0 else max(0, 10 - (t - CD0)); n = math.ceil(k10) if t >= CD0 else 10; key = ("sw", n, round(k10 * 4) / 4)
        if key not in _sc: _sc[key] = npa(stopwatch(n, round(k10 * 4) / 4))
        ph = (t - CD0) % 1 if t >= CD0 else 0
        blit(fr, _sc[key], 205, 430, ob((t - v(19.06)) / 0.35) * (1 + 0.07 * (1 - ss(ph * 3))), fio(t, v(19.06), CD1 + 0.4, 0.2), rot=5 * math.sin(t * 25) if k10 < 3.5 else 0)
    pt, pn = pose_at(t); spr = sprite(("tops", pn), lambda: tops(pn))
    e = env[min(len(env) - 1, int(t * FPS))]; bob = -14 * e * abs(math.sin(t * 9)); pop = ob((t - pt) / 0.3)
    small = v(10.4) <= t < v(20.78); hs = 0.78 if small else 1.0; xs = 140 if small else 230
    squash = 1 - 0.12 * fio(t, 3.2, 3.6, 0.1)
    if t < v(38.4): blit(fr, spr, xs, H - spr.shape[0] * hs * (0.92 + 0.08 * pop) * squash / 2 + 30 + bob, hs * (0.92 + 0.08 * pop))
    for t0, t1, text, kind in CAPS:
        if t0 <= t < t1:
            if kind == "hint":
                blit(fr, sprite(("hint", text), lambda: panel_txt(text, 56, GOLD, bg=(60, 30, 90, 225))), W / 2, 1000, ob((t - t0) / 0.35) * (1 + 0.03 * math.sin(t * 6)), fio(t, t0, t1, 0.2)); continue
            s = ob((t - t0) / 0.35) if kind != "cap" else 0.9 + 0.1 * ob((t - t0) / 0.3)
            blit(fr, sprite(("cap", text, kind), lambda: A.cap_sprite(text, kind) if kind != "cap" else panel_txt(text, 52)), W / 2, A.CAP_Y[kind], s, fio(t, t0, t1, 0.2))
    if t > END - 0.5: fr = cv2.addWeighted(fr, cl((END - t) / 0.5), np.full_like(fr, 255), 1 - cl((END - t) / 0.5), 0)
    return fr

if __name__ == "__main__":
    import time
    env = build_audio()
    if len(sys.argv) > 1:
        for s in sys.argv[1:]: cv2.imwrite(f"/tmp/x_{s}.jpg", cv2.cvtColor(frame(float(s), env), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 80])
        sys.exit()
    a = M + "audio/"; out = M + "out/Museum_Hall7.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", a + "voice7_tl.wav", "-i", a + "sfx7.wav", "-i", a + "music7.wav", "-filter_complex",
                          "[1]volume=1.0[v];[2]volume=0.8[s];[3]volume=0.55[m];[v][s][m]amix=inputs=3:normalize=0,alimiter=limit=0.95[au]",
                          "-map", "0:v", "-map", "[au]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-maxrate", "6M", "-bufsize", "12M",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "160k", "-shortest", out], stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(int(END * FPS)): p.stdin.write(frame(i / FPS, env).tobytes())
    p.stdin.close(); p.wait(); print("done", out, round(time.time() - t0, 1))
