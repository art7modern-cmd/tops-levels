# «اهرب من المتحف!» — hall 5: pharaohs (symbol code: sun eye pyramid moon = 2 6 9 4)
import sys, math, subprocess, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/home/claude/museum")
import museum1 as A
import museum2 as B
import museum4 as D
from museum1 import (W, H, FPS, K, M, WHITE, GOLD, RED, GREEN, cl, ss, ob, fio, with_shadow, txt, panel_txt, fancy, npa,
                     sprite, blit, load, cam_frame, w2s, track, tops, stopwatch, confetti, SB, _sc)
import sfx

CUT = 16.2; G = 10.3
def v(x): return x if x < CUT else x + G
CD0 = 16.2; CD1 = CD0 + 10
END = v(37.96) + 1.2
B77 = load("B77")
DOOR = (1112, 250, 1192, 560)
NUMF = K + "fonts/Omnes-black.ttf"

def sym(name, s=200, col=(95, 62, 28, 255), lw=None):
    S = 3; r = s * S; im = Image.new("RGBA", (r, r), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = r / 2; lw = lw or int(r * 0.07)
    if name == "sun":
        d.ellipse((c - r * .22, c - r * .22, c + r * .22, c + r * .22), outline=col, width=lw); d.ellipse((c - r * .07, c - r * .07, c + r * .07, c + r * .07), fill=col)
        for k in range(8):
            a = k * math.pi / 4; d.line((c + math.cos(a) * r * .3, c + math.sin(a) * r * .3, c + math.cos(a) * r * .45, c + math.sin(a) * r * .45), fill=col, width=lw)
    elif name == "eye":
        d.arc((c - r * .42, c - r * .3, c + r * .42, c + r * .3), 200, 340, fill=col, width=lw); d.arc((c - r * .42, c - r * .38, c + r * .42, c + r * .12), 20, 160, fill=col, width=lw)
        d.ellipse((c - r * .12, c - r * .17, c + r * .12, c + r * .07), fill=col)
        d.line((c - r * .05, c + r * .1, c - r * .12, c + r * .38), fill=col, width=lw); d.arc((c + r * .0, c + r * .05, c + r * .35, c + r * .4), 0, 180, fill=col, width=lw)
    elif name == "pyramid":
        d.polygon([(c, c - r * .38), (c + r * .42, c + r * .32), (c - r * .42, c + r * .32)], outline=col, width=lw)
        d.line((c, c - r * .38, c + r * .05, c + r * .32), fill=col, width=lw // 2); d.line((c - r * .21, c - r * .03, c + r * .2, c - r * .03), fill=col, width=lw // 2)
    elif name == "moon":
        m = Image.new("L", (r, r), 0); md = ImageDraw.Draw(m); md.ellipse((c - r * .38, c - r * .38, c + r * .38, c + r * .38), fill=255); md.ellipse((c - r * .2, c - r * .48, c + r * .5, c + r * .3), fill=0)
        im.paste(Image.new("RGBA", (r, r), col), (0, 0), m)
    elif name == "water":
        for k in range(3):
            y = c - r * .25 + k * r * .25; pts = [(c - r * .42 + j * r * .14, y + (r * .07 if j % 2 else -r * .07)) for j in range(7)]; d.line(pts, fill=col, width=lw, joint="curve")
    elif name == "star":
        pts = [(c + math.cos(-math.pi / 2 + j * math.pi / 5) * r * (.42 if j % 2 == 0 else .18), c + math.sin(-math.pi / 2 + j * math.pi / 5) * r * (.42 if j % 2 == 0 else .18)) for j in range(10)]
        d.polygon(pts, fill=col)
    return im.resize((s, s), Image.LANCZOS)
LEG = [("sun", 2), ("water", 1), ("eye", 6), ("star", 7), ("pyramid", 9), ("moon", 4)]     # 2 columns x 3 rows on the tablet
LOCK = ["sun", "eye", "pyramid", "moon"]; CODE = "2694"
def leg_pos(i): return (240 + 115 * (i % 2), 205 + 85 * (i // 2))          # world coords (symbol centre); digit to its left
def leg_entry(name, n, glow=False):
    im = Image.new("RGBA", (300, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 299, 149), radius=30, fill=(255, 225, 120, 235) if glow else (238, 218, 172, 225), outline=(120, 85, 35, 255), width=5)
    im.alpha_composite(sym(name, 140, (70, 40, 12, 255)), (150, 5)); f = ImageFont.truetype(NUMF, 96)
    d.text((95, 75), f"{n}", font=f, fill=(70, 40, 12, 255), anchor="mm"); d.text((140, 72), "=", font=ImageFont.truetype(NUMF, 60), fill=(70, 40, 12, 255), anchor="mm")
    return im
LEGS = [sprite(("leg", i), with_shadow(leg_entry(*LEG[i]), 3, 5, 0.4, 8)) for i in range(6)]; LEGG = [sprite(("legg", i), leg_entry(*LEG[i], True)) for i in range(6)]
def lock_panel(digits, hl=-1, opened=False):
    S = 2; w, h = 640, 300; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=36 * S, fill=(120, 92, 55, 240) if not opened else (40, 140, 70, 240), outline=(255, 210, 90, 255), width=5 * S)
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    for i, nm in enumerate(LOCK):
        x0 = 40 + i * 145; d.rounded_rectangle((x0, 26, x0 + 125, 150), radius=18, fill=(225, 190, 120, 255) if i != hl else (255, 235, 150, 255), outline=(90, 60, 25, 255), width=4)
        im.alpha_composite(sym(nm, 110, (110, 70, 25, 255)), (x0 + 8, 33))
        d.rounded_rectangle((x0 + 12, 170, x0 + 113, 280), radius=16, fill=(255, 255, 255, 255))
        ch = digits[i] if i < len(digits) else "?"
        d.text((x0 + 62, 226), ch, font=ImageFont.truetype(NUMF, 78), fill=(22, 36, 84, 255) if ch != "?" else (170, 175, 200, 255), anchor="mm")
    return with_shadow(im, 6, 8, 0.4, 18)
def glasses_img(w=260):
    S = 3; W_ = w * S; h = int(w * 0.45) * S; im = Image.new("RGBA", (W_ + 20 * S, h + 20 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = 10 * S
    lw = 9 * S; fc = (25, 25, 32, 255)
    for x0 in (o, o + W_ * 0.56):
        d.rectangle((x0, o + h * .15, x0 + W_ * 0.42, o + h * .9), fill=(170, 210, 235, 150), outline=fc, width=lw)
    d.line((o + W_ * 0.42, o + h * .35, o + W_ * 0.56, o + h * .35), fill=fc, width=lw)
    x0 = o + W_ * 0.56; d.line((x0 + W_ * .06, o + h * .25, x0 + W_ * .22, o + h * .6, x0 + W_ * .16, o + h * .85), fill=(255, 255, 255, 230), width=3 * S)
    d.line((x0 + W_ * .22, o + h * .6, x0 + W_ * .38, o + h * .45), fill=(255, 255, 255, 230), width=3 * S)
    d.line((o, o + h * .3, o - 2, o + h * .05), fill=fc, width=lw)
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)
GL = sprite("glasses", with_shadow(glasses_img(), 4, 6, 0.4, 10))
def bar5(done, cur, ev):
    im = D.bar4(done, cur, min(ev, 4))
    if ev >= 5: g = glasses_img(60); im.alpha_composite(g, (30 + 36 + 336 + 33 - g.width // 2, 18 + 48 - g.height // 2))
    return im
BAR_A = sprite("bar5a", bar5([1, 2, 3, 4], 5, 4)); BAR_B = sprite("bar5b", bar5([1, 2, 3, 4], 5, 5)); BAR_C = sprite("bar5c", bar5([1, 2, 3, 4, 5], 6, 5))

WIDE = (688, 384, 1376); PUZ = (560, 320, 1000)
CAM = [(0.0, 688, 400, 1200), (2.9, *WIDE), (3.6, 1180, 400, 640), (6.6, 1180, 400, 620), (7.5, *PUZ), (v(26.7), *PUZ),
       (v(27.4), 1150, 420, 760), (v(28.6), 1100, 560, 560), (v(32.4), 1080, 600, 520), (v(33.4), *WIDE), (v(35.8), *WIDE),
       (v(36.8), 1152, 400, 420), (v(37.96) + 1.2, 1152, 400, 260)]
POSES = [(0.0, "T12"), (3.04, "T08"), (6.97, "T20"), (11.46, "T27"), (14.7, "T28"), (v(16.42), "T10"), (v(22.72), "T13"),
         (v(26.95), "T46"), (v(28.74), "T22"), (v(32.55), "T29"), (v(34.05), "T14"), (v(35.88), "T08")]
CAPS = [(3.04, 6.8, "البابُ الحجريُّ مقفلٌ… والقفلُ عليه 4 رموز!", "cap"), (6.97, 11.2, "وعلى الحائطِ لوحةٌ قديمة… كلُّ رمزٍ يساوي رقماً", "cap"),
        (11.46, CD0 + 3.0, "حوِّلِ الرموزَ إلى أرقام… واكتشفِ الكود!", "cap"), (CD0 + 3.0, CD1, "تلميح: ابحثْ عن كلِّ رمزٍ في اللوحة… وخذْ رقمَه!", "hint"),
        (14.7, CD0 + 1.4, "معك 10 ثوانٍ!", "gold"), (v(16.42), v(22.6), "الشمسُ 2… العينُ 6… الهرمُ 9… القمرُ 4", "cap"),
        (v(22.72), v(26.8), "الكودُ هو… 2694!", "cap"), (v(26.95), v(28.6), "انفتحَ البابُ الحجري!", "green"),
        (v(28.74), v(32.4), "وفي الرمل… نظّارةٌ مكسورة… إطارُها مربّع!", "cap"), (v(32.55), v(35.7), "صاحبُها كان هنا… هذا دليلُنا الخامس!", "cap"),
        (v(35.88), END - 0.5, "هيّا… إلى القاعةِ السادسة!", "big")]
SYMT = [(16.42, 17.22), (18.04, 18.79), (19.57, 20.42), (21.13, 21.97)]       # «الشمس… اثنان» etc. (voice time)

def build_audio():
    a = M + "audio/"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a + "voice5.mp3", "-filter_complex",
                    f"[0]atrim=0:{CUT},asetpts=PTS-STARTPTS[x];[0]atrim={CUT},asetpts=PTS-STARTPTS,adelay={int((CUT + G) * 1000)}:all=1[y];"
                    f"[x][y]amix=inputs=2:duration=longest:normalize=0,apad=whole_dur={END},atrim=0:{END}[o]",
                    "-map", "[o]", "-ar", "44100", "-ac", "1", a + "voice5_tl.wav"], check=True)
    with wave.open(a + "voice5_tl.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    hop = 44100 // FPS; env = np.nan_to_num(np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-9) if i * hop < len(x) else 0 for i in range(int(END * FPS) + 2)]))
    env = np.convolve(env / (env.max() + 1e-9), np.ones(3) / 3, "same")
    sfx.FX.update(thud=sfx.thud, tick=sfx.lock_tick, chime=sfx.FX["ding"])
    ev = [(0.0, "whooshD", .7), (0.25, "popB", .8), (0.3, "chime", .6), (3.1, "whoosh", .6), (3.3, "popB", .7), (3.4, "lock", .7),
          (7.6, "whooshS", .6)] + [(7.8 + 0.2 * i, "popS", .6) for i in range(6)] + [(11.6, "popB", .7), (14.75, "popB", .7), (14.8, "whooshS", .6), (CD0 + 3.0, "ding", .5)]
    ev += [(CD0 + k, "tick", .9) for k in range(10)] + [(CD1, "ding", .7)]
    ev += [(v(b_), "coin", .7) for a_, b_ in SYMT] + [(v(a_), "click", .6) for a_, b_ in SYMT]
    ev += [(v(23.82), "pop", .6), (v(24.64), "pop", .6), (v(25.48), "pop", .6), (v(26.18), "pop", .6), (v(26.95), "right", .9), (v(27.0), "lock", .8),
           (v(27.05), "rattle", .7), (v(27.3), "rumble", .9), (v(27.4), "thud", .6), (v(29.63), "ding", .7), (v(31.15), "popS", .6),
           (v(33.6), "whoosh", .6), (v(34.3), "coin", .9), (v(35.9), "whooshD", .7), (END - 0.6, "whoosh", .6)]
    sfx.build(ev, END, a + "sfx5.wav"); B.music(a + "music5.wav", END, CD0, CD1)
    return env

def pose_at(t):
    p = POSES[0]
    for q in POSES:
        if t >= q[0]: p = q
    return p

PRE = None
def frame(t, env):
    cam = track(CAM, t); base = B77
    op = ss((t - v(27.1)) / 1.4)
    if op > 0:                                   # the stone door slides up, dust and light
        base = B77.copy(); x0, y0, x1, y1 = [c * SB for c in DOOR]; reg = B77[y0:y1, x0:x1]; hh, ww = reg.shape[:2]
        yy, xx = np.mgrid[0:hh, 0:ww]; light = np.exp(-(((xx - ww / 2) / (ww * .6)) ** 2 + ((yy - hh * .6) / (hh * .6)) ** 2))[..., None]
        dd = np.clip(np.array([70, 55, 40], np.float32) + light * np.array([185, 175, 140], np.float32), 0, 255) + np.zeros_like(reg, np.float32)
        sh = int(hh * 0.92 * op); dd[:hh - sh] = reg[sh:].astype(np.float32); base[y0:y1, x0:x1] = dd.astype(np.uint8)
    sx = 6 * math.sin(t * 60) * fio(t, v(27.1), v(28.5), 0.2)
    fr = cam_frame(base, *cam, sx, 0)
    if PRE is not None: PRE(t, fr, cam)
    if t < 0.45: fr = cv2.addWeighted(fr, ss(t / 0.45), np.full_like(fr, 255), 1 - ss(t / 0.45), 0)
    # legend on the stone tablet
    for i in range(6):
        tp = 7.8 + 0.2 * i
        if t < tp: continue
        x, y = leg_pos(i); X, Y, k = w2s(cam, x, y); nm = LEG[i][0]
        j = LOCK.index(nm) if nm in LOCK else -1
        hl = j >= 0 and v(SYMT[j][0]) <= t < v(SYMT[j][1]) + 0.4
        blit(fr, LEGG[i] if hl else LEGS[i], X - 25 * k, Y, ob((t - tp) / 0.3) * k * 0.36 * (1 + 0.12 * hl))
    # the symbol lock (screen panel)
    if 3.3 <= t < v(28.4):
        n = sum(1 for a_, b_ in SYMT if t >= v(b_)); hl = next((j for j, (a_, b_) in enumerate(SYMT) if v(a_) <= t < v(b_) + 0.4), -1)
        if v(22.72) <= t: hl = next((j for j, tt in enumerate((23.82, 24.64, 25.48, 26.18)) if v(tt) <= t < v(tt) + 0.5), -1)
        st = t >= v(26.95)
        key = ("lockp", CODE[:n], hl, st)
        if key not in _sc: _sc[key] = npa(lock_panel(CODE[:n], hl, st))
        px, py = (W / 2 + 110, 560) if t < 7.4 else (1390, 600)
        blit(fr, _sc[key], px, py, ob((t - 3.3) / 0.35) * (1 + 0.06 * fio(t, v(26.95), v(27.3), 0.1)), fio(t, 3.3, v(28.4), 0.3))
    # glasses in the sand
    if t < v(33.6):
        X, Y, k = w2s(cam, 1062, 652); blit(fr, GL, X, Y, k * 50 / GL.shape[1] * (1 + 0.12 * fio(t, v(29.63), v(32.3), 0.15)), 1, rot=-14)
    if v(28.74) <= t < v(32.45):
        X, Y, k = w2s(cam, 1062, 652); a2 = fio(t, v(28.74), v(32.45), 0.3)
        m = np.full((H // 4, W // 4), 1.0 - 0.6 * a2, np.float32); cv2.circle(m, (int(X / 4), int(Y / 4)), int(36 * k / 4), 1.0, -1, cv2.LINE_AA)
        fr[:] = (fr * cv2.resize(cv2.GaussianBlur(m, (0, 0), 6), (W, H))[..., None]).astype(np.uint8)
        cv2.circle(fr, (int(X), int(Y)), int(34 * k), (255, 220, 70), max(4, int(1.4 * k)), cv2.LINE_AA)
    if v(33.6) <= t < v(34.3):
        u = ss((t - v(33.6)) / 0.7); X0, Y0, k = w2s(track(CAM, v(33.6)), 1062, 652); ex, ey = B.ev_slot(4)
        blit(fr, GL, X0 + (ex - X0) * u, Y0 + (ey - Y0) * u - 240 * math.sin(math.pi * u), (k * 50 / GL.shape[1]) * (1 - u) + 0.25 * u + 0.3 * math.sin(math.pi * u), 1, rot=-14 + 300 * u)
    bar = BAR_A if t < v(34.3) else BAR_B
    if t >= v(35.9): bar = BAR_C
    blit(fr, bar, W / 2, 65, 1 + 0.03 * fio(t, v(34.3), v(34.6), 0.1))
    if 0.2 <= t < 2.9:
        a = fio(t, 0.2, 2.9, 0.25); s = ob((t - 0.2) / 0.4)
        blit(fr, sprite("b5a", lambda: fancy("القاعة 5", 120)), W / 2, 400, s, a)
        blit(fr, sprite("b5b", lambda: panel_txt("قاعةُ الفراعنة", 80)), W / 2, 560, s, a)
    A.padlock(fr, t, v(26.95), v(28.1), 1500, 470, True)
    if 14.75 <= t < CD1 + 0.4:
        k10 = 10 if t < CD0 else max(0, 10 - (t - CD0)); n = math.ceil(k10) if t >= CD0 else 10; key = ("sw", n, round(k10 * 4) / 4)
        if key not in _sc: _sc[key] = npa(stopwatch(n, round(k10 * 4) / 4))
        ph = (t - CD0) % 1 if t >= CD0 else 0
        blit(fr, _sc[key], 1390, 300, ob((t - 14.75) / 0.35) * (1 + 0.07 * (1 - ss(ph * 3))), fio(t, 14.75, CD1 + 0.4, 0.2), rot=5 * math.sin(t * 25) if k10 < 3.5 else 0)
    pt, pn = pose_at(t); spr = sprite(("tops", pn), lambda: tops(pn))
    e = env[min(len(env) - 1, int(t * FPS))]; bob = -14 * e * abs(math.sin(t * 9)); pop = ob((t - pt) / 0.3)
    small = 7.4 <= t < v(26.9); hs = 0.78 if small else 1.0; xs = 140 if small else 230
    if t < v(37.4): blit(fr, spr, xs, H - spr.shape[0] * hs * (0.92 + 0.08 * pop) / 2 + 30 + bob, hs * (0.92 + 0.08 * pop))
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
        for s in sys.argv[1:]: cv2.imwrite(f"/tmp/s_{s}.jpg", cv2.cvtColor(frame(float(s), env), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 80])
        sys.exit()
    a = M + "audio/"; out = M + "out/Museum_Hall5.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", a + "voice5_tl.wav", "-i", a + "sfx5.wav", "-i", a + "music5.wav", "-filter_complex",
                          "[1]volume=1.0[v];[2]volume=0.8[s];[3]volume=0.55[m];[v][s][m]amix=inputs=3:normalize=0,alimiter=limit=0.95[au]",
                          "-map", "0:v", "-map", "[au]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-maxrate", "6M", "-bufsize", "12M",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "160k", "-shortest", out], stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(int(END * FPS)): p.stdin.write(frame(i / FPS, env).tobytes())
    p.stdin.close(); p.wait(); print("done", out, round(time.time() - t0, 1))
