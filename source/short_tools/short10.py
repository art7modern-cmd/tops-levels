"""Vertical Short 1080x1920 «الشاحنة تحت الجسر» (Fusha voice, diacritised).
World = [B44, flipped B44, B43(bridge)] side by side (picture px), with sky added on top. The truck drives in and jams under the
bridge deck; long traffic jam with angry funny people; police / engineer / firefighter propose bad ideas; a boy with a red balloon
says «I have the solution». Answer (never shown): let some air out of the tyres.  Helpers reused from short9.
Run from kit_short/short10:  python3 ../tools/short10.py [t1,t2,...]"""
import sys, os, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import short9 as K
from short9 import (W, H, NAVY, WHITE, YEL, RED, GREEN, cl, ob, oc, ic, io, lerp, bump, img, with_shadow, font, txt, put,
                    paste_clip, crown, sparkle, plane, comment_bar, countdown_img, like_btn, sub_btn, bell, draw_logo, yt_pill, wash, AR)

GAP = 37.38
def T(x): return x + (5.0 if x > GAP else 0.0)
END = T(51.10) + 1.3

# ---------------------------------------------------------------- world
PW, PH = 1344, 756; SKY = 300; WHt = PH + SKY; X0 = -2 * PW          # world x from -2688 to 1344
UP = 2
@functools.lru_cache(None)
def world():
    a = Image.open("raw/B44.jpg").convert("RGB"); b = Image.open("raw/B43.jpg").convert("RGB")
    a = ImageEnhance.Color(a).enhance(1.1); b = ImageEnhance.Color(b).enhance(1.1)
    w = Image.new("RGB", (3 * PW, WHt))
    top = np.array(b.crop((0, 0, PW, 6))).reshape(-1, 3).mean(0); d = ImageDraw.Draw(w)
    for y in range(SKY + 2):
        d.line([(0, y), (3 * PW, y)], fill=tuple(int(v) for v in lerp(top * np.array([0.78, 0.86, 0.95]), top, y / SKY)))
    for i, cx in enumerate(range(150, 3 * PW, 420)):
        cy = 70 + (i * 97) % 170; r = 55 + (i * 31) % 30
        for dx, dy, rr in ((0, 0, r), (r * 0.9, 12, r * 0.7), (-r * 0.9, 14, r * 0.65)):
            d.ellipse((cx + dx - rr, cy + dy - rr * 0.6, cx + dx + rr, cy + dy + rr * 0.6), fill=(255, 255, 255))
    w.paste(a, (0, SKY)); w.paste(a.transpose(Image.FLIP_LEFT_RIGHT), (PW, SKY)); w.paste(b, (2 * PW, SKY))
    return w.resize((w.width * UP, w.height * UP), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2)).convert("RGBA")
def WY(y): return y + SKY                       # picture y → world y
PILLAR = [(1047, 322), (1203, 322), (1203, 612), (1216, 618), (1219, 705), (1040, 705), (1040, 615), (1047, 610)]
@functools.lru_cache(None)
def pillar_layer():
    """the front bridge pillar cut out of B43 so it can be drawn in front of the truck"""
    b = Image.open("raw/B43.jpg").convert("RGBA"); b = ImageEnhance.Color(b).enhance(1.1)
    m = Image.new("L", b.size, 0); ImageDraw.Draw(m).polygon(PILLAR, fill=255)
    b.putalpha(m); bb = m.getbbox(); return b.crop(bb), bb

ROAD = WY(640); FAR = WY(560); WALK = WY(728)        # wheel line near lane, far lane, front sidewalk feet
TRUCK_W = 432; TRUCK_FRONT = 1040; ROOF = WY(381)
VEH = {"truck": TRUCK_W, "car_blue": 232, "taxi": 232, "bus": 430, "pickup": 250, "icecream": 236, "scooter": 128}
@functools.lru_cache(None)
def veh_img(name, z100):
    im = img(name); s = VEH[name] * z100 / 100 / im.width
    return with_shadow(im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS), 8, 8, 0.25, 20)
# jam (front x of each vehicle, lane wheel line)
JAM = [("car_blue", 590), ("taxi", 335), ("bus", 80), ("pickup", -370), ("icecream", -640), ("scooter", -900),
       ("taxi", -1050), ("car_blue", -1300), ("bus", -1560), ("pickup", -2010), ("car_blue", -2280)]
FAR_JAM = [("pickup", 300), ("car_blue", -120), ("taxi", -700), ("bus", -1250), ("car_blue", -1800), ("icecream", -2150)]
PEOPLE = [("angry_man", 200, 170), ("angry_woman", -140, 170), ("grandpa", -480, 166), ("girl", -760, 112), ("delivery", -1000, 170)]
CREW = {"police": 560, "engineer": 720, "fireman": 880}
ADULT = 190; BOY_H = 215
OUT = 26.3; BOY0, BOY1 = 420, 610
RING_Y = 650; RING_X = {"police": 250, "engineer": 540, "fireman": 830}

# ---------------------------------------------------------------- timeline (story seconds)
T_IN, T_HIT = 3.44, 5.35
def truck_front(t):
    if t < T_IN: return -700
    u = (t - T_IN) / (T_HIT - T_IN); return lerp(-700, TRUCK_FRONT, 1 - (1 - min(u, 1)) ** 2)
