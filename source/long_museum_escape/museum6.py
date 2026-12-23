# «اهرب من المتحف!» — hall 6: paintings (the founder's eyes follow Tops; spot 3 differences; clue: a gold pen)
import sys, math, subprocess, wave
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, "/home/claude/museum")
import museum1 as A
import museum2 as B
import museum5 as E
from museum1 import (W, H, FPS, K, M, WHITE, GOLD, RED, GREEN, cl, ss, ob, fio, with_shadow, txt, panel_txt, fancy, npa,
                     sprite, blit, load, cam_frame, w2s, track, tops, stopwatch, confetti, SB, _sc)
import sfx

G1 = 3.0; CUT = 16.72; G = 15.3
def v(x): return x if x < 2.9 else (x + G1 if x < CUT else x + G1 + G)
CD0 = CUT + G1; CD1 = CD0 + 15
END = v(33.41) + 1.2

# ---- world: B78 with the founder's portrait over the small tree painting; «now» = 3 changes
PC = (948, 352); PW = 124
def compose(img, flip=False, tint=False, pen=False):
    im = img.copy()
    if flip:                                       # his mirrored landscape, warped into the frame's perspective
        la = np.array(Image.open(M + "cut/land_a.png").convert("RGB"))[83:590, 82:767]
        src = np.float32([(0, 0), (la.shape[1], 0), (la.shape[1], la.shape[0]), (0, la.shape[0])])
        dst = np.float32([(84, 211.5), (347.5, 230), (347.5, 422.5), (84, 422.5)]) * SB
        Hm = cv2.getPerspectiveTransform(src, dst); wp = cv2.warpPerspective(la, Hm, (im.shape[1], im.shape[0]), flags=cv2.INTER_AREA)
        m = cv2.warpPerspective(np.full(la.shape[:2], 255, np.uint8), Hm, (im.shape[1], im.shape[0]))
        m = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)), (0, 0), 1.0)[..., None] / 255.0
        im = (im * (1 - m) + wp * m).astype(np.uint8)
    if tint:                                       # an apple disappears from the fruit painting
        m = np.zeros(im.shape[:2], np.uint8); cv2.circle(m, (520 * SB, int(367.5 * SB)), 13 * SB, 255, -1)
        im = cv2.inpaint(im, m, 6, cv2.INPAINT_TELEA)
    pil = Image.fromarray(im)
    po = Image.open(M + "cut/portrait.png").convert("RGBA"); s = PW * SB / po.width; po = po.resize((int(po.width * s), int(po.height * s)), Image.LANCZOS)
    pil.paste(po, (int(PC[0] * SB - po.width / 2), int(PC[1] * SB - po.height / 2)), po)
    if pen:
        p = pen_img(70 * SB).rotate(12, Image.BICUBIC, expand=True); pil.paste(p, (int(800 * SB - p.width / 2), int(566 * SB - p.height / 2)), p)
    return np.array(pil)
