"""Vertical Short 1080x1920 «أيّ كاسة بتتعبّى أول؟» — pipes & glasses puzzle, drawn fully in code.
Network (answer 6, never shown):
  tap → G1.  G1 low-left outlet → pipe to G2 but BLOCKED.  G1 high-right outlet → G3.
  G3 low-left outlet → G4.  G3 high-right outlet → G5 (only after G4+G6 are full).
  G4 has a hole in its bottom → pipe down to G6.  So G6 fills first, then G4, then G5. G2 never.
Run from kit_short/short16:  python3 ../tools/short16.py [t,…]"""
import sys, os, math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from short9 import W, H, NAVY, WHITE, YEL, RED, with_shadow, put, ar
import omnes as OM

WATER = (255, 150, 30); WATER_D = (230, 110, 20); PIPE = (196, 206, 224); PIPE_H = (235, 240, 250)
GW, GH = 150, 200
G = {1: (540, 640), 2: (230, 1010), 3: (830, 1010), 4: (540, 1310), 5: (880, 1520), 6: (300, 1620)}
def gbox(n):
    x, y = G[n]; return x - GW / 2, y - GH / 2, x + GW / 2, y + GH / 2
L1x0, L1y = gbox(1)[0], 712; R1x1, R1y = gbox(1)[2], 595
L3x0, L3y = gbox(3)[0], 1072; R3x1, R3y = gbox(3)[2], 945
PIPES = [  # (points, blocked_at or None)
    ([(L1x0, L1y), (230, L1y), (230, gbox(2)[1] - 30)], (360, L1y)),
    ([(R1x1, R1y), (830, R1y), (830, gbox(3)[1] - 30)], None),
    ([(L3x0, L3y), (540, L3y), (540, gbox(4)[1] - 30)], None),
    ([(R3x1, R3y), (1010, R3y), (1010, 1360), (880, 1360), (880, gbox(5)[1] - 30)], None),
    ([(540, gbox(4)[3]), (540, 1462), (300, 1462), (300, gbox(6)[1] - 30)], None),
]
TAP = (540, 420)