JAM_IN = 10.06
def jam_offset(i, t):
    """vehicles roll in behind the truck and brake"""
    if t < JAM_IN: return -9999
    u = cl((t - JAM_IN - 0.25 * min(i, 3)) / 1.1); return -700 * (1 - oc(u))
CAM = [(0.0, 1.9, 300, None), (T_IN, 1.9, "TRUCK", None), (6.70, 4.2, 930, WY(395)), (10.0, 1.9, 700, None),
       (12.45, 1.9, -1750, None), (16.05, 2.3, 735, None), (17.35, 2.45, 700, None), (20.7, 2.45, 770, None), (23.95, 2.45, 820, None),
       (26.3, 2.0, 800, None), (29.6, 2.0, 790, None), (33.3, 2.0, 790, None)]
def cam_target(e, t):
    a, z, cx, cy = e
    if cx == "TRUCK": cx = truck_front(t) - 200
    if cy is None: cy = WHt - H / 2 / z
    return z, cx, cy
def cam(t):
    i = max(j for j, e in enumerate(CAM) if e[0] <= t)
    z1, x1, y1 = cam_target(CAM[i], t)
    if i == 0: return z1, x1, y1
    z0, x0, y0 = cam_target(CAM[i - 1], t)
    dur = 3.4 if CAM[i][2] == -1750 else (0.5 if CAM[i][0] == 16.05 else (0.8 if CAM[i][0] == 26.3 else 0.6))
    k = io((t - CAM[i][0]) / dur)
    return lerp(z0, z1, k), lerp(x0, x1, k), lerp(y0, y1, k)

def shake(t):
    dx = dy = 0.0
    for ts, a in ((T_HIT, 22), (10.9, 6), (11.3, 5), (17.95, 10), (18.45, 10), (18.95, 12)):
        if 0 <= t - ts < 0.6:
            e = a * math.exp(-(t - ts) / 0.15); dx += e * math.sin(70 * (t - ts)); dy += e * math.cos(55 * (t - ts))
    return dx, dy

