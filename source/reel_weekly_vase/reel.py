import os, sys, math, functools, subprocess, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/home/claude/kit_short/tools"); import sfx

D = "/home/claude/reelw/"
W, H, FPS, END = 1080, 1920, 30, 33.2
FAR = "/home/claude/kit_short/fonts/BalooBhaijaan2-ExtraBold.ttf"
EMO = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
WHITE, NAVY, YEL, RED = (255, 255, 255, 255), (30, 42, 90, 255), (255, 214, 40, 255), (240, 60, 60, 255)

def cl(x): return max(0.0, min(1.0, x))
def ss(x): x = cl(x); return x * x * (3 - 2 * x)
def ob(x):
    x = cl(x); return 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2

@functools.lru_cache(None)
def shot(n): return cv2.imread(D + n + ".png")

@functools.lru_cache(None)
def txt(text, size, fill=WHITE, stroke=NAVY, sw=None):
    f = ImageFont.truetype(FAR, size, layout_engine=ImageFont.Layout.RAQM)
    sw = int(size * 0.1) if sw is None else sw
    bb = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textbbox((0, 0), text, font=f, stroke_width=sw, direction="rtl", language="ar")
    im = Image.new("RGBA", (bb[2] - bb[0] + 24, bb[3] - bb[1] + 24), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((12 - bb[0], 12 - bb[1]), text, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke, direction="rtl", language="ar")
    return np.ascontiguousarray(np.array(im)[..., [2, 1, 0, 3]])

@functools.lru_cache(None)
def emo(ch, px):
    f = ImageFont.truetype(EMO, 109)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0)); ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
    a = np.array(im); ys, xs = np.where(a[..., 3] > 0); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    s = px / a.shape[0]; a = cv2.resize(a, (int(a.shape[1] * s), px), interpolation=cv2.INTER_AREA)
    return np.ascontiguousarray(a[..., [2, 1, 0, 3]])

@functools.lru_cache(None)
def logo(wd):
    im = cv2.imread("/home/claude/kite/in/logo_col.png", cv2.IMREAD_UNCHANGED)
    return cv2.resize(im, (wd, int(im.shape[0] * wd / im.shape[1])), interpolation=cv2.INTER_AREA)

