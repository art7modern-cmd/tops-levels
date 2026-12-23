# «اهرب من المتحف!» — hall 8: treasures (laser dodge; harder mistake: 31 April; clue: the fake plaque in gold ink)
import sys, math, subprocess, wave
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, "/home/claude/museum")
import museum1 as A
import museum2 as B
import museum6 as F
import museum7 as G7
from museum1 import (W, H, FPS, K, M, WHITE, GOLD, RED, GREEN, cl, ss, ob, fio, with_shadow, txt, panel_txt, fancy, npa,
                     sprite, blit, load, cam_frame, w2s, track, tops, stopwatch, confetti, SB, _sc)
import sfx

CUT = 18.87; G = 10.3
def v(x): return x if x < CUT else x + G
CD0 = CUT; CD1 = CD0 + 10
END = v(36.75) + 1.3
B80 = load("B80")
DOORC = (1160, 345); DOORR = (108, 160)
PLAQ = [(450, 523), (688, 523), (930, 523)]
INFO = [("سيفُ القائد", "15 مارس 1720"), ("عِقدُ اللؤلؤ", "31 أبريل 1801"), ("القناعُ الذهبي", "28 فبراير 1650")]

def plaque(i, hl=0):
    S = 2; w, h = 400, 150; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=22 * S, fill=(240, 205, 110, 250), outline=(120, 80, 20, 255) if hl == 0 else (225, 50, 50, 255), width=(5 if hl == 0 else 9) * S)
    d.rounded_rectangle((10 * S, 10 * S, (w - 10) * S, (h - 10) * S), radius=16 * S, outline=(170, 120, 40, 255), width=2 * S)
    im = im.resize((w, h), Image.LANCZOS)
    ink = (150, 100, 10, 255) if i == 1 else (60, 38, 18, 255)
    n = txt(INFO[i][0], 46, ink, stroke=0, shadow=False); dt = txt(INFO[i][1], 52, ink if hl < 2 else (220, 40, 40, 255), stroke=0, shadow=False)
    im.alpha_composite(n, ((w - n.width) // 2, 8)); im.alpha_composite(dt, ((w - dt.width) // 2, 66)); return with_shadow(im, 6, 8, 0.4, 16)
PL = [sprite(("pq8", i, 0), plaque(i)) for i in range(3)]; PL_HL = sprite(("pq8", 1, 1), plaque(1, 1)); PL_RED = sprite(("pq8", 1, 2), plaque(1, 2))
def calendar():
    S = 2; w, h = 460, 400; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=26 * S, fill=(255, 255, 255, 250), outline=(60, 70, 110, 255), width=4 * S)
    d.rounded_rectangle((0, 0, w * S - 1, 80 * S), radius=26 * S, fill=(220, 60, 60, 255)); d.rectangle((0, 50 * S, w * S - 1, 80 * S), fill=(220, 60, 60, 255))
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    t = txt("أبريل", 56, WHITE, stroke=0, shadow=False); im.alpha_composite(t, ((w - t.width) // 2, 0))
    from PIL import ImageFont
    f = ImageFont.truetype(K + "fonts/Omnes-black.ttf", 30)
    for n in range(1, 32):
        r_, c_ = (n - 1) // 7, (n - 1) % 7; x, y = 40 + c_ * 63, 115 + r_ * 58
        if n == 31:
            d.rounded_rectangle((x - 26, y - 22, x + 26, y + 22), radius=8, outline=(220, 50, 50, 255), width=3)
            d.text((x, y), "31", font=f, fill=(220, 50, 50, 255), anchor="mm"); d.line((x - 24, y - 20, x + 24, y + 20), fill=(220, 50, 50, 255), width=5)
            d.line((x - 24, y + 20, x + 24, y - 20), fill=(220, 50, 50, 255), width=5)
        else:
            d.text((x, y), str(n), font=f, fill=(40, 45, 70, 255) if n != 30 else (30, 150, 70, 255), anchor="mm")
    return with_shadow(im, 8, 10, 0.4, 20)
CAL = sprite("cal8", calendar())
def plaque_icon(w=60):
    im = Image.new("RGBA", (w, int(w * .5)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, int(w * .5) - 1), radius=6, fill=(240, 205, 110, 255), outline=(120, 80, 20, 255), width=3)
    for k in range(2): d.line((8, 9 + k * 10, w - 8, 9 + k * 10), fill=(185, 135, 25, 255), width=3)
    return im
PQI = sprite("pqi", with_shadow(plaque_icon(140), 4, 6, 0.4, 10))
def bar8(done, cur, ev):
    im = G7.bar7(done, cur, min(ev, 7))
    if ev >= 8: p = plaque_icon(58); im.alpha_composite(p, (30 + 36 + 588 + 33 - p.width // 2, 18 + 48 - p.height // 2))
    return im
BAR_A = sprite("bar8a", bar8([1, 2, 3, 4, 5, 6, 7], 8, 7)); BAR_B = sprite("bar8b", bar8([1, 2, 3, 4, 5, 6, 7], 8, 8)); BAR_C = sprite("bar8c", bar8([1, 2, 3, 4, 5, 6, 7, 8], 9, 8))

WIDE = (688, 384, 1376); PUZ = (688, 470, 900)
CAM = [(0.0, 688, 400, 1150), (2.8, *WIDE), (v(7.6), *WIDE), (v(8.6), *PUZ), (v(29.9), *PUZ), (v(30.9), 688, 380, 560), (v(33.7), 688, 380, 580),
       (v(34.6), 1100, 360, 900), (v(35.6), 1160, 345, 520), (v(36.75) + 1.3, 1160, 345, 260)]
POSES = [(0.0, "T12"), (2.97, "T18"), (4.99, "T18"), (5.69, "T22"), (6.71, "T14"), (7.75, "T20"), (12.27, "T13"), (16.34, "T28"),
         (v(19.08), "T10"), (v(22.26), "T20"), (v(25.13), "T22"), (v(30.14), "T29"), (v(32.35), "T14"), (v(33.94), "T08")]
CAPS = [(2.97, 4.8, "انتبه! أشعّةُ ليزر!", "big"), (4.99, 7.5, "قفزة… وانحناءة… نجوتُ!", "cap"),
        (7.75, 12.0, "أمامَ كلِّ كنزٍ لوحةٌ… فيها اسمُه وتاريخُه", "cap"), (12.27, 16.2, "لكنَّ واحدةً منها مزيّفة… فيها خطأٌ صعب!", "cap"),
        (16.34, CD0 + 3.0, "اقرأْ جيداً… أين الخطأ؟", "cap"), (CD0 + 3.0, CD1, "تلميح: كم يوماً في كلِّ شهر؟", "hint"),
        (17.4, CD0 + 1.4, "معك 10 ثوانٍ!", "gold"), (v(19.08), v(22.1), "الخطأُ في العِقد… 31 أبريل!", "cap"),
        (v(22.26), v(25.0), "شهرُ أبريل فيه 30 يوماً فقط!", "cap"), (v(25.13), v(29.95), "الكتابةُ بحبرٍ ذهبيّ… مثلُ القلمِ الذهبيِّ الذي وجدناه!", "cap"),
        (v(30.14), v(33.7), "السارقُ هو مَن بدّلَ العِقد… هذا دليلُنا الثامن!", "cap"), (v(33.94), END - 0.5, "انطفأَ الليزر… هيّا إلى القاعةِ التاسعة!", "big")]

def build_audio():
    a = M + "audio/"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a + "voice8.mp3", "-filter_complex",
                    f"[0]atrim=0:{CUT},asetpts=PTS-STARTPTS[x];[0]atrim={CUT},asetpts=PTS-STARTPTS,adelay={int((CUT + G) * 1000)}:all=1[y];"
                    f"[x][y]amix=inputs=2:duration=longest:normalize=0,apad=whole_dur={END},atrim=0:{END}[o]",
                    "-map", "[o]", "-ar", "44100", "-ac", "1", a + "voice8_tl.wav"], check=True)
    with wave.open(a + "voice8_tl.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    hop = 44100 // FPS; env = np.nan_to_num(np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-9) if i * hop < len(x) else 0 for i in range(int(END * FPS) + 2)]))
    env = np.convolve(env / (env.max() + 1e-9), np.ones(3) / 3, "same")
    sfx.FX.update(thud=sfx.thud, tick=sfx.lock_tick, chime=sfx.FX["ding"])
    ev = [(0.0, "whooshD", .7), (0.25, "popB", .8), (0.3, "chime", .6)]
    ev += [(2.9 + 0.35 * k, "wrong", .45) for k in range(4)] + [(3.0, "rise", .5), (4.99, "boing", .9), (5.2, "whoosh", .6), (5.69, "whooshS", .7), (6.71, "right", .8), (6.75, "chime", .6)]
    ev += [(7.8, "whooshS", .6)] + [(8.0 + 0.25 * i, "popS", .7) for i in range(3)] + [(12.3, "drum", .6), (17.4, "popB", .7), (17.45, "whooshS", .6), (CD0 + 3.0, "ding", .5)]
    ev += [(CD0 + k, "tick", .9) for k in range(10)] + [(CD1, "ding", .7)]
    ev += [(v(19.08), "wrong", .8), (v(20.4), "pop", .7), (v(22.3), "popB", .7), (v(25.9), "ding", .7), (v(27.8), "popS", .6), (v(30.2), "whoosh", .5),
           (v(32.4), "whoosh", .6), (v(33.1), "coin", .9), (v(33.95), "click", .8), (v(34.0), "rumble", .5), (v(35.1), "lock", .8), (v(35.15), "rattle", .7),
           (v(35.3), "rumble", .9), (v(35.6), "rise", .6), (END - 0.6, "whoosh", .6)]
    sfx.build(ev, END, a + "sfx8.wav"); B.music(a + "music8.wav", END, CD0, CD1)
    return env

def pose_at(t):
    p = POSES[0]
    for q in POSES:
        if t >= q[0]: p = q
    return p

def lasers(fr, t, a):
    """moving red beams across the room (additive glow)"""
    if a <= 0: return
    lay = np.zeros((H // 2, W // 2, 3), np.uint8)
    beams = [(560 + 40 * math.sin(t * 1.3), 620 + 30 * math.sin(t * 1.1)), (380 + 50 * math.sin(t * 0.9 + 1), 330 + 40 * math.sin(t * 1.4)),
             (760 + 20 * math.sin(t * 1.7 + 2), 700 + 30 * math.sin(t * 1.2 + 1))]
    if 4.6 <= t < 5.6: beams[0] = (900, 900)                                             # the beam Tops jumps over
    if 5.4 <= t < 6.6: beams[1] = (560 + 60 * math.sin(t * 2), 540)                     # the beam he ducks under
    for y0, y1 in beams: cv2.line(lay, (0, int(y0 / 2)), (W // 2, int(y1 / 2)), (255, 40, 40), 3, cv2.LINE_AA)
    glow = cv2.GaussianBlur(lay, (0, 0), 6); core = cv2.resize(lay, (W, H)); glow = cv2.resize(glow, (W, H))
    fr[:] = cv2.add(fr, cv2.addWeighted(core, a, glow, 1.6 * a, 0))

def frame(t, env):
    cam = track(CAM, t); base = B80
    op = ss((t - v(35.2)) / 1.0)
    if op > 0:
        base = B80.copy(); (cx, cy), (rx, ry) = DOORC, DOORR; x0, y0, x1, y1 = (cx - rx) * SB, (cy - ry) * SB, (cx + rx) * SB, (cy + ry) * SB
        reg = B80[y0:y1, x0:x1].astype(np.float32); hh, ww = reg.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww]
        msk = cv2.GaussianBlur(((((xx - ww / 2) / (ww / 2)) ** 2 + ((yy - hh / 2) / (hh / 2)) ** 2) <= 1).astype(np.float32), (0, 0), 2)[..., None]
        light = np.exp(-(((xx - ww / 2) / (ww * .45)) ** 2 + ((yy - hh * .55) / (hh * .55)) ** 2))[..., None]
        dd = np.zeros_like(reg) + np.clip(np.array([40, 30, 20], np.float32) + light * np.array([215, 190, 120], np.float32), 0, 255)
        nw = max(2, int(ww * (1 - 0.82 * op))); dd[:, :nw] = cv2.resize(B80[y0:y1, x0:x1], (nw, hh)).astype(np.float32) * (1 - 0.35 * op)
        base[y0:y1, x0:x1] = (reg * (1 - msk) + dd * msk).astype(np.uint8)
    sx = 5 * math.sin(t * 60) * fio(t, v(35.2), v(36.2), 0.2)
    fr = cam_frame(base, *cam, sx, 0)
    if t < 0.45: fr = cv2.addWeighted(fr, ss(t / 0.45), np.full_like(fr, 255), 1 - ss(t / 0.45), 0)
    if 2.95 <= t < 3.8:                         # alarm: red flash
        f_ = 0.35 * (0.5 + 0.5 * math.sin((t - 2.95) * 22)); fr[:] = cv2.addWeighted(fr, 1, np.full_like(fr, (255, 0, 0)), f_ * 0.4, 0)
    lasers(fr, t, fio(t, 3.0, v(34.1), 0.25) * (1.0 if t < 7.6 else 0.45))
    # plaques: big readable copies under each case
    if 8.0 <= t < v(30.0):
        for i in range(3):
            tp = 8.0 + 0.25 * i
            if t < tp: continue
            X, Y, k = w2s(cam, PLAQ[i][0], PLAQ[i][1] + 82); spr = PL[i]
            if i == 1 and t >= v(19.08): spr = PL_RED if t >= v(20.38) else PL_HL
            pul = 1 + (0.08 * math.sin(t * 8) if i == 1 and t >= v(19.08) else 0)
            blit(fr, spr, X, Y, ob((t - tp) / 0.35) * pul * (1.08 if i == 1 and t >= v(19.08) else 1), fio(t, tp, v(30.0), 0.25))
    if v(22.26) <= t < v(25.05): blit(fr, CAL, W / 2 + 470, 400, ob((t - v(22.26)) / 0.35), fio(t, v(22.26), v(25.05), 0.2), rot=3)
    if v(25.83) <= t < v(29.95):
        X, Y, k = w2s(cam, PLAQ[1][0], PLAQ[1][1] + 82)
        blit(fr, F.PEN, X + 330, Y - 30, 0.9 * ob((t - v(27.79)) / 0.35) if t >= v(27.79) else 0, fio(t, v(27.79), v(29.95), 0.2), rot=12 + 6 * math.sin(t * 4))
        for j in range(4):
            ph = (t * 1.4 + j / 4) % 1; blit(fr, A.SPK, X - 160 + 320 * ((j * 0.37) % 1), Y - 10 + 20 * math.sin(j), 0.35 * math.sin(math.pi * ph), math.sin(math.pi * ph))
    if v(32.35) <= t < v(33.1):
        u = ss((t - v(32.35)) / 0.75); X0, Y0, k = w2s(track(CAM, v(32.35)), PLAQ[1][0], PLAQ[1][1]); ex, ey = B.ev_slot(7)
        blit(fr, PQI, X0 + (ex - X0) * u, Y0 + (ey - Y0) * u - 240 * math.sin(math.pi * u), 0.9 * (1 - u) + 0.42 * u + 0.3 * math.sin(math.pi * u), 1, rot=360 * u)
    bar = BAR_A if t < v(33.1) else BAR_B
    if t >= v(35.2): bar = BAR_C
    blit(fr, bar, W / 2, 65, 1 + 0.03 * fio(t, v(33.1), v(33.4), 0.1))
    if 0.2 <= t < 2.8:
        a = fio(t, 0.2, 2.8, 0.25); s = ob((t - 0.2) / 0.4)
        blit(fr, sprite("b8a", lambda: fancy("القاعة 8", 120)), W / 2, 400, s, a)
        blit(fr, sprite("b8b", lambda: panel_txt("قاعةُ الكنوز", 80)), W / 2, 560, s, a)
    A.padlock(fr, t, v(35.1), v(36.2), 900, 520, True)
    if 17.45 <= t < CD1 + 0.4:
        k10 = 10 if t < CD0 else max(0, 10 - (t - CD0)); n = math.ceil(k10) if t >= CD0 else 10; key = ("sw", n, round(k10 * 4) / 4)
        if key not in _sc: _sc[key] = npa(stopwatch(n, round(k10 * 4) / 4))
        ph = (t - CD0) % 1 if t >= CD0 else 0
        blit(fr, _sc[key], 205, 330, ob((t - 17.45) / 0.35) * (1 + 0.07 * (1 - ss(ph * 3))), fio(t, 17.45, CD1 + 0.4, 0.2), rot=5 * math.sin(t * 25) if k10 < 3.5 else 0)
    pt, pn = pose_at(t); spr = sprite(("tops", pn), lambda: tops(pn))
    e = env[min(len(env) - 1, int(t * FPS))]; bob = -14 * e * abs(math.sin(t * 9)); pop = ob((t - pt) / 0.3)
    small = 7.75 <= t < v(30.0); hs = 0.78 if small else 1.0; xs = 140 if small else (560 if 2.9 <= t < 7.6 else 230)
    jump = -150 * math.sin(math.pi * cl((t - 4.99) / 0.6)) if 4.99 <= t < 5.6 else 0
    if t < v(36.4): blit(fr, spr, xs, H - spr.shape[0] * hs * (0.92 + 0.08 * pop) / 2 + 30 + bob + jump, hs * (0.92 + 0.08 * pop), 1, rot=-12 * math.sin(math.pi * cl((t - 4.99) / 0.6)) if jump else 0)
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
        for s in sys.argv[1:]: cv2.imwrite(f"/tmp/y_{s}.jpg", cv2.cvtColor(frame(float(s), env), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 80])
        sys.exit()
    a = M + "audio/"; out = M + "out/Museum_Hall8.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", a + "voice8_tl.wav", "-i", a + "sfx8.wav", "-i", a + "music8.wav", "-filter_complex",
                          "[1]volume=1.0[v];[2]volume=0.8[s];[3]volume=0.55[m];[v][s][m]amix=inputs=3:normalize=0,alimiter=limit=0.95[au]",
                          "-map", "0:v", "-map", "[au]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-maxrate", "6M", "-bufsize", "12M",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "160k", "-shortest", out], stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(int(END * FPS)): p.stdin.write(frame(i / FPS, env).tobytes())
    p.stdin.close(); p.wait(); print("done", out, round(time.time() - t0, 1))