def pen_img(L=140):
    S = 3; w, h = L * S, int(L * 0.16) * S; im = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = 4
    d.rounded_rectangle((o + w * .18, o, o + w, o + h), radius=h // 2, fill=(230, 180, 50, 255), outline=(110, 70, 10, 255), width=2 * S)
    d.polygon([(o + w * .18, o + h * .1), (o, o + h / 2), (o + w * .18, o + h * .9)], fill=(40, 40, 50, 255))
    d.line((o + w * .62, o + h * .25, o + w * .95, o + h * .25), fill=(255, 240, 170, 255), width=2 * S)
    d.rectangle((o + w * .55, o, o + w * .6, o + h), fill=(160, 110, 20, 255))
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)
B78 = load("B78"); B78P = compose(B78); B78N = compose(load("B78n"), True, False, True)
C_ICX = sprite("icx", lambda: Image.open(K + "short21/raw22/ic_x.png").convert("RGBA"))
ICK = sprite("ick", lambda: Image.open(K + "short24/raw22/ic_check.png").convert("RGBA"))
def card(name, w, label=None, col=(22, 36, 84, 255)):
    im = Image.open(M + f"cut/{name}.png").convert("RGBA"); im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    if label:
        t = panel_txt(label, 50, WHITE, bg=col[:3] + (235,)); out = Image.new("RGBA", (max(im.width, t.width), im.height + t.height - 30), (0, 0, 0, 0))
        out.alpha_composite(im, ((out.width - im.width) // 2, t.height - 30)); out.alpha_composite(t, ((out.width - t.width) // 2, 0)); im = out
    return with_shadow(im, 8, 10, 0.45, 22)
LAND_A = sprite("land_a2", card("land_b", 760, "قبلَ الإغلاق")); LAND_B = sprite("land_b2", card("land_a", 760, "الآن", (200, 40, 40, 255)))
FRUIT = sprite("fruit_now", card("fruit_now", 600, "الآن", (200, 40, 40, 255)))
PEN = sprite("pen", with_shadow(pen_img(140), 4, 6, 0.4, 10))
# eyes of the portrait (portrait px, relative to its centre), radius
EYES = [(-56, -77.5), (39, -80)]; ER = 27
def eyes(fr, cam, look, wink=0.0):
    X, Y, k = w2s(cam, *PC); s = PW / 717 * k
    for j, (ex, ey) in enumerate(EYES):
        cx, cy = X + ex * s, Y + ey * s; r = ER * s
        cv2.ellipse(fr, (int(cx), int(cy)), (int(r * 1.02), int(r * 1.05)), 0, 0, 360, (250, 247, 240), -1, cv2.LINE_AA)
        px, py = cx + look[0] * r * 0.5, cy + look[1] * r * 0.35
        cv2.circle(fr, (int(px), int(py)), max(2, int(r * 0.32)), (25, 20, 20), -1, cv2.LINE_AA)
        cv2.circle(fr, (int(px - r * .1), int(py - r * .12)), max(1, int(r * 0.09)), (255, 255, 255), -1, cv2.LINE_AA)
        if j == 1 and wink > 0:
            cv2.ellipse(fr, (int(cx), int(cy)), (int(r * 1.08), int(r * 1.1 * wink)), 0, 0, 360, (232, 165, 130), -1, cv2.LINE_AA)
            cv2.line(fr, (int(cx - r), int(cy)), (int(cx + r), int(cy)), (60, 30, 20), max(2, int(r * .12)), cv2.LINE_AA)

# ---- the two photos
CROP = (20, 130, 1300, 690); PWD, PHD = 860, 376
QUAD = np.float32([(0, 140), (1300, 262), (1300, 610), (0, 695)])          # the wall in perspective -> straight photo
HM = cv2.getPerspectiveTransform(QUAD * SB, np.float32([(0, 0), (PWD * 2, 0), (PWD * 2, PHD * 2), (0, PHD * 2)]))
def photo(img, label, col):
    p = Image.fromarray(cv2.resize(cv2.warpPerspective(img, HM, (PWD * 2, PHD * 2), flags=cv2.INTER_LINEAR), (PWD, PHD), interpolation=cv2.INTER_AREA))
    fr = Image.new("RGBA", (PWD + 28, PHD + 90), (255, 255, 255, 255)); fr.paste(p, (14, 14))
    t = txt(label, 52, col, stroke=0, shadow=False); fr.alpha_composite(t, ((fr.width - t.width) // 2, PHD + 14 + (76 - t.height) // 2))
    return with_shadow(fr, 8, 10, 0.4, 20)
PH_B = sprite("ph_b", photo(B78P, "قبلَ الإغلاق", (22, 36, 84, 255))); PH_N = sprite("ph_n", photo(B78N, "الآن", (200, 40, 40, 255)))
PB_X, PN_X, P_Y = W / 2 + 465, W / 2 - 465, 545            # «before» on the right (read first), «now» on the left
DIFF = [((215, 318), 140), ((488, 368), 46), ((800, 566), 48)]
def to_panel(cx, x, y):
    q = cv2.perspectiveTransform(np.float32([[[x * SB, y * SB]]]), HM)[0, 0] / 2
    return cx - (PWD + 28) / 2 + 14 + q[0], P_Y - (PHD + 90) / 2 + 14 + q[1]
TD = [v(16.93), v(20.32), v(23.85)]

def bar6(done, cur, ev):
    im = E.bar5(done, cur, min(ev, 5))
    if ev >= 6: p = pen_img(58).rotate(30, Image.BICUBIC, expand=True); im.alpha_composite(p, (30 + 36 + 420 + 33 - p.width // 2, 18 + 48 - p.height // 2))
    return im
BAR_A = sprite("bar6a", bar6([1, 2, 3, 4, 5], 6, 5)); BAR_B = sprite("bar6b", bar6([1, 2, 3, 4, 5], 6, 6)); BAR_C = sprite("bar6c", bar6([1, 2, 3, 4, 5, 6], 7, 6))

WIDE = (688, 384, 1376)
CAM = [(0.0, 300, 330, 820), (2.8, 1000, 330, 860), (3.3, 948, 345, 560), (8.6, 948, 345, 540), (9.4, *WIDE), (v(27.55), *WIDE),
       (v(28.35), 800, 560, 420), (v(31.4), 800, 560, 440), (v(32.1), 1300, 380, 600), (v(33.41) + 1.2, 1330, 380, 300)]
CAPS = [(v(2.97), v(5.5), "لحظة… هل هذه اللوحةُ تنظرُ إليّ؟!", "cap"), (v(5.72), v(9.2), "هذه صورةٌ للقاعة… التُقطت قبلَ الإغلاق", "cap"),
        (v(9.35), v(12.85), "وهذه القاعةُ الآن… فيها 3 اختلافات!", "cap"), (v(12.99), CD0 + 5, "جِدِ الاختلافاتِ الثلاثة!", "cap"),
        (CD0 + 5, CD1, "تلميح: ركّزْ على اللوحاتِ… وعلى المقعد!", "hint"), (v(14.74), CD0 + 1.4, "معك 15 ثانية!", "gold"),
        (v(16.93), v(20.15), "الأول… اللوحةُ الكبيرةُ صارت معكوسة!", "cap"), (v(20.32), v(23.6), "الثاني… تفاحةٌ اختفت من لوحةِ الفواكه!", "cap"),
        (v(23.85), v(27.45), "والثالث… قلمٌ ذهبيٌّ فاخر… على المقعد!", "cap"), (v(27.6), v(31.35), "السارقُ نسيَ قلمَه هنا… هذا دليلُنا السادس!", "cap"),
        (v(31.45), END - 0.5, "هيّا… إلى القاعةِ السابعة!", "big")]

def build_audio():
    a = M + "audio/"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a + "line6.mp3", "-filter_complex",
                    f"[0]atrim=0:2.9,asetpts=PTS-STARTPTS[x];[0]atrim=2.9:{CUT},asetpts=PTS-STARTPTS,adelay={int((2.9 + G1) * 1000)}:all=1[y];"
                    f"[0]atrim={CUT},asetpts=PTS-STARTPTS,adelay={int((CUT + G1 + G) * 1000)}:all=1[z];"
                    f"[x][y][z]amix=inputs=3:duration=longest:normalize=0,apad=whole_dur={END},atrim=0:{END}[o]",
                    "-map", "[o]", "-ar", "44100", "-ac", "1", a + "voice6_tl.wav"], check=True)
    with wave.open(a + "voice6_tl.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    hop = 44100 // FPS; env = np.nan_to_num(np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-9) if i * hop < len(x) else 0 for i in range(int(END * FPS) + 2)]))
    env = np.convolve(env / (env.max() + 1e-9), np.ones(3) / 3, "same")
    sfx.FX.update(thud=sfx.thud, tick=sfx.lock_tick, chime=sfx.FX["ding"])
    ev = [(0.0, "whooshD", .7), (0.25, "popB", .8), (0.3, "chime", .6), (2.9, "whooshS", .6)] + [(3.2 + 0.36 * i, "click", .35) for i in range(7)]
    ev += [(4.2, "rise", .4), (v(2.97), "boing", .8), (v(3.62), "popB", .6), (8.4, "ding", .8), (8.45, "pop", .6),
           (v(5.72), "whooshS", .6), (v(5.85), "popB", .7), (v(9.35), "whooshS", .6), (v(9.5), "popB", .7), (v(14.74), "popB", .7), (v(14.75), "whooshS", .6), (CD0 + 5, "ding", .5)]
    ev += [(CD0 + k, "tick", .9) for k in range(15)] + [(CD1, "ding", .7)]
    ev += [(t_, "right", .8) for t_ in TD] + [(t_ + 0.05, "popB", .6) for t_ in TD]
    ev += [(v(27.6), "whoosh", .6), (v(28.4), "ding", .7), (v(29.76), "whoosh", .6), (v(30.45), "coin", .9), (v(31.45), "whooshD", .7), (END - 0.6, "whoosh", .6)]
    sfx.build(ev, END, a + "sfx6.wav"); B.music(a + "music6.wav", END, CD0, CD1)
    return env

def frame(t, env):
    cam = track(CAM, t); fr = cam_frame(B78N, *cam)
    if t < 0.45: fr = cv2.addWeighted(fr, ss(t / 0.45), np.full_like(fr, 255), 1 - ss(t / 0.45), 0)
    # the founder's eyes follow Tops while he walks past
    walk = cl((t - 3.2) / 2.7); tx = 200 + 1300 * ss(walk)
    if 3.0 <= t < 9.6:
        X, Y, k = w2s(cam, *PC); look = (max(-1, min(1, (tx - X) / 600)), 0.6)
        if t >= v(3.62) - 0.2: look = (max(-1, min(1, (1500 - X) / 600)), 0.8)
        eyes(fr, cam, look, wink=fio(t, 8.35, 8.95, 0.12))
    # pen on the bench (live world): glow, then it flies to evidence slot 6
    if v(28.35) <= t < v(29.76):
        X, Y, k = w2s(cam, 800, 566); cv2.circle(fr, (int(X), int(Y)), int(48 * k), (255, 220, 70), max(4, int(1.4 * k)), cv2.LINE_AA)
    if v(29.76) <= t < v(30.45):
        u = ss((t - v(29.76)) / 0.7); X0, Y0, k = w2s(track(CAM, v(29.76)), 800, 566); ex, ey = B.ev_slot(5)
        blit(fr, PEN, X0 + (ex - X0) * u, Y0 + (ey - Y0) * u - 240 * math.sin(math.pi * u), 0.9 * (1 - u) + 0.35 * u + 0.3 * math.sin(math.pi * u), 1, rot=12 + 360 * u)
    # the photos
    tb, tn, tout = v(5.85), v(9.5), v(27.6)
    if tb <= t < tout + 0.5:
        ob_ = ob((t - tb) / 0.45); slide = (1 - ss((t - tout) / 0.5)) if t >= tout else 1
        blit(fr, PH_B, PB_X + 700 * (1 - ob_) + 900 * (1 - slide), P_Y, 1, 1, rot=0)
        if t >= tn: blit(fr, PH_N, PN_X - 700 * (1 - ob((t - tn) / 0.45)) - 900 * (1 - slide), P_Y, 1, 1, rot=0)
        for j, ((x, y), r) in enumerate(DIFF):
            if t >= TD[j] and t < tout:
                rr = r / 1280 * PWD * (1.15 if j == 0 else 1.0) * (1 + 0.25 * (1 - ob((t - TD[j]) / 0.35)))
                for cx in (PN_X, PB_X):
                    px, py = to_panel(cx, x, y); cv2.ellipse(fr, (int(px), int(py)), (int(rr), int(rr * 0.85)), 0, 0, 360, (235, 60, 60) if cx == PN_X else (90, 200, 120), 6, cv2.LINE_AA)
                px, py = to_panel(PN_X, x, y); blit(fr, ICK, px + rr * 0.8, py - rr * 0.6, 0.45 * ob((t - TD[j]) / 0.3))
    # close-ups of the first two differences, over the photos
    if TD[0] <= t < TD[2] - 0.1:
        dk = fio(t, TD[0], TD[2] - 0.1, 0.25); fr[:] = (fr * (1 - 0.55 * dk)).astype(np.uint8)
        if t < TD[1] - 0.1:
            a = fio(t, TD[0], TD[1] - 0.1, 0.2); s1 = ob((t - TD[0]) / 0.4)
            blit(fr, LAND_A, W / 2 + 420, 560, s1, a, rot=3); blit(fr, LAND_B, W / 2 - 420, 560, ob((t - TD[0] - 0.25) / 0.4), a, rot=-3)
        else:
            a = fio(t, TD[1], TD[2] - 0.1, 0.2); blit(fr, FRUIT, W / 2, 560, ob((t - TD[1]) / 0.4), a)
            if t >= TD[1] + 0.4:
                rr = int(62 * (1 + 0.2 * (1 - ob((t - TD[1] - 0.4) / 0.35)))); cx, cy = int(W / 2 + 165), int(560 + 135)
                cv2.circle(fr, (cx, cy), rr, (235, 60, 60), 7, cv2.LINE_AA); blit(fr, C_ICX, cx + 50, cy - 50, 0.5 * ob((t - TD[1] - 0.45) / 0.3))
    bar = BAR_A if t < v(30.45) else BAR_B
    if t >= v(31.45): bar = BAR_C
    blit(fr, bar, W / 2, 65, 1 + 0.03 * fio(t, v(30.45), v(30.75), 0.1))
    if 0.2 <= t < 2.8:
        a = fio(t, 0.2, 2.8, 0.25); s = ob((t - 0.2) / 0.4)
        blit(fr, sprite("b6a", lambda: fancy("القاعة 6", 120)), W / 2, 400, s, a)
        blit(fr, sprite("b6b", lambda: panel_txt("قاعةُ اللوحات", 80)), W / 2, 560, s, a)
    if v(14.74) <= t < CD1 + 0.4:
        rem = 15 if t < CD0 else max(0, 15 - (t - CD0)); n = math.ceil(rem) if t >= CD0 else 15; k10 = round(rem * 10 / 15 * 4) / 4; key = ("sw", n, k10)
        if key not in _sc: _sc[key] = npa(stopwatch(n, k10))
        ph = (t - CD0) % 1 if t >= CD0 else 0
        blit(fr, _sc[key], W / 2, 215, 0.8 * ob((t - v(14.74)) / 0.35) * (1 + 0.07 * (1 - ss(ph * 3))), fio(t, v(14.74), CD1 + 0.4, 0.2), rot=5 * math.sin(t * 25) if rem < 3.5 else 0)
    # Tops: walks past the portrait, jumps, then stands aside; hidden while the photos fill the screen
    e = env[min(len(env) - 1, int(t * FPS))]; bob = -14 * e * abs(math.sin(t * 9))
    if 3.0 <= t < 9.6:
        if t < v(2.97) - 0.1: pn = "T08"; x = tx; hop = -abs(math.sin(t * 9)) * 14; sc = 0.9
        else: pn = "T18" if t < 8.3 else "T29"; x = 1500; hop = -50 * math.sin(math.pi * cl((t - v(2.97)) / 0.45)) if pn == "T18" else 0; sc = 0.9
        spr = sprite(("tops", pn), lambda: tops(pn)); blit(fr, spr, x, H - spr.shape[0] * sc / 2 + 30 + hop + bob, sc)
    elif t >= v(27.55) and t < v(33.0):
        pn = "T22" if t < v(29.76) else ("T14" if t < v(31.45) else "T08"); spr = sprite(("tops", pn), lambda: tops(pn))
        blit(fr, spr, 230, H - spr.shape[0] * ob((t - v(27.55)) / 0.3) / 2 + 30 + bob, ob((t - v(27.55)) / 0.3))
    for t0, t1, text, kind in CAPS:
        if t0 <= t < t1:
            if kind == "hint":
                blit(fr, sprite(("hint", text), lambda: panel_txt(text, 56, GOLD, bg=(60, 30, 90, 225))), W / 2, 1000, ob((t - t0) / 0.35) * (1 + 0.03 * math.sin(t * 6)), fio(t, t0, t1, 0.2)); continue
            s = ob((t - t0) / 0.35) if kind != "cap" else 0.9 + 0.1 * ob((t - t0) / 0.3)
            y = A.CAP_Y[kind] if kind != "gold" else 215
            if kind == "gold" and t >= v(14.74) + 0.3: continue
            blit(fr, sprite(("cap", text, kind), lambda: A.cap_sprite(text, kind) if kind != "cap" else panel_txt(text, 52)), W / 2, y, s, fio(t, t0, t1, 0.2))
    if t > END - 0.5: fr = cv2.addWeighted(fr, cl((END - t) / 0.5), np.full_like(fr, 255), 1 - cl((END - t) / 0.5), 0)
    return fr

if __name__ == "__main__":
    import time
    env = build_audio()
    if len(sys.argv) > 1:
        for s in sys.argv[1:]: cv2.imwrite(f"/tmp/w_{s}.jpg", cv2.cvtColor(frame(float(s), env), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 80])
        sys.exit()
    a = M + "audio/"; out = M + "out/Museum_Hall6.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", a + "voice6_tl.wav", "-i", a + "sfx6.wav", "-i", a + "music6.wav", "-filter_complex",
                          "[1]volume=1.0[v];[2]volume=0.8[s];[3]volume=0.55[m];[v][s][m]amix=inputs=3:normalize=0,alimiter=limit=0.95[au]",
                          "-map", "0:v", "-map", "[au]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-maxrate", "6M", "-bufsize", "12M",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "160k", "-shortest", out], stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(int(END * FPS)): p.stdin.write(frame(i / FPS, env).tobytes())
    p.stdin.close(); p.wait(); print("done", out, round(time.time() - t0, 1))
