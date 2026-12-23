# «اهرب من المتحف!» — hall 9: rooftop (lightning shows the thief running into the dome; star code: red 5 blue 3 yellow 7 green 4)
import sys, math, subprocess, wave
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, "/home/claude/museum")
import museum1 as A
import museum2 as B
import museum5 as E
import museum8 as H8
from museum1 import (W, H, FPS, K, M, WHITE, GOLD, RED, GREEN, cl, ss, ob, fio, with_shadow, txt, panel_txt, fancy, npa,
                     sprite, blit, load, cam_frame, w2s, track, tops, stopwatch, confetti, SB, _sc)
import sfx

CUT = 21.38; G = 10.3
def v(x): return x if x < CUT else x + G
CD0 = CUT; CD1 = CD0 + 10
END = v(36.13) + 1.3
B81 = load("B81"); B81O = load("B81o")
DOOR = (412, 383, 465, 497)
COLS = {"red": (235, 70, 70), "blue": (80, 140, 255), "yellow": (250, 210, 60), "green": (80, 210, 110)}
LOCKORD = ["red", "blue", "yellow", "green"]; CODE = "5374"
CONS = {  # world star points, joined in order
    "green": [(300, 160), (345, 135), (390, 170), (360, 210)],
    "red": [(520, 115), (565, 150), (610, 125), (650, 165), (600, 205)],
    "yellow": [(735, 190), (770, 150), (815, 135), (860, 160), (900, 135), (930, 180), (880, 210)],
    "blue": [(1060, 100), (1110, 82), (1160, 112)]}
CNT_T = {"red": (21.58, 22.39), "blue": (23.46, 24.31), "yellow": (25.04, 25.86), "green": (26.56, 27.5)}     # name, number (voice time)

def lock9(digits, hl=-1, opened=False):
    S = 2; w, h = 600, 280; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=36 * S, fill=(18, 30, 70, 235) if not opened else (40, 140, 70, 240), outline=(255, 210, 90, 255), width=5 * S)
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    from PIL import ImageFont
    f = ImageFont.truetype(K + "fonts/Omnes-black.ttf", 78)
    for i, c in enumerate(LOCKORD):
        x0 = 40 + i * 135; cx = x0 + 57
        r = 42 if i != hl else 50; d.ellipse((cx - r, 80 - r, cx + r, 80 + r), fill=COLS[c] + (255,), outline=(255, 255, 255, 255), width=5)
        d.rounded_rectangle((x0 + 7, 150, x0 + 107, 260), radius=16, fill=(255, 255, 255, 255))
        ch = digits[i] if i < len(digits) else "?"
        d.text((cx, 206), ch, font=f, fill=(22, 36, 84, 255) if ch != "?" else (170, 175, 200, 255), anchor="mm")
    return with_shadow(im, 6, 8, 0.4, 18)
def crown(w=120):
    S = 3; h = int(w * .7); im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(0, h * S * .35), (w * S * .25, h * S * .55), (w * S * .5, 0), (w * S * .75, h * S * .55), (w * S, h * S * .35), (w * S * .9, h * S), (w * S * .1, h * S)]
    d.polygon(pts, fill=(255, 200, 40, 255), outline=(140, 90, 10, 255)); d.ellipse((w * S * .44, h * S * .55, w * S * .56, h * S * .72), fill=(220, 40, 60, 255))
    return im.resize((w, h), Image.LANCZOS)
def silhouette(name, h):
    im = Image.open(M + f"cut/{name}.png").convert("RGBA"); im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    a = np.array(im); a[..., :3] = (10, 12, 26); return Image.fromarray(a)
THIEF = sprite("thief_sil", silhouette("thief_run", 300)); CROWN = sprite("crown9", crown())

WIDE = (688, 384, 1376); SKY = (700, 300, 1100)
CAM = [(0.0, 600, 420, 1100), (2.4, *WIDE), (3.3, *WIDE), (4.4, 1050, 330, 820), (7.6, 1080, 320, 760), (8.2, 480, 430, 700), (10.9, 480, 430, 720),
       (11.6, *SKY), (v(31.9), *SKY), (v(32.5), 450, 440, 560), (v(35.1), 450, 440, 520), (v(36.13) + 1.3, 440, 440, 260)]
