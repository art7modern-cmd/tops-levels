import os, sys, math, functools, subprocess, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

D = "/home/claude/cctv/"
W, H, FPS = 1080, 1920, 30
K = W / 768.0
END = 57.5
FAR = "/home/claude/kit_short/fonts/BalooBhaijaan2-ExtraBold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
WHITE, NAVY, YEL, RED = (255, 255, 255, 255), (16, 28, 64, 255), (255, 214, 40, 255), (235, 40, 40, 255)

def cl(x): return max(0.0, min(1.0, x))
def ss(x): x = cl(x); return x * x * (3 - 2 * x)
def fio(t, a, b, f=0.25): return cl((t - a) / f) * cl((b - t) / f)
def ob(x):
    x = cl(x); return 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2

# ---------------- assets ----------------
@functools.lru_cache(None)
def bg(name):
    im = cv2.imread(D + "in/" + name + ".jpg")
    return cv2.resize(im, (W, int(round(im.shape[0] * K))), interpolation=cv2.INTER_CUBIC)

@functools.lru_cache(None)
def char(name):
    im = cv2.imread(D + "in/" + name + ".jpg").astype(np.int16)
    b, g, r = im[..., 0], im[..., 1], im[..., 2]
    key = (g > 90) & (g > r * 1.2 + 15) & (g > b * 1.2 + 15)
    a = (~key).astype(np.uint8) * 255
    a = cv2.erode(a, np.ones((3, 3), np.uint8)); a = cv2.GaussianBlur(a, (3, 3), 0)
    g2 = np.minimum(g, np.maximum(r, b) + 12)
    rgb = np.dstack([b, g2, r]).clip(0, 255).astype(np.uint8)
    ys, xs = np.where(a > 20); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return np.dstack([rgb, a])[y0:y1, x0:x1].copy()