# ---------------------------------------------------------------- props
@functools.lru_cache(None)
def bubble(text, col=NAVY, size=54, tail="left"):
    t = txt(text, size, WHITE, None, 8, 6)                       # white text, navy stroke
    w, h = t.width + 50, t.height + 30
    im = Image.new("RGBA", (w + 20, h + 56), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    tx = 80 if tail == "left" else w - 60; tip = (tx - 34 if tail == "left" else tx + 34, h + 46)
    d.polygon([(tx - 30, h - 14), (tx + 30, h - 14), tip], fill=NAVY)
    d.rounded_rectangle((4, 4, w - 4, h - 4), radius=38, fill=NAVY)
    d.polygon([(tx - 21, h - 16), (tx + 21, h - 16), (tip[0] + (5 if tail == "left" else -5), tip[1] - 13)], fill=col)
    d.rounded_rectangle((12, 12, w - 12, h - 12), radius=30, fill=col)
    d.rounded_rectangle((20, 18, w - 20, h // 2 - 2), radius=24, fill=tuple(min(255, c + 30) for c in col))
    im.alpha_composite(t, (25, 15)); return with_shadow(im, 9, 9, 0.25, 24)
@functools.lru_cache(None)
def ring(k, R=112):
    """round portrait of a helper: head and shoulders inside a coloured circle"""
    col = {"police": (40, 95, 200), "engineer": (240, 130, 25), "fireman": (215, 45, 45)}[k]
    c = R + 14; im = Image.new("RGBA", (2 * c, 2 * c), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((2, 2, 2 * c - 2, 2 * c - 2), fill=NAVY); d.ellipse((9, 9, 2 * c - 9, 2 * c - 9), fill=WHITE)
    d.ellipse((c - R, c - R, c + R, c + R), fill=col)
    d.ellipse((c - R + 10, c - R + 10, c + R - 10, c - 10), fill=tuple(min(255, v + 35) for v in col))
    p = img(k); sc = 2 * R * 1.12 / p.width; p = p.resize((int(p.width * sc), int(p.height * sc)), Image.LANCZOS)
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); lay.alpha_composite(p, (c - p.width // 2, c - R + 8))
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).ellipse((c - R, c - R, c + R, c + R), fill=255)
    lay.putalpha(Image.fromarray((np.array(lay.getchannel("A"), np.float32) * np.array(m, np.float32) / 255).astype(np.uint8)))
    im.alpha_composite(lay); return with_shadow(im, 10, 10, 0.3, 24)
@functools.lru_cache(None)
def xmark(size=150, col=RED):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im); m = size * 0.18
    for p, q in [((m, m), (size - m, size - m)), ((size - m, m), (m, size - m))]:
        d.line([p, q], fill=NAVY, width=int(size * 0.24)); d.line([p, q], fill=col, width=int(size * 0.15))
    return with_shadow(im, 8, 8, 0.25, 20)
@functools.lru_cache(None)
def steam():
    im = Image.new("RGBA", (90, 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for b in [(4, 22, 44, 62), (26, 6, 70, 50), (46, 24, 86, 64)]: d.ellipse(b, fill=(250, 250, 255), outline=NAVY, width=4)
    for b in [(8, 26, 40, 58), (30, 10, 66, 46), (50, 28, 82, 60)]: d.ellipse(b, fill=(250, 250, 255))
    return im
@functools.lru_cache(None)
def honk():
    return txt("بيييب!", 46, YEL, None, 6, 4, shadow=True)

HITS = (17.95, 18.45, 18.95); HIT_PT = (786, WY(325))
def hammer_rot(t):
    if t < 17.5 or t >= 19.45: return None
    pe, pa = 17.5, -5
    for h in HITS:
        a0 = h - 0.28
        if t < a0: return lerp(pa, 30, io((t - pe) / max(0.05, a0 - pe)))
        if t < h: return lerp(30, -31, ic((t - a0) / 0.28))
        if t < h + 0.16: return -31 + 5 * math.sin((t - h) * 50) * math.exp(-(t - h) / 0.05)
        pe, pa = h + 0.16, -31
    return -31
@functools.lru_cache(None)
def hammer():
    L = 372; c = L + 110; im = Image.new("RGBA", (2 * c, 2 * c), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((c - 15, c - L, c + 15, c + 30), radius=12, fill=(160, 95, 40), outline=NAVY, width=6)
    d.rounded_rectangle((c - 90, c - L - 48, c + 90, c - L + 48), radius=16, fill=(150, 160, 178), outline=NAVY, width=8)
    d.rounded_rectangle((c - 78, c - L - 38, c + 78, c - L - 14), radius=10, fill=(205, 212, 225))
    d.rounded_rectangle((c - 98, c - L - 54, c - 70, c - L + 54), radius=10, fill=(110, 118, 135), outline=NAVY, width=6)
    d.rounded_rectangle((c + 70, c - L - 54, c + 98, c - L + 54), radius=10, fill=(110, 118, 135), outline=NAVY, width=6)
    return im
@functools.lru_cache(None)
def saw():
    im = Image.new("RGBA", (420, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    teeth = [(20 + i * 18, 112 + (14 if i % 2 else 0)) for i in range(16)]
    d.polygon([(10, 50), (300, 30), (300, 112)] + teeth[::-1] + [(10, 112)], fill=(185, 195, 210), outline=NAVY)
    d.line([(10, 50), (300, 30)], fill=NAVY, width=6); d.line([(10, 50), (10, 112)], fill=NAVY, width=6)
    for a, b in zip(teeth, teeth[1:]): d.line([a, b], fill=NAVY, width=5)
    d.line([(30, 62), (280, 46)], fill=(235, 240, 248), width=8)
    d.rounded_rectangle((290, 20, 410, 128), radius=36, fill=(220, 120, 30), outline=NAVY, width=7)
    d.rounded_rectangle((322, 50, 382, 98), radius=20, fill=(0, 0, 0, 0), outline=NAVY, width=6)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((328, 56, 376, 92), radius=16, fill=255)
    im.paste((0, 0, 0, 0), (0, 0), m); return im
def tug(t):
    """truck jerks backwards while the firefighter pulls"""
    return -6 * abs(math.sin(t * 15)) * cl((t - 24.35) / 0.15) * (1 - cl((t - 25.55) / 0.15)) if 24.35 <= t < 25.7 else 0
def lean(t):
    if not 24.2 <= t < 25.9: return 0
    return 16 * io((t - 24.2) / 0.2) * (1 - io((t - 25.6) / 0.3)) + 2 * math.sin(t * 40)
CRACK = [[(0, 0), (-18, -22), (-8, -40), (-26, -62)], [(0, 0), (24, -14), (34, -38)], [(0, 0), (-30, 8), (-52, 0)],
         [(0, 0), (16, 12), (40, 6), (58, 18)], [(-8, -40), (12, -55)]]
def actions(v, S, z, t):
    # 1) police: giant hammer hits the bridge
    r = hammer_rot(t); nh = sum(1 for h in HITS if t >= h); hx, hy = S(*HIT_PT)
    if nh and t < 19.7:
        o = 1 - cl((t - 19.4) / 0.3); lay = Image.new("RGBA", v.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for line in CRACK[:2 + nh]:
            pts = [(hx + a * z * 0.9, hy + b * z * 0.9) for a, b in line]
            d.line(pts, fill=(40, 35, 45, int(255 * o)), width=int(3 * z), joint="curve")
        v.alpha_composite(lay)
    if r is not None:
        o = cl((t - 17.5) / 0.12) * (1 - cl((t - 19.3) / 0.15))
        px, py = S(CREW["police"] + 35, WALK - 85)
        put(v, ("hammer",), hammer(), px, py, z, o, rot=r)
    if nh and t < 19.7:
        for h in HITS:
            u = t - h
            if 0 <= u < 0.9:
                for i in range(6):
                    vx = (i - 2.5) * 55; vy = -120 - 25 * (i % 3)
                    cx_, cy_ = HIT_PT[0] + vx * u, HIT_PT[1] + vy * u + 520 * u * u
                    x, y = S(cx_, cy_); rr = (5 + (i % 3) * 3) * z
                    d2 = ImageDraw.Draw(v); d2.rectangle((x - rr, y - rr, x + rr, y + rr), fill=(150, 140, 125), outline=NAVY, width=max(1, int(z)))
                if u < 0.45:
                    put(v, ("tok",), txt("طق!", 64, YEL), hx - 110 * z, hy - 60 * z, ob(u / 0.15) * z / 2.4, 1 - cl((u - 0.3) / 0.15), rot=12)
                    for k in range(5):
                        a = k * 1.26 + h; rr = 70 * z * oc(u / 0.3)
                        put(v, ("spkh",), sparkle(), hx + math.cos(a) * rr, hy + math.sin(a) * rr * 0.6, 0.35 * z / 2.4, 1 - cl(u / 0.45))
    # 2) engineer: a saw cuts the truck roof
    if 20.85 <= t < 22.75:
        o = cl((t - 20.85) / 0.15) * (1 - cl((t - 22.55) / 0.2)); prog = cl((t - 21.0) / 1.5)
        x0, y0 = S(650, ROOF + 16); x1, _ = S(lerp(650, 1010, prog), ROOF + 16)
        lay = Image.new("RGBA", v.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for xx in range(int(x0), int(x1), int(16 * z)): d.line([(xx, y0), (xx + 9 * z, y0)], fill=(230, 40, 40, int(255 * o)), width=int(3 * z))
        v.alpha_composite(lay)
        sx = lerp(650, 1010, prog) + 40 * math.sin(2 * math.pi * 3.2 * (t - 21.0))
        x, y = S(sx, ROOF + 4)
        put(v, ("saw",), saw(), x + 120 * z * 0.5, y - 10 * z, 0.5 * z, o, rot=-4 + 3 * math.sin(t * 20))
        if t >= 21.0 and o > 0.5:
            for k in range(6):
                a = -math.pi * (0.15 + 0.12 * k) + 0.3 * math.sin(t * 30 + k); rr = (25 + 22 * ((t * 7 + k * 0.37) % 1)) * z
                put(v, ("spks",), sparkle(), x - 50 * z + math.cos(a) * rr, y + 10 * z + math.sin(a) * rr, 0.22 * z / 2.4, o)
    # 3) firefighter: a rope pulls the truck backwards
    if 24.1 <= t < 25.9:
        o = 1 - cl((t - 25.65) / 0.2); th = lean(t) * math.pi / 180
        hx, hy = S(CREW["fireman"] - 30 - 60 * math.sin(th), WALK - 100 + 10 * (1 - math.cos(th)))
        bx, by = S(TRUCK_FRONT - 8 + tug(t), ROAD - 42)
        k = io((t - 24.1) / 0.25); ex, ey = lerp(hx, bx, k), lerp(hy, by, k)
        sag = 40 * z * (1 - cl((t - 24.3) / 0.15)) + 4 * z * math.sin(t * 30)
        pts = [(lerp(hx, ex, i / 20), lerp(hy, ey, i / 20) + sag * math.sin(math.pi * i / 20)) for i in range(21)]
        lay = Image.new("RGBA", v.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.line(pts, fill=NAVY + (int(255 * o),), width=int(13 * z), joint="curve")
        d.line(pts, fill=(240, 200, 120, int(255 * o)), width=int(8 * z), joint="curve")
        v.alpha_composite(lay)
        if t >= 24.35:
            fx, fy = S(CREW["fireman"], WALK - ADULT - 10)
            for j in (-1, 1):
                ph = (t * 2 + (j + 1) * 0.25) % 1
                put(v, ("steam",), steam(), fx + j * 40 * z / 1.9, fy - 40 * ph * z / 1.9, 0.6 * z / 1.9, (1 - ph) * o)

def view(t):
    z, cx, cy = cam(t)
    hw, hh = W / 2 / z, H / 2 / z
    cx = min(max(cx, X0 + hw), PW - hw); cy = min(max(cy, hh), WHt - hh)
    box = tuple(int(round(v * UP)) for v in (cx - hw - X0, cy - hh, cx + hw - X0, cy + hh))
    v = world().crop(box).resize((W, H), Image.BICUBIC)
    def S(x, y): return W / 2 + (x - cx) * z, H / 2 + (y - cy) * z
    zk = int(round(z * 100))
    # far-lane jam (behind)
    if t >= JAM_IN:
        for i, (n, fx) in enumerate(FAR_JAM):
            im = veh_img(n, int(zk * 0.86)); x, y = S(fx + jam_offset(i, t) - VEH[n] * 0.43, FAR)
            if -400 < x < W + 400: paste_clip(v, im, int(x - im.width / 2), int(y - im.height + 20))
    # near-lane jam
    if t >= JAM_IN:
        for i, (n, fx) in enumerate(JAM):
            im = veh_img(n, zk); x, y = S(fx + jam_offset(i, t) - VEH[n] / 2, ROAD)
            bounce = 3 * z * abs(math.sin(t * 7 + i)) * (1 if 14.63 <= t < 16.1 else 0)
            if -500 < x < W + 500:
                paste_clip(v, im, int(x - im.width / 2), int(y - im.height + 20 - bounce))
                if 14.63 <= t < 16.1 and int((t * 3 + i) % 3) == 0:
                    put(v, ("honk",), honk(), x + VEH[n] * z * 0.3, y - im.height + 10 * z, 0.55 * z / 1.9, 1, rot=-8)
    # the truck
    tf = truck_front(t) + tug(t); im = veh_img("truck", zk); x, y = S(tf - TRUCK_W / 2, ROAD)
    rock = 0
    if T_HIT <= t < T_HIT + 0.7: rock = 3 * math.exp(-(t - T_HIT) / 0.2) * math.sin(40 * (t - T_HIT))
    tim = im.rotate(rock, Image.BICUBIC) if rock else im
    paste_clip(v, tim, int(x - im.width / 2), int(y - im.height + 20))
    # front pillar over the truck
    pl, bb = pillar_layer(); px, py = S(bb[0] + 2 * PW + X0, WY(bb[1]))
    pli = pl.resize((max(1, int(pl.width * z)), max(1, int(pl.height * z))), Image.BICUBIC)
    paste_clip(v, pli, int(px), int(py))
    # sparks at the impact
    if T_HIT <= t < T_HIT + 0.8:
        sx, sy = S(TRUCK_FRONT - 60, ROOF)
        for i in range(8):
            a = -math.pi * (0.05 + 0.9 * i / 7); r = 140 * oc((t - T_HIT) / 0.6) * z / 1.9
            put(v, ("spk",), sparkle(), sx + math.cos(a) * r, sy + math.sin(a) * r * 0.7, 0.5 * z / 1.9, 1 - cl((t - T_HIT - 0.5) / 0.3))
    # people on the front sidewalk
    if t >= 12.3:
        for i, (n, x0, hgt) in enumerate(PEOPLE):
            x, y = S(x0, WALK); im = img(n); s = hgt * z / im.height
            ang = 14.63 <= t < 16.1
            jump = abs(math.sin(t * 9 + i)) * 10 * z / 1.9 if ang else 0
            put(v, (n, "p"), with_shadow(im, 6, 6, 0.25, 14), x, y - im.height * s / 2 - jump, s, 1, rot=(6 * math.sin(t * 12 + i) if ang else 0))
            if ang:
                for j in (-1, 1):
                    ph = (t * 1.5 + i * 0.3 + (j + 1) * 0.25) % 1
                    put(v, ("steam",), steam(), x + j * 50 * z / 1.9, y - im.height * s - 10 * z - 40 * ph * z / 1.9, 0.7 * z / 1.9, 1 - ph)
    # the crew
    if 16.3 <= t < OUT + 0.12:
        for k, x0 in CREW.items():
            a = {"police": 16.3, "engineer": 16.5, "fireman": 16.7}[k]
            x, y = S(x0, WALK); im = img(k); s = ADULT * z / im.height * ob((t - a) / 0.4) * (1 - cl((t - OUT) / 0.12))
            talk = {"police": (17.5, 19.2), "engineer": (20.8, 22.6), "fireman": (24.07, 25.7)}[k]
            hop = 6 * z / 1.9 * abs(math.sin(t * 12)) if talk[0] <= t < talk[1] and k != "fireman" else 0
            surprised = 31.93 <= t < 33.3
            rot = -8 if surprised else (lean(t) if k == "fireman" else 0)
            if k == "police" and hammer_rot(t) is not None: rot = -0.25 * hammer_rot(t)
            xo = -s * im.height / 2 * math.sin(rot * math.pi / 180)
            put(v, (k, "c"), with_shadow(im, 6, 6, 0.25, 14), x + xo, y - im.height * s / 2 - hop, s * (1.06 if surprised else 1), 1, rot=rot)
    # the boy
    if t >= 29.85:
        u = io((t - 29.85) / 1.4); x0 = lerp(BOY0, BOY1, u); x, y = S(x0, WALK)
        im = img("boy"); s = BOY_H * z / im.height
        walk = abs(math.sin(t * 10)) * 6 * z / 1.9 if u < 1 else 0
        put(v, ("boy", "b"), with_shadow(im, 6, 6, 0.25, 14), x, y - im.height * s / 2 - walk, s, 1, rot=2 * math.sin(t * 2.5))
    actions(v, S, z, t)
    return v, S, z

# ---------------------------------------------------------------- frame
TITLES = [(0.00, 3.05, "أرسل هذا الفيديو", 92, WHITE, 300), (1.30, 3.05, "لأذكى صديقٍ لديك!", 112, YEL, 440),
          (3.44, 6.70, "شاحنةٌ كبيرة…", 104, WHITE, 300), (5.11, 6.70, "علِقت تحت الجسر!", 96, RED, 430),
          (10.06, 12.40, "وتوقّف الشارع كلُّه!", 92, WHITE, 300),
          (12.50, 16.00, "وامتدّ طابور السيارات…", 80, WHITE, 300), (14.63, 16.00, "والجميع غاضب!", 100, RED, 430),
          (25.85, 29.00, "لكنّ كل الحلول…", 96, WHITE, 300), (27.52, 29.00, "ستُفسد شيئاً!", 104, RED, 430),
          (29.10, 31.80, "وفجأة…", 120, YEL, 300),
          (33.36, 34.60, "ماذا قال الولد؟", 104, YEL, 300), (34.71, 35.80, "فكّر جيداً…", 104, WHITE, 300),
          (35.87, GAP + 5.0, "معك خمس ثوانٍ!", 96, YEL, 300)]
TITLES += [(T(37.55), T(40.20), "إن عرفت الجواب…", 92, WHITE, 300), (T(38.78), T(40.20), "فأنت عبقري!", 124, YEL, 430),
           (T(42.24), T(47.30), "تابعونا على يوتيوب!", 92, WHITE, 300), (T(47.43), END, "إذا أعجبك التحدي…", 88, YEL, 300)]
SAY = {"police": (17.50, 19.30, "نكسر جزءاً من الجسر!", "left"), "engineer": (20.80, 22.70, "بل نقصّ سقف الشاحنة!", "left"),
       "fireman": (24.07, 25.80, "نسحبها بالقوة!", "right"), "boy": (31.93, GAP + 5.0, "أنا لديّ الحل!", "left")}
BCOL = {"police": (40, 95, 200), "engineer": (240, 130, 25), "fireman": (215, 45, 45), "boy": (40, 160, 225)}
XS = {"police": 19.25, "engineer": 22.62, "fireman": 25.62}
GEN, COMMENT, YT = T(38.78), T(40.32), T(42.24)
LIKE = T(49.09); SUB = LIKE + 0.9
Q0 = 33.36

def frame(t):
    v, S, z = view(t)
    dx, dy = shake(t)
    if abs(dx) + abs(dy) > 0.5:
        cv = Image.new("RGBA", (W, H), NAVY + (255,)); cv.alpha_composite(v, (int(dx), int(dy)))
    else: cv = v
    if T_HIT <= t < T_HIT + 1.1:
        put(cv, ("bang",), txt("طاخ!", 150, RED, None, 10, 4), 540, 620, ob((t - T_HIT) / 0.3), 1 - cl((t - T_HIT - 0.9) / 0.2), rot=-10)
    # «2 cm» ruler on the zoom
    if 7.0 <= t < 10.1:
        o = cl((t - 7.0) / 0.3) * (1 - cl((t - 9.85) / 0.25))
        x0, y0 = S(TRUCK_FRONT - 330, ROOF); x1, _ = S(TRUCK_FRONT - 40, ROOF)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        gap = 2.2 * z
        for xx in range(int(x0), int(x1), 34): d.line([(xx, y0 - gap), (xx + 18, y0 - gap)], fill=(255, 220, 40, int(255 * o)), width=6)
        for xx in range(int(x0), int(x1), 34): d.line([(xx, y0 + gap), (xx + 18, y0 + gap)], fill=(240, 60, 60, int(255 * o)), width=6)
        bx = x1 + 30
        d.line([(bx, y0 - gap - 30), (bx, y0 + gap + 30)], fill=(240, 60, 60, int(255 * o)), width=8)
        for yy in (y0 - gap - 30, y0 + gap + 30): d.line([(bx - 18, yy), (bx + 18, yy)], fill=(240, 60, 60, int(255 * o)), width=8)
        cv.alpha_composite(lay)
        if t >= 8.45:
            put(cv, ("cm",), txt("٢ سم فقط!", 84, WHITE, RED, 30, 8, WHITE), min(W - 230, bx + 10), y0 + 190, ob((t - 8.45) / 0.35), o)
    # speech bubbles + red X
    for k, (a, b, text, tail) in SAY.items():
        if not (a <= t < b + 0.2): continue
        x0 = {"police": CREW["police"], "engineer": CREW["engineer"], "fireman": CREW["fireman"], "boy": lerp(BOY0, BOY1, io((t - 29.85) / 1.4))}[k]
        hgt = BOY_H if k == "boy" else ADULT
        x, y = S(x0, WALK - hgt - 30)
        bub = bubble(text, BCOL[k], 68 if k != "boy" else 74, tail)
        bx = x + (bub.width / 2 - 70 if tail == "left" else -bub.width / 2 + 70)
        bx = min(max(bx, bub.width / 2 + 10), W - bub.width / 2 - 10)
        if k != "boy": y = 640
        put(cv, ("bub", k), bub, bx, y - bub.height / 2, ob((t - a) / 0.35), 1 - cl((t - b) / 0.2))
    for k, a in XS.items():
        if a <= t < OUT:
            x, y = S(CREW[k], WALK - ADULT * 0.55)
            put(cv, ("x", k), xmark(), x, y, 0.95 * ob((t - a) / 0.3) * (bump(t, 25.85, 0.4, 0.2) if t >= 25.85 else 1) * (1 - cl((t - OUT + 0.08) / 0.08)), 1)
    # after the ideas: the three fly up into circles, the street stays clear
    if OUT <= t < Q0 + 0.3:
        o = 1 - cl((t - Q0) / 0.3)
        for i, k in enumerate(CREW):
            u = io((t - OUT - 0.07 * i) / 0.5)
            if u <= 0: continue
            sx, sy = S(CREW[k], WALK - ADULT * 0.6)
            x, y = lerp(sx, RING_X[k], u), lerp(sy, RING_Y, u) - 120 * math.sin(math.pi * u)
            sur = bump(t, 31.95 + 0.06 * i, 0.35, 0.15) if t >= 31.95 else 1
            sc = lerp(0.45, 1, u) * (1 if u < 1 else bump(t, OUT + 0.57 + 0.07 * i, 0.3, 0.1)) * sur
            put(cv, ("ring", k), ring(k), x, y + 4 * math.sin(t * 3 + i), sc, o)
            if u >= 1:
                put(cv, ("xs", k), xmark(), x + 70, y + 70, 0.55 * ob((t - OUT - 0.6 - 0.07 * i) / 0.3), o)
            if 31.93 <= t < 33.3:
                put(cv, ("ex",), txt("!", 96, YEL), x - 80, y - 90, ob((t - 32.0 - 0.06 * i) / 0.3), 1 - cl((t - 33.1) / 0.2), rot=-12)
    # question + countdown
    if t >= Q0:
        cv.alpha_composite(wash((12, 20, 48), int(120 * cl((t - Q0) / 0.4) * (1 - 0.0))))
        if t < T(37.55) + 0.2:
            x, y = S(BOY1, WALK - BOY_H)
            put(cv, ("q?",), txt("؟", 160, YEL), x + 170, y + 40, ob((t - Q0) / 0.35) * (1 + 0.06 * math.sin(t * 6)), 1 - cl((t - T(37.55)) / 0.2), rot=10 * math.sin(t * 3))
        if 35.87 <= t < T(37.55) + 0.2:
            CD0 = GAP; CD1 = GAP + 5; rem = max(0.0, CD1 - max(t, CD0)); n = min(5, math.ceil(rem - 1e-6)) if t >= CD0 else 5
            frac = int(round(rem / 5 * 60))
            put(cv, ("cd", n, frac), countdown_img(n, frac), 540, 600, ob((t - 35.87) / 0.4) * (bump(t, CD1 - n, 0.25, 0.1) if CD0 <= t < CD1 else 1), 1 - cl((t - T(37.55)) / 0.2))
    if GEN <= t < COMMENT + 0.2:
        put(cv, ("crown",), crown(), 540, 700, 0.9 * ob((t - GEN) / 0.4) * (1 - ic((t - COMMENT) / 0.25)), 1, rot=4 * math.sin(t * 4))
        for i in range(8):
            a = i * 0.785 + t * 1.5
            put(cv, ("spk2",), sparkle(), 540 + math.cos(a) * 260, 700 + math.sin(a) * 180, 0.5 * ob((t - GEN - 0.04 * i) / 0.3), 1 - cl((t - COMMENT) / 0.2))
    if t >= T(40.20):
        cv.alpha_composite(wash((12, 20, 48), int(80 * cl((t - T(40.2)) / 0.4))))
    if COMMENT <= t < YT + 0.3:
        put(cv, ("cbar",), comment_bar(), 540, 560 + 6 * math.sin(t * 3), ob((t - COMMENT) / 0.4) * 0.92, 1 - cl((t - YT) / 0.3))
    if t >= YT:
        draw_logo(cv, t, YT, 540, 760)
        put(cv, ("ytp",), yt_pill(), 540, 1060, ob((t - YT - 0.5) / 0.4) * bump(t, T(44.0), 0.3, 0.08), 1)
        im = img("tops_happy"); s = 600 / im.height * ob((t - YT) / 0.45)
        put(cv, ("topsH",), with_shadow(im), 200, 1930 - im.height * s / 2, s, 1)
    if t >= T(47.43):
        on = t >= LIKE + 0.3
        put(cv, ("like", on), like_btn(on), 700, 1260, ob((t - T(47.43)) / 0.35) * bump(t, LIKE + 0.3, 0.3, 0.18), 1)
    if t >= SUB:
        done = t >= SUB + 0.6; b_ = 1 + 0.15 * math.sin(math.pi * cl((t - SUB - 0.6) / 0.3))
        put(cv, ("sub", done), sub_btn(done), 640, 1450, ob((t - SUB) / 0.35) * b_, 1)
        onb = t >= SUB + 0.9
        put(cv, ("bell", onb), bell(onb), 935, 1445, 0.6 * ob((t - SUB) / 0.4), 1, rot=(14 * math.sin(t * 22) * cl(1 - (t - SUB - 0.9) / 1.2)) if onb else 0)
    for a, b, text, size, fill, y in TITLES:
        if a <= t <= b + 0.2:
            put(cv, ("T", text, size, fill), txt(text, size, fill), 540, y, ob((t - a) / 0.35), 1 - cl((t - b) / 0.2))
    if t < 3.12:
        p_ = oc((t - 0.25) / 0.7); q = ic((t - 1.3) / 0.5)
        if t >= 0.25: put(cv, ("plane",), plane(), lerp(1000, 640, p_) + 600 * q, lerp(1250, 720, p_) - 700 * q, 0.75, 1, rot=10)
        put(cv, ("crown0",), crown(), 975, 345, 0.42 * ob((t - 1.5) / 0.4), 1 - cl((t - 2.85) / 0.2), rot=-22 + 4 * math.sin(t * 5))
    return cv

def render(path):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-color_primaries", "bt709",
           "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(round(END * 30))): p.stdin.write(frame(i / 30).convert("RGB").tobytes())
    p.stdin.close(); p.wait()

sfx = K.sfx; SR = sfx.SR
def engine():
    n = int(SR * 2.0); tt = np.arange(n) / SR
    return 0.14 * np.sign(np.sin(2 * np.pi * (55 + 25 * tt) * tt)) * np.minimum(1, tt / 0.2) * np.minimum(1, (2.0 - tt) / 0.3)
def crash():
    x = sfx.lowpass(np.random.RandomState(2).normal(0, 1, int(SR * 0.9)), 2500); tt = np.arange(len(x)) / SR
    return 0.9 * x * np.exp(-tt / 0.18) / (np.abs(x).max() + 1e-9)
def horn(f=420):
    n = int(SR * 0.45); tt = np.arange(n) / SR
    return 0.16 * (np.sign(np.sin(2 * np.pi * f * tt)) + 0.6 * np.sign(np.sin(2 * np.pi * f * 1.25 * tt))) * np.minimum(1, tt / 0.02) * np.minimum(1, (0.45 - tt) / 0.05)
def brake():
    n = int(SR * 0.7); tt = np.arange(n) / SR
    return 0.1 * np.sin(2 * np.pi * (2400 - 600 * tt) * tt) * np.exp(-tt / 0.5)
def grumble():
    x = sfx.lowpass(np.random.RandomState(8).normal(0, 1, int(SR * 1.4)), 600); tt = np.arange(len(x)) / SR
    return 0.3 * x * (0.5 + 0.5 * np.sin(2 * np.pi * 5 * tt)) / (np.abs(x).max() + 1e-9)
def sawfx():
    n = int(SR * 1.6); tt = np.arange(n) / SR; x = np.random.RandomState(5).normal(0, 1, n)
    x = x - sfx.lowpass(x, 1500); env = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 3.2 * tt))
    return 0.35 * x / (np.abs(x).max() + 1e-9) * env * np.minimum(1, tt / 0.05) * np.minimum(1, (1.6 - tt) / 0.1)
def strain():
    n = int(SR * 1.2); tt = np.arange(n) / SR
    return 0.25 * np.sin(2 * np.pi * (90 + 8 * np.sin(2 * np.pi * 15 * tt)) * tt) * np.minimum(1, tt / 0.1) * np.minimum(1, (1.2 - tt) / 0.2)
sfx.FX.update(saw=sawfx, strain=strain)
sfx.FX.update(thud=sfx.thud, engine=engine, crash=crash, horn=horn, horn2=lambda: horn(330), brake=brake, grumble=grumble)
EVENTS = [(0.10, "pop", .9), (0.25, "whoosh", .7), (1.30, "whooshS", .7), (1.50, "ding", .6),
          (T_IN, "engine", 1.0), (T_HIT, "crash", 1.0), (T_HIT + 0.05, "thud", .8), (6.7, "whooshS", .6), (8.45, "popB", .8),
          (10.1, "brake", .8), (10.9, "brake", .7), (11.2, "horn", .9), (12.5, "whoosh", .6),
          *[(13.0 + i * 0.45, "horn" if i % 2 else "horn2", .7) for i in range(7)], (14.63, "grumble", .9), (16.05, "whooshD", .8),
          (17.5, "pop", .7), (17.55, "whooshS", .5), *[(h, "crash", .45) for h in HITS], *[(h, "thud", .7) for h in HITS], (19.25, "wrong", .6),
          (20.8, "pop", .7), (21.0, "saw", .8), (22.62, "wrong", .6), (24.07, "pop", .7), (24.1, "whooshS", .6), (24.35, "strain", .9), (25.62, "wrong", .6),
          (25.85, "drum", .6), (29.1, "boing", .7), (31.93, "popB", .9), (32.0, "ding", .5),
          (Q0, "whooshD", .8), *[(GAP + i, "tick", 1.0) for i in range(5)], (GAP + 5, "ding", .7),
          (GEN, "coin", .9), (COMMENT, "popB", .9), (YT, "popB", .8), (T(44.0), "pop", .6), (T(47.43), "pop", .7), (LIKE + 0.3, "click", .9),
          (SUB, "popB", .8), (SUB + 0.6, "click", .9), (SUB + 0.9, "chime", .9)]

def voice_edit():
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "audio/voice.mp3", "-filter_complex",
                    f"[0:a]atrim=0:{GAP},asetpts=N/SR/TB[a];anullsrc=r=44100:cl=mono,atrim=0:5[s];[0:a]atrim={GAP},asetpts=N/SR/TB[b];[a][s][b]concat=n=3:v=0:a=1[o]",
                    "-map", "[o]", "-ar", "44100", "-ac", "1", "-b:a", "192k", "audio/voice_edit.mp3"], check=True)

if __name__ == "__main__":
    if len(sys.argv) == 2:
        for tt in map(float, sys.argv[1].split(",")): frame(tt).convert("RGB").save(f"ref/f_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    voice_edit()
    render("out/short10_raw.mp4")
    sfx.build(EVENTS, END, "out/Short10_SFX.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/short10_raw.mp4", "-i", "audio/voice_edit.mp3",
                    "-i", "out/Short10_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Short10_Truck_preview.mp4"], check=True)