POSES = [(0.0, "T12"), (2.48, "T18"), (3.28, "T13"), (7.86, "T08"), (11.29, "T20"), (15.73, "T27"), (19.88, "T28"), (v(21.58), "T10"),
         (v(28.18), "T13"), (v(32.13), "T46"), (v(33.31), "T10"), (v(35.2), "T08")]
CAPS = [(2.48, 3.2, "برق!", "big"), (3.28, 7.7, "انظرْ! السارقُ يحملُ التاج… ودخلَ القاعةَ الكبرى!", "cap"),
        (7.86, 11.1, "بابُ النزولِ مقفلٌ بكودٍ من 4 أرقام", "cap"), (11.29, 15.5, "في السماء… 4 مجموعاتِ نجوم… لكلٍّ منها لون", "cap"),
        (15.73, CD0 + 3.0, "عُدَّ النجومَ… حسبَ ترتيبِ الألوانِ على القفل!", "cap"), (CD0 + 3.0, CD1, "تلميح: عُدَّ النجومَ المتّصلةَ بنفسِ اللون!", "hint"),
        (19.88, CD0 + 1.4, "معك 10 ثوانٍ!", "gold"), (v(21.58), v(28.0), "الأحمرُ 5… الأزرقُ 3… الأصفرُ 7… الأخضرُ 4", "cap"),
        (v(28.18), v(32.0), "الكودُ هو… 5374!", "cap"), (v(32.13), v(33.2), "انفتحَ الباب!", "green"),
        (v(33.31), END - 0.5, "السارقُ في القاعةِ الكبرى… هيّا نمسكُه!", "big")]

