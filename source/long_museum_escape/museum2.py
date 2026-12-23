# «اهرب من المتحف!» — hall 2: dinosaurs (eagle eye: find the key). Reuses hall-1 helpers.
import sys, math, subprocess, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, "/home/claude/museum")
import museum1 as A
from museum1 import (W, H, FPS, K, M, WHITE, GOLD, RED, GREEN, cl, ss, ob, fio, with_shadow, txt, panel_txt, fancy, tile_img, npa,
                     sprite, blit, load, cam_frame, w2s, track, tops, stopwatch, button_img, sparkle, confetti, SB, _sc)
import sfx

CUT = 18.0; G = 10.3
def v(x): return x if x < CUT else x + G
CD0 = 18.0; CD1 = CD0 + 10
END = v(33.41) + 1.3
B73 = load("B73")
KEY_W = (684, 272); KEY_ROT = 62; FOOT_W = (806, 490)
DOOR = (1172, 212, 1312, 548)

# ---------------- drawn props ----------------
def key_img(L=300, col=(196, 152, 82), dark=(92, 62, 30)):
    S = 2; w, h = L * S, int(L * 0.42) * S; im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    o = 10; r = h * 0.48; cx, cy = o + r, o + h / 2; lw = max(2, int(h * 0.07))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col, outline=dark, width=lw)
    d.ellipse((cx - r * .45, cy - r * .45, cx + r * .45, cy + r * .45), fill=(0, 0, 0, 0), outline=dark, width=lw)
    sh = h * 0.16; d.rectangle((cx + r * .9, cy - sh, o + w - h * 0.05, cy + sh), fill=col, outline=dark, width=lw)
    for k, tw in enumerate((0.16, 0.24)):
        x0 = o + w - h * (0.32 + 0.42 * k); d.rectangle((x0, cy + sh - lw, x0 + h * tw, cy + sh + h * 0.26), fill=col, outline=dark, width=lw)
    d.line((cx - r * .55, cy - r * .62, cx - r * .1, cy - r * .85), fill=(255, 235, 170, 255), width=lw)
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)
def sole_img(kind, L=260):
    """top-down shoe print; formal = smooth sole + separate heel, sneaker = zig-zag treads"""
    S = 3; w, h = int(L * 0.42) * S, L * S; im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = 10
    if kind == "formal":
        col = (24, 24, 32, 255)
        d.ellipse((o, o, o + w, o + h * 0.58), fill=col); d.rectangle((o + w * 0.1, o + h * 0.3, o + w * 0.9, o + h * 0.6), fill=col)
        d.rounded_rectangle((o + w * 0.12, o + h * 0.7, o + w * 0.88, o + h), radius=int(w * 0.3), fill=col)
        d.arc((o + w * 0.18, o + h * 0.05, o + w * 0.7, o + h * 0.45), 200, 260, fill=(150, 160, 200, 255), width=5 * S)
        d.arc((o + w * 0.25, o + h * 0.72, o + w * 0.6, o + h * 0.95), 200, 260, fill=(150, 160, 200, 255), width=4 * S)
    else:
        col = (110, 115, 125, 255)
        d.rounded_rectangle((o, o, o + w, o + h), radius=int(w * 0.48), fill=col)
        for k in range(1, 11):
            y = o + h * k / 11.5
            pts = [(o + w * (j / 6), y + (8 * S if j % 2 else -8 * S)) for j in range(7)]
            d.line(pts, fill=(60, 62, 70, 255), width=5 * S)
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)
def foot_world():
    """the print as it lies on the platform (squashed, a little shine)"""
    im = sole_img("formal", 200).rotate(-78, Image.BICUBIC, expand=True)
    return im.resize((im.width, int(im.height * 0.55)), Image.LANCZOS)