@functools.lru_cache(None)
def background():
    im = Image.new("RGB", (W, H)); a = np.zeros((H, W, 3), np.float32)
    t = np.linspace(0, 1, H)[:, None]
    a[...] = (np.array([255, 244, 222]) * (1 - t) + np.array([255, 226, 190]) * t)[:, None, :][:, :, 0:3].reshape(H, 1, 3)
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    for y in range(0, H, 90):
        for x in range(0 if (y // 90) % 2 == 0 else -45, W, 90):
            d.rounded_rectangle((x + 4, y + 4, x + 86, y + 86), radius=12, outline=(246, 220, 185), width=3)
    d.rectangle((0, 1760, W, H), fill=(205, 150, 105)); d.line([(0, 1760), (W, 1760)], fill=NAVY, width=6)
    return im.convert("RGBA")

def pipe(d, pts, w=30):
    d.line(pts, fill=NAVY, width=w + 12, joint="curve")
    for p in pts: d.ellipse((p[0] - (w + 12) / 2, p[1] - (w + 12) / 2, p[0] + (w + 12) / 2, p[1] + (w + 12) / 2), fill=NAVY)
    d.line(pts, fill=PIPE, width=w, joint="curve")
    for p in pts: d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=PIPE)
    off = [(x - 6, y - 6) for x, y in pts]; d.line(off, fill=PIPE_H, width=6, joint="curve")
    # mouth
    x, y = pts[-1]; d.rounded_rectangle((x - w / 2 - 10, y - 8, x + w / 2 + 10, y + 14), radius=6, fill=PIPE, outline=NAVY, width=5)
def block(d, x, y):
    d.rounded_rectangle((x - 32, y - 34, x + 32, y + 34), radius=12, fill=RED, outline=NAVY, width=6)
    d.rectangle((x - 22, y - 6, x + 22, y + 6), fill=WHITE)
def tap(d):
    x, y = TAP
    d.rounded_rectangle((x - 150, y - 120, x + 40, y - 70), radius=20, fill=(170, 180, 200), outline=NAVY, width=7)
    d.rounded_rectangle((x - 30, y - 120, x + 30, y - 10), radius=16, fill=(190, 200, 218), outline=NAVY, width=7)
    d.rounded_rectangle((x - 60, y - 160, x + 60, y - 130), radius=14, fill=RED, outline=NAVY, width=6)
    d.rectangle((x - 8, y - 132, x + 8, y - 118), fill=NAVY)
def glass(cv, n, level):
    x0, y0, x1, y1 = gbox(n); d = ImageDraw.Draw(cv)
    d.rounded_rectangle((x0, y0, x1, y1), radius=18, fill=(225, 242, 255, 255), outline=NAVY, width=8)
    if level > 0:
        top = y1 - 8 - (y1 - y0 - 16) * level
        lay = Image.new("RGBA", cv.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle((x0 + 8, top, x1 - 8, y1 - 8), radius=12, fill=WATER + (255,))
        ld.rectangle((x0 + 8, top, x1 - 8, top + 10), fill=(255, 200, 110, 255))
        cv.alpha_composite(lay)
        d = ImageDraw.Draw(cv); d.rounded_rectangle((x0, y0, x1, y1), radius=18, outline=NAVY, width=8)
    d.rounded_rectangle((x0 + 20, y0 + 20, x0 + 34, y1 - 40), radius=7, fill=(255, 255, 255, 200))
def badge(cv, n):
    x0, y0, x1, y1 = gbox(n); cx = (x0 + x1) / 2
    BP = {4: (x1 + 50, (y0 + y1) / 2)}
    bx, by = BP.get(n, (cx, y1 + 42))
    im = Image.new("RGBA", (96, 96), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((2, 2, 93, 93), fill=NAVY); d.ellipse((9, 9, 86, 86), fill=YEL)
    l = OM.line(ar(n), 64, NAVY, "black", 0, tight=False); im.alpha_composite(l, (48 - l.width // 2, 48 - l.height // 2))
    cv.alpha_composite(with_shadow(im, 4, 4, 0.25, 8), (int(bx - 52), int(by - 52)))

FAM = {1: ("dad", "أبو سامي", 370, 560), 2: ("jiddo", "جدّو", 82, 1010), 3: ("uncle", "عمّو خالد", 685, 900),
       4: ("sami", "سامي", 390, 1255), 5: ("ziad", "زياد", 720, 1520), 6: ("lulu", "لولو", 452, 1630)}
@functools.lru_cache(None)
def head(n, D=128):
    im = Image.open(f"av_{n}.webp").convert("RGBA").resize((D, D), Image.LANCZOS); return with_shadow(im, 5, 5, 0.25, 10)
@functools.lru_cache(None)
def name_tag(t):
    l = OM.line(t, 34, WHITE, "black", 4)
    im = Image.new("RGBA", (l.width + 24, l.height + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=im.height // 2, fill=NAVY)
    im.alpha_composite(l, (12, 6)); return im
def family(cv, t=0.0, pop=None):
    for n, (av, nm, x, y) in FAM.items():
        s = 1.0 if pop is None else pop.get(n, 1.0)
        if s <= 0: continue
        put(cv, ("hd", av), head(av), x, y + 3 * math.sin(t * 3 + n), s, 1)
        put(cv, ("nt", nm), name_tag(nm), x, y + 78, s, 1)

def scene(levels=None, stream=1.0, t=0.0, fam=True):
    levels = levels or {}
    cv = background().copy(); d = ImageDraw.Draw(cv)
    for pts, blk in PIPES: pipe(d, pts)
    for pts, blk in PIPES:
        if blk: block(d, *blk)
    for n in G: glass(cv, n, levels.get(n, 0))
    d = ImageDraw.Draw(cv)
    # water stream from the tap into glass 1
    if stream > 0:
        x, y = TAP; top_w = gbox(1)[3] - 8 - (GH - 16) * levels.get(1, 0)
        w = 14 * stream
        d.rounded_rectangle((x - w, y - 12, x + w, top_w), radius=int(w), fill=WATER)
        for k in range(4):
            yy = top_w - 6 + 5 * math.sin(t * 20 + k)
            d.ellipse((x - 40 + k * 22, yy - 6, x - 28 + k * 22, yy + 6), fill=(255, 205, 120))
    tap(d)
    for n in G: badge(cv, n)
    if fam: family(cv, t)
    return cv

if __name__ == "__main__":
    os.makedirs("ref", exist_ok=True)
    scene({1: 0.35}).convert("RGB").save("ref/still.jpg", quality=88)