def blit(fr, spr, cx, cy, alpha=1.0):
    h, w = spr.shape[:2]; x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(fr.shape[1], x0 + w), min(fr.shape[0], y0 + h)
    if X0 >= X1 or Y0 >= Y1: return
    s = spr[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    a = s[..., 3:4].astype(np.float32) / 255 * alpha
    roi = fr[Y0:Y1, X0:X1]
    roi[:] = (roi * (1 - a) + s[..., :3] * a).astype(np.uint8)

def put_char(fr, name, bx, by, hb, sx=1.0, sy=1.0, flip=False):
    """bottom-centre at bg coords (bx,by), figure height hb in bg px"""
    c = char(name); s = hb * K / c.shape[0]
    w, h = max(2, int(c.shape[1] * s * sx)), max(2, int(c.shape[0] * s * sy))
    spr = cv2.resize(c, (w, h), interpolation=cv2.INTER_AREA)
    if flip: spr = spr[:, ::-1]
    blit(fr, spr, bx * K, by * K - h / 2)

@functools.lru_cache(None)
def txt(text, size, fill=WHITE, stroke=NAVY, sw=None, font=FAR):
    f = ImageFont.truetype(font, size, layout_engine=ImageFont.Layout.RAQM)
    sw = int(size * 0.09) if sw is None else sw
    kw = dict(direction="rtl", language="ar") if font == FAR else {}
    bb = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textbbox((0, 0), text, font=f, stroke_width=sw, **kw)
    im = Image.new("RGBA", (bb[2] - bb[0] + 20, bb[3] - bb[1] + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - bb[0], 10 - bb[1]), text, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke, **kw)
    a = np.array(im); return np.ascontiguousarray(a[..., [2, 1, 0, 3]])

def blit_s(fr, spr, cx, cy, sc=1.0, alpha=1.0):
    if sc != 1.0: spr = cv2.resize(spr, (max(2, int(spr.shape[1] * sc)), max(2, int(spr.shape[0] * sc))), interpolation=cv2.INTER_AREA)
    blit(fr, spr, cx, cy, alpha)

@functools.lru_cache(None)
def logo():
    im = cv2.imread("/home/claude/kite/in/logo_white.png", cv2.IMREAD_UNCHANGED)
    s = 460 / im.shape[1]; return cv2.resize(im, (460, int(im.shape[0] * s)), interpolation=cv2.INTER_AREA)

# ---------------- CCTV look ----------------
RNG = np.random.RandomState(7)
NOISE = [cv2.cvtColor(RNG.randint(0, 255, (H // 2, W // 2), np.uint8), cv2.COLOR_GRAY2BGR) for _ in range(10)]
NOISE = [cv2.resize(n, (W, H), interpolation=cv2.INTER_NEAREST) for n in NOISE]
def _mask():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - 0.55 * (((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
    scan = 0.9 + 0.1 * (np.sin(yy * np.pi / 2.0) ** 2)
    m = np.clip(v * scan, 0.25, 1.0) * 255
    return cv2.merge([m.astype(np.uint8)] * 3)
MASK = _mask()
x = np.arange(256) / 255.0
LUT = np.dstack([np.clip(255 * (0.06 + 0.98 * x ** 0.9) * 1.06, 0, 255),
                 np.clip(255 * (0.05 + 0.96 * x ** 0.92) * 1.03, 0, 255),
                 np.clip(255 * (0.03 + 0.95 * x ** 0.95) * 0.88, 0, 255)]).astype(np.uint8).reshape(256, 1, 3)

@functools.lru_cache(None)
def mask_for(h, w): return MASK if (h, w) == (H, W) else cv2.resize(MASK, (w, h), interpolation=cv2.INTER_AREA)
def grade(f, i, noise=0.10):
    h, w = f.shape[:2]
    g = cv2.cvtColor(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    f = cv2.addWeighted(f, 0.42, g, 0.58, 0)
    f = cv2.LUT(f, LUT)
    f = cv2.addWeighted(f, 1.0, NOISE[i % 10][:h, :w], noise, -255 * noise / 2)
    return cv2.multiply(f, mask_for(h, w), scale=1 / 255)

def glitch(f, amt, seed):
    if amt <= 0: return f
    r = np.random.RandomState(seed); f = f.copy(); h = f.shape[0]
    for _ in range(int(4 + 14 * amt)):
        y = r.randint(0, h - 10); hh = r.randint(6, int(20 + 140 * amt)); dx = r.randint(-int(80 * amt) - 1, int(80 * amt) + 2)
        f[y:y + hh] = np.roll(f[y:y + hh], dx, axis=1)
    b, g, rr = cv2.split(f); s = int(10 * amt)
    f = cv2.merge([np.roll(b, -s, 1), g, np.roll(rr, s, 1)])
    return cv2.addWeighted(f, 1 - 0.6 * amt, NOISE[seed % 10][:f.shape[0], :f.shape[1]], 0.6 * amt, 0)

def cam_view(canvas, cx, cy, z, out=(W, H)):
    """zoom z around canvas point (cx,cy) -> out size"""
    ow, oh = out; s = z * ow / W
    M = np.float32([[s, 0, ow / 2 - cx * s], [0, s, oh / 2 - cy * s]])
    return cv2.warpAffine(canvas, M, (ow, oh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def ts(sec):
    sec = int(sec) % 86400; return "%02d:%02d:%02d" % (sec // 3600, sec % 3600 // 60, sec % 60)
def T(h, m, s): return h * 3600 + m * 60 + s

def hud(fr, t, cam, clock, scale=1.0, rec=True, extra=None, ccol=WHITE):
    sc = scale; x0, y0 = int(44 * sc), int(130 * sc) if sc == 1.0 else int(26 * sc)
    if rec and (t % 1.0) < 0.62:
        cv2.circle(fr, (x0 + int(14 * sc), y0 + int(18 * sc)), int(13 * sc), (40, 40, 235), -1, cv2.LINE_AA)
    blit_s(fr, txt("REC", 40, WHITE, (0, 0, 0, 255), 3, MONO), x0 + int(80 * sc), y0 + int(18 * sc), sc)
    blit_s(fr, txt(cam, 34, WHITE, (0, 0, 0, 255), 3, MONO), x0 + int(48 * sc) + txt(cam, 34, WHITE, (0, 0, 0, 255), 3, MONO).shape[1] * sc / 2, y0 + int(72 * sc), sc)
    st = txt(ts(clock), 62, ccol, (0, 0, 0, 255), 4, MONO)
    blit_s(fr, st, x0 + st.shape[1] * sc / 2 - 6 * sc, y0 + int(140 * sc), sc)
    dt = txt("17-12-2026", 32, WHITE, (0, 0, 0, 255), 3, MONO)
    blit_s(fr, dt, fr.shape[1] - int(40 * sc) - dt.shape[1] * sc / 2, y0 + int(18 * sc), sc)
    if extra:
        et = txt(extra, 40, (80, 220, 255, 255), (0, 0, 0, 255), 3, MONO)
        blit_s(fr, et, fr.shape[1] - int(40 * sc) - et.shape[1] * sc / 2, y0 + int(72 * sc), sc)
    # corner brackets
    c, L, th = (230, 230, 230), int(70 * sc), max(2, int(4 * sc)); m = int(24 * sc); h, w = fr.shape[:2]
    for (px, py, dx, dy) in [(m, m, 1, 1), (w - m, m, -1, 1), (m, h - m, 1, -1), (w - m, h - m, -1, -1)]:
        cv2.line(fr, (px, py), (px + dx * L, py), c, th); cv2.line(fr, (px, py), (px, py + dy * L), c, th)

def label(fr, t, t0, text, y=1320, col=YEL, size=84, dur=None):
    if t < t0: return
    u = ob((t - t0) / 0.35); a = cl((t - t0) / 0.15)
    if dur is not None: a *= cl((t0 + dur - t) / 0.25)
    blit_s(fr, txt(text, size, col, NAVY), W / 2, y, 0.6 + 0.4 * u, a)

def quote(fr, t, t0, text, y=1470, dur=None):
    if t < t0: return
    a = cl((t - t0) / 0.25)
    if dur is not None: a *= cl((t0 + dur - t) / 0.25)
    sp = txt("«" + text + "»", 66, WHITE, NAVY)
    pad = 26; bw, bh = sp.shape[1] + 2 * pad, sp.shape[0] + 10
    x0, y0 = int(W / 2 - bw / 2), int(y - bh / 2)
    ov = fr[y0:y0 + bh, x0:x0 + bw]; ov[:] = (ov * (1 - 0.55 * a)).astype(np.uint8)
    blit(fr, sp, W / 2, y + 2, a)

# ---------------- scene canvases (bg coords) ----------------
COUNTER = (np.array([(0, 940), (20, 935), (100, 918), (250, 918), (330, 935), (390, 975), (425, 1030), (438, 1120), (445, 1376), (0, 1376)]) * K).astype(np.int32)
@functools.lru_cache(None)
def counter_mask():
    m = np.zeros(bg("lobby").shape[:2], np.uint8); cv2.fillPoly(m, [COUNTER], 255, cv2.LINE_AA); return m

def lobby(t, recep=True, cleaner=True, partner=None):
    fr = bg("lobby").copy()
    if cleaner: put_char(fr, "c_cleaner_sleep", 612, 778, 232, 1.0, 1.0 + 0.012 * math.sin(t * 2.4))
    if partner is not None:
        u = ss(partner); bob = abs(math.sin(partner * 18)) * 4
        put_char(fr, "c_partner_walk", 470 - 255 * u, 800 - 75 * u - bob, 290 - 30 * u, flip=True)
    if recep:
        put_char(fr, "c_recep", 220, 1072, 330, 1.0, 1.0 + 0.008 * math.sin(t * 2.0))
        m = counter_mask(); base = bg("lobby"); a = (m.astype(np.float32) / 255)[..., None]
        fr[:] = (fr * (1 - a) + base * a).astype(np.uint8)
    return fr

def corridor(t, flicker=True):
    fr = bg("corridor").copy()
    if flicker:
        k = 1.0 - 0.18 * (math.sin(t * 37) > 0.93) - 0.1 * (math.sin(t * 11.3) > 0.97)
        fr = cv2.convertScaleAbs(fr, alpha=k)
    return fr

LED = (np.array([110, 68, 215, 125]) * K).astype(int)
def elevator(t, floor=None, partner=True, glow=0.0):
    fr = bg("elev").copy()
    if partner: put_char(fr, "c_partner_watch", 470, 1362, 880, 1.0, 1.0 + 0.006 * math.sin(t * 2.2))
    if floor is not None:
        x0, y0, x1, y1 = LED; cv2.rectangle(fr, (x0, y0), (x1, y1), (18, 12, 12), -1)
        col = (60, 60, int(200 + 55 * glow))
        sp = txt("%d" % floor, 64, (255, 70, 70, 255), (60, 0, 0, 255), 2, MONO)
        ar = txt("▲", 34, (255, 70, 70, 255), (60, 0, 0, 255), 1, "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
        blit(fr, sp, (x0 + x1) / 2 + 22, (y0 + y1) / 2); blit(fr, ar, (x0 + x1) / 2 - 38, (y0 + y1) / 2)
        if glow > 0:
            g = np.zeros_like(fr); cv2.rectangle(g, (x0 - 10, y0 - 10), (x1 + 10, y1 + 10), (60, 60, 255), -1)
            fr[:] = cv2.addWeighted(fr, 1, cv2.GaussianBlur(g, (0, 0), 30), 0.6 * glow, 0)
    return fr

def room(t): return bg("room").copy()

def sec(t, guard=False):
    fr = bg("sec").copy()
    if guard: put_char(fr, "c_guard_sit", 300, 1165, 430, 1.0, 1.0 + 0.007 * math.sin(t * 1.9))
    return fr

# cameras: name -> (canvas fn, cam text)
def feed(name, t):
    if name == "lobby": return lobby(t), "CAM 01  LOBBY"
    if name == "corr": return corridor(t), "CAM 03  FLOOR 3"
    if name == "elev": return elevator(t, floor=None, partner=False), "CAM 02  ELEVATOR"
    if name == "room": return room(t), "CAM 07  ROOM 307"

def finish(fr, i, t, cam, clock, extra=None, rec=True, noise=0.10):
    fr = grade(fr, i, noise); hud(fr, t, cam, clock, extra=extra, rec=rec); return fr

def grid(t, i, clocks, rew=False, z=1.0, cells=("lobby", "corr", "elev", "room"), ccol=WHITE):
    out = np.zeros((H, W, 3), np.uint8)
    for k, nm in enumerate(cells):
        cv_, cam = feed(nm, t)
        v = cam_view(cv_, cv_.shape[1] / 2, cv_.shape[0] / 2, 1.0, (W // 2, H // 2))
        v = grade(v, i + k * 3)
        if rew: v = glitch(v, 0.18, i * 7 + k)
        hud(v, t, cam.split("  ")[0], clocks[k], scale=0.5, rec=not rew, ccol=ccol)
        out[(k // 2) * (H // 2):(k // 2 + 1) * (H // 2), (k % 2) * (W // 2):(k % 2 + 1) * (W // 2)] = v
    cv2.line(out, (W // 2, 0), (W // 2, H), (10, 10, 10), 6); cv2.line(out, (0, H // 2), (W, H // 2), (10, 10, 10), 6)
    if z != 1.0: out = cam_view(out, W / 2, H / 2, z)
    return out

SUS = [("c_recep", "موظفة الاستقبال", "lobby", (220, 880), 2.6),
       ("c_partner_watch", "الشريك", "elev", (470, 900), 1.25),
       ("c_cleaner_sleep", "عامل التنظيف", "lobby", (612, 700), 3.1),
       ("c_guard_sit", "حارس الأمن", "sec", (300, 980), 2.0)]
def sus_canvas(k, t):
    nm = SUS[k][0]
    if nm == "c_recep": return lobby(t, recep=True, cleaner=False)
    if nm == "c_cleaner_sleep": return lobby(t, recep=False, cleaner=True)
    if nm == "c_partner_watch": return elevator(t, None, True)
    return sec(t, True)

def lineup(t, i, t0, final=False):
    out = np.zeros((H, W, 3), np.uint8); cw, ch = W // 2, H // 2
    for k in range(4):
        cvs = sus_canvas(k, t); bx, by = SUS[k][3]
        v = cam_view(cvs, bx * K, by * K, SUS[k][4] * (1 + 0.03 * (t - t0)), (cw, ch))
        v = grade(v, i + k * 3)
        if final and t > 53.0 and k == int(t * 2.5) % 4: v = glitch(v, 0.25, i)
        out[(k // 2) * ch:(k // 2 + 1) * ch, (k % 2) * cw:(k % 2 + 1) * cw] = v
    cv2.line(out, (cw, 0), (cw, H), (10, 10, 10), 8); cv2.line(out, (0, ch), (W, ch), (10, 10, 10), 8)
    for k in range(4):
        tk = t0 + 0.35 * k; cx, cy = (k % 2) * cw + cw / 2, (k // 2) * ch
        if t >= tk:
            u = ob((t - tk) / 0.3)
            blit_s(out, txt(SUS[k][1], 60, WHITE, NAVY), cx, cy + ch - 120, 0.7 + 0.3 * u, cl((t - tk) / 0.15))
            r = int(52 * u); c = (int((k % 2) * cw + 80), int(cy + 90 if k < 2 else cy + ch - 230))
            cv2.circle(out, c, r, (40, 200, 255), -1, cv2.LINE_AA); cv2.circle(out, c, r, (64, 28, 16), 6, cv2.LINE_AA)
            if r > 20: blit_s(out, txt(str(k + 1), 70, NAVY, NAVY, 0, MONO), c[0], c[1] + 2, u)
    return out

# ---------------- timeline ----------------
def scene_frame(t, i):
    # S1 hook: security room, empty
    if t < 5.0:
        fr = finish(cam_view(sec(t), W / 2, 1935 / 2, 1.0 + 0.03 * t), i, t, "CAM 05  SECURITY", T(2, 58, 41) + t)
        if t < 0.25: fr = glitch(fr, 1 - t / 0.25, i)
        label(fr, t, 0.05, "أرسل هذا الفيديو...", 820, WHITE, 92)
        label(fr, t, 1.5, "لأذكى صديق لديك!", 960, YEL, 104)
        label(fr, t, 3.5, "...إن كان يجرؤ", 1110, (255, 60, 60, 255), 92)
        return fr
    if t < 8.27:
        u = (t - 5.0) / 3.27
        fr = cam_view(lobby(t), W / 2, 1935 / 2, 1.0 + 0.05 * u)
        fr = finish(fr, i, t, "CAM 01  LOBBY", T(2, 59, 30) + t - 5.0)
        if t < 5.25: fr = glitch(fr, 1 - (t - 5.0) / 0.25, i)
        label(fr, t, 5.05, "الثالثة فجرًا", 1240, WHITE, 90)
        label(fr, t, 6.94, "فندق النجمة", 1380, YEL, 104)
        return fr
    if t < 12.41:
        u = (t - 8.27) / 4.14
        fr = cam_view(corridor(t), W / 2, 900 + 60 * u, 1.05 + 0.1 * u)
        fr = finish(fr, i, t, "CAM 03  FLOOR 3", T(2, 59, 47) + t - 8.27)
        if t < 8.5: fr = glitch(fr, 1 - (t - 8.27) / 0.23, i)
        return fr
    if t < 17.21:
        u = (t - 12.41) / 4.8
        fr = cam_view(room(t), 380 * K, 860 * K, 1.0 + 0.45 * ss(u))
        clk = T(3, 0, 54) + (t - 12.41)
        fr = finish(fr, i, t, "CAM 07  ROOM 307", min(clk, T(3, 0, 59)))
        if t < 12.65: fr = glitch(fr, 1 - (t - 12.41) / 0.24, i)
        if t > 16.75: fr = glitch(fr, cl((t - 16.75) / 0.3) * 0.9 + 0.1, i)
        label(fr, t, 12.5, "الغرفة 307", 1420, YEL, 104, dur=4.0)
        return fr
    if t < 20.09:
        c = T(3, 3, 0) + (t - 17.21)
        fr = grid(t, i, [c, c, c, c], z=1.0 + 0.02 * (t - 17.21), ccol=((255, 60, 60, 255) if (t < 18.9 and (t * 4) % 1 < 0.6) else WHITE))
        if t < 17.45: fr = glitch(fr, 1 - (t - 17.21) / 0.24, i)
        label(fr, t, 17.25, "أربع كاميرات", H / 2, WHITE, 96)
        return fr
    if t < 23.35:
        fr = lineup(t, i, 20.09)
        if t < 20.3: fr = glitch(fr, 1 - (t - 20.09) / 0.21, i)
        return fr
    if t < 28.16:
        u = (t - 23.35) / 4.81
        fr = cam_view(lobby(t), 225 * K, 880 * K, 2.3 + 0.25 * ss(u))
        fr = finish(fr, i, t, "CAM 01  LOBBY", T(3, 3, 12) + t - 23.35)
        if t < 23.58: fr = glitch(fr, 1 - (t - 23.35) / 0.23, i)
        label(fr, t, 23.4, "موظفة الاستقبال", 1250, YEL, 90)
        quote(fr, t, 25.5, "لم أترك مكاني لحظة واحدة")
        return fr
    if t < 33.12:
        u = (t - 28.16) / 4.96
        cvs = lobby(t, recep=True, cleaner=True, partner=u)
        px, py = (470 - 255 * ss(u)) * K, (700 - 75 * ss(u)) * K
        fr = cam_view(cvs, W / 2 * 0.5 + px * 0.5, 700 * K * 0.5 + py * 0.5, 1.5)
        fr = finish(fr, i, t, "CAM 01  LOBBY", T(3, 3, 20) + t - 28.16)
        if t < 28.4: fr = glitch(fr, 1 - (t - 28.16) / 0.24, i)
        label(fr, t, 28.2, "الشريك", 1250, YEL, 96)
        quote(fr, t, 30.96, "كنت في الأسفل")
        return fr
    if t < 37.61:
        fl = 1 if t < 34.6 else (2 if t < 35.55 else 3)
        glow = cl((t - 35.55) / 0.2) * (0.6 + 0.4 * math.sin(t * 9) ** 2) if t >= 35.55 else 0
        z = 1.0 + 0.04 * (t - 33.12) + (0.7 * ss((t - 35.6) / 0.6) if t > 35.6 else 0)
        cx = W / 2 + ((LED[0] + LED[2]) / 2 - W / 2) * ss((t - 35.6) / 0.6) if t > 35.6 else W / 2
        cy = 1935 / 2 + ((LED[1] + LED[3]) / 2 + 250 - 1935 / 2) * ss((t - 35.6) / 0.6) if t > 35.6 else 1935 / 2
        fr = cam_view(elevator(t, fl, True, glow), cx, cy, z)
        fr = finish(fr, i, t, "CAM 02  ELEVATOR", T(3, 3, 27) + t - 33.12)
        if t < 33.35: fr = glitch(fr, 1 - (t - 33.12) / 0.23, i)
        label(fr, t, 33.2, "المصعد لا يكذب", 1300, WHITE, 90)
        label(fr, t, 35.6, "الطابق الثالث!", 1440, YEL, 104)
        return fr
    if t < 39.16:
        u = (t - 37.61) / 1.55
        fr = cam_view(lobby(t), 612 * K, 705 * K, 2.8 + 0.2 * u)
        fr = finish(fr, i, t, "CAM 01  LOBBY", T(3, 3, 35) + t - 37.61)
        if t < 37.84: fr = glitch(fr, 1 - (t - 37.61) / 0.23, i)
        label(fr, t, 37.65, "عامل التنظيف", 1250, YEL, 90)
        for k in range(3):
            ph = ((t - 37.61) * 0.9 + k / 3) % 1
            blit_s(fr, txt("z", 70 + 20 * k, WHITE, NAVY, None, MONO), W / 2 + 120 + 60 * ph * (k + 1), 700 - 260 * ph, 1.0, 1 - ph)
        return fr
    if t < 41.01:
        u = (t - 39.16) / 1.85
        fr = cam_view(corridor(t), 510 * K, 820 * K, 2.0 + 0.3 * u)
        fr = finish(fr, i, t, "CAM 03  FLOOR 3", T(3, 3, 37) + t - 39.16)
        if t < 39.38: fr = glitch(fr, 1 - (t - 39.16) / 0.22, i)
        if t > 39.2:
            q = txt("؟", 300, YEL, NAVY); blit_s(fr, q, W / 2 + 230, 700, 0.6 + 0.4 * ob((t - 39.2) / 0.3) + 0.04 * math.sin(t * 8))
        label(fr, t, 39.25, "من حرّك عربته؟", 1300, WHITE, 92)
        return fr
    if t < 45.05:
        u = (t - 41.01) / 4.04
        fr = cam_view(sec(t, True), 330 * K, 900 * K, 1.55 + 0.25 * ss(u))
        fr = finish(fr, i, t, "CAM 05  SECURITY", T(3, 3, 41) + t - 41.01)
        if t < 41.24: fr = glitch(fr, 1 - (t - 41.01) / 0.23, i)
        label(fr, t, 41.05, "حارس الأمن", 1250, YEL, 96)
        quote(fr, t, 42.5, "كنت أراقب الشاشات طوال الليل")
        return fr
    if t < 49.26:
        r = t - 45.05; start = T(3, 3, 48); c = start - 32 * r
        if c < T(3, 3, 0): c = c - (T(3, 3, 0) - T(3, 0, 59)) + 0  # rewinding skips the missing minutes
        fr = grid(t, i, [c, c, c, c], rew=True)
        if abs(c - T(3, 0, 59)) < 12: fr = glitch(fr, 0.6, i)
        blit_s(fr, txt("◀◀  REWIND", 64, WHITE, (0, 0, 0, 255), 4, "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"), W / 2, H / 2, 1.0, 0.6 + 0.4 * (t % 0.8 < 0.5))
        label(fr, t, 45.1, "في كل جريمة...", 700, WHITE, 90)
        label(fr, t, 46.7, "تفصيل صغير", 1250, YEL, 100)
        label(fr, t, 48.1, "ينساه القاتل", 1380, (255, 70, 70, 255), 96)
        return fr
    if t < 51.75:
        c = T(3, 3, 52)
        fr = grid(t, i, [c, c, c, c], z=1.0 + 0.06 * ss((t - 49.26) / 2.5))
        blit_s(fr, txt("❚❚  PAUSE", 60, WHITE, (0, 0, 0, 255), 4, "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"), W / 2, H / 2, 1.0, 0.9)
        label(fr, t, 49.3, "أمام عينيك...", 760, WHITE, 96)
        label(fr, t, 50.2, "منذ البداية!", 1170, YEL, 104)
        return fr
    fr = lineup(t, i, 51.75, final=True)
    if t < 51.95: fr = glitch(fr, 1 - (t - 51.75) / 0.2, i)
    q = txt("من هو القاتل؟", 120, YEL, NAVY); u = ob((t - 51.8) / 0.4)
    ov = fr[H // 2 - 110:H // 2 + 110]; ov[:] = (ov * 0.35).astype(np.uint8)
    blit_s(fr, q, W / 2, H / 2, 0.6 + 0.4 * u)
    if t > 53.04:
        a = cl((t - 53.04) / 0.25); y = H // 2 + 150
        ov = fr[y - 60:y + 60]; ov[:] = (ov * (1 - 0.5 * a)).astype(np.uint8)
        blit_s(fr, txt("اكتب رقمه بالتعليقات", 76, WHITE, NAVY), W / 2, y, 1.0, a)
    if t > 53.9:
        blit_s(fr, txt("تلميح: انتبه للساعة", 64, WHITE, (150, 20, 20, 255)), W / 2, H // 2 + 400, 0.7 + 0.3 * ob((t - 53.9) / 0.3), cl((t - 53.9) / 0.15))
    if t > 54.96:
        blit_s(fr, txt("ولا تثق بأحد", 84, (255, 70, 70, 255), NAVY), W / 2, H // 2 + 290, 0.7 + 0.3 * ob((t - 54.96) / 0.3), cl((t - 54.96) / 0.15))
    if t > 56.3:
        a = cl((t - 56.3) / 0.6); fr[:] = (fr * (1 - 0.85 * a)).astype(np.uint8)
        lg = logo(); blit(fr, lg, W / 2, H / 2, a)
    return fr

def render(name, t0, t1):
    out = D + "out/%s.mp4" % name; tmp = D + "out/_%s.mp4" % name
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    n0, n1 = int(round(t0 * FPS)), int(round(t1 * FPS))
    for i in range(n0, n1):
        t = i / FPS
        fr = scene_frame(t, i)
        if fr.shape[0] != H: fr = fr[:H]
        p.stdin.write(np.ascontiguousarray(fr).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)

CUTS = [0, 5.0, 8.27, 12.41, 17.21, 20.09, 23.35, 28.16, 33.12, 37.61, 41.01, 45.05, 49.26, 51.75, END]

if __name__ == "__main__":
    os.makedirs(D + "out", exist_ok=True)
    if sys.argv[1] == "still":
        for t in map(float, sys.argv[2:]):
            fr = scene_frame(t, int(t * FPS)); cv2.imwrite(D + "out/st_%05.2f.jpg" % t, fr[:H], [cv2.IMWRITE_JPEG_QUALITY, 85])
    elif sys.argv[1] == "seg":
        k = int(sys.argv[2]); render("s%02d" % k, CUTS[k], CUTS[k + 1])
