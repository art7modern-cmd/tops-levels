"""Vertical Short 1080x1920 «وين التاكسي؟» — tracking game (shell game with taxis), our version of a 6M-view format.
12 taxis in a 3x4 grid on a top-down Arab avenue (B61); the yellow one (E170) turns white, then groups of 2-4 cars orbit
and swap for SH seconds, speeding up; heads of our characters pop out of random roofs. Numbers ١..١٢ right-to-left,
then the logo card (blurred background, logo, follow pill) and a seamless loop back to the start.
Run from kit_short/short19:  python3 ../tools/short19.py [t,…]"""
import sys, os, math, subprocess, functools, random, colorsys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import short9 as K
from short9 import (W, H, NAVY, WHITE, YEL, RED, cl, ob, oc, ic, io, lerp, bump, with_shadow, put, paste_clip,
                    crown, sparkle, draw_logo, wash, ar)
from short14 import txt
import omnes as OM

GAP, SH = 7.05, 20.0                                  # the shuffle is inserted into the voice here
def T(x): return x + (SH if x > GAP else 0)
S0, S1 = GAP, GAP + SH                                # shuffle window (video time)
WHERE, WRITE, IFK, GENIUS, FOLLOW = T(7.20), T(8.17), T(10.0), T(10.98), T(12.64)
END = T(16.77) + 1.0
LOOP = 0.5                                            # last LOOP seconds cross-fade into frame 0

# ---------------------------------------------------------------- grid
XS = [742.5, 540.0, 337.5]                            # right → left, so ١ is top-right (Arabic order)
YS = [560.0, 905.0, 1250.0, 1595.0]
SLOT = [(XS[c], YS[r]) for r in range(4) for c in range(3)]
DX, DY = 202.5, 345.0
CAR_H = 258
TARGET0 = 4                                           # starts in the middle of the second row

@functools.lru_cache(None)
def bg():
    im = Image.open("raw/B61.jpg").convert("RGB").crop((471, 0, 903, 768)).resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(1.05).filter(ImageFilter.UnsharpMask(3, 70, 2))
    return im.convert("RGBA")
BLEND, SPEED = 265, 1000.0                             # seamless tile overlap (px) and road speed (px/s)
@functools.lru_cache(None)
def road_tile():
    a = np.asarray(bg().convert("RGB")).astype(np.float32); B = BLEND
    k = np.linspace(0, 1, B)[:, None, None]
    top = a[H - B:] * (1 - k) + a[:B] * k                # the bottom of the picture fades into its top
    tile = np.concatenate([top, a[B:H - B]], 0)           # height H - B, wraps seamlessly
    return np.concatenate([tile, tile, tile], 0).clip(0, 255).astype(np.uint8)
