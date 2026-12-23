# «اهرب من السفينة!» — intro + room 1 (ship wheel). Reuses museum1 tools. 1920x1080 30fps
import sys, math, subprocess, wave, time
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, "/home/claude/museum")
import museum1 as A
from museum1 import (W, H, FPS, K, M, WHITE, GOLD, RED, GREEN, cl, ss, ob, fio, with_shadow, txt, panel_txt, fancy, npa,
                     sprite, blit, load, cam_frame, w2s, track, tops, stopwatch, confetti, tile_img, font, SB, _sc)
import mus2 as MU2
import sfx
# ---- timing: (voice time, inserted gap)
CUTS = [(8.75, 5.3), (60.93, 10.3), (62.10, 0.8), (62.79, 0.9), (63.53, 1.2), (64.18, 1.0)]
import json, os
LANG = os.environ.get("LANG_V", "ar")            # ar / en / de ...: timing file + texts file per language
_tm = json.load(open(M + f"ship1_timing_{LANG}.json")); _R, _V = _tm["ref"] + [90], _tm["voice"] + [_tm["voice"][-1] + 90 - _tm["ref"][-1]]
def vw(x): return float(np.interp(x, _R, _V))    # reference voice time -> this voice
def v(x): return vw(x) + sum(g for c, g in CUTS if x >= c)
_tx = json.load(open(M + f"ship1_text_{LANG}.json")) if LANG != "ar" else {}
USED = {}
def L(s_):
    if any("\u0600" <= c <= "\u06ff" for c in s_): USED[s_] = 1
    return _tx.get(s_, s_)
def _wrap(f): return lambda s_, *a, **k: f(L(s_), *a, **k)
if not hasattr(A, "_wr"):
    A._wr = 1; A.fancy, A.txt, A.panel_txt = _wrap(A.fancy), _wrap(A.txt), _wrap(A.panel_txt)
    fancy, txt, panel_txt = A.fancy, A.txt, A.panel_txt; A.BAR0, A.BAR1 = npa(A.bar_img(False)), npa(A.bar_img(True))
C1a = v(8.53) + .2; C1b = C1a + 5; C2a = v(60.9) + .05; C2b = C2a + 10
T_TITLE = v(11.75); T_HALL = v(18.38); T_MAP = v(23.08); T_BR = v(34.2); END = v(73.82) + 3.6
NAVY = (22, 36, 84)
CAB, HALL, MAP, BR = load("cabin"), load("hall"), load("map"), load("bridge")
def cimg(n, h, sh=True):
    im = Image.open(M + f"cut/{n}.png").convert("RGBA"); im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    return with_shadow(im, 8, 12, .35, 24) if sh else im
WHEEL = npa(cimg("wheel", 776, False)); COMP = sprite("comp", cimg("compass", 400)); CLOTH = sprite("cloth", cimg("cloth", 400))
CSH = sprite("csh", cimg("cap_shock", 760)); CPA = sprite("cpa", cimg("cap_paper", 760)); SPK = A.SPK

