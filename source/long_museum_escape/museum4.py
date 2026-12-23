# «اهرب من المتحف!» — hall 4: guard room (who is lying? the guard: screens were off in the power cut)
import sys, math, subprocess, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/home/claude/museum")
import museum1 as A
import museum2 as B
import museum3 as C
from museum1 import (W, H, FPS, K, M, WHITE, GOLD, RED, GREEN, cl, ss, ob, fio, with_shadow, txt, panel_txt, fancy, npa,
                     sprite, blit, load, cam_frame, w2s, track, tops, stopwatch, confetti, SB, _sc)
import sfx

CUT = 26.8; G = 10.3
def v(x): return x if x < CUT else x + G
CD0 = 26.8; CD1 = CD0 + 10
END = v(48.04) + 1.2
B76 = load("B76")
DOOR = (1183, 62, 1336, 592)

def char(name, h=600, dark=False):
    im = Image.open(M + f"cut/{name}.png").convert("RGBA"); im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    if dark:
        a = np.array(im).astype(np.float32); a[..., :3] *= np.array([0.5, 0.52, 0.65]); im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    return with_shadow(im, 10, 10, 0.35, 24)
CH = {n: sprite(("ch", n), char(n)) for n in ("guard_a", "guard_b", "cleaner", "guide")}
CHD = {n: sprite(("chd", n), char(n, dark=True)) for n in ("guard_a", "guard_b", "cleaner", "guide")}
POS = {"guard": (650, 330), "cleaner": (1090, 260), "guide": (1520, 330)}          # x, bubble y
BUB = {"guard": "كنتُ أراقبُ الكاميرات!", "cleaner": "كنتُ أمسحُ قاعةَ الديناصورات", "guide": "كنتُ أرتّبُ كتبَ المكتبة"}
SPEAK = {"guard": (6.81, 12.3), "cleaner": (12.49, 19.1), "guide": (19.25, 22.5)}
def bubble(text, col=(255, 255, 255, 245), tcol=(22, 36, 84, 255)):
    t = txt(text, 44, tcol, stroke=0, shadow=False); w, h = t.width + 40, t.height + 16; S = 2
    im = Image.new("RGBA", ((w) * S, (h + 34) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=h * S // 2, fill=col, outline=(255, 210, 90, 255), width=4 * S)
    d.polygon([(w * S * .45, (h - 3) * S), (w * S * .58, (h - 3) * S), (w * S * .5, (h + 30) * S)], fill=col)
    im = im.resize((w, h + 34), Image.LANCZOS); im.alpha_composite(t, ((w - t.width) // 2, (h - t.height) // 2 + 2))
    return with_shadow(im, 5, 7, 0.35, 14)
BUBS = {n: sprite(("bub", n), bubble(t)) for n, t in BUB.items()}
def keyring(R=150):
    im = Image.new("RGBA", (R * 3, R * 3), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = R * 1.5
    d.ellipse((c - R * .45, c - R * .95, c + R * .45, c - R * .05), outline=(150, 105, 30, 255), width=14)
    d.ellipse((c - R * .45, c - R * .95, c + R * .45, c - R * .05), outline=(245, 200, 80, 255), width=8)
    k = B.key_img(int(R * 1.5))
    for ang in (-60, -90, -120):
        kk = k.rotate(ang, Image.BICUBIC, expand=True); im.alpha_composite(kk, (int(c - kk.width / 2 + math.cos(math.radians(-ang)) * R * .7), int(c - R * .1 - kk.height / 2 + R * .7 * math.sin(math.radians(-ang)))))
    return with_shadow(im.crop(im.getbbox()), 6, 8, 0.4, 16)
KR = sprite("keyring", keyring())
def zzz():
    f = ImageFont.truetype(K + "fonts/Omnes-black.ttf", 90); im = Image.new("RGBA", (330, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, (x, y, s) in enumerate(((10, 110, 60), (110, 60, 80), (220, 0, 100))):
        d.text((x, y), "Z", font=ImageFont.truetype(K + "fonts/Omnes-black.ttf", s), fill=(255, 255, 255, 255), stroke_width=6, stroke_fill=(22, 36, 84, 255))
    return im
ZZZ = sprite("zzz", zzz()); ICX = C.ICX; ICK = C.ICK
def bar4(done, cur, ev):
    im = C.bar3(done, cur, min(ev, 3))
    if ev >= 4: kr = keyring(60).resize((58, 58), Image.LANCZOS); im.alpha_composite(kr, (30 + 36 + 252 + 33 - 29, 18 + 48 - 29))
    return im
BAR_A = sprite("bar4a", bar4([1, 2, 3], 4, 3)); BAR_B = sprite("bar4b", bar4([1, 2, 3], 4, 4)); BAR_C = sprite("bar4c", bar4([1, 2, 3, 4], 5, 4))

WIDE = (688, 384, 1376)
CAM = [(0.0, 688, 400, 1200), (2.9, *WIDE), (v(29.2), *WIDE), (v(30.2), 850, 220, 640), (v(34.7), 850, 220, 620), (v(35.5), *WIDE),
       (v(45.9), *WIDE), (v(46.8), 1260, 330, 520), (v(48.04) + 1.2, 1260, 330, 300)]
POSES = [(0.0, "T12"), (2.97, "T20"), (6.81, "T27"), (22.65, "T13"), (25.21, "T28"), (v(27.09), "T10"), (v(29.36), "T20"),
         (v(34.94), "T29"), (v(41.2), "T22"), (v(44.37), "T14"), (v(46.01), "T08")]
CAPS = [(2.97, 6.6, "وقتَ انقطاعِ الكهرباء… كان في المتحفِ 3 موظفين", "cap"),
        (6.81, 12.3, "الحارس: «كنتُ أراقبُ الكاميراتِ طوالَ الوقت… ولم أرَ شيئاً!»", "cap"),
        (12.49, 19.1, "عاملةُ التنظيف: «كنتُ أمسحُ قاعةَ الديناصورات… على ضوءِ مصباحي»", "cap"),
        (19.25, 22.5, "المرشد: «كنتُ في المكتبة… أرتّبُ الكتبَ على ضوءِ شمعة»", "cap"),
        (22.65, CD0 + 3.0, "واحدٌ منهم يكذب… مَن هو؟", "cap"), (CD0 + 3.0, CD1, "تلميح: تذكّرْ… الكهرباءُ كانت مقطوعة!", "hint"),
        (25.21, CD0 + 1.4, "معك 10 ثوانٍ!", "gold"),
        (v(27.09), v(29.2), "الكاذبُ هو… الحارس!", "cap"), (v(29.36), v(32.85), "الكهرباءُ كانت مقطوعة… فالشاشاتُ كانت مطفأة!", "cap"),
        (v(32.97), v(34.8), "فكيف كان يراقبُ الكاميرات؟", "cap"), (v(34.94), v(37.1), "اعترفَ الحارس: «كنتُ نائماً…»", "cap"),
        (v(37.24), v(41.0), "«لكنّي سمعتُ صوتَ مفاتيحَ كثيرة… والأبوابُ تُفتح!»", "cap"),
        (v(41.2), v(44.2), "إذاً… السارقُ يملكُ المفاتيحَ الرئيسية!", "cap"), (v(44.37), v(45.85), "هذا دليلُنا الرابع!", "cap"),
        (v(46.01), END - 0.5, "هيّا… إلى القاعةِ الخامسة!", "big")]

def build_audio():
    a = M + "audio/"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a + "voice4.mp3", "-filter_complex",
                    f"[0]atrim=0:{CUT},asetpts=PTS-STARTPTS[x];[0]atrim={CUT},asetpts=PTS-STARTPTS,adelay={int((CUT + G) * 1000)}:all=1[y];"
                    f"[x][y]amix=inputs=2:duration=longest:normalize=0,apad=whole_dur={END},atrim=0:{END}[o]",
                    "-map", "[o]", "-ar", "44100", "-ac", "1", a + "voice4_tl.wav"], check=True)
    with wave.open(a + "voice4_tl.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    hop = 44100 // FPS; env = np.nan_to_num(np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-9) if i * hop < len(x) else 0 for i in range(int(END * FPS) + 2)]))
    env = np.convolve(env / (env.max() + 1e-9), np.ones(3) / 3, "same")
    sfx.FX.update(thud=sfx.thud, tick=sfx.lock_tick, chime=sfx.FX["ding"])
    ev = [(0.0, "whooshD", .7), (0.25, "popB", .8), (0.3, "chime", .6), (3.0, "whooshS", .5), (3.3, "popS", .6), (3.6, "popS", .6), (3.9, "popS", .6)]
    ev += [(6.85, "popB", .6), (12.5, "popB", .6), (19.3, "popB", .6), (22.7, "drum", .7), (25.25, "popB", .7), (25.3, "whooshS", .6), (CD0 + 3.0, "ding", .5)]
    ev += [(CD0 + k, "tick", .9) for k in range(10)] + [(CD1, "ding", .7)]
    ev += [(v(28.32), "wrong", .9), (v(28.35), "drum", .8), (v(29.4), "whooshS", .6), (v(31.2), "click", .8), (v(32.97), "boing", .5),
           (v(34.94), "boing", .7), (v(36.22), "popS", .6), (v(37.3), "rattle", .9), (v(37.9), "rattle", .7), (v(39.75), "rumble", .6),
           (v(41.2), "popB", .7), (v(41.25), "chime", .6), (v(44.0), "whoosh", .6), (v(44.6), "coin", .9), (v(46.05), "lock", .8), (v(46.07), "rattle", .7),
           (v(46.1), "popB", .7), (v(46.3), "rise", .6), (END - 0.6, "whoosh", .6)]
    sfx.build(ev, END, a + "sfx4.wav"); B.music(a + "music4.wav", END, CD0, CD1)
    return env

def pose_at(t):
    p = POSES[0]
    for q in POSES:
        if t >= q[0]: p = q
    return p

def frame(t, env):
    cam = track(CAM, t); base = B76
    op = ss((t - v(46.1)) / 0.9)
    if op > 0:
        base = B76.copy(); x0, y0, x1, y1 = [c * SB for c in DOOR]; reg = B76[y0:y1, x0:x1].astype(np.float32); hh, ww = reg.shape[:2]
        yy, xx = np.mgrid[0:hh, 0:ww]; light = np.exp(-(((xx - ww / 2) / (ww * .5)) ** 2 + ((yy - hh * .55) / (hh * .55)) ** 2))[..., None]
        dd = np.zeros_like(reg) + np.clip(np.array([70, 60, 50], np.float32) + light * np.array([185, 180, 150], np.float32), 0, 255)
        nw = max(2, int(ww * (1 - 0.8 * op))); dd[:, ww - nw:] = cv2.resize(B76[y0:y1, x0:x1], (nw, hh)).astype(np.float32) * (1 - 0.4 * op)
        base[y0:y1, x0:x1] = dd.astype(np.uint8)
    fr = cam_frame(base, *cam)
    if t < 0.45: fr = cv2.addWeighted(fr, ss(t / 0.45), np.full_like(fr, 255), 1 - ss(t / 0.45), 0)
    # black screens: red ✗ on them while «الشاشات مطفأة»
    if v(31.13) <= t < v(34.8):
        for sx_, sy_ in ((705, 125), (850, 120), (990, 115), (705, 230), (855, 230), (995, 230)):
            X, Y, k = w2s(cam, sx_, sy_); ti = v(31.2) + 0.12 * ((sx_ // 140) % 3 + (sy_ > 180) * 3)
            if t >= ti: blit(fr, ICX, X, Y, 1.6 * k / 3.0 * ob((t - ti) / 0.3))
    # the three staff (hidden while the camera is on the screens)
    ca = 1 - fio(t, v(29.9), v(35.0), 0.4)
    if t >= 3.2 and ca > 0.01 and t < v(45.95):
        for j, nm in enumerate(("guard", "cleaner", "guide")):
            tp = 3.3 + 0.3 * j
            if t < tp: continue
            spr_n = "guard_b" if (nm == "guard" and t >= v(34.94)) else ("guard_a" if nm == "guard" else nm)
            sp = SPEAK[nm]; speaking = sp[0] <= t < sp[1]
            anyone = any(a_ <= t < b_ for a_, b_ in SPEAK.values())
            dim = (anyone and not speaking) or (v(28.32) <= t and nm != "guard")
            x = POS[nm][0]; s = ob((t - tp) / 0.35) * (1.05 if speaking or (nm == "guard" and t >= v(28.32)) else 1.0)
            spr = CHD[spr_n] if dim else CH[spr_n]
            bob = -8 * abs(math.sin(t * 8)) if speaking else 0
            blit(fr, spr, x, H - spr.shape[0] * s / 2 + 40 + bob, s, ca)
            if t >= sp[0] and t < CD1 and (speaking or t >= 22.6):
                blit(fr, BUBS[nm], x, POS[nm][1] + 40, ob((t - (sp[0] if speaking else 22.6)) / 0.3) * (0.92 if not speaking else 1.0), ca)
        if v(28.32) <= t < v(34.9):
            gx = POS["guard"][0]; rr = int(300 * (1 + 0.15 * (1 - ob((t - v(28.32)) / 0.35))))
            cv2.ellipse(fr, (gx, 760), (int(rr * 0.72), rr), 0, 0, 360, (235, 70, 70), 8, cv2.LINE_AA)
            blit(fr, ICX, gx + 170, 520, 0.9 * ob((t - v(28.4)) / 0.3), ca)
        if v(36.22) <= t < v(37.3): blit(fr, ZZZ, POS["guard"][0] + 180, 380 - 30 * math.sin(t * 3), ob((t - v(36.22)) / 0.3), fio(t, v(36.22), v(37.3), 0.15))
    # the keyring («صوت مفاتيح»), then it flies to evidence slot 4
    if v(37.24) <= t < v(44.37) + 0.7:
        u = ss((t - v(44.37)) / 0.7) if t >= v(44.37) else 0; ex, ey = B.ev_slot(3)
        X = W / 2 + 120 + (ex - W / 2 - 120) * u; Y = 560 + (ey - 560) * u - 260 * math.sin(math.pi * u)
        shake = 10 * math.sin(t * 40) * fio(t, v(37.24), v(39.7), 0.1)
        blit(fr, KR, X + shake, Y, (1.4 * ob((t - v(37.24)) / 0.35)) * (1 - 0.8 * u), 1, rot=12 * math.sin(t * 30) * fio(t, v(37.24), v(39.7), 0.1) + 300 * u)
        if t < v(39.7):
            for j in range(3):
                ph = (t * 2.2 + j / 3) % 1; cv2.ellipse(fr, (int(W / 2 + 120), 560), (int(170 + 120 * ph), int(130 + 90 * ph)), 0, -50, 50, (255, 230, 120), 5, cv2.LINE_AA)
    bar = BAR_A if t < v(45.07) else BAR_B
    if t >= v(46.1): bar = BAR_C
    blit(fr, bar, W / 2, 65, 1 + 0.03 * fio(t, v(45.07), v(45.4), 0.1))
    if 0.2 <= t < 2.9:
        a = fio(t, 0.2, 2.9, 0.25); s = ob((t - 0.2) / 0.4)
        blit(fr, sprite("b4a", lambda: fancy("القاعة 4", 120)), W / 2, 400, s, a)
        blit(fr, sprite("b4b", lambda: panel_txt("غرفةُ الحارس", 80)), W / 2, 560, s, a)
    A.padlock(fr, t, v(46.05), v(47.2), 1150, 560, True)
    if 25.25 <= t < CD1 + 0.4:
        k10 = 10 if t < CD0 else max(0, 10 - (t - CD0)); n = math.ceil(k10) if t >= CD0 else 10; key = ("sw", n, round(k10 * 4) / 4)
        if key not in _sc: _sc[key] = npa(stopwatch(n, round(k10 * 4) / 4))
        ph = (t - CD0) % 1 if t >= CD0 else 0
        blit(fr, _sc[key], 205, 430, ob((t - 25.25) / 0.35) * (1 + 0.07 * (1 - ss(ph * 3))), fio(t, 25.25, CD1 + 0.4, 0.2), rot=5 * math.sin(t * 25) if k10 < 3.5 else 0)
    pt, pn = pose_at(t); spr = sprite(("tops", pn), lambda: tops(pn))
    e = env[min(len(env) - 1, int(t * FPS))]; bob = -14 * e * abs(math.sin(t * 9)); pop = ob((t - pt) / 0.3)
    small = 22.65 <= t < v(27.09) or t >= 3.2; hs = 0.78 if small else 1.0; xs = 165 if small else 230
    if t < v(47.6): blit(fr, spr, xs, H - spr.shape[0] * hs * (0.92 + 0.08 * pop) / 2 + 30 + bob, hs * (0.92 + 0.08 * pop))
    for t0, t1, text, kind in CAPS:
        if t0 <= t < t1:
            if kind == "hint":
                blit(fr, sprite(("hint", text), lambda: panel_txt(text, 56, GOLD, bg=(60, 30, 90, 225))), W / 2, 1000, ob((t - t0) / 0.35) * (1 + 0.03 * math.sin(t * 6)), fio(t, t0, t1, 0.2)); continue
            s = ob((t - t0) / 0.35) if kind != "cap" else 0.9 + 0.1 * ob((t - t0) / 0.3)
            blit(fr, sprite(("cap", text, kind), lambda: A.cap_sprite(text, kind) if kind != "cap" else panel_txt(text, 50)), W / 2, A.CAP_Y[kind], s, fio(t, t0, t1, 0.2))
    if t > END - 0.5: fr = cv2.addWeighted(fr, cl((END - t) / 0.5), np.full_like(fr, 255), 1 - cl((END - t) / 0.5), 0)
    return fr

if __name__ == "__main__":
    import time
    env = build_audio()
    if len(sys.argv) > 1:
        for s in sys.argv[1:]: cv2.imwrite(f"/tmp/r_{s}.jpg", cv2.cvtColor(frame(float(s), env), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 80])
        sys.exit()
    a = M + "audio/"; out = M + "out/Museum_Hall4.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", a + "voice4_tl.wav", "-i", a + "sfx4.wav", "-i", a + "music4.wav", "-filter_complex",
                          "[1]volume=1.0[v];[2]volume=0.8[s];[3]volume=0.55[m];[v][s][m]amix=inputs=3:normalize=0,alimiter=limit=0.95[au]",
                          "-map", "0:v", "-map", "[au]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-maxrate", "6M", "-bufsize", "12M",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "160k", "-shortest", out], stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(int(END * FPS)): p.stdin.write(frame(i / FPS, env).tobytes())
    p.stdin.close(); p.wait(); print("done", out, round(time.time() - t0, 1))