TH = H - BLEND
@functools.lru_cache(None)
def wide_tile():
    """the whole B61 picture at the same scale, made seamless the same way (for the zoomed-out opening)"""
    im = Image.open("raw/B61.jpg").convert("RGB"); im = im.resize((int(im.width * H / im.height), H), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(1.05).filter(ImageFilter.UnsharpMask(3, 70, 2))
    a = np.asarray(im).astype(np.float32); B = BLEND
    k = np.linspace(0, 1, B)[:, None, None]
    tile = np.concatenate([a[H - B:] * (1 - k) + a[:B] * k, a[B:H - B]], 0).clip(0, 255).astype(np.uint8)
    return np.concatenate([tile] * 4, 0)
WCX = (471 + 216) * H / 768                              # the road centre in the wide picture
ZOOM0, ZT = 0.5, 2.9                                     # opening: far away, then fly down to the convoy
def zoomed(cv, t, z):
    wt = wide_tile(); off = int((SPEED * t) % TH); y0 = TH - off + TH      # same scroll phase as road(t), one tile down
    hw, hh = W / 2 / z, H / 2 / z; cy = y0 + H / 2
    reg = Image.fromarray(wt[int(cy - hh):int(cy + hh), int(WCX - hw):int(WCX + hw)]).resize((W, H), Image.BILINEAR).convert("RGBA")
    small = cv.resize((int(W * z), int(H * z)), Image.BILINEAR)
    reg.alpha_composite(small, ((W - small.width) // 2, (H - small.height) // 2))
    return reg
def road(t):
    off = int((SPEED * t) % TH)                           # the road slides down → the convoy drives up
    tl = road_tile(); y0 = TH - off
    return Image.fromarray(tl[y0:y0 + H]).convert("RGBA")
@functools.lru_cache(None)
def sprite(kind):
    im = Image.open("cut/taxi.png").convert("RGBA")
    im = im.resize((int(im.width * CAR_H / im.height), CAR_H), Image.LANCZOS)
    if kind == "white":
        a = np.asarray(im).astype(np.float32) / 255
        rgb = a[..., :3]; mx = rgb.max(-1); mn = rgb.min(-1)
        sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        yellow = (r > 0.45) & (g > 0.35) & (b < g * 0.75) & (sat > 0.3) & (r - g < 0.35)
        lum = 0.55 * mx + 0.45 * (0.3 * r + 0.59 * g + 0.11 * b)
        w = np.clip(0.62 + 0.42 * lum, 0, 1)
        new = np.stack([w * 0.97, w * 0.98, w], -1)
        rgb = np.where(yellow[..., None], new, rgb)
        a = np.concatenate([rgb, a[..., 3:]], -1)
        im = Image.fromarray((a * 255).astype(np.uint8), "RGBA")
    return with_shadow(im, 10, 10, 0.45, 26)
@functools.lru_cache(maxsize=200)
def car_rot(kind, deg):
    im = sprite(kind)
    return im.rotate(deg, Image.BICUBIC, expand=True) if deg else im
@functools.lru_cache(maxsize=64)
def car_mix(k):                                        # yellow → white (k in 0..20)
    return Image.blend(sprite("yellow"), sprite("white"), k / 20)

# ---------------------------------------------------------------- the shuffle plan
def neighbours():
    rc = lambda s: (s // 3, s % 3)
    groups = []
    for s in range(12):
        r, c = rc(s)
        for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
            r2, c2 = r + dr, c + dc
            if 0 <= r2 < 4 and 0 <= c2 < 3: groups.append([s, r2 * 3 + c2])
    for r in range(3):
        for c in range(2):
            blk = [r * 3 + c, r * 3 + c + 1, (r + 1) * 3 + c, (r + 1) * 3 + c + 1]
            groups.append(blk)
            for drop in range(4): groups.append([x for i, x in enumerate(blk) if i != drop])
    return groups
GROUPS = neighbours()

def order_cycle(g, d):
    cx = sum(SLOT[s][0] for s in g) / len(g) / DX; cy = sum(SLOT[s][1] for s in g) / len(g) / DY
    g = sorted(g, key=lambda s: math.atan2(SLOT[s][1] / DY - cy, SLOT[s][0] / DX - cx))
    return g if d > 0 else g[::-1]

def make_plan(seed):
    rnd = random.Random(seed); moves = []; t = S0 + 0.25
    phases = [(S0 + 5.2, 0.80, 0.16, (1,)), (S0 + 12.0, 0.58, 0.10, (1, 1, 2)), (S1 - 0.55, 0.42, 0.06, (1, 2, 2, 3))]
    where = TARGET0; tgt_moves = 0
    for p_end, dur, gap, ng in phases:
        while t + dur <= p_end:
            n = rnd.choice(ng); used = set(); grp = []
            want_t = rnd.random() < 0.5
            for k in range(n):
                cand = [g for g in GROUPS if not used & set(g)]
                if k == 0 and want_t: cand = [g for g in cand if where in g] or cand
                if not cand: break
                if k == 0 and len(ng) == 1: cand = [g for g in cand if len(g) <= 3] or cand
                g = rnd.choice(cand); used |= set(g); d = rnd.choice((-1, 1)); grp.append(order_cycle(g, d))
            for cyc in grp:
                if where in cyc: where = cyc[(cyc.index(where) + 1) % len(cyc)]; tgt_moves += 1
            moves.append((t, dur, grp)); t += dur + gap
    return moves, where, tgt_moves

for seed in range(1, 400):
    MOVES, ANSWER, TM = make_plan(seed)
    if TM >= 9 and ANSWER not in (TARGET0,) and ANSWER in (0, 2, 3, 5, 6, 8, 9, 11): break
print(f"seed {seed}: {len(MOVES)} moves, target moved {TM}×, answer = slot {ANSWER} → number {ANSWER + 1}", file=sys.stderr)

@functools.lru_cache(None)
def states():
    """car_at[slot] before each move (car ids are their start slots)"""
    at = list(range(12)); out = []
    for t0, dur, grp in MOVES:
        out.append(at[:])
        nxt = at[:]
        for cyc in grp:
            for i, s in enumerate(cyc): nxt[cyc[(i + 1) % len(cyc)]] = at[s]
        at = nxt
    return out, at

def cars_at(t):
    """list of (car_id, x, y, deg, moving)"""
    st, final = states()
    if t < MOVES[0][0]: return [(s, *SLOT[s], 0.0, False) for s in range(12)]
    i = max(k for k, m in enumerate(MOVES) if m[0] <= t)
    t0, dur, grp = MOVES[i]; at = st[i]
    if t >= t0 + dur:
        at = st[i + 1] if i + 1 < len(st) else final
        return [(at[s], *SLOT[s], 0.0, False) for s in range(12)]
    u = io((t - t0) / dur); res = []; moving = set()
    for cyc in grp:
        cx = sum(SLOT[s][0] for s in cyc) / len(cyc); cy = sum(SLOT[s][1] for s in cyc) / len(cyc)
        for j, s in enumerate(cyc):
            e = cyc[(j + 1) % len(cyc)]; moving.add(s)
            ax, ay = (SLOT[s][0] - cx) / DX, (SLOT[s][1] - cy) / DY; bx, by = (SLOT[e][0] - cx) / DX, (SLOT[e][1] - cy) / DY
            a0, a1 = math.atan2(ay, ax), math.atan2(by, bx); r0, r1 = math.hypot(ax, ay), math.hypot(bx, by)
            da = (a1 - a0) % (2 * math.pi)
            if len(cyc) > 2 and da > math.pi: da -= 2 * math.pi
            a = a0 + da * u; r = lerp(r0, r1, u)
            x = cx + r * math.cos(a) * DX; y = cy + r * math.sin(a) * DY
            deg = -math.copysign(1, da) * 38 * math.sin(math.pi * u)
            res.append((at[s], x, y, deg, True))
    for s in range(12):
        if s not in moving: res.append((at[s], *SLOT[s], 0.0, False))
    return res

# ---------------------------------------------------------------- character pops
AV = ["sami", "lulu", "jiddo", "abu", "tops", "teta", "ziad", "uncle", "dad", "mom"]
SAYS = ["يوهوو!", "هههه!", "ركِّزْ!", "واو!", "انتبه!", "لا ترمِشْ!"]
POPS = []
_r = random.Random(11)
for k, tp in enumerate((S0 + 2.9, S0 + 6.2, S0 + 9.3, S0 + 12.6, S0 + 15.6, S0 + 18.3)):
    POPS.append((tp, _r.randrange(12), AV[k % len(AV)] if k else "sami", SAYS[k % len(SAYS)]))
@functools.lru_cache(None)
def head(name):
    im = Image.open(f"../app2/img/av_{name}.webp").convert("RGBA").resize((210, 210), Image.LANCZOS)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).ellipse((2, 2, 207, 207), fill=255)
    im.putalpha(Image.fromarray(np.minimum(np.asarray(im.getchannel("A")), np.asarray(m))))
    ring = Image.new("RGBA", (226, 226), (0, 0, 0, 0)); ImageDraw.Draw(ring).ellipse((0, 0, 225, 225), fill=WHITE)
    ring.alpha_composite(im, (8, 8)); return with_shadow(ring, 10, 10, 0.4, 24)

# ---------------------------------------------------------------- UI bits
@functools.lru_cache(None)
def num_badge(n):
    im = Image.new("RGBA", (130, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((4, 4, 125, 125), fill=WHITE); d.ellipse((13, 13, 116, 116), fill=NAVY)
    t = OM.line(str(n), 64 if n < 10 else 58, WHITE, "black", stroke=0)
    im.alpha_composite(t, ((130 - t.width) // 2, (130 - t.height) // 2 + 2)); return with_shadow(im, 8, 8, 0.35, 20)
PANEL = (14, 22, 54, 212)
def put_now(cv, im, x, y, sc=1.0, o=1.0):
    """like put() but never cached (for pictures that change every frame)"""
    if sc <= 0.01 or o <= 0.004: return
    if abs(sc - 1) > 1e-3: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
    if o < 0.999: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * o)))
    paste_clip(cv, im, int(round(x - im.width / 2)), int(round(y - im.height / 2)))
@functools.lru_cache(None)
def plain(text, size, fill):
    return OM.line(text, size, fill, "black" if fill != WHITE else "bold", stroke=0)
@functools.lru_cache(None)
def panel_bg(w, h):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=38, fill=PANEL, outline=(255, 255, 255, 55), width=3)
    return with_shadow(im, 16, 14, 0.35, 34)
GAPL = 22
def lines_size(lines):
    ims = [plain(tx, sz, fl) for _, tx, sz, fl in lines]
    return ims, max(i.width for i in ims) + 110, sum(i.height for i in ims) + GAPL * (len(ims) - 1) + 70
def card(cv, key, t, lines, y, a0, a1, o=1.0):
    """soft rounded panel with stacked lines; each line = (start, text, size, fill); it pops in at a0 and out at a1"""
    if not (a0 <= t <= a1 + 0.2): return
    ims, w, h = lines_size(lines)
    sc = ob((t - a0) / 0.35) * (1 - ic((t - a1) / 0.2)); al = o * (1 - cl((t - a1) / 0.2))
    if sc <= 0.01: return
    im = panel_bg(w, h).copy(); pad = 34; yy = 34 + 35
    for (st, *_), li in zip(lines, ims):
        k = cl((t - st) / 0.25)
        if k > 0:
            l2 = li if k >= 1 else li.copy()
            if k < 1: l2.putalpha(l2.getchannel("A").point(lambda v: int(v * k)))
            im.alpha_composite(l2, ((im.width - li.width) // 2, yy))
        yy += li.height + GAPL
    put_now(cv, im, 540, y, sc, al)
def timer_bar(cv, left, o):
    im = panel_bg(940, 230).copy(); d = ImageDraw.Draw(im); pad = 34
    tt = plain("تتبَّعِ التاكسي!", 92, YEL); im.alpha_composite(tt, ((im.width - tt.width) // 2, pad + 26))
    w = 690; x0, y0 = pad + 170, pad + 168
    d.rounded_rectangle((x0, y0, x0 + w, y0 + 22), radius=11, fill=(255, 255, 255, 50))
    k = cl(left / SH); col = (255, 196, 30) if k > 0.35 else ((255, 130, 30) if k > 0.15 else (235, 50, 40))
    if k > 0: d.rounded_rectangle((x0, y0, x0 + max(22, w * k), y0 + 22), radius=11, fill=col)
    sec = OM.line(f"{int(math.ceil(left))}s", 54, WHITE, "black", stroke=0)
    im.alpha_composite(sec, (pad + 40, y0 + 11 - sec.height // 2))
    put_now(cv, im, 540, 190, 1, o)
@functools.lru_cache(None)
def pill(text, fill=YEL, fg=NAVY, size=54):
    t = OM.line(text, size, fg, "black", stroke=0)
    w, h = t.width + 80, t.height + 44
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=fill)
    im.alpha_composite(t, (40, 22)); return with_shadow(im, 10, 10, 0.35, 24)
@functools.lru_cache(None)
def glow_ring(r):
    im = Image.new("RGBA", (2 * r + 80, 2 * r + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((40, 40, 40 + 2 * r, 40 + 2 * r), outline=(255, 230, 120, 255), width=14)
    return im.filter(ImageFilter.GaussianBlur(6))

TITLES = [(0.00, 3.25, "أرسِلْ هذا الفيديو", 92, WHITE, 175), (1.51, 3.25, "لأذكى صديقٍ لديك!", 104, YEL, 290),
          (3.52, 6.95, "ركِّزْ جيداً…", 92, WHITE, 175), (4.30, 6.95, "على التاكسي الأصفر!", 96, YEL, 290),
          (5.84, 6.95, "ولا ترمِشْ!", 120, (255, 90, 70), 1840)]

def scene(t, numbers=0.0):
    cv = road(t)
    cars = cars_at(t); cars.sort(key=lambda c: c[4])           # moving cars on top
    for cid, x, y, deg, mv in cars:
        if cid == TARGET0 and t < 6.75:
            k = int(round(20 * cl((t - 6.25) / 0.45)))
            im = car_mix(k) if k else sprite("yellow")
            if deg: im = im.rotate(deg, Image.BICUBIC, expand=True)
        else:
            im = car_rot("white", int(round(deg)))
        x += 1.6 * math.sin(t * 2.3 + cid * 1.7); y += 3.0 * math.sin(t * 3.1 + cid * 2.9)
        paste_clip(cv, im, int(x - im.width / 2), int(y - im.height / 2))
    for tp, slot, who, say in POPS:                             # a head pops out of a roof
        u = t - tp
        if 0 <= u < 0.85:
            car = [c for c in cars_at(tp) if abs(c[1] - SLOT[slot][0]) < 1 and abs(c[2] - SLOT[slot][1]) < 1]
            cid = car[0][0] if car else slot
            cx, cy = next((c[1], c[2]) for c in cars if c[0] == cid)
            s = ob(u / 0.18) * (1 - ic((u - 0.62) / 0.23))
            put(cv, ("hd", who), head(who), cx, cy - 20 - 60 * s, 0.95 * s, 1, rot=10 * math.sin(u * 18))
            put(cv, ("hs", say), txt(say, 58, YEL, weight="black"), cx, cy - 210 * s - 40, s, 1 if u < 0.7 else 1 - cl((u - 0.7) / 0.15), rot=-6)
    if 3.6 <= t < 6.9:                                          # the yellow taxi under a spotlight
        x, y = SLOT[TARGET0]; o = cl((t - 3.6) / 0.3) * (1 - cl((t - 6.6) / 0.3))
        for k in range(2):
            ph = ((t - 3.6) * 0.9 + k * 0.5) % 1
            put(cv, ("gr", k), glow_ring(130), x, y, 0.9 + 0.6 * ph, o * (1 - ph))
        if t >= 6.25:
            u = (t - 6.25) / 0.45
            if u < 1:
                put(cv, ("fl", int(u * 10)), glow_ring(60), x, y, 1 + 3 * u, 1 - u)
                for i in range(8):
                    a = i * 0.785 + u
                    put(cv, ("spk",), sparkle(WHITE), x + math.cos(a) * 200 * u, y + math.sin(a) * 260 * u, 0.6, 1 - u)
    if numbers > 0:
        cv.alpha_composite(wash((10, 14, 36), int(90 * numbers)))
        for s in range(12):
            put(cv, ("nb", s), num_badge(s + 1), *SLOT[s], ob(numbers * 1.6 - s * 0.05), 1)
    return cv

@functools.lru_cache(maxsize=8)
def blurred(key):
    return scene(WHERE + 2.0, 1.0).filter(ImageFilter.GaussianBlur(key))

def frame(t):
    if t >= END - LOOP:                                         # seamless loop back into the start
        a = frame_core(t); b = frame_core(0.0)
        return Image.blend(a, b, io((t - (END - LOOP)) / LOOP))
    return frame_core(t)

@functools.lru_cache(maxsize=2)
def frame_core(t):
    if t < FOLLOW:
        num = cl((t - WHERE) / 0.7) if t >= WHERE else 0.0
        cv = scene(min(t, S1 - 0.01) if t >= S1 else t, num)
        if t < ZT: cv = zoomed(cv, t, lerp(ZOOM0, 1.0, io(t / ZT)))
        if S0 <= t < S1 + 0.25:                                 # header during the shuffle
            o = cl((t - S0) / 0.25) * (1 - cl((t - S1) / 0.25))
            timer_bar(cv, max(0.0, S1 - t), o)
        if t >= WHERE:
            card(cv, "where", t, [(WHERE, "أين التاكسي؟", 112, YEL), (WRITE, "اكتُبِ الرقمَ في التعليقات!", 62, WHITE)], 215, WHERE, FOLLOW - 0.3)
        if IFK <= t < FOLLOW:                                   # «إن عرفتَه… فأنت عبقري!»
            card(cv, "ifk", t, [(IFK, "إن عرفتَه…", 80, WHITE)], 1790, IFK, FOLLOW - 0.3)
        if GENIUS <= t < FOLLOW:
            o = 1 - cl((t - FOLLOW + 0.25) / 0.25)
            cv.alpha_composite(wash((10, 14, 36), int(120 * cl((t - GENIUS) / 0.3) * o)))
            put(cv, ("crown",), crown(), 540, 900, 1.15 * ob((t - GENIUS) / 0.4), o, rot=4 * math.sin(t * 4))
            for i in range(8):
                a = i * 0.785 + t * 1.5
                put(cv, ("spk2",), sparkle(), 540 + math.cos(a) * 300, 900 + math.sin(a) * 220, 0.55 * ob((t - GENIUS - 0.04 * i) / 0.3), o)
            card(cv, "gen", t, [(GENIUS, "فأنت عبقري!", 112, YEL)], 1200, GENIUS, FOLLOW - 0.3)
        card(cv, "hook", t, [(0.0, "أرسِلْ هذا الفيديو", 84, WHITE), (1.51, "لأذكى صديقٍ لديك!", 100, YEL)], 225, 0.0, 3.25)
        card(cv, "focus", t, [(3.52, "ركِّزْ جيداً…", 84, WHITE), (4.30, "على التاكسي الأصفر!", 96, YEL)], 225, 3.52, 6.95)
        card(cv, "blink", t, [(5.84, "ولا ترمِشْ!", 104, (255, 110, 90))], 1800, 5.84, 6.95)
        return cv
    # ---- the logo card, like the reference: blurred scene, logo, two lines, yellow pill
    u = t - FOLLOW
    cv = blurred(int(round(2 + 22 * oc(u / 0.5)))).copy() if u < 0.5 else blurred(24).copy()
    cv.alpha_composite(wash((10, 14, 36), int(140 * cl(u / 0.4))))
    draw_logo(cv, t, FOLLOW + 0.1, 540, 690, 1.75)
    put(cv, ("l1",), txt("ألغازٌ لك ولعائلتك", 84, WHITE), 540, 1075, ob((t - FOLLOW - 0.45) / 0.35), 1)
    put(cv, ("l2",), txt("كلَّ يوم… لغزٌ جديد!", 84, YEL), 540, 1190, ob((t - FOLLOW - 0.65) / 0.35), 1)
    put(cv, ("fp",), pill("تابِعْنا لمزيدٍ من الألغاز", YEL, NAVY, 66), 540, 1360, ob((t - FOLLOW - 1.0) / 0.35) * bump(t, T(13.59), 0.3, 0.1), 1)
    return cv

def render(path):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-color_primaries", "bt709",
           "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(round(END * 30))):
        im = frame(i / 30).convert("RGB"); assert im.size == (W, H), (i, im.size); p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()

# ---------------------------------------------------------------- sound: a Hijaz groove + whooshes
sfx = K.sfx; SR = sfx.SR
def music():
    n = int(SR * END); out = np.zeros(n); bpm = 124; beat = 60 / bpm; rnd = np.random.RandomState(5)
    def add(i, x, g):
        if i < n: seg = x[:n - i]; out[i:i + len(seg)] += g * seg
    def kick():
        L = int(SR * 0.25); u = np.arange(L) / SR; return np.sin(2 * np.pi * (45 + 90 * np.exp(-u / 0.03)) * u) * np.exp(-u / 0.12)
    def hat():
        L = int(SR * 0.05); return (rnd.normal(0, 1, L) - sfx.lowpass(rnd.normal(0, 1, L), 6000)) * np.exp(-np.arange(L) / SR / 0.012)
    def clap():
        L = int(SR * 0.18); x = sfx.lowpass(rnd.normal(0, 1, L), 2500); return x * np.exp(-np.arange(L) / SR / 0.05)
    def pluck(f, d=0.22):
        L = int(SR * d); u = np.arange(L) / SR
        return (np.sin(2 * np.pi * f * u) + 0.4 * np.sin(4 * np.pi * f * u) + 0.15 * np.sin(6 * np.pi * f * u)) * np.exp(-u / 0.09) * np.minimum(1, u / 0.003)
    def bass(f, d):
        L = int(SR * d); u = np.arange(L) / SR; x = np.sign(np.sin(2 * np.pi * f * u)) * 0.5 + np.sin(2 * np.pi * f * u)
        return sfx.lowpass(x, 500) * np.minimum(1, u / 0.01) * np.minimum(1, (d - u) / 0.03)
    hijaz = [293.66, 311.13, 369.99, 392.0, 440.0, 466.16, 523.25, 587.33]       # D Eb F# G A Bb C D
    riff = [0, 2, 4, 3, 2, 1, 2, -1, 0, 2, 4, 5, 4, 3, 2, 1]
    roots = [73.42, 73.42, 98.0, 73.42, 77.78, 73.42, 98.0, 87.31]
    nb = int(END / beat) + 1
    for b in range(nb):
        t = b * beat; i = int(t * SR)
        hard = S0 + 12 <= t < S1; inside = S0 <= t < S1 + 0.5
        lvl = 1.0 if inside else 0.5
        add(i, kick(), 0.55 * lvl)
        if b % 2 == 1: add(i, clap(), 0.30 * lvl)
        for h in ((0, 0.5) if not hard else (0, 0.25, 0.5, 0.75)): add(int((t + h * beat) * SR), hat(), 0.10 * lvl)
        if b % 2 == 0: add(i, bass(roots[(b // 2) % len(roots)], 2 * beat * 0.92), 0.16 * lvl)
        if inside or t < 7.0:
            for h in range(2):
                k = riff[(2 * b + h) % len(riff)]
                f = hijaz[k] if k >= 0 else 277.18
                add(int((t + h * beat / 2) * SR), pluck(f * (2 if hard else 1)), 0.07 * lvl)
    return out

def events():
    ev = [(0.05, "whooshS", .6), (1.51, "popB", .6), (3.52, "whooshS", .5), (3.65, "rise", .5), (5.84, "boing", .5), (6.25, "coin", .9),
          (6.3, "whooshD", .6)]
    for t0, dur, grp in MOVES: ev.append((t0, "whooshS", 0.45 if dur > 0.5 else 0.35))
    for tp, *_ in POPS: ev.append((tp, "popS", 0.9)); ev.append((tp + 0.05, "boing", 0.35))
    ev += [(S1 - 3 + i, "tick", .9) for i in range(3)] + [(S1, "ding", .8), (WHERE, "popB", .9)]
    ev += [(WHERE + 0.05 * s, "popS", .35) for s in range(12)] + [(WRITE, "pop", .7), (GENIUS, "coin", .9), (FOLLOW, "whooshD", .7), (FOLLOW + 0.15, "chime", .8), (FOLLOW + 1.0, "popB", .8)]
    return ev
sfx.FX.update(thud=sfx.thud, tick=sfx.FX.get("tick", sfx.lock_tick), chime=sfx.FX.get("chime", lambda: sfx.ding(1760, 0.8, 0.35)))

def voice_edit():
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "audio/voice.mp3", "-filter_complex",
                    f"[0:a]atrim=0:{GAP},asetpts=N/SR/TB[a];anullsrc=r=44100:cl=mono,atrim=0:{SH}[s];[0:a]atrim={GAP},asetpts=N/SR/TB[b];[a][s][b]concat=n=3:v=0:a=1[o]",
                    "-map", "[o]", "-ar", "44100", "-ac", "1", "-b:a", "192k", "audio/voice_edit.mp3"], check=True)

if __name__ == "__main__":
    if len(sys.argv) == 2:
        for tt in map(float, sys.argv[1].split(",")): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    voice_edit()
    render("out/short19_raw.mp4")
    fx = sfx.build(events(), END, "out/Short19_SFX.wav")
    m = music(); m = m[:len(fx)]
    mix = 0.45 * fx[:len(m)] + 0.55 * m
    mix *= 0.95 / max(1e-6, np.abs(mix).max())
    import wave
    with wave.open("out/Short19_FXM.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/short19_raw.mp4", "-i", "audio/voice_edit.mp3",
                    "-i", "out/Short19_FXM.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.55[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Short19_Taxi_preview.mp4"], check=True)