def blit(fr, spr, cx, cy, sc=1.0, alpha=1.0, rot=0.0):
    if sc != 1.0 or rot:
        h, w = spr.shape[:2]; nw, nh = max(2, int(w * sc)), max(2, int(h * sc))
        spr = cv2.resize(spr, (nw, nh), interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR)
        if rot:
            M = cv2.getRotationMatrix2D((nw / 2, nh / 2), rot, 1.0); spr = cv2.warpAffine(spr, M, (nw, nh), borderValue=(0, 0, 0, 0))
    h, w = spr.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if X0 >= X1 or Y0 >= Y1: return
    s = spr[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; a = s[..., 3:4].astype(np.float32) / 255 * alpha
    roi = fr[Y0:Y1, X0:X1]; roi[:] = (roi * (1 - a) + s[..., :3] * a).astype(np.uint8)

def cam(img, cx, cy, z):
    M = np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def dim(fr, a): fr[:] = (fr * (1 - a)).astype(np.uint8)

def band(fr, y, h, a=0.55):
    roi = fr[int(y - h / 2):int(y + h / 2)]; roi[:] = (roi * (1 - a) + np.array([60, 30, 20]) * a).astype(np.uint8)

def pop_txt(fr, t, t0, text, y, col=WHITE, size=90, dur=None):
    if t < t0: return
    a = cl((t - t0) / 0.12)
    if dur is not None: a *= cl((t0 + dur - t) / 0.2)
    blit(fr, txt(text, size, col), W / 2, y, 0.55 + 0.45 * ob((t - t0) / 0.35), a)

def ring(fr, cx, cy, r, t, t0, col=(40, 210, 255)):
    if t < t0: return
    u = ob((t - t0) / 0.35); rr = int(r * (0.6 + 0.4 * u) + 6 * math.sin(t * 6))
    cv2.circle(fr, (int(cx), int(cy)), rr, col, 14, cv2.LINE_AA)

def clue_badge(fr, t, t0, text, col):
    if t < t0: return
    u = ob((t - t0) / 0.3); sp = txt(text, 78, WHITE, NAVY)
    bw, bh = sp.shape[1] + 50, sp.shape[0] + 10
    x0, y0 = W // 2 - bw // 2, 1080 - bh // 2
    ov = fr.copy(); cv2.rectangle(ov, (x0, y0), (x0 + bw, y0 + bh), col, -1, cv2.LINE_AA)
    cv2.rectangle(ov, (x0, y0), (x0 + bw, y0 + bh), (90, 42, 30), 6, cv2.LINE_AA)
    a = cl((t - t0) / 0.12); fr[:] = cv2.addWeighted(ov, a, fr, 1 - a, 0)
    blit(fr, sp, W / 2, 1080, 0.7 + 0.3 * u, a)

# token centres (px) from the captured layout (css px * 2.5)
TOK = {3: (210, 1604), 5: (430, 1604), 6: (650, 1604), 8: (870, 1604)}
SALON = (723, 655); KIDS = (346, 662)
BUB = (540, 1340)

def frame(t):
    if t < 3.36:                                      # hook
        fr = cam(shot("B"), W / 2, H / 2, 1.08 - 0.03 * t); dim(fr, 0.5)
        pop_txt(fr, t, 0.05, "أرسل هذا الفيديو...", 820, WHITE, 100)
        pop_txt(fr, t, 1.45, "لأذكى صديق لديك!", 980, YEL, 112)
        blit(fr, emo("🕵", 170), W / 2, 1210, 0.6 + 0.4 * ob((t - 1.9) / 0.4), cl((t - 1.9) / 0.15))
        return fr
    if t < 6.8:                                       # vase broken in salon
        u = ss((t - 3.36) / 1.2)
        fr = cam(shot("B"), W / 2 + (SALON[0] - W / 2) * u, H / 2 + (SALON[1] - H / 2) * u, 1.0 + 1.1 * u)
        sx, sy = W / 2 + (SALON[0] - (W / 2 + (SALON[0] - W / 2) * u)) * (1 + 0.55 * u), H / 2
        if t > 4.0:
                        blit(fr, emo("💥", 150), W / 2 + 110, H / 2 - 120, 0.5 + 0.5 * ob((t - 4.3) / 0.3), cl((t - 4.3) / 0.1))
        band(fr, 330, 210)
        pop_txt(fr, t, 3.4, "انكسرت مزهرية تيتا!", 330, YEL, 104)
        pop_txt(fr, t, 5.3, "في الصالون", 1460, WHITE, 96)
        return fr
    if t < 12.08:                                     # four suspects
        u = ss((t - 6.8) / 0.8)
        fr = cam(shot("B"), W / 2, H / 2 + (1560 - H / 2) * u, 1.0 + 0.2 * u)
        def tp(k):
            x, y = TOK[k]; z = 1.0 + 0.2 * u; cy = H / 2 + (1560 - H / 2) * u
            return W / 2 + (x - W / 2) * z, H / 2 + (y - cy) * z
        for k, t0 in ((6, 8.59), (5, 9.28), (8, 10.13), (3, 10.92)):
            x, y = tp(k); ring(fr, x, y, 125, t, t0)
        band(fr, 700, 200)
        pop_txt(fr, t, 6.85, "4 كانوا بالبيت", 700, WHITE, 104)
        return fr
    if t < 15.27:                                     # clue 1
        fr = cam(shot("C"), W / 2, H / 2, 1.0 + 0.02 * (t - 12.08))
        ring(fr, KIDS[0], KIDS[1], 0, t, 99)
        clue_badge(fr, t, 12.1, "الدليل 1", (60, 170, 70))
        return fr
    if t < 19.21:                                     # clue 2
        fr = cam(shot("D"), W / 2, H / 2, 1.0 + 0.02 * (t - 15.27))
        clue_badge(fr, t, 15.3, "الدليل 2", (60, 170, 70))
        return fr
    if t < 22.65:                                     # clue 3 locked
        fr = cam(shot("E"), W / 2, H / 2, 1.0); dim(fr, 0.45)
        sh = 10 * math.sin(t * 40) * cl((21.0 - t) / 0.4) * (t > 20.6)
        blit(fr, emo("🔒", 300), W / 2 + sh, 760, 0.5 + 0.5 * ob((t - 19.25) / 0.35), cl((t - 19.25) / 0.12))
        clue_badge(fr, t, 19.3, "الدليل 3 ؟", (40, 60, 230))
        pop_txt(fr, t, 20.95, "بيكشف كل شي!", 1290, YEL, 104)
        return fr
    if t < 26.55:                                     # weekly case in the app
        u = ss((t - 22.65) / 0.6)
        fr = cam(shot("A"), W / 2, H / 2 + 120 * u, 1.0 + 0.18 * u)
        blit(fr, logo(520), W / 2, 230, 0.6 + 0.4 * ob((t - 24.4) / 0.4), cl((t - 24.4) / 0.15))
        band(fr, 1750, 170)
        pop_txt(fr, t, 22.7, "⭐ قضية الأسبوع", 1750, YEL, 96, dur=1.75)
        pop_txt(fr, t, 24.5, "بتطبيق ألغاز توبس", 1750, WHITE, 96)
        return fr
    fr = cam(shot("B"), W / 2, 1450, 1.12); dim(fr, 0.25)   # question + CTA
    for k in TOK:
        x, y = TOK[k]; x2, y2 = W / 2 + (x - W / 2) * 1.12, H / 2 + (y - 1450) * 1.12
        ring(fr, x2, y2, 120, t, 26.6 + 0.12 * list(TOK).index(k), (40, 200, 255))
    band(fr, 560, 230)
    pop_txt(fr, t, 26.6, "مين كسر المزهرية؟", 560, YEL, 112)
    if t > 28.1:
        band(fr, 820, 160)
        pop_txt(fr, t, 28.15, "اكتب توقّعك بالتعليقات", 820, WHITE, 84)
        blit(fr, emo("👇", 120), W / 2, 960, 1.0 + 0.08 * math.sin(t * 10), cl((t - 28.15) / 0.15))
    if t > 30.0:
        band(fr, 1420, 150)
        pop_txt(fr, t, 30.05, "والحل بالتطبيق، الرابط بالبايو", 1420, YEL, 76)
    if t > 32.2:
        a = cl((t - 32.2) / 0.5); dim(fr, 0.85 * a); blit(fr, logo(600), W / 2, H / 2, 0.7 + 0.3 * ob((t - 32.2) / 0.4), a)
    return fr

def audio():
    ev = [(0.05, "whooshS", .7), (1.45, "pop", .8), (1.9, "popB", .7), (3.36, "whoosh", .7), (4.0, "drum", 1.0), (4.3, "rattle", .8), (5.3, "pop", .6),
          (6.8, "whooshD", .6), (6.85, "popB", .7)] + [(x, "popS", .8) for x in (8.59, 9.28, 10.13, 10.92)]
    ev += [(12.08, "whooshS", .6), (12.1, "ding", .6), (15.27, "whooshS", .6), (15.3, "ding", .6), (19.21, "lock", .9), (19.25, "wrong", .5), (20.6, "rattle", .6),
           (22.65, "whoosh", .7), (22.7, "coin", .8), (24.4, "popB", .8), (24.45, "right", .6), (26.55, "whooshD", .7), (26.6, "drum", .8), (28.15, "pop", .7), (30.05, "coin", .7), (32.2, "ding", .7)]
    sfx.build(ev, END, D + "out/sfx.wav")
    SR = sfx.SR; n = int(SR * END); mus = np.zeros(n); beat = 60 / 100
    def add(i, x, g):
        if 0 <= i < n: s = x[:n - i]; mus[i:i + len(s)] += g * s
    def pluck(f, d=0.4):
        L = int(SR * d); u = np.arange(L) / SR; return (np.sin(2 * np.pi * f * u) + 0.3 * np.sin(4 * np.pi * f * u)) * np.exp(-u / 0.14) * np.minimum(1, u / 0.003)
    def mar(f, d=0.5):
        L = int(SR * d); u = np.arange(L) / SR; return (np.sin(2 * np.pi * f * u) + 0.2 * np.sin(2 * np.pi * 4 * f * u) * np.exp(-u / 0.03)) * np.exp(-u / 0.25)
    sc = [261.63, 293.66, 329.63, 392.0, 440.0, 523.25]; pat = [0, 2, 4, 2, 3, 1, 4, 5]; bass = [130.81, 110.0, 87.31, 98.0]
    for b in range(int(END / beat) + 1):
        t = b * beat; i = int(t * SR); lvl = 0.55 if 19.2 < t < 22.6 else 1.0
        add(i, pluck(sc[pat[b % 8]]), 0.05 * lvl)
        if b % 2 == 0: add(i, mar(bass[(b // 4) % 4], 0.9), 0.07 * lvl)
        if b % 4 == 2: add(int((t + beat / 2) * SR), pluck(sc[pat[(b + 3) % 8]] * 2, 0.2), 0.025)
    mus *= np.clip((END - np.arange(n) / SR) / 1.0, 0, 1)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", D + "voice.mp3", "-ac", "1", "-ar", str(SR), D + "out/voice.wav"], check=True)
    rd = lambda p: np.frombuffer(wave.open(p).readframes(10 ** 9), np.int16).astype(np.float32) / 32768
    v = rd(D + "out/voice.wav"); s = rd(D + "out/sfx.wav")
    vv = np.zeros(n); vv[:min(n, len(v))] = v[:n]; ss_ = np.zeros(n); ss_[:min(n, len(s))] = s[:n]
    g = min(1.6, 0.9 / (np.abs(vv).max() + 1e-9))
    mix = vv * g + ss_ * 0.45 + mus
    mix = mix / max(1.0, np.abs(mix).max() / 0.97)
    with wave.open(D + "out/mix.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())

CUTS = [0, 3.36, 6.8, 12.08, 15.27, 19.21, 22.65, 26.55, END]
def render(k):
    t0, t1 = CUTS[k], CUTS[k + 1]; out = D + "out/s%d.mp4" % k; tmp = D + "out/_s%d.mp4" % k
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(int(round(t0 * FPS)), int(round(t1 * FPS))): p.stdin.write(np.ascontiguousarray(frame(i / FPS)).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)

if __name__ == "__main__":
    if sys.argv[1] == "still":
        for t in map(float, sys.argv[2:]): cv2.imwrite(D + "out/st_%05.2f.jpg" % t, frame(t), [cv2.IMWRITE_JPEG_QUALITY, 85])
    elif sys.argv[1] == "seg": render(int(sys.argv[2]))
    elif sys.argv[1] == "audio": audio()