def build_audio():
    a = M + "audio/"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a + "voice9.mp3", "-filter_complex",
                    f"[0]atrim=0:{CUT},asetpts=PTS-STARTPTS[x];[0]atrim={CUT},asetpts=PTS-STARTPTS,adelay={int((CUT + G) * 1000)}:all=1[y];"
                    f"[x][y]amix=inputs=2:duration=longest:normalize=0,apad=whole_dur={END},atrim=0:{END}[o]",
                    "-map", "[o]", "-ar", "44100", "-ac", "1", a + "voice9_tl.wav"], check=True)
    with wave.open(a + "voice9_tl.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    hop = 44100 // FPS; env = np.nan_to_num(np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-9) if i * hop < len(x) else 0 for i in range(int(END * FPS) + 2)]))
    env = np.convolve(env / (env.max() + 1e-9), np.ones(3) / 3, "same")
    sfx.FX.update(thud=sfx.thud, tick=sfx.lock_tick, chime=sfx.FX["ding"])
    ev = [(0.0, "whooshD", .7), (0.25, "popB", .8), (0.3, "chime", .6), (1.2, "whoosh", .4), (2.42, "thud", 1.0), (2.45, "rumble", 1.0), (2.9, "rumble", .8),
          (4.25, "thud", .7), (4.3, "rumble", .7), (3.4, "drum", .7)] + [(3.6 + 0.33 * i, "click", .3) for i in range(11)] + [(7.3, "whooshS", .5)]
    ev += [(7.9, "whoosh", .6), (8.3, "popB", .7), (8.4, "lock", .7), (11.3, "whooshS", .6)] + [(11.6 + 0.3 * i, "chime", .35) for i in range(4)]
    ev += [(19.9, "popB", .7), (19.95, "whooshS", .6), (CD0 + 3.0, "ding", .5)] + [(CD0 + k, "tick", .9) for k in range(10)] + [(CD1, "ding", .7)]
    for c, (tn, tc) in CNT_T.items():
        ev += [(v(tc) + 0.1 * j, "popS", .5) for j in range(len(CONS[c]))] + [(v(tc) + 0.1 * len(CONS[c]) + 0.05, "coin", .7)]
    ev += [(v(29.22), "pop", .6), (v(29.97), "pop", .6), (v(30.69), "pop", .6), (v(31.43), "pop", .6), (v(32.13), "right", .9), (v(32.15), "lock", .8),
           (v(32.17), "rattle", .7), (v(32.4), "rise", .6), (v(33.3), "drum", .7), (v(35.2), "whooshD", .7), (END - 0.6, "whoosh", .6)]
    sfx.build(ev, END, a + "sfx9.wav"); B.music(a + "music9.wav", END, CD0, CD1)
    return env

def pose_at(t):
    p = POSES[0]
    for q in POSES:
        if t >= q[0]: p = q
    return p
def bolt(fr, t0, t, x, y0, y1, seed):
    u = t - t0
    if not (0 <= u < 0.35): return
    rnd = np.random.RandomState(seed); pts = [(x, y0)]; y = y0
    while y < y1: y += rnd.uniform(30, 60); pts.append((pts[-1][0] + rnd.uniform(-45, 45), y))
    a = 1 - u / 0.35; lay = np.zeros_like(fr)
    for p, q in zip(pts, pts[1:]): cv2.line(lay, (int(p[0]), int(p[1])), (int(q[0]), int(q[1])), (230, 235, 255), 6, cv2.LINE_AA)
    fr[:] = cv2.add(fr, cv2.addWeighted(lay, a, cv2.GaussianBlur(lay, (0, 0), 10), 2 * a, 0))

def frame(t, env):
    cam = track(CAM, t); base = B81
    op = ss((t - v(32.15)) / 0.6)                     # his rooftop picture with the door open
    if op > 0: base = cv2.addWeighted(B81, 1 - op, B81O, op, 0) if op < 1 else B81O
    sx = 10 * math.sin(t * 50) * fio(t, 2.42, 3.0, 0.1)
    fr = cam_frame(base, *cam, sx, 0)
    if t < 0.45: fr = cv2.addWeighted(fr, ss(t / 0.45), np.full_like(fr, 255), 1 - ss(t / 0.45), 0)
    # storm: darker sky, lightning flashes, a bolt, blowing leaves
    storm = fio(t, 1.0, 8.4, 0.6)
    if storm > 0:
        fr[:] = (fr * (1 - 0.3 * storm)).astype(np.uint8)
        for t0, seed, bx in ((2.42, 3, 700), (4.25, 7, 1300)):
            fl = max(0.0, 1 - abs(t - t0 - 0.05) / 0.12) + 0.5 * max(0.0, 1 - abs(t - t0 - 0.25) / 0.08)
            if fl > 0: fr[:] = cv2.addWeighted(fr, 1, np.full_like(fr, 255), 0.55 * min(1, fl), 0)
            bolt(fr, t0, t, bx, 0, 420, seed)
        rnd = np.random.RandomState(2)
        for j in range(24):
            ph = (t * rnd.uniform(0.35, 0.6) + rnd.uniform(0, 1)) % 1; x = -50 + (W + 100) * ph; y = rnd.uniform(100, 900) + 60 * math.sin(t * 3 + j)
            cv2.ellipse(fr, (int(x), int(y)), (14, 6), (t * 300 + j * 40) % 360, 0, 360, (60, 140, 60) if j % 2 else (120, 170, 80), -1, cv2.LINE_AA)
    # the thief's silhouette runs along the far roof into the dome (seen in the lightning)
    if 3.3 <= t < 7.4:
        u = (t - 3.3) / 4.1; x = 860 + 300 * u; y = 400 - 10 * abs(math.sin(u * 30))
        X, Y, k = w2s(cam, x, y); s = k * 70 / THIEF.shape[0]; a = fio(t, 3.3, 7.4, 0.3)
        blit(fr, THIEF, X, Y - THIEF.shape[0] * s / 2, s, a); blit(fr, CROWN, X - 20 * k, Y - 64 * k, k * 22 / CROWN.shape[1], a)
    # constellations
    if t >= 11.5:
        a = fio(t, 11.5, v(31.95), 0.4)
        lay = fr.copy()
        for c, pts in CONS.items():
            tn, tc = CNT_T[c]; P = [w2s(cam, *p)[:2] for p in pts]; k = w2s(cam, 0, 0)[2]
            for p, q in zip(P, P[1:]): cv2.line(lay, (int(p[0]), int(p[1])), (int(q[0]), int(q[1])), COLS[c], max(3, int(2 * k)), cv2.LINE_AA)
            for j, p in enumerate(P):
                lit = t >= v(tc) + 0.1 * j
                cv2.circle(lay, (int(p[0]), int(p[1])), int((7 if not lit else 10) * k), (255, 250, 220), -1, cv2.LINE_AA)
                if lit and t < v(28.1):
                    blit(lay, sprite(("sn", j + 1), lambda: txt(str(j + 1), 40, COLS[c] + (255,), stroke=3)), p[0] + 18 * k, p[1] - 18 * k, 0.75, 1)
        fr[:] = cv2.addWeighted(fr, 1 - a, lay, a, 0)
        if t >= 11.6:
            for i, c in enumerate(["green", "red", "yellow", "blue"]):
                if t >= 11.6 + 0.3 * i and t < 11.6 + 0.3 * i + 0.6:
                    P = [w2s(cam, *p)[:2] for p in CONS[c]]; cx = sum(p[0] for p in P) / len(P); cy = sum(p[1] for p in P) / len(P)
                    blit(fr, A.SPK, cx, cy, 0.8 * math.sin(math.pi * (t - 11.6 - 0.3 * i) / 0.6), 1)
    # the colour lock (screen panel)
    if 8.3 <= t < v(33.0):
        n = sum(1 for c in LOCKORD if t >= v(CNT_T[c][1]) + 0.1 * len(CONS[c]))
        hl = next((i for i, c in enumerate(LOCKORD) if v(CNT_T[c][0]) <= t < v(CNT_T[c][1]) + 0.8), -1)
        if t >= v(28.18): hl = next((i for i, tt in enumerate((29.22, 29.97, 30.69, 31.43)) if v(tt) <= t < v(tt) + 0.5), -1)
        st = t >= v(32.13); key = ("lock9", CODE[:n], hl, st)
        if key not in _sc: _sc[key] = npa(lock9(CODE[:n], hl, st))
        px, py = (W / 2 + 160, 560) if t < 11.4 else (W / 2 + 420, 790)
        blit(fr, _sc[key], px, py, ob((t - 8.3) / 0.35) * (0.85 if t >= 11.4 else 1) * (1 + 0.06 * fio(t, v(32.13), v(32.5), 0.1)), fio(t, 8.3, v(33.0), 0.3))
    blit(fr, H8.BAR_C, W / 2, 65)
    if 0.2 <= t < 2.3:
        a = fio(t, 0.2, 2.3, 0.25); s = ob((t - 0.2) / 0.4)
        blit(fr, sprite("b9a", lambda: fancy("القاعة 9", 120)), W / 2, 400, s, a)
        blit(fr, sprite("b9b", lambda: panel_txt("السطح", 80)), W / 2, 560, s, a)
    A.padlock(fr, t, 8.4, 10.9, 720, 560); A.padlock(fr, t, v(32.15), v(33.2), 900, 560, True)
    if 19.95 <= t < CD1 + 0.4:
        k10 = 10 if t < CD0 else max(0, 10 - (t - CD0)); n = math.ceil(k10) if t >= CD0 else 10; key = ("sw", n, round(k10 * 4) / 4)
        if key not in _sc: _sc[key] = npa(stopwatch(n, round(k10 * 4) / 4))
        ph = (t - CD0) % 1 if t >= CD0 else 0
        blit(fr, _sc[key], 205, 760, ob((t - 19.95) / 0.35) * (1 + 0.07 * (1 - ss(ph * 3))), fio(t, 19.95, CD1 + 0.4, 0.2), rot=5 * math.sin(t * 25) if k10 < 3.5 else 0)
    pt, pn = pose_at(t); spr = sprite(("tops", pn), lambda: tops(pn))
    e = env[min(len(env) - 1, int(t * FPS))]; bob = -14 * e * abs(math.sin(t * 9)); pop = ob((t - pt) / 0.3)
    small = 11.29 <= t < v(32.13); hs = 0.72 if small else 1.0; xs = 520 if small else 230
    wind = 6 * math.sin(t * 7) * storm if storm > 0 else 0
    if t < v(35.7): blit(fr, spr, xs, H - spr.shape[0] * hs * (0.92 + 0.08 * pop) / 2 + 30 + bob, hs * (0.92 + 0.08 * pop), 1, rot=wind)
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
        for s in sys.argv[1:]: cv2.imwrite(f"/tmp/z_{s}.jpg", cv2.cvtColor(frame(float(s), env), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 80])
        sys.exit()
    a = M + "audio/"; out = M + "out/Museum_Hall9.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", a + "voice9_tl.wav", "-i", a + "sfx9.wav", "-i", a + "music9.wav", "-filter_complex",
                          "[1]volume=1.0[v];[2]volume=0.8[s];[3]volume=0.55[m];[v][s][m]amix=inputs=3:normalize=0,alimiter=limit=0.95[au]",
                          "-map", "0:v", "-map", "[au]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-maxrate", "6M", "-bufsize", "12M",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "160k", "-shortest", out], stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(int(END * FPS)): p.stdin.write(frame(i / FPS, env).tobytes())
    p.stdin.close(); p.wait(); print("done", out, round(time.time() - t0, 1))