# ---- puzzle 0: hole and three patches (unit polygon)
HOLE = [(-1, -.35), (-.45, -1), (.1, -.55), (.75, -.95), (1, -.05), (.55, .35), (.7, .95), (-.1, .7), (-.75, .95), (-.6, .2)]
P1 = [(-1, -.35), (-.45, -1), (.1, -.55), (.75, -.95), (1, -.05), (.95, .5), (.3, .95), (-.1, .7), (-.75, .95), (-.6, .2)]
P3 = [(-1, -.35), (-.75, -.95), (-.1, -.9), (.75, -.95), (1, -.05), (.55, .35), (.7, .95), (-.1, .7), (-.75, .95), (-.95, .3)]
PCS = [P1, HOLE, P3]
def piece_img(poly, R=105):
    S = 3; n = int((2 * R + 50) * S); im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = n / 2
    p = [(c + x * R * S, c + y * R * S) for x, y in poly]
    d.line(p + p[:2], fill=(60, 25, 20, 255), width=18 * S, joint="curve"); d.polygon(p, fill=(255, 164, 60, 255))
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); e = ImageDraw.Draw(g)
    for k in range(-3, 4):
        y = c + k * R * S * .3; e.line((0, y, n, y + 12 * S), fill=(214, 112, 30, 255), width=4 * S)
    e.line((0, c - R * S * .62, n, c - R * S * .55), fill=(255, 210, 120, 255), width=9 * S)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon(p, fill=255); im.paste(g, (0, 0), Image.composite(g.getchannel("A"), Image.new("L", im.size, 0), m))
    for x, y in ((-.55, -.5), (.6, -.55), (.25, .5), (-.45, .6)):
        X, Y = c + x * R * S, c + y * R * S; d.ellipse((X - 9 * S, Y - 9 * S, X + 9 * S, Y + 9 * S), fill=(200, 205, 220, 255), outline=(60, 25, 20, 255), width=3 * S)
    return im.resize((n // S, n // S), Image.LANCZOS)
PIMG = [npa(with_shadow(piece_img(p), 6, 8, .35, 16)) for p in PCS]; PPLAIN = npa(piece_img(HOLE))
def hole_img(R=105):
    S = 3; n = int((2 * R + 50) * S); im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = n / 2
    p = [(c + x * R * S, c + y * R * S) for x, y in HOLE]
    d.line(p + p[:2], fill=(60, 25, 90, 255), width=20 * S, joint="curve"); d.polygon(p, fill=(12, 60, 110, 255))
    return npa(im.resize((n // S, n // S), Image.LANCZOS))
HIMG = hole_img(); HP = (728, 235); HR = 105
SLOT = [W / 2 - 330, W / 2, W / 2 + 330]
def panel(w, h, r=44, fill=(18, 30, 70, 215)):
    S = 2; p = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); ImageDraw.Draw(p).rounded_rectangle((3, 3, w * S - 4, h * S - 4), radius=r * S, fill=fill, outline=(255, 210, 90, 255), width=5 * S)
    return with_shadow(p.resize((w, h), Image.LANCZOS), 6, 8, .35, 18)
def num_badge(n, r=36, col=(233, 68, 126, 255)):
    S = 3; im = Image.new("RGBA", (2 * r * S, 2 * r * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); q = 2 * r * S
    d.ellipse((0, 0, q - 1, q - 1), fill=NAVY + (255,)); d.ellipse((4 * S, 4 * S, q - 4 * S, q - 4 * S), fill=(255, 255, 255, 255)); d.ellipse((8 * S, 8 * S, q - 8 * S, q - 8 * S), fill=col)
    from PIL import ImageFont
    d.text((q / 2, q / 2), str(n), font=ImageFont.truetype(K + "fonts/Omnes-black.ttf", int(r * 1.15 * S)), fill=WHITE if col[0] < 250 or col[1] < 200 else NAVY + (255,), anchor="mm")
    return im.resize((2 * r, 2 * r), Image.LANCZOS)

def water(fr, t, lvl, x_split=None):
    """foreground water rising: lvl px from the bottom"""
    if lvl < 2: return
    xs = np.arange(0, W + 24, 24)
    for off, col, al, ph, am in ((34, (40, 190, 205), .55, 0, 15), (0, (0, 128, 156), .80, 2.1, 13)):
        ys = H - lvl - off + am * np.sin(xs / 150 + t * 2.6 + ph) + 6 * np.sin(xs / 61 - t * 3.4)
        y0 = max(0, int(ys.min()) - 6)
        if y0 >= H: continue
        ov = fr[y0:].copy(); pts = np.concatenate([np.stack([xs, ys - y0], 1), [[W + 30, H], [-10, H]]]).astype(np.int32)
        cv2.fillPoly(ov, [pts], col, cv2.LINE_AA); cv2.polylines(ov, [pts[:len(xs)]], False, (225, 252, 255), 9, cv2.LINE_AA)
        fr[y0:] = cv2.addWeighted(ov, al, fr[y0:], 1 - al, 0)
def jet(fr, x, y, k, t, power, yb=820):
    if power <= .02: return
    gy = 1010 / 1.0; pts_l, pts_r = [], []
    for i in range(17):
        u = i / 16; yy = y + (yb - y) * (u ** 1.6) ; xx = x - 30 * u; wd = (62 + 70 * u) * k * power + 6 * math.sin(t * 22 + i * 1.3)
        pts_l.append((xx - wd, yy)); pts_r.append((xx + wd, yy))
    P = np.array(pts_l + pts_r[::-1], np.int32); ov = fr.copy()
    cv2.fillPoly(ov, [P], (64, 200, 232), cv2.LINE_AA); fr[:] = cv2.addWeighted(ov, .88, fr, .12, 0); [cv2.polylines(fr, [np.array(q_, np.int32)], False, (12, 70, 120), 6, cv2.LINE_AA) for q_ in (pts_l, pts_r)]
    for j in range(7):
        f = (j - 3) / 3.6; ph = (t * 2.2 + j * .37) % 1; a, b = ph * 13, ph * 13 + 3.2; q = []
        for z in np.linspace(a, min(16, b), 6):
            u = z / 16; q.append((x - 30 * u + f * (62 + 70 * u) * k * power, y + (yb - y) * u ** 1.6))
        cv2.polylines(fr, [np.array(q, np.int32)], False, (235, 253, 255), 7, cv2.LINE_AA)
    for c_, d_ in (((12, 90, 140), 5), ((225, 250, 255), 0)):
        for j in range(9): cv2.circle(fr, (int(x - 30 + (j - 4) * 34 * power), int(yb + 5 * math.sin(t * 13 + j * 2))), int((24 + 9 * math.sin(t * 17 + j * 1.9)) * power) + d_, c_, -1, cv2.LINE_AA)
    for j in range(16):
        ph = (t * 1.7 + j * .618) % 1; a = -math.pi * (.08 + .84 * ((j * .37) % 1)); r = 210 * ph * power
        X, Y = x - 30 + math.cos(a) * r * 1.5, yb - 5 + math.sin(a) * r + 190 * ph * ph; rr = int(15 * (1 - ph) * power + 3)
        cv2.circle(fr, (int(X), int(Y)), rr + 3, (12, 90, 140), -1, cv2.LINE_AA); cv2.circle(fr, (int(X), int(Y)), rr, (205, 246, 255), -1, cv2.LINE_AA)

# ---- hearts
def heart_img(s=120, state=0):
    S = 4; n = s * S; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = []
    for i in range(121):
        a = i / 120 * 2 * math.pi; x = 16 * math.sin(a) ** 3; y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)); pts.append((n / 2 + x * n / 38, n / 2 + y * n / 38 - n * .02))
    d.line(pts + pts[:2], fill=(70, 10, 35, 255), width=int(n * .085), joint="curve"); d.polygon(pts, fill=(246, 45, 80, 255) if state == 0 else (120, 125, 150, 255))
    d.ellipse((n * .22, n * .22, n * .40, n * .36), fill=(255, 190, 205, 255) if state == 0 else (170, 175, 195, 255))
    if state: d.line([(n * .52, n * .2), (n * .43, n * .4), (n * .57, n * .52), (n * .46, n * .84)], fill=(40, 40, 70, 255), width=int(n * .05), joint="curve")
    return im.resize((s, s), Image.LANCZOS)
HB = sprite("hb", with_shadow(heart_img(230), 8, 10, .4, 20)); HBX = sprite("hbx", with_shadow(heart_img(230, 1), 8, 10, .4, 20))
HUDP = sprite("hudp", panel(290, 92, 46)); 
def hud(fr, t, a, lvl):
    X0, Y0 = 175, 178
    blit(fr, HUDP, X0, Y0, 1, a)
    for i in range(3): blit(fr, HB, X0 - 84 + 84 * i, Y0, .27 * (1 + .05 * math.sin(t * 5 + i)), a)
    g = 74; cx, cy = 385, 178                                   # sinking gauge: porthole filling with water
    if a > .5:
        cv2.circle(fr, (cx, cy), 48, NAVY, -1, cv2.LINE_AA); cv2.circle(fr, (cx, cy), 44, (255, 205, 70), -1, cv2.LINE_AA)
        R = 34; yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; m = xx ** 2 + yy ** 2 <= R * R; s = fr[cy - R:cy + R + 1, cx - R:cx + R + 1]
        w_ = yy > (R - 2 * R * lvl + 3 * np.sin(xx / 8 + t * 4)); s[m & ~w_] = (225, 246, 255); s[m & w_] = (0, 150, 190)

# ---- wheel puzzle
WC = (690, 378); WS = .665          # world centre / scale of 776px sprite
MOV = [3, -2, 5, -4]; COD = "4273"
NUMS = [sprite(("wn", i), num_badge(i + 1, 40, (255, 255, 255, 255))) for i in range(8)]; NUMH = [sprite(("wh", i), num_badge(i + 1, 40)) for i in range(8)]
def arrow_img():
    S = 3; im = Image.new("RGBA", (120 * S, 460 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = 60 * S; m = 230 * S
    p = [(c - 15 * S, m), (c - 15 * S, 92 * S), (c - 42 * S, 92 * S), (c, 26 * S), (c + 42 * S, 92 * S), (c + 15 * S, 92 * S), (c + 15 * S, m)]
    d.line(p + p[:2], fill=NAVY + (255,), width=14 * S, joint="curve"); d.polygon(p, fill=(233, 50, 110, 255)); d.line((c - 5 * S, m - 40 * S, c - 5 * S, 90 * S), fill=(255, 150, 185, 255), width=6 * S)
    d.ellipse((c - 34 * S, m - 34 * S, c + 34 * S, m + 34 * S), fill=NAVY + (255,)); d.ellipse((c - 27 * S, m - 27 * S, c + 27 * S, m + 27 * S), fill=(255, 208, 70, 255))
    return im.resize((120, 460), Image.LANCZOS)
ARR = sprite("arr", arrow_img())
DIG = [v(62.25), v(62.90), v(63.61), v(64.27)]; ST = [DIG[0] - 1.25, DIG[1] - .85, DIG[2] - 1.15, DIG[3] - .95]
def arrow_pos(t):
    p = 0
    for m, a, b in zip(MOV, ST, DIG):
        if t < a: break
        n = abs(m); u = cl((t - a) / (b - a - .05)) * n; i = min(n - 1, int(u)); f = ss((u - i) / .7) if u < n else 1
        p += math.copysign(i + f, m)
    return p
def wheel(fr, t, cam, sx, sy, s0, a=1):
    X, Y, k = w2s(cam, *WC); X += sx; Y += sy; s = WS * k * s0; blit(fr, WHEEL, X, Y, s, a, rot=0)
    p = arrow_pos(t); cur = int(round(p)) % 8; still = abs(p - round(p)) < .02
    for i in range(8):
        tt = T_BR + 5.4 + .09 * i
        if t < tt: continue
        an = i * math.pi / 4; r = 256 * s; on = i == cur and still and t > v(41.6)
        blit(fr, NUMH[i] if on else NUMS[i], X + r * math.sin(an), Y - r * math.cos(an), ob((t - tt) / .3) * s * (1.18 if on else 1), a)
    if t >= v(41.6): blit(fr, ARR, X, Y, ob((t - v(41.6)) / .35) * s * 1.0, a, rot=-45 * p)
def paper_img(hl=-1, done=0):
    S = 2; w, h = 470, 640; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w * S - 5, h * S - 5), radius=26 * S, fill=(255, 240, 178, 255), outline=(150, 100, 30, 255), width=6 * S)
    d.text((w * S / 2, 58 * S), L("ورقةُ القبطان"), font=font(56 * S), fill=(150, 60, 20, 255), anchor="mm")
    from PIL import ImageFont
    f = ImageFont.truetype(K + "fonts/Omnes-black.ttf", 84 * S)
    for i, m in enumerate(MOV):
        y = (165 + i * 122) * S; right = m > 0; col = (225, 60, 40, 255) if right else (20, 110, 200, 255)
        if i == hl or i < done: d.rounded_rectangle((20 * S, y - 56 * S, (w - 20) * S, y + 56 * S), radius=24 * S, fill=(255, 212, 80, 255) if i == hl else (200, 240, 190, 255))
        d.text((400 * S, y), str(abs(m)), font=f, fill=NAVY + (255,), anchor="mm"); d.text((250 * S, y + 2 * S), L("يمين") if right else L("يسار"), font=font(66 * S), fill=col, anchor="mm")
        cx, r = 92 * S, 36 * S; d.arc((cx - r, y - r, cx + r, y + r), 200 if right else 20 - 40, 520 if right else 340, fill=col, width=11 * S) if False else d.arc((cx - r, y - r + 8 * S, cx + r, y + r + 8 * S), 180, 360, fill=col, width=12 * S)
        ex = cx + (r - 6 * S) * (1 if right else -1); d.polygon([(ex - 24 * S, y + 2 * S), (ex + 24 * S, y + 2 * S), (ex, y + 38 * S)], fill=col)
    return with_shadow(im.resize((w, h), Image.LANCZOS), 8, 12, .4, 22)

# ---- top bar (10 rooms + 8 evidence)
def bar_img(done):
    im = Image.new("RGBA", (W, 130), (0, 0, 0, 0)); im.alpha_composite(Image.fromarray(A.BAR1 if done else A.BAR0), (0, 0)); return im
def kp_img(digits, st=0):
    S = 2; w, h = 640, 180; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 3, w * S - 4, h * S - 4), radius=42 * S, fill=(18, 30, 70, 238) if not st else (30, 150, 80, 242), outline=(255, 210, 90, 255), width=5 * S)
    lk = cimg("pad_broken" if st else "pad_locked", 148 * S, False); im.alpha_composite(lk, (int((92 if not st else 100) * S - lk.width / 2), 16 * S))
    for i in range(4):
        x0 = (188 + i * 108) * S; d.rounded_rectangle((x0, 32 * S, x0 + 92 * S, 148 * S), radius=18 * S, fill=(255, 255, 255, 255)); ch = digits[i] if i < len(digits) else "?"
        d.text((x0 + 46 * S, 93 * S), ch, font=font(84 * S), fill=NAVY + (255,) if ch != "?" else (170, 175, 200, 255), anchor="mm")
    return with_shadow(im.resize((w, h), Image.LANCZOS), 6, 8, .35, 18)
BAR0, BAR1 = A.BAR0, A.BAR1; EV = A.EV_SLOT
# ---- map
ROOM = {1: (1130, 260), 2: (683, 285), 3: (460, 520), 4: (913, 285), 5: (235, 285), 6: (460, 285), 7: (683, 590), 8: (222, 540), 9: (913, 540), 10: (1140, 520)}
NAMES = {1: "القيادة"}
COLS = A.TILE_COL; POPS = [v(23.31) + .2 + .22 * i for i in range(10)]
MARK = sprite("mark", lambda: tops("T08", 190))
PATH = [(290, 386), (1075, 386), (1085, 345), (1120, 280)]
def along(p):
    seg = [math.dist(PATH[i], PATH[i + 1]) for i in range(3)]; d = p * sum(seg)
    for i, s in enumerate(seg):
        if d <= s or i == 2: u = min(1, d / s); return PATH[i][0] + (PATH[i + 1][0] - PATH[i][0]) * u, PATH[i][1] + (PATH[i + 1][1] - PATH[i][1]) * u, i
        d -= s
def map_scene(t):
    z = ss((t - (T_BR - .75)) / .8); cam = (688 + (1130 - 688) * z, 384 + (230 - 384) * z, 1376 - 940 * z)
    sy = 6 * math.sin(t * 1.6); fr = cam_frame(MAP, *cam, 0, sy); w0 = v(32.3); p = ss((t - w0) / 1.35); k = w2s(cam, 0, 0)[2]
    mx, my, si = along(p); S = lambda q: tuple(int(c) for c in w2s(cam, *q)[:2])
    if t > w0:
        q = [S(PATH[i]) for i in range(si + 1)] + [S((mx, my))]
        for a, b in zip(q, q[1:]): cv2.line(fr, a, b, (233, 50, 110), int(9 * k / 1.4), cv2.LINE_AA)
    for n in range(1, 11):
        if t < POPS[n - 1]: continue
        X, Y, _ = w2s(cam, *ROOM[n]); s = .72 * k / 1.4 * ob((t - POPS[n - 1]) / .3)
        if n == 1: s *= 1 + .1 * cl((t - v(33)) / .3) * math.sin(t * 9)
        blit(fr, sprite(("mt", n), lambda: with_shadow(tile_img(n, COLS[(n - 1) % 6], 120), 5, 7, .45, 14)), X, Y - 10 + sy, s)
    walk = 0 < p < 1; X, Y, _ = w2s(cam, mx, my); hop = -abs(math.sin(t * 14)) * 12 if walk else 0
    blit(fr, MARK, X, Y - 62 * k / 1.4 + hop + sy, k / 1.4 * .85, 1, rot=5 * math.sin(t * 14) if walk else 0)
    return fr

# ---- cameras (world 1376x768)
WIDE = (688, 384, 1340)
CAM_C = [(0, 728, 330, 1000), (v(1.7), 688, 384, 1340), (v(4.3), 688, 384, 1340), (C1b + 1.6, 700, 360, 1240), (T_TITLE, 688, 384, 1330)]
CAM_H = [(T_HALL, 688, 400, 1000), (v(19.0), 688, 400, 760), (v(20.5), 688, 384, 1300), (T_MAP, 688, 384, 1330)]
CAM_B = [(T_BR, *WIDE), (v(37.0), *WIDE), (v(37.6), 1040, 390, 650), (v(39.3), 1048, 390, 630), (v(40.1), *WIDE), (v(65.0), *WIDE), (v(65.5), 1010, 400, 710),
         (v(66.35), 1018, 400, 690), (v(66.9), *WIDE), (v(68.4), *WIDE), (v(69.1), 690, 600, 580), (v(71.2), 690, 600, 540), (v(72.2), *WIDE)]
FL = [v(17.12), v(35.0), v(40.6), v(52.2), C2a + 4.6, v(68.0), v(73)]        # lightning
def flash(t): return max([0] + [math.exp(-(t - a) * 7) * (1 if (t - a) < .09 or (t - a) > .15 else .2) for a in FL if 0 <= t - a < .7])
WINS = [(250, 108, 470, 325), (497, 108, 880, 322), (906, 108, 1125, 322)]
rn = np.random.RandomState(4); DROPS = rn.rand(70, 4)
def rain(fr, cam, t, sx, sy):
    for a, b, c, d in DROPS:
        w = WINS[0 if a < .25 else (1 if a < .75 else 2)]; x = w[0] + 18 + b * (w[2] - w[0] - 40); y = w[1] + 6 + ((c + t * (1.6 + d)) % 1) * (w[3] - w[1] - 40)
        X, Y, k = w2s(cam, x, y); L = (14 + 12 * d) * k; cv2.line(fr, (int(X + sx), int(Y + sy)), (int(X - L * .35 + sx), int(Y + L + sy)), (170, 220, 255), 3, cv2.LINE_AA)
DP = np.array([(1266, 215), (1275, 180), (1300, 160), (1376, 142), (1376, 700), (1290, 650), (1270, 625)], np.int32) * SB
def door_open(u):
    b = BR.copy(); m = np.zeros(b.shape[:2], np.uint8); cv2.fillPoly(m, [DP], 255, cv2.LINE_AA); x0 = 1250 * SB; reg = b[:, x0:].copy(); wd = reg.shape[1]; s = int(wd * 1.0 * u)
    g = np.zeros_like(reg); yy = np.linspace(0, 1, reg.shape[0])[:, None]; g[:] = (np.array([255, 248, 200]) * (1 - yy[..., None]) + np.array([255, 196, 70]) * yy[..., None]).astype(np.uint8)
    if s < wd: g[:, s:] = reg[:, :wd - s]; 
    if s > 6: g[:, max(0, s + 28):s + 34] = (90, 20, 50)
    g[:, :min(wd, s + 28)] = (np.array([255, 248, 200]) * (1 - yy[..., None]) + np.array([255, 196, 70]) * yy[..., None]).astype(np.uint8)
    al = (m[:, x0:, None] / 255.0); b[:, x0:] = (reg * (1 - al) + g * al).astype(np.uint8); return b
_door = {}
POSES = [(0.0, "T29"), (v(2.86), "T27"), (v(7.1), "T13"), (C1a + .3, "T28"), (v(8.97), "T10"), (v(10.67), "T46"), (T_TITLE, "T18"), (v(16.21), "T29"), (T_HALL, "T22"), (v(19.3), "T29"),
         (v(20.67), "T02"), (T_BR, "T08"), (v(37.13), "T12"), (v(39.52), "T10"), (v(41.69), "T12"), (v(46.21), "T20"), (v(50.48), "T27"), (v(59.31), "T13"), (C2a + .4, "T28"), (v(61.12), "T12"),
         (v(65.06), "T55"), (v(66.41), "T13"), (v(68.57), "T22"), (v(71.47), "T46"), (v(73.10), "T28")]
def pose_at(t):
    p = POSES[0]
    for q in POSES:
        if t >= q[0]: p = q
    return p
CAPS = [(0.1, v(1.75), "الماءُ يدخلُ إلى الغرفة!", "big"), (v(1.92), v(2.75), "بسرعة!", "big"), (v(2.86), C1b, "أيُّ قطعةٍ تسدُّ الثقب؟", "cap"), (v(7.16), C1a - .1, "معك 5 ثوانٍ!", "gold"),
        (v(8.97), v(10.55), "القطعةُ رقم 2!", "cap"), (v(10.67), T_TITLE, "أحسنت!", "green"),
        (v(12.0), v(16.05), "اهربْ من السفينة!", "title"), (v(12.96), v(16.05), "صعدتُ إلى السفينةِ في رحلةٍ هادئة…", "cap"), (v(16.21), v(17.05), "وفجأة!", "big"), (v(17.12), T_HALL, "هبّتِ العاصفة!", "big"),
        (v(18.49), v(20.55), "وسُرقتِ البوصلةُ الذهبية!", "cap"), (v(20.67), T_MAP, "ومن دونِها… سنتوهُ في البحر!", "cap"),
        (v(23.31), v(26.8), "10 غرف… وفي كلِّ غرفةٍ لغز!", "cap"), (v(26.90), v(29.3), "ومعك 3 قلوبٍ فقط!", "cap"), (v(29.46), v(32.2), "كلُّ جوابٍ خاطئ… يُفقدُك قلباً!", "cap"), (v(32.37), T_BR - .1, "فهل تصلُ معي إلى النهاية؟", "cap"),
        (v(37.13), v(39.4), "البابُ مقفلٌ بأربعةِ أرقام!", "cap"), (v(39.52), v(41.5), "السرُّ في دفّةِ السفينة!", "cap"), (v(41.69), v(44.2), "السهمُ يقفُ الآن على الرقم 1", "cap"),
        (v(44.47), v(46.0), "اتبعْ ورقةَ القبطان!", "cap"), (v(46.21), C2b, "بعدَ كلِّ حركة… اكتبِ الرقمَ الذي يقفُ عندَه السهم!", "cap"),
        (v(65.06), v(66.3), "انفتحَ الباب!", "green"), (v(66.41), v(68.4), "هل أخطأت؟ احذفْ قلباً!", "cap"),
        (v(68.57), v(71.3), "وعلى الأرض… منديلٌ عليه طحين!", "cap"), (v(71.47), v(72.95), "هذا دليلُنا الأوّل!", "cap"), (v(73.10), v(73.82) + .5, "فمن صاحبُه؟", "big"),
        (v(73.82) + .7, END, "التالي: المطبخ… مَن الطبّاخُ المزيّف؟", "gold")]
def sq(fr, img, u):
    return cv2.addWeighted(img, 1 - u, fr, u, 0)
def shake(t):
    sx = sy = 0
    for a, m in ((0, 16), (v(1.9), 12), (v(9.15), 14), (v(16.21), 12), (v(17.12), 30), (v(19.2), 16), (v(37.2), 8), (v(65.06), 14)):
        if a <= t < a + .5: k = 1 - (t - a) / .5; sx += m * k * math.sin(t * 90); sy += m * k * math.cos(t * 77)
    return sx, sy

def cabin(t):
    sx, sy = shake(t); sy += 7 * math.sin(t * 1.9); cam = track(CAM_C, t); fr = cam_frame(CAB, *cam, sx, sy); X, Y, k = w2s(cam, *HP); X += sx; Y += sy; hs = .78 * k / 1.43
    fx = v(9.0) + .75; fixed = t >= fx
    if not fixed: blit(fr, HIMG, X, Y, hs); jet(fr, X, Y + 10, hs, t, 1.0 if t < fx - .1 else (fx - t) / .1)
    else: blit(fr, PPLAIN, X, Y, hs * (1 + .25 * math.exp(-(t - fx) * 9)))
    # hole outline hint while water runs
    if not fixed and t > v(2.4):
        p = np.array([(X + x * HR * hs, Y + y * HR * hs) for x, y in HOLE], np.int32); g = .5 + .5 * math.sin(t * 7); cv2.polylines(fr, [p], True, (255, int(210 + 40 * g), 60), int(7 + 4 * g), cv2.LINE_AA)
    lvl = 150 * ss(t / 8) + 110 * cl((t - 8) / 6)
    if fixed: lvl *= 1 - .75 * ss((t - fx) / 2)
    draw_tops(fr, t, W - 235, 0.92); water(fr, t, lvl)
    a = fio(t, v(3.0), T_TITLE - .5, .25)
    if t >= v(3.0):
        PY = 755; blit(fr, sprite("ppan", lambda: panel(1080, 330, 50)), W / 2, PY + 8, .9 + .1 * ob((t - v(3)) / .3), a)
        for i in range(3):
            tp = v(3.25) + .22 * i; say = v((4.65, 5.39, 6.18)[i]); s = ob((t - tp) / .35) * (1 + .16 * fio(t, say, say + .5, .12)) if t >= tp else 0
            x, y, r = SLOT[i], PY, 0
            if i == 1 and t >= v(9.0):
                u = ss((t - v(9.0)) / .75); x += (X - x) * u; y += (Y - y) * u - 90 * math.sin(math.pi * u); s = 1 + (hs - 1) * u; r = 360 * u
                if fixed: s = 0
            blit(fr, PIMG[i], x + 25, y, s, a, rot=r)
            if not (i == 1 and t >= v(9.0)): blit(fr, sprite(("pn", i), lambda: num_badge(i + 1, 38)), x - 118, y - 98, s, a)
            if i != 1 and t >= fx: blit(fr, sprite("icx", lambda: Image.open(K + "short21/raw22/ic_x.png").convert("RGBA")), x + 25, y, 2.0 * ob((t - fx) / .3), a)
    if fixed:
        blit(fr, sprite("ick", lambda: Image.open(K + "short24/raw22/ic_check.png").convert("RGBA")), X + 105, Y - 80, 1.7 * ob((t - fx) / .3)); confetti(fr, t, fx, X, Y, 70, 3)
        for j in range(9):
            u = cl((t - fx) / .6); an = j * .7; blit(fr, SPK, X + math.cos(an) * 260 * u, Y + math.sin(an) * 220 * u, .5, 1 - u)
    watch(fr, t, C1a, 5, 210, 480)
    return fr
def watch(fr, t, c0, n0, x, y):
    if not (c0 - 1.3 <= t < c0 + n0 + .3): return
    k10 = max(0, min(n0, n0 - (t - c0))); n = math.ceil(k10); q = round(k10 * 10 / n0 * 4) / 4; key = ("sw", n, q)
    if key not in _sc: _sc[key] = npa(stopwatch(n, q))
    ph = (t - c0) % 1 if t >= c0 else 0
    blit(fr, _sc[key], x, y, ob((t - c0 + 1.3) / .35) * 1.1 * (1 + .07 * (1 - ss(ph * 3))), fio(t, c0 - 1.3, c0 + n0 + .3, .2), rot=5 * math.sin(t * 25) if k10 < 3.5 else 0)
ENV = None
TH = {"T18": 780, "T55": 780, "T02": 820, "T10": 840, "T13": 840}          # wide poses a little smaller
def draw_tops(fr, t, x, hs=1.0):
    """half body, large, cut by the bottom edge"""
    pt, pn = pose_at(t); h = TH.get(pn, 900); spr = sprite(("tops", pn, h), lambda: tops(pn, h)); e = ENV[min(len(ENV) - 1, int(t * FPS))]
    bob = -16 * e * abs(math.sin(t * 9)); pop = .94 + .06 * ob((t - pt) / .3); hw = (spr.shape[1] - 104) * pop / 2; m = 12
    x = min(x, W - m - hw) if x > W / 2 else max(x, m + hw)
    top = {"T28": 440, "T10": 400}.get(pn, 520); blit(fr, spr, x, top - 52 + spr.shape[0] / 2 + bob + (1 - pop) * 300, pop)
def title(t):
    u = t - T_TITLE; i = int(u * FPS) % 240 + 1; fr = cv2.cvtColor(cv2.imread(M + f"in/clip_{i:03d}.jpg"), cv2.COLOR_BGR2RGB); sx, sy = shake(t)
    z = 1.05 + .10 * ss((t - v(16.2)) / 1.2) + .0; Mx = np.float32([[z, 0, W / 2 * (1 - z) + sx], [0, z, H / 2 * (1 - z) + sy]]); fr = cv2.warpAffine(fr, Mx, (W, H), borderMode=cv2.BORDER_REFLECT)
    if v(16.2) <= t: fr = cv2.convertScaleAbs(fr, alpha=1 - .25 * ss((t - v(16.2)) / .3))
    draw_tops(fr, t, W - 260); return fr
def hall(t):
    sx, sy = shake(t); sy += 6 * math.sin(t * 1.7); cam = track(CAM_H, t); fr = cam_frame(HALL, *cam, sx, sy); g = v(19.2); X, Y, k = w2s(cam, 684, 412); X += sx; Y += sy
    if t < g + .25:
        u = cl((t - g) / .25); blit(fr, COMP, X, Y - 90 * u, .27 * k * (1 + .06 * math.sin(t * 8)) * (1 + .4 * u), 1 - u, rot=200 * u)
        for j in range(5):
            ph = (t * 1.3 + j / 5) % 1; an = j * 1.26; blit(fr, SPK, X + math.cos(an) * 70 * k, Y + math.sin(an) * 55 * k, .5 * math.sin(math.pi * ph), math.sin(math.pi * ph))
    if g <= t < g + .7:
        u = (t - g) / .7
        for j in range(10):
            an = j * .628; r = 150 * k * ss(u); cv2.circle(fr, (int(X + math.cos(an) * r), int(Y + math.sin(an) * r * .8)), int(42 * k * (1 - u)) + 1, (250, 240, 255), -1, cv2.LINE_AA)
    if t >= g + .15:
        blit(fr, sprite("stol", lambda: txt("اختفت!", 170, RED, stroke=12, sfill=WHITE)), W / 2, 215, ob((t - g - .15) / .3), fio(t, g + .15, v(20.6), .15), rot=-5)
        u = ob((t - g - .2) / .5); blit(fr, CSH, -250 + 620 * u, H - 330 + 5 * math.sin(t * 11), .98, 1)
    if t >= v(20.67):
        for j in range(3): blit(fr, sprite("qm", lambda: fancy("؟", 170)), 660 + 300 * j, 300 - 30 * math.sin(t * 3 + j), ob((t - v(20.7) - .15 * j) / .3), 1, rot=10 * math.sin(t * 4 + j))
    draw_tops(fr, t, W - 300); return fr
def mapp(t):
    fr = map_scene(t); a0 = v(26.9)
    if a0 <= t < v(32.3):
        for i in range(3):
            tp = a0 + .15 + .2 * i; u = ss((t - v(31.75)) / .5); x, y = W / 2 + (i - 1) * 270, 520; x += (91 + 84 * i - x) * u; y += (178 - y) * u; s = (1.1 + (.27 - 1.1) * u) * ob((t - tp) / .35) * (1 + .05 * math.sin(t * 7 + i)) if t >= tp else 0
            c0, c1 = v(30.83), v(31.7); lost = i == 2 and c0 <= t < c1
            if lost: s *= 1 + .3 * math.exp(-(t - c0) * 8)
            blit(fr, HBX if lost else HB, x, y, s, 1, rot=10 * math.exp(-(t - c0) * 5) * math.sin((t - c0) * 40) if lost else 0)
    if t >= v(32.25): hud(fr, t, cl((t - v(32.25)) / .2), .24)
    return fr
def bridge(t):
    sx, sy = shake(t); sx += 5 * math.sin(t * 1.1); sy += 8 * math.sin(t * 1.7); cam = track(CAM_B, t); op = ss((t - v(65.1)) / .8); q = int(op * 24)
    if q and q not in _door: _door.clear(); _door[q] = door_open(q / 24)
    fr = cam_frame(_door[q] if q else BR, *cam, sx, sy); rain(fr, cam, t, sx, sy)
    wa = max(1 - ss((t - v(65.9)) / .4), ss((t - v(72.0)) / .4)); ws = ob((t - T_BR - .2) / .5)
    if wa > 0 and t > T_BR + .2: wheel(fr, t, cam, sx, sy, ws * (.6 + .4 * wa), wa)
    # clue on the floor
    X, Y, k = w2s(cam, 690, 640)
    if v(68.75) <= t < v(71.5):
        s = .42 * k * ob((t - v(68.75)) / .4); blit(fr, CLOTH, X + sx, Y + sy, s, 1, rot=6 * math.sin(t * 2))
        for j in range(4):
            ph = (t * 1.5 + j / 4) % 1; blit(fr, SPK, X + (-75 + 50 * j) * k, Y - (50 + 16 * (j % 2)) * k, .8 * math.sin(math.pi * ph), math.sin(math.pi * ph))
    fl = v(71.5)
    if fl <= t < fl + .75:
        u = ss((t - fl) / .75); X, Y, k = w2s(track(CAM_B, fl), 690, 640); blit(fr, CLOTH, X + (EV[0] - X) * u, Y + (EV[1] - Y) * u - 250 * math.sin(math.pi * u), .42 * k * (1 - u) + .15 * u, 1, rot=360 * u)
    # captain + paper
    ca, cb = v(44.3), v(46.1)
    if ca <= t < cb + .5:
        u = ob((t - ca) / .45) * (1 - ss((t - cb) / .4)); blit(fr, CPA, -260 + 590 * u, H - 330 + 4 * math.sin(t * 6), .98)
    if v(45.9) <= t < v(65.3):
        hl = -1; done = 0
        for i, a_ in enumerate((50.48, 52.47, 54.48, 56.80)):
            if v(a_) <= t < v(a_) + 2.0: hl = i
        for i in range(4):
            if ST[i] - .15 <= t: hl = i if t < DIG[i] + .35 else -1; done = i + (t >= DIG[i])
        s = ob((t - v(45.9)) / .4) * (1 + .02 * math.sin(t * 3)); blit(fr, sprite(("pap", hl, done), lambda: paper_img(hl, done)), 265, 640, .94 * s, fio(t, v(45.9), v(65.3), .25), rot=2)
    # keypad code
    if v(37.3) <= t < v(39.45): blit(fr, sprite(("kp", "", 0), lambda: kp_img("")), W / 2 - 160, 640, ob((t - v(37.3)) / .35), fio(t, v(37.3), v(39.45), .2)); A.padlock(fr, t, v(37.3), v(39.45), W / 2 - 160, 420)
    if v(61.12) <= t < v(66.3):
        n = sum(t >= x for x in DIG); st = int(t >= v(65.06)); s = 1 + .08 * (fio(t, DIG[n - 1], DIG[n - 1] + .3, .1) if n else 0)
        blit(fr, sprite(("kp", COD[:n], st), lambda: kp_img(COD[:n], st)), W / 2, 985, ob((t - v(61.12)) / .35) * s * .98, fio(t, v(61.12), v(66.3), .2))
    A.padlock(fr, t, v(65.06), v(66.3), W / 2 - 60, 560, True); confetti(fr, t, v(65.1), W / 2, 450, 70, 5)
    if v(66.41) <= t < v(68.4):
        c0 = v(67.38); lost = t >= c0; blit(fr, HBX if lost else HB, W / 2, 520, 1.9 * ob((t - v(66.41)) / .35) * (1 + .3 * math.exp(-(t - c0) * 8) * lost + .04 * math.sin(t * 8)), fio(t, v(66.41), v(68.4), .2), rot=12 * math.exp(-(t - c0) * 5) * math.sin((t - c0) * 40) if lost else 0)
    f = flash(t); 
    if f > .02: fr = cv2.addWeighted(fr, 1 - .55 * f, np.full_like(fr, 255), .55 * f, 0)
    if not (v(37.1) <= t < v(39.9)): draw_tops(fr, t, W - 235 if t < v(65.0) else 250, .92)
    else: draw_tops(fr, t, 260, 1.0)
    a = ss((t - T_BR - .2) / .4); got = t >= fl + .75; blit(fr, BAR1 if got else BAR0, W / 2, 65 - 80 * (1 - a), 1, a)
    if got: blit(fr, CLOTH, EV[0], EV[1], .14 * ob((t - fl - .75) / .3))
    hud(fr, t, 1, .24 + .10 * cl((t - T_BR) / 40)); watch(fr, t, C2a, 10, W - 235, 330)
    b0, b1 = T_BR + .2, v(36.95)
    if b0 <= t < b1:
        a = fio(t, b0, b1, .25); s = ob((t - b0) / .4); blit(fr, sprite("ban1", lambda: fancy("الغرفة 1", 150)), W / 2, 430, s, a)
        if t >= v(35.6): blit(fr, sprite("ban2", lambda: panel_txt("غرفةُ القيادة", 88)), W / 2, 610, ob((t - v(35.6)) / .35), a)
    return fr
CY = dict(A.CAP_Y); CY["title"] = 215
SC = [(0, cabin), (T_TITLE, title), (T_HALL, hall), (T_MAP, mapp), (T_BR, bridge)]
def frame(t):
    i = max(j for j, (a, _) in enumerate(SC) if t >= a); a, f = SC[i]; fr = f(t)
    if i and t < a + .3: fr = sq(fr, SC[i - 1][1](t), ss((t - a) / .3))
    for t0, t1, s_, kind in CAPS:
        if t0 <= t < t1:
            s = ob((t - t0) / .35) if kind != "cap" else .9 + .1 * ob((t - t0) / .3); spr = sprite(("cap", s_, kind), lambda: A.cap_sprite(s_, kind)); s *= min(1, 1720 / spr.shape[1])
            y = CY[kind]
            if f is bridge and kind in ("big", "gold", "green"): y = 330
            if f is cabin and kind != "cap": y = 905 if t < v(2.8) else 500
            blit(fr, spr, W / 2, y, s, fio(t, t0, t1, .2))
    if t > END - .5: u = cl((END - t) / .5); fr = cv2.addWeighted(fr, u, np.full_like(fr, 255), 1 - u, 0)
    return fr
def build_audio():
    a = M + "audio/"; b = [0] + [vw(c) for c, _ in CUTS]; e = [vw(c) for c, _ in CUTS] + [80]; n = len(b)
    fc = "[0]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,asplit=" + str(n) + "".join(f"[s{i}]" for i in range(n)) + ";"
    fc += "".join(f"[s{i}]atrim={b[i]}:{e[i]},asetpts=PTS-STARTPTS,adelay={int((b[i] + sum(g for _, g in CUTS[:i])) * 1000)}:all=1[d{i}];" for i in range(n))
    fc += "".join(f"[d{i}]" for i in range(n)) + f"amix=inputs={n}:duration=longest:normalize=0,apad=whole_dur={END},atrim=0:{END}[o]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a + "ship1.mp3", "-filter_complex", fc, "-map", "[o]", "-ar", "44100", "-ac", "1", a + "sv.wav"], check=True)
    with wave.open(a + "sv.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    h = 1470; env = np.array([np.sqrt(np.mean(x[i * h:(i + 1) * h] ** 2) + 1e-9) if i * h < len(x) else 0 for i in range(int(END * FPS) + 2)]); return np.convolve(env / env.max(), np.ones(3) / 3, "same")
def build_fx():
    a = M + "audio/"; rg = np.random.default_rng(3); SR = sfx.SR
    def thunder():
        n = int(SR * 1.9); u = np.arange(n) / SR; x = sfx.lowpass(rg.normal(0, 1, n), 200 + 1500 * np.exp(-u * 5)); return .8 * x / abs(x).max() * np.exp(-u * 2.1)
    def splash():
        n = int(SR * .7); u = np.arange(n) / SR; x = sfx.lowpass(rg.normal(0, 1, n), 2600 * np.exp(-u * 3) + 300); return .7 * x / abs(x).max() * np.exp(-u * 5) * np.minimum(1, u / .01)
    sfx.FX.update(thud=sfx.thud, tick=sfx.lock_tick, chime=sfx.FX["ding"], thunder=thunder, splash=splash); fx = v(9.0) + .75; g = v(19.2)
    ev = [(0, "splash", 1), (.1, "popB", .7), (1.92, "drum", .8), (3.0, "whooshS", .7)] + [(3.25 + .22 * i, "popB", .6) for i in range(3)] + [(x, "pop", .6) for x in (4.65, 5.39, 6.18)] + [(7.5, "popB", .7)]
    ev += [(C1a + i, "tick", .9) for i in range(5)] + [(C1b, "ding", .7), (v(9.0), "whoosh", .8), (fx, "thud", 1), (fx + .05, "right", .9), (fx + .3, "splash", .4)]
    ev += [(T_TITLE - .1, "whooshD", .8), (v(12.0), "thud", .8), (v(12.05), "chime", .6), (v(16.21), "drum", .9), (v(17.12), "thunder", 1.1)]
    ev += [(T_HALL - .1, "whoosh", .7), (v(18.6), "chime", .5), (g, "whooshD", .9), (g + .15, "wrong", .7), (g + .25, "boing", .6), (v(20.75), "popB", .6), (v(20.95), "popS", .6)]
    ev += [(T_MAP - .1, "whooshD", .7)] + [(p, "popS", .7) for p in POPS] + [(v(26.9) + .15 + .2 * i, "coin", .6) for i in range(3)] + [(v(30.83), "wrong", .9), (v(31.7), "ding", .5), (v(31.8), "whooshS", .7), (v(32.25), "coin", .6)] + [(v(32.4) + .2 * i, "click", .45) for i in range(6)]
    ev += [(T_BR - .3, "whooshD", .8), (T_BR + .25, "popB", .8), (T_BR + .3, "thud", .7), (v(35.6), "chime", .6), (v(37.15), "whooshS", .6), (v(37.35), "lock", .9), (v(39.6), "whoosh", .6), (v(41.6), "popB", .8), (v(44.3), "whooshS", .7), (v(45.9), "popB", .7)]
    ev += [(T_BR + 5.4 + .09 * i, "popS", .5) for i in range(8)] + [(v(x), "click", .9) for x in (50.48, 52.47, 54.48, 56.80)] + [(v(59.35), "popB", .8)] + [(C2a + i, "tick", .9) for i in range(10)] + [(C2b, "ding", .7)]
    for m, s0, d in zip(MOV, ST, DIG): ev += [(s0 + (i + .5) / abs(m) * (d - s0 - .05), "click", .8) for i in range(abs(m))] + [(d, "coin", .8)]
    ev += [(v(65.06), "right", 1), (v(65.08), "lock", .8), (v(65.1), "rattle", .7), (v(66.41), "popB", .7), (v(67.38), "wrong", .8), (v(68.5), "whooshS", .7), (v(68.8), "ding", .8), (v(71.5), "whoosh", .7), (v(71.5) + .75, "coin", .9), (v(73.1), "boing", .6), (v(73.82) + .7, "whooshD", .8), (v(73.82) + .8, "popB", .8)]
    ev += [(x + .12, "thunder", .45) for x in FL[1:]]
    sfx.build(sorted(ev), END, a + "sf.wav"); MU2.music(a + "sm.wav", END, C2a, C2b)
    n = int(SR * END); u = np.arange(n) / SR; x = rg.normal(0, 1, n); x = sfx.lowpass(x, 700.); x /= abs(x).max()      # sea / leak bed
    e = np.where(u < fx, .34, .07) * (1 + .35 * np.sin(u * 1.7)); e = np.convolve(e, np.ones(4410) / 4410, "same")
    with wave.open(a + "sb.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x * e, -1, 1) * 32767).astype(np.int16).tobytes())
if __name__ == "__main__":
    ENV = build_audio(); mode = sys.argv[1]
    if mode == "still":
        for s in sys.argv[2:]:
            f = frame(float(s)); cv2.imwrite(f"/tmp/s_{s}.jpg", cv2.cvtColor(cv2.resize(f, (960, 540), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2BGR))
    elif mode == "fx": build_fx()
    else:
        i0, i1 = int(sys.argv[2]), int(sys.argv[3]); t0 = time.time()
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-threads", "1", "-pix_fmt", "yuv420p", "-vf", "scale=out_color_matrix=bt709", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", M + f"out/sp_{sys.argv[4]}.mp4"], stdin=subprocess.PIPE)
        for i in range(i0, i1): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); p.wait(); print("done", i0, i1, round(time.time() - t0))