def card(kind, ok):
    S = 2; w, h = 300, 360; c = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=36 * S, fill=(255, 255, 255, 245), outline=(80, 200, 110, 255) if ok else (235, 80, 80, 255), width=7 * S)
    c = c.resize((w, h), Image.LANCZOS); so = sole_img(kind, 250); c.alpha_composite(so, ((w - so.width) // 2, 40))
    ic = Image.open(K + ("short24/raw22/ic_check.png" if ok else "short21/raw22/ic_x.png")).convert("RGBA").resize((110, 110), Image.LANCZOS)
    c.alpha_composite(ic, (w - 100, h - 100)); return with_shadow(c, 8, 10, 0.4, 20)
def target_card():
    S = 2; w, h = 300, 190; c = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=30 * S, fill=(18, 30, 70, 225), outline=(255, 210, 90, 255), width=4 * S)
    c = c.resize((w, h), Image.LANCZOS); k = key_img(200); c.alpha_composite(k, ((w - k.width) // 2, 28))
    t = txt("ابحثْ عن هذا!", 44, GOLD, stroke=0, shadow=False); c.alpha_composite(t, ((w - t.width) // 2, h - t.height + 2))
    return with_shadow(c, 6, 8, 0.35, 18)
def bar2(done, cur, ev):
    im = Image.new("RGBA", (W, 130), (0, 0, 0, 0)); S = 2
    p = Image.new("RGBA", (860 * S, 96 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    d.rounded_rectangle((0, 0, 860 * S - 1, 96 * S - 1), radius=36 * S, fill=(18, 30, 70, 215), outline=(255, 210, 90, 230), width=3 * S)
    p = p.resize((860, 96), Image.LANCZOS)
    for i in range(10):
        n = i + 1; col = A.TILE_COL[i % 6] if (n in done or n == cur) else "grey"
        p.alpha_composite(tile_img(n, col, 66, n in done), (int(860 - 108 - i * 76), 14))
    im.alpha_composite(p, (W - 860 - 30, 18))
    q = Image.new("RGBA", (856 * S, 96 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(q)
    d.rounded_rectangle((0, 0, 856 * S - 1, 96 * S - 1), radius=48 * S, fill=(18, 30, 70, 215), outline=(255, 210, 90, 230), width=3 * S)
    for i in range(8):
        x0 = (36 + i * 84) * S; d.rounded_rectangle((x0, 16 * S, x0 + 66 * S, 80 * S), radius=14 * S, outline=(255, 255, 255, 150), width=3 * S, fill=(255, 255, 255, 25))
    q = q.resize((856, 96), Image.LANCZOS); t_ = txt("الأدلّة", 46, GOLD, stroke=0, shadow=False)
    q.alpha_composite(t_, (856 - t_.width - 18, (96 - t_.height) // 2 + 2))
    btn = button_img().resize((54, 54), Image.LANCZOS); fw = sole_img("formal", 58).rotate(-30, Image.BICUBIC, expand=True)
    if ev >= 1: q.alpha_composite(btn, (36 + 33 - 27 - 5, 48 - 27 - 6))
    if ev >= 2: q.alpha_composite(fw, (36 + 84 + 33 - fw.width // 2, 48 - fw.height // 2))
    im.alpha_composite(q, (30, 18)); return im
def ev_slot(i): return (30 + 36 + 33 + 84 * i, 18 + 48)

KEYS = sprite("key", key_img(300)); FOOT = sprite("foot", foot_world()); FOOTI = sprite("footi", sole_img("formal", 120).rotate(-30, Image.BICUBIC, expand=True))
SPK = sprite("spk", sparkle()); LIKE = sprite("like", Image.open(K + "short23/cut/ic_like.png")); LIKED = sprite("liked", Image.open(K + "short23/cut/ic_liked.png"))
HAND = sprite("hand", with_shadow(Image.open(K + "short24/raw22/hand.png").convert("RGBA").resize((170, 162), Image.LANCZOS), 8, 8, 0.3, 18))
BAR_A = sprite("bar2a", bar2([1], 2, 1)); BAR_B = sprite("bar2b", bar2([1], 2, 2)); BAR_C = sprite("bar2c", bar2([1, 2], 3, 2))
TARGET = sprite("target", target_card()); CARD_S = sprite("cards", card("sneaker", False)); CARD_F = sprite("cardf", card("formal", True))

CAM = [(0.0, 688, 400, 1200), (2.9, 688, 384, 1376), (6.6, 688, 384, 1376), (7.6, 1240, 390, 560), (10.3, 1240, 390, 540),
       (11.6, 688, 384, 1376), (v(18.2), 688, 384, 1376), (v(19.4), 684, 285, 420), (v(21.1), 690, 330, 480), (v(22.0), 785, 465, 440),
       (v(28.0), 785, 460, 520), (v(29.0), 900, 384, 1100), (v(31.0), 1000, 384, 1000), (v(32.4), 1242, 380, 380), (v(33.4) + 0.8, 1242, 380, 200)]
POSES = [(0.0, "T12"), (3.22, "T46"), (6.82, "T08"), (10.57, "T22"), (14.95, "T28"), (v(18.25), "T10"), (v(21.36), "T22"),
         (v(24.98), "T27"), (v(28.2), "T14"), (v(31.14), "T08")]
CAPS = [(3.22, 6.5, "إذا أعجبكَ التحدّي… اضغطْ لايك، لنكملَ معاً!", "cap"),
        (6.82, 10.4, "البابُ مقفلٌ… والمفتاحُ ضاعَ هنا!", "cap"), (10.57, 14.8, "المفتاحُ صغيرٌ جداً… بينَ العظامِ والصخور", "cap"),
        (14.95, CD1, "هل تستطيعُ أن تراه؟", "cap"), (16.46, CD0 + 1.4, "معك 10 ثوانٍ!", "gold"),
        (v(18.25), v(19.6), "ها هو!", "green"), (v(19.69), v(21.2), "بينَ أضلاعِ الديناصور!", "cap"),
        (v(21.36), v(24.85), "وبجانبه… أثرُ حذاءٍ أسودَ لامع!", "cap"), (v(24.98), v(28.1), "ليس رياضياً… بل حذاءٌ رسميّ!", "cap"),
        (v(28.2), v(31.0), "هذا دليلُنا الثاني… احفظْه!", "cap"), (v(31.14), END - 0.5, "والآن… إلى القاعةِ الثالثة!", "big")]

# ---------------- audio ----------------
def music(path, END, cd0, cd1):
    SR = sfx.SR; n = int(SR * END); mus = np.zeros(n); beat = 60 / 96
    def add(i, x, g):
        if 0 <= i < n: s = x[:n - i]; mus[i:i + len(s)] += g * s
    def pluck(f, d=0.45):
        L = int(SR * d); u = np.arange(L) / SR; return (np.sin(2 * np.pi * f * u) + 0.3 * np.sin(4 * np.pi * f * u)) * np.exp(-u / 0.16) * np.minimum(1, u / 0.003)
    def pad(f, d):
        L = int(SR * d); u = np.arange(L) / SR
        return sum(np.sin(2 * np.pi * f * m * u + m) / m for m in (1, 2, 3)) * np.minimum(1, u / 0.6) * np.minimum(1, (d - u) / 0.6)
    def kick():
        L = int(SR * 0.3); u = np.arange(L) / SR; return np.sin(2 * np.pi * (40 + 70 * np.exp(-u / 0.03)) * u) * np.exp(-u / 0.15)
    sc = [220.0, 261.63, 293.66, 329.63, 392.0, 440.0]; pat = [0, 2, 3, 1, 4, 3, 2, 5]; ch = [110.0, 87.31, 98.0, 82.41]
    for b in range(int(END / beat) + 1):
        t = b * beat; i = int(t * SR); lvl = 1.25 if cd0 <= t < cd1 else 1.0
        add(i, kick(), 0.35 * lvl * (b % 2 == 0))
        if b % 4 == 0: add(i, pad(ch[(b // 4) % 4], 4 * beat), 0.06 * lvl)
        add(i, pluck(sc[pat[b % 8]]), 0.05 * lvl)
        if cd0 <= t < cd1: add(int((t + beat / 2) * SR), pluck(sc[pat[(b + 3) % 8]] * 2, 0.2), 0.03)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mus * 0.9, -1, 1) * 32767).astype(np.int16).tobytes())
def build_audio():
    a = M + "audio/"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a + "voice2.mp3", "-filter_complex",
                    f"[0]atrim=0:{CUT},asetpts=PTS-STARTPTS[x];[0]atrim={CUT},asetpts=PTS-STARTPTS,adelay={int((CUT + G) * 1000)}:all=1[y];"
                    f"[x][y]amix=inputs=2:duration=longest:normalize=0,apad=whole_dur={END},atrim=0:{END}[o]",
                    "-map", "[o]", "-ar", "44100", "-ac", "1", a + "voice2_tl.wav"], check=True)
    with wave.open(a + "voice2_tl.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    hop = 44100 // FPS; env = np.nan_to_num(np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-9) if i * hop < len(x) else 0 for i in range(int(END * FPS) + 2)]))
    env = np.convolve(env / (env.max() + 1e-9), np.ones(3) / 3, "same")
    sfx.FX.update(thud=sfx.thud, tick=sfx.lock_tick, chime=sfx.FX["ding"])
    ev = [(0.0, "whooshD", .7), (0.25, "popB", .8), (0.3, "chime", .6), (1.6, "rumble", .9), (1.65, "thud", .7),
          (3.4, "popB", .7), (4.9, "click", .9), (4.95, "pop", .8), (5.0, "chime", .7), (6.9, "whoosh", .6), (7.0, "popB", .7), (7.9, "lock", .8), (8.3, "rattle", .6),
          (10.7, "whooshS", .5), (11.0, "popB", .6), (16.5, "popB", .7), (16.55, "whooshS", .6)]
    ev += [(CD0 + k, "tick", .9) for k in range(10)] + [(CD1, "ding", .7)]
    ev += [(v(18.25), "right", .9), (v(18.3), "whooshS", .6), (v(19.1), "ding", .7), (v(21.4), "whooshS", .5), (v(22.8), "popB", .7),
           (v(24.98), "popB", .6), (v(25.2), "wrong", .6), (v(26.63), "popB", .6), (v(26.8), "right", .7),
           (v(28.3), "whoosh", .6), (v(29.0), "coin", .9), (v(31.2), "whoosh", .6), (v(32.0), "click", .9), (v(32.15), "lock", .8), (v(32.17), "rattle", .7), (v(32.2), "popB", .8),
           (v(32.4), "rattle", .5), (v(32.6), "rise", .6), (END - 0.6, "whooshD", .7)]
    sfx.build(ev, END, a + "sfx2.wav"); music(a + "music2.wav", END, CD0, CD1)
    return env

def pose_at(t):
    p = POSES[0]
    for q in POSES:
        if t >= q[0]: p = q
    return p

def frame(t, env):
    sx = sy = 0
    for ts, amp in ((1.6, 16),):
        if ts <= t < ts + 0.6: k = 1 - (t - ts) / 0.6; sx += amp * k * math.sin(t * 70); sy += amp * k * math.cos(t * 61)
    cam = track(CAM, t); base = B73
    op = ss((t - v(32.35)) / 0.9)
    if op > 0:                                   # double door opens, light behind
        base = B73.copy(); x0, y0, x1, y1 = [c * SB for c in DOOR]; reg = B73[y0:y1, x0:x1].astype(np.float32)
        hh, ww = reg.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww]; rr = ww / 2
        msk = cv2.GaussianBlur(((yy >= rr) | ((xx - rr) ** 2 + (yy - rr) ** 2 <= rr * rr)).astype(np.float32), (0, 0), 2)[..., None]
        light = np.exp(-(((xx - rr) / (rr * 0.9)) ** 2 + ((yy - hh * 0.55) / (hh * 0.6)) ** 2))[..., None]
        dd = np.zeros_like(reg) + np.clip(np.array([150, 120, 80], np.float32) + light * np.array([110, 130, 150], np.float32), 0, 255)
        half = ww // 2; nw = max(2, int(half * (1 - 0.85 * op)))
        dd[:, :nw] = cv2.resize(B73[y0:y1, x0:x0 + half], (nw, hh)).astype(np.float32) * (1 - 0.4 * op)
        dd[:, ww - nw:] = cv2.resize(B73[y0:y1, x0 + half:x1], (nw, hh)).astype(np.float32) * (1 - 0.4 * op)
        base[y0:y1, x0:x1] = (reg * (1 - msk) + dd * msk).astype(np.uint8)
    fr = cam_frame(base, *cam, sx, sy)
    if t < 0.45: fr = cv2.addWeighted(fr, ss(t / 0.45), np.full_like(fr, 255), 1 - ss(t / 0.45), 0)
    # keyhole glow while «الباب مقفل»
    if 7.5 <= t < 10.4:
        X, Y, k = w2s(cam, 1238, 395); a = fio(t, 7.6, 10.4, 0.25) * (0.6 + 0.4 * math.sin(t * 8))
        cv2.circle(fr, (int(X), int(Y)), int(40 + 8 * math.sin(t * 8)), (255, 215, 90), 6, cv2.LINE_AA) if a > 0.3 else None
    # hidden key (in the ribs) until it flies to the door
    kfly = ss((t - v(31.3)) / 0.9)
    if t < v(32.3):
        X0, Y0, k = w2s(cam, *KEY_W); pul = fio(t, v(18.25), v(21.1), 0.15)
        if kfly > 0:
            X1, Y1, _ = w2s(cam, 1238, 400); X = X0 + (X1 - X0) * kfly; Y = Y0 + (Y1 - Y0) * kfly - 220 * math.sin(math.pi * kfly)
        else: X, Y = X0, Y0
        blit(fr, KEYS, X + sx, Y + sy, k * 32 / 300 * (1 + 0.35 * pul + 1.2 * math.sin(math.pi * kfly)), 1, rot=KEY_ROT + (360 - KEY_ROT) * kfly)
    if v(32.0) <= t < v(32.45):                   # key turns in the lock
        X, Y, k = w2s(cam, 1238, 400); blit(fr, KEYS, X, Y, k * 32 / 300, 1 - cl((t - v(32.3)) / 0.15), rot=-90 * ss((t - v(32.0)) / 0.25))
    # footprint on the platform (until it flies to evidence)
    if t < v(28.4):
        X, Y, k = w2s(cam, *FOOT_W); blit(fr, FOOT, X + sx, Y + sy, k * 58 / FOOT.shape[1] * (1 + 0.15 * fio(t, v(22.8), v(24.9), 0.15)), 0.9)
    # spotlight on the key / the print
    def spot(px, py, r, a):
        m = np.full((H // 4, W // 4), 1.0 - 0.62 * a, np.float32); cv2.circle(m, (int(px / 4), int(py / 4)), int(r / 4), 1.0, -1, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), 6); m = cv2.resize(m, (W, H))[..., None]; return (fr * m).astype(np.uint8)
    a1 = fio(t, v(18.25), v(21.2), 0.3); a2 = fio(t, v(21.4), v(24.9), 0.3)
    if a1 > 0:
        X, Y, k = w2s(cam, *KEY_W); fr[:] = spot(X, Y, 70 * k, a1); rr = int(60 * k * (1 + 0.2 * (1 - ob((t - v(18.25)) / 0.4))))
        cv2.circle(fr, (int(X), int(Y)), rr, (255, 220, 70), max(4, int(3 * k)), cv2.LINE_AA)
    if a2 > 0:
        X, Y, k = w2s(cam, *FOOT_W); fr[:] = spot(X, Y, 50 * k, a2)
        cv2.ellipse(fr, (int(X), int(Y)), (int(44 * k), int(20 * k)), 0, 0, 360, (255, 220, 70), max(4, int(3 * k)), cv2.LINE_AA)
    # print flies to evidence slot 2
    if v(28.3) <= t < v(29.0):
        u = ss((t - v(28.3)) / 0.7); X0, Y0, k = w2s(track(CAM, v(28.3)), *FOOT_W); ex, ey = ev_slot(1)
        blit(fr, FOOTI, X0 + (ex - X0) * u, Y0 + (ey - Y0) * u - 260 * math.sin(math.pi * u), 0.3 + 0.25 * math.sin(math.pi * u), 1, rot=200 * u)
    # top bar
    bar = BAR_A if t < v(29.0) else (BAR_B if t < v(32.6) else BAR_C)
    blit(fr, bar, W / 2, 65, 1 + 0.03 * fio(t, v(29.0), v(29.3), 0.1))
    if 0.2 <= t < 3.1:
        a = fio(t, 0.2, 3.1, 0.25); s = ob((t - 0.2) / 0.4)
        blit(fr, sprite("b2a", lambda: fancy("القاعة 2", 120)), W / 2, 400, s, a)
        blit(fr, sprite("b2b", lambda: panel_txt("قاعةُ الديناصورات", 80)), W / 2, 560, s, a)
    # like call
    if 3.3 <= t < 6.5:
        a = fio(t, 3.3, 6.5, 0.25); s = ob((t - 3.3) / 0.35) * (1 + 0.12 * fio(t, 4.9, 5.25, 0.1))
        blit(fr, LIKED if t >= 4.95 else LIKE, W / 2 + 150, 520, 1.5 * s, a, rot=-8 * fio(t, 4.95, 5.4, 0.1))
        u = (t - 4.3) / 1.1
        if 0 <= u < 1: blit(fr, HAND, W / 2 + 150 + 90, 520 + 120 + 80 * (1 - cl(u / 0.4)) - 16 * (0.45 < u < 0.6), 1, cl(u / 0.15) * cl((1 - u) / 0.15))
        confetti(fr, t, 4.95, W / 2 + 150, 520, 40, 7)
    A.padlock(fr, t, 7.0, 10.35, 760, 560); A.padlock(fr, t, v(32.15), v(33.35), W / 2 - 300, 560, True)
    # «ابحثْ عن هذا!»
    if 11.0 <= t < CD1 + 0.3:
        blit(fr, TARGET, W - 210, 270, ob((t - 11.0) / 0.35) * (1 + 0.04 * math.sin(t * 4)), fio(t, 11.0, CD1 + 0.3, 0.25))
    # stopwatch
    if 16.5 <= t < CD1 + 0.4:
        k10 = 10 if t < CD0 else max(0, 10 - (t - CD0)); n = math.ceil(k10) if t >= CD0 else 10; key = ("sw", n, round(k10 * 4) / 4)
        if key not in _sc: _sc[key] = npa(stopwatch(n, round(k10 * 4) / 4))
        ph = (t - CD0) % 1 if t >= CD0 else 0
        blit(fr, _sc[key], 205, 430, ob((t - 16.5) / 0.35) * (1 + 0.07 * (1 - ss(ph * 3))), fio(t, 16.5, CD1 + 0.4, 0.2), rot=5 * math.sin(t * 25) if k10 < 3.5 else 0)
    # sneaker vs formal cards
    if v(24.98) <= t < v(28.15):
        a = fio(t, v(24.98), v(28.15), 0.25)
        blit(fr, CARD_S, W / 2 + 230, 520, ob((t - v(24.98)) / 0.35), a, rot=4)
        if t >= v(26.63): blit(fr, CARD_F, W / 2 - 230, 520, ob((t - v(26.63)) / 0.35) * (1 + 0.04 * math.sin(t * 6)), a, rot=-4)
    # Tops
    pt, pn = pose_at(t); spr = sprite(("tops", pn), lambda: tops(pn))
    e = env[min(len(env) - 1, int(t * FPS))]; bob = -14 * e * abs(math.sin(t * 9)); pop = ob((t - pt) / 0.3)
    small = 14.95 <= t < v(18.25); hs = 0.78 if small else 1.0; xs = 165 if small else 230
    if t < v(33.1):
        blit(fr, spr, xs, H - spr.shape[0] * hs * (0.92 + 0.08 * pop) / 2 + 30 + bob, hs * (0.92 + 0.08 * pop))
    # captions
    for t0, t1, text, kind in CAPS:
        if t0 <= t < t1:
            s = ob((t - t0) / 0.35) if kind != "cap" else 0.9 + 0.1 * ob((t - t0) / 0.3)
            blit(fr, sprite(("cap", text, kind), lambda: A.cap_sprite(text, kind)), W / 2, A.CAP_Y[kind], s, fio(t, t0, t1, 0.2))
    if t > END - 0.5: fr = cv2.addWeighted(fr, cl((END - t) / 0.5), np.full_like(fr, 255), 1 - cl((END - t) / 0.5), 0)
    return fr

if __name__ == "__main__":
    import time
    env = build_audio()
    if len(sys.argv) > 1:
        for s in sys.argv[1:]:
            cv2.imwrite(f"/tmp/n_{s}.jpg", cv2.cvtColor(frame(float(s), env), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 80])
        sys.exit()
    a = M + "audio/"; out = M + "out/Museum_Hall2_preview.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", a + "voice2_tl.wav", "-i", a + "sfx2.wav", "-i", a + "music2.wav", "-filter_complex",
                          "[1]volume=1.0[v];[2]volume=0.8[s];[3]volume=0.55[m];[v][s][m]amix=inputs=3:normalize=0,alimiter=limit=0.95[au]",
                          "-map", "0:v", "-map", "[au]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-shortest", out], stdin=subprocess.PIPE)
    t0 = time.time(); N = int(END * FPS)
    for i in range(N): p.stdin.write(frame(i / FPS, env).tobytes())
    p.stdin.close(); p.wait(); print("done", out, round(time.time() - t0, 1))
