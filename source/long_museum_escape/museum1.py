# «اهرب من المتحف!» — intro + hall 1 (clocks). 1920x1080 long-video test.
import sys, math, functools, subprocess, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, "/home/claude/kit_short/tools"); import sfx
K = "/home/claude/kit_short/"; M = "/home/claude/museum/"
W, H, FPS = 1920, 1080, 30
FONT = K + "fonts/Lalezar-Regular.ttf"
NAVY = (22, 36, 84, 255); WHITE = (255, 255, 255, 255); GOLD = (255, 205, 70, 255); RED = (240, 70, 70, 255); GREEN = (80, 215, 110, 255)

# ---------------- timing (voice gap inserted for the countdown) ----------------
CUT = 34.58; G = 10.3
def v(x): return x if x < CUT else x + G          # voice time -> video time
CD0 = 34.6; CD1 = CD0 + 10
END = v(45.71) + 2.8

# ---------------- helpers ----------------
def cl(x): return max(0.0, min(1.0, x))
def ss(x): x = cl(x); return x * x * (3 - 2 * x)
def ob(x):                                         # overshoot pop 0..1
    x = cl(x); return 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2 if x < 1 else 1.0
def fio(t, a, b, f=0.2): return cl((t - a) / f) * cl((b - t) / f)

def with_shadow(im, dx=8, dy=8, op=0.3, blur=20):
    pad = blur * 2; out = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    a = im.split()[3].point(lambda p: int(p * op)); sh = Image.new("RGBA", im.size, (0, 0, 30, 255)); sh.putalpha(a)
    out.alpha_composite(sh, (pad + dx, pad + dy)); out = out.filter(ImageFilter.GaussianBlur(blur / 2))
    out.alpha_composite(im, (pad, pad)); return out

@functools.lru_cache(None)
def font(s): return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
@functools.lru_cache(None)
def txt(text, size, fill=WHITE, stroke=None, sfill=NAVY, shadow=True):
    stroke = max(3, size // 15) if stroke is None else max(0, int(stroke * 0.8)); f = font(size)
    text = text.replace("…", "...")
    bb = ImageDraw.Draw(Image.new("RGBA", (8, 8))).textbbox((0, 0), text, font=f, stroke_width=stroke)
    w, h = bb[2] - bb[0] + 40, bb[3] - bb[1] + 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((w / 2, h / 2), text, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=sfill)
    return with_shadow(im, 6, 8, 0.35, 18) if shadow else im
@functools.lru_cache(None)
def panel_txt(text, size=58, fill=WHITE, bg=(18, 30, 70, 205), padx=60):
    t = txt(text, size, fill, stroke=0, shadow=False)
    w, h = t.width + padx * 2 - 40, max(t.height + 10, size + 54); S = 2
    p = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=h * S // 2, fill=bg, outline=(255, 210, 90, 230), width=4 * S)
    p = p.resize((w, h), Image.LANCZOS); p.alpha_composite(t, ((w - t.width) // 2, (h - t.height) // 2 + 2))
    return with_shadow(p, 6, 8, 0.35, 18)

from PIL import ImageChops
def lerp(a, b, u): return tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(len(a)))
@functools.lru_cache(None)
def fancy(text, size):
    text = text.replace("…", "..."); f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
    s1 = max(2, size // 20); s3 = max(2, size // 32); dep = 0
    bb = ImageDraw.Draw(Image.new("L", (8, 8))).textbbox((0, 0), text, font=f, stroke_width=s1 + s3)
    w, h = bb[2] - bb[0] + 40, bb[3] - bb[1] + 40 + dep; w += dep // 2; x, y = w / 2, (h - dep) / 2
    def mask(stroke, dy=0):
        m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).text((x - dy * 0.25, y + dy), text, font=f, fill=255, anchor="mm", stroke_width=stroke, stroke_fill=255); return m
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # yellow outer outline around the whole block (face + extrusion)
    yel = Image.new("L", (w, h), 0)
    for k in [0]: yel = ImageChops.lighter(yel, mask(s1 + s3, k))
    im.paste((255, 222, 30, 255), (0, 0), yel)
    # 3D extrusion: red -> dark maroon going down
    for k in range(dep, 0, -1):
        im.paste(lerp((150, 15, 20, 255), (70, 8, 10, 255), k / dep) , (0, 0), mask(s1, k))
    # red rim on the face
    rim = Image.composite(Image.new('RGBA', (w, h), (170, 20, 25, 255)), Image.new('RGBA', (w, h), (235, 45, 40, 255)), Image.linear_gradient('L').resize((w, h)))
    im.paste(rim, (0, 0), mask(s1))
    # white face with a soft vertical shade
    face = mask(0); g = Image.linear_gradient("L").resize((w, h))
    top = Image.new("RGBA", (w, h), (255, 255, 255, 255)); bot = Image.new("RGBA", (w, h), (255, 225, 225, 255))
    fill = Image.composite(bot, top, g.point(lambda p: max(0, p - 110) * 2))
    im.paste(fill, (0, 0), face)
    return with_shadow(im, 6, 10, 0.35, 18)
TILE_COL = ["blue", "green", "yellow", "orange", "red", "purple"]
NUMF = K + "fonts/Omnes-black.ttf"
@functools.lru_cache(None)
def tile_img(n, col, h=110, done=False):
    im = Image.open(M + f"cut/tile_{col}.png").convert("RGBA"); im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    f = ImageFont.truetype(NUMF, int(h * (0.56 if n < 10 else 0.48))); cx, cy = im.width * 0.48, im.height * 0.44
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((cx + h * 0.02, cy + h * 0.045), str(n), font=f, fill=(0, 0, 0, 110), anchor="mm")
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(h * 0.015)))
    ImageDraw.Draw(im).text((cx, cy), str(n), font=f, fill=(255, 255, 255, 255) if col != "grey" else (225, 228, 235, 255), anchor="mm")
    if done:
        ck = Image.open(K + "short24/raw22/ic_check.png").convert("RGBA"); ck = ck.resize((int(h * 0.55), int(h * 0.55)), Image.LANCZOS)
        im.alpha_composite(ck, (im.width - ck.width + 2, im.height - ck.height + 2)) if False else None
        out = Image.new("RGBA", (im.width + ck.width // 3, im.height + ck.height // 3), (0, 0, 0, 0)); out.alpha_composite(im, (0, 0))
        out.alpha_composite(ck, (out.width - ck.width, out.height - ck.height)); im = out
    return im
def npa(im): return np.ascontiguousarray(np.array(im.convert("RGBA")))
_sc = {}
def sprite(key, make):
    if key not in _sc: _sc[key] = npa(make() if callable(make) else make)
    return _sc[key]

def blit(fr, spr, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
    """spr RGBA np uint8; centered at (cx,cy) in screen px"""
    if alpha <= 0.003 or scale <= 0.01: return
    h0, w0 = spr.shape[:2]
    if rot:
        Mx = cv2.getRotationMatrix2D((w0 / 2, h0 / 2), rot, scale)
        c, s = abs(Mx[0, 0]), abs(Mx[0, 1]); nw, nh = int(w0 * c + h0 * s) + 2, int(w0 * s + h0 * c) + 2
        Mx[0, 2] += nw / 2 - w0 / 2; Mx[1, 2] += nh / 2 - h0 / 2
        img = cv2.warpAffine(spr, Mx, (nw, nh), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    elif abs(scale - 1) > 0.002:
        nw, nh = max(1, int(w0 * scale)), max(1, int(h0 * scale))
        img = cv2.resize(spr, (nw, nh), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)
    else: img = spr
    h, w = img.shape[:2]; x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb: return
    s = img[ya - y0:yb - y0, xa - x0:xb - x0]
    a = s[:, :, 3:4].astype(np.float32) * (alpha / 255.0)
    roi = fr[ya:yb, xa:xb]
    roi[:] = (roi * (1 - a) + s[:, :, :3] * a).astype(np.uint8)

# ---------------- backgrounds (source 1376x768, kept at 2x) ----------------
SB = 2
def load(n):
    im = cv2.cvtColor(cv2.imread(M + f"in/{n}.jpg"), cv2.COLOR_BGR2RGB)
    im = cv2.resize(im, (im.shape[1] * SB, im.shape[0] * SB), interpolation=cv2.INTER_CUBIC)
    bl = cv2.GaussianBlur(im, (0, 0), 1.2); return cv2.addWeighted(im, 1.35, bl, -0.35, 0)
B70, B71, B72 = load("B70"), load("B71"), load("B72")
# dark museum: blue night, light kept in the dome beam around the case
def make_dark(im):
    f = im.astype(np.float32); hh, ww = im.shape[:2]
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    beam = np.exp(-(((xx - 690 * SB) / (230 * SB)) ** 2 + ((yy - 380 * SB) / (330 * SB)) ** 2))
    k = (0.28 + 0.62 * beam)[..., None]
    tint = np.array([0.8, 0.9, 1.25], np.float32)
    return np.clip(f * k * (tint * (1 - beam[..., None]) + beam[..., None]), 0, 255).astype(np.uint8)
B71D = make_dark(B71)

def cam_frame(base, cx, cy, vw, sx=0, sy=0):
    k = W / vw / SB; vh = vw * H / W
    Mx = np.float32([[k, 0, -(cx - vw / 2) * SB * k + sx], [0, k, -(cy - vh / 2) * SB * k + sy]])
    return cv2.warpAffine(base, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def w2s(cam, x, y):
    cx, cy, vw = cam; k = W / vw; vh = vw * H / W
    return (x - (cx - vw / 2)) * k, (y - (cy - vh / 2)) * k, k
def track(keys, t):
    if t <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if t < b[0]:
            u = ss((t - a[0]) / (b[0] - a[0])); return tuple(a[i] + (b[i] - a[i]) * u for i in (1, 2, 3))
    return keys[-1][1:]

CAM70 = [(3.4, 688, 400, 1376), (6.9, 688, 470, 980), (7.45, 688, 560, 420)]
CAM71 = [(7.4, 688, 384, 1376), (11.2, 688, 400, 1300), (12.3, 690, 420, 600), (13.4, 690, 420, 560), (14.6, 688, 400, 1240), (18.7, 688, 400, 1300)]
CAM72 = [(18.6, 688, 384, 1376), (21.2, 688, 384, 1376), (22.2, 1040, 450, 760), (24.3, 1040, 450, 720),
         (25.2, 540, 395, 1040), (v(38.7), 540, 395, 1040), (v(39.5), 960, 430, 1000), (v(40.4), 1040, 600, 640),
         (v(42.6), 1040, 620, 600), (v(43.5), 688, 384, 1376)]

# ---------------- drawn props ----------------
HOURS = [9, 7, 4, 2]; PLAQ = [3, 1, 4, 2]      # plaque k -> clock; sorted by plaque: 7 2 9 4
CX = [270, 470, 670, 870]; CY = 320; CR = 82; PY = 470
def clock_img(hour, R=200):
    S = 3; r = R * S; im = Image.new("RGBA", (2 * r + 20 * S, 2 * r + 60 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = (im.width // 2, r + 10 * S)
    d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=(120, 78, 30, 255))
    d.ellipse((c[0] - r * .93, c[1] - r * .93, c[0] + r * .93, c[1] + r * .93), fill=(222, 170, 70, 255))
    d.ellipse((c[0] - r * .80, c[1] - r * .80, c[0] + r * .80, c[1] + r * .80), fill=(150, 100, 40, 255))
    d.ellipse((c[0] - r * .77, c[1] - r * .77, c[0] + r * .77, c[1] + r * .77), fill=(252, 243, 220, 255))
    fn = font(int(r * 0.2))
    for n in range(1, 13):
        a = math.radians(n * 30 - 90); rr = r * 0.6
        d.text((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a)), str(n), font=fn, fill=(60, 40, 25, 255), anchor="mm")
    for n in range(60):
        a = math.radians(n * 6); r1 = r * (0.70 if n % 5 == 0 else 0.73)
        d.line((c[0] + r1 * math.cos(a), c[1] + r1 * math.sin(a), c[0] + r * .76 * math.cos(a), c[1] + r * .76 * math.sin(a)),
               fill=(90, 60, 35, 255), width=(5 if n % 5 == 0 else 2) * S)
    def hand(ang, L, wd, col):
        a = math.radians(ang - 90); ex, ey = c[0] + L * math.cos(a), c[1] + L * math.sin(a)
        d.line((c[0], c[1], ex, ey), fill=col, width=wd); d.ellipse((ex - wd / 2, ey - wd / 2, ex + wd / 2, ey + wd / 2), fill=col)
    hand(0, r * 0.58, 9 * S, (45, 45, 60, 255))            # minute hand on 12
    hand(hour * 30, r * 0.42, 17 * S, (180, 40, 40, 255))  # hour hand (red, thick)
    d.ellipse((c[0] - 16 * S, c[1] - 16 * S, c[0] + 16 * S, c[1] + 16 * S), fill=(200, 150, 50, 255))
    im = im.resize((im.width // S, im.height // S), Image.LANCZOS)
    return with_shadow(im, 8, 12, 0.4, 22)
def plaque_img(n, glow=False):
    S = 3; w, h = 150 * S, 96 * S; im = Image.new("RGBA", (w + 20 * S, h + 20 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if glow: d.rounded_rectangle((0, 0, w + 20 * S - 1, h + 20 * S - 1), radius=30 * S, fill=(255, 240, 150, 150))
    o = 10 * S
    d.rounded_rectangle((o, o, o + w, o + h), radius=20 * S, fill=(120, 80, 30, 255))
    d.rounded_rectangle((o + 7 * S, o + 7 * S, o + w - 7 * S, o + h - 7 * S), radius=15 * S, fill=(235, 190, 90, 255))
    for px, py in ((o + 18 * S, o + 18 * S), (o + w - 18 * S, o + 18 * S), (o + 18 * S, o + h - 18 * S), (o + w - 18 * S, o + h - 18 * S)):
        d.ellipse((px - 5 * S, py - 5 * S, px + 5 * S, py + 5 * S), fill=(130, 90, 40, 255))
    d.text((o + w / 2, o + h / 2 + 3 * S), str(n), font=font(70 * S), fill=(60, 35, 15, 255), anchor="mm")
    im = im.resize((im.width // S, im.height // S), Image.LANCZOS); return with_shadow(im, 5, 8, 0.4, 14)
def button_img(R=120):
    S = 3; r = R * S; im = Image.new("RGBA", (2 * r + 8, 2 * r + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = r + 4
    d.ellipse((c - r, c - r, c + r, c + r), fill=(150, 100, 20, 255))
    d.ellipse((c - r * .9, c - r * .9, c + r * .9, c + r * .9), fill=(255, 200, 60, 255))
    d.ellipse((c - r * .72, c - r * .72, c + r * .72, c + r * .72), outline=(190, 130, 30, 255), width=6 * S)
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        x, y = c + dx * r * .22, c + dy * r * .22; d.ellipse((x - r * .1, y - r * .1, x + r * .1, y + r * .1), fill=(120, 75, 15, 255))
    d.ellipse((c - r * .6, c - r * .75, c - r * .05, c - r * .45), fill=(255, 245, 190, 170))
    im = im.resize((im.width // S, im.height // S), Image.LANCZOS); return with_shadow(im, 6, 8, 0.4, 16)
def sparkle(R=60):
    S = 3; r = R * S; im = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = r
    d.polygon([(c, 0), (c + r * .16, c - r * .16), (2 * r, c), (c + r * .16, c + r * .16), (c, 2 * r), (c - r * .16, c + r * .16), (0, c), (c - r * .16, c - r * .16)], fill=(255, 250, 200, 255))
    return im.resize((2 * R, 2 * R), Image.LANCZOS)
def keypad_disp(digits, state=0):
    """4 slots; state 0 locked(navy), 1 open(green)"""
    S = 2; w, h = 620, 170; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bg = (18, 30, 70, 235) if state == 0 else (30, 140, 70, 240)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=40 * S, fill=bg, outline=(255, 210, 90, 255), width=5 * S)
    lx, ly = 85 * S, 92 * S                                   # padlock
    if state == 0: d.arc((lx - 30 * S, ly - 72 * S, lx + 30 * S, ly - 12 * S), 180, 360, fill=(255, 210, 90, 255), width=11 * S)
    else: d.arc((lx - 30 * S, ly - 92 * S, lx + 30 * S, ly - 32 * S), 180, 330, fill=(255, 255, 255, 255), width=11 * S)
    d.rounded_rectangle((lx - 44 * S, ly - 40 * S, lx + 44 * S, ly + 40 * S), radius=12 * S, fill=(255, 210, 90, 255) if state == 0 else WHITE)
    d.ellipse((lx - 9 * S, ly - 14 * S, lx + 9 * S, ly + 4 * S), fill=bg); d.rectangle((lx - 4 * S, ly, lx + 4 * S, ly + 20 * S), fill=bg)
    for i in range(4):
        x0 = 175 * S + i * 108 * S
        d.rounded_rectangle((x0, 28 * S, x0 + 92 * S, 142 * S), radius=18 * S, fill=(255, 255, 255, 255))
        ch = digits[i] if i < len(digits) else "?"
        d.text((x0 + 46 * S, 88 * S), ch, font=font(84 * S), fill=(22, 36, 84, 255) if ch != "?" else (170, 175, 200, 255), anchor="mm")
    im = im.resize((w, h), Image.LANCZOS); return with_shadow(im, 6, 8, 0.35, 18)
def stopwatch(n, k10):
    im = Image.open(K + "short21/raw22/stopwatch.png").convert("RGBA").crop((90, 20, 500, 500)); cx, cy = 209, 276
    d = ImageDraw.Draw(im); r = 100
    if k10 < 10: d.pieslice((cx - r, cy - r, cx + r, cy + r), -90 + 360 * k10 / 10, 270, fill=(20, 120, 140, 110))
    t_ = txt(str(n), 150, WHITE if n > 3 else (255, 120, 120, 255), shadow=False)
    im.alpha_composite(t_, (int(cx - t_.width / 2), int(cy - t_.height / 2) + 4))
    return with_shadow(im.resize((im.width * 3 // 5, im.height * 3 // 5), Image.LANCZOS), 8, 8, 0.3, 22)
def hall_dot(n, state):
    """state 0 locked grey, 1 current gold, 2 done green"""
    S = 3; r = 34 * S; im = Image.new("RGBA", (2 * r + 6 * S, 2 * r + 6 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = r + 3 * S
    col = [(90, 100, 140, 255), (255, 200, 60, 255), (70, 200, 100, 255)][state]
    d.ellipse((c - r, c - r, c + r, c + r), fill=(255, 255, 255, 255)); d.ellipse((c - r * .84, c - r * .84, c + r * .84, c + r * .84), fill=col)
    d.text((c, c + 2 * S), str(n), font=font(40 * S), fill=WHITE if state != 1 else (60, 35, 15, 255), anchor="mm")
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)
def bar_img(done1):
    """top bar: halls progress (right) + evidence (left)"""
    im = Image.new("RGBA", (W, 130), (0, 0, 0, 0))
    S = 2; p = Image.new("RGBA", (860 * S, 96 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    d.rounded_rectangle((0, 0, 860 * S - 1, 96 * S - 1), radius=36 * S, fill=(18, 30, 70, 215), outline=(255, 210, 90, 230), width=3 * S)
    p = p.resize((860, 96), Image.LANCZOS)
    for i in range(10):
        tl = tile_img(i + 1, "blue" if i == 0 else "grey", 66, done1 and i == 0)
        p.alpha_composite(tl, (int(860 - 108 - i * 76), 14))
    im.alpha_composite(p, (W - 860 - 30, 18))
    q = Image.new("RGBA", (856 * S, 96 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(q)
    d.rounded_rectangle((0, 0, 856 * S - 1, 96 * S - 1), radius=48 * S, fill=(18, 30, 70, 215), outline=(255, 210, 90, 230), width=3 * S)
    for i in range(8):
        x0 = (36 + i * 84) * S; d.rounded_rectangle((x0, 16 * S, x0 + 66 * S, 80 * S), radius=14 * S, outline=(255, 255, 255, 150), width=3 * S, fill=(255, 255, 255, 25))
    q = q.resize((856, 96), Image.LANCZOS); t_ = txt("الأدلّة", 46, GOLD, stroke=0, shadow=False)
    q.alpha_composite(t_, (856 - t_.width - 18, (96 - t_.height) // 2 + 2)); im.alpha_composite(q, (30, 18))
    return im
EV_SLOT = (30 + 36 + 33, 18 + 48)     # first evidence slot centre (screen)

def tops(name, h=520):
    im = Image.open(K + ("short23/cut/tops22.png" if name == "tops22" else f"tops/{name}.png")).convert("RGBA")
    im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS); return with_shadow(im, 10, 10, 0.35, 26)
POSES = [(0.0, "T55"), (3.5, "T02"), (7.55, "T18"), (11.3, "T29"), (13.6, "T20"), (17.3, "T13"), (18.7, "T08"), (24.6, "T27"),
         (33.1, "T28"), (v(34.78), "T10"), (v(38.8), "T46"), (v(40.1), "T22"), (v(42.8), "T14")]
def pose_at(t):
    p = POSES[0]
    for q in POSES:
        if t >= q[0]: p = q
    return p

# captions: (t0, t1, text, kind)  kind: cap / big / gold / red / green
CAPS = [(3.75, 7.3, "اهربْ من المتحف!", "title"), (4.5, 7.3, "10 ألغاز… هل تستطيعُ الخروج؟", "sub"),
        (4.65, 7.3, "دخلتُ المتحفَ قبلَ الإغلاقِ بدقيقة…", "cap"),
        (8.4, 9.8, "انطفأتِ الأضواء!", "big"), (9.85, 11.2, "وأُغلقتِ الأبواب!", "big"),
        (11.3, 13.5, "والتاجُ الذهبيُّ…", "cap"), (12.63, 13.55, "اختفى!", "red"),
        (13.65, 17.25, "لكي أخرجَ… يجبُ أن أحلَّ لغزاً في كلِّ قاعة!", "cap"), (17.3, 18.6, "فهل تساعدني؟", "big"),
        (21.47, 24.45, "البابُ مقفلٌ بقفلٍ من 4 أرقام!", "cap"), (24.63, 29.35, "4 ساعاتٍ متوقّفة… وتحتَ كلِّ ساعةٍ رقم", "cap"),
        (29.43, CD1, "رتّبِ الساعاتِ حسبَ أرقامِها… واكتشفِ الكود!", "cap"), (33.11, CD0 + 1.2, "معك 10 ثوانٍ!", "gold"),
        (v(34.8), v(38.75), "الكودُ هو…", "cap"), (v(38.8), v(40.0), "انفتحَ الباب!", "green"),
        (v(40.08), v(42.75), "وعلى الأرض… زرٌّ ذهبيٌّ صغير!", "cap"), (v(42.8), v(45.71) + 0.3, "احفظْه جيداً… سنحتاجُه في النهاية!", "cap"),
        (v(45.71) + 0.5, END, "يتبع… القاعة 2: الديناصورات!", "gold")]
def cap_sprite(text, kind):
    if kind == "cap": return panel_txt(text, 56)
    if kind == "title": return fancy(text, 160)
    if kind == "sub": return txt(text, 64, WHITE, stroke=6)
    if kind == "big": return fancy(text, 125)
    if kind == "gold": return fancy(text, 105)
    if kind == "red": return txt(text, 170, RED, stroke=12, sfill=(255, 255, 255, 255))
    if kind == "green": return txt(text, 120, GREEN, stroke=10, sfill=(255, 255, 255, 255))
CAP_Y = {"cap": 1000, "title": 250, "sub": 395, "big": 230, "gold": 200, "red": 520, "green": 230}

# ---------------- audio ----------------
def build_audio():
    a = M + "audio/"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a + "voice.mp3", "-filter_complex",
                    f"[0]atrim=0:{CUT},asetpts=PTS-STARTPTS[x];[0]atrim={CUT},asetpts=PTS-STARTPTS,adelay={int((CUT + G) * 1000)}:all=1[y];"
                    f"[x][y]amix=inputs=2:duration=longest:normalize=0,apad=whole_dur={END},atrim=0:{END}[o]",
                    "-map", "[o]", "-ar", "44100", "-ac", "1", a + "voice_tl.wav"], check=True)
    with wave.open(a + "voice_tl.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    hop = 44100 // FPS; env = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-9) for i in range(int(END * FPS) + 2)])
    env = np.nan_to_num(env); env = np.convolve(env / (env.max() + 1e-9), np.ones(3) / 3, "same")
    sfx.FX.update(thud=sfx.thud, tick=sfx.lock_tick, chime=sfx.FX["ding"])
    ev = [(0.05, "whooshS", .8), (0.52, "thud", .9), (0.55, "boing", .8), (1.0, "chime", .7), (0.6, "popB", .6), (1.5, "popB", .7), (3.45, "whooshD", .8), (3.8, "popB", .8), (3.85, "chime", .5),
          (7.3, "whoosh", .8), (8.4, "rumble", .8), (8.5, "click", .8), (8.75, "click", .7), (9.85, "thud", 1.0), (10.15, "thud", .9),
          (12.0, "rise", .5), (12.63, "drum", .9), (12.65, "wrong", .5), (17.3, "boing", .5),
          (18.6, "whooshD", .8), (18.85, "popB", .7), (18.9, "chime", .6), (21.6, "thud", .8), (21.65, "popB", .7), (21.7, "lock", .8)]
    ev += [(24.9 + 0.4 * i, "popS", .7) for i in range(4)] + [(27.5 + 0.3 * i, "pop", .6) for i in range(4)]
    ev += [(29.6 + 0.5 * i, "click", .6) for i in range(4)] + [(31.8, "popB", .7), (33.15, "whooshS", .6), (33.3, "popB", .7)]
    ev += [(CD0 + k, "tick", .9) for k in range(10)] + [(CD1, "ding", .7)]
    ev += [(v(34.9), "whooshS", .6)] + [(v(x), "coin", .7) for x in (35.84, 36.56, 37.34, 38.03)]
    ev += [(v(38.8), "right", .9), (v(38.82), "lock", .8), (v(38.85), "rattle", .7), (v(38.85), "popB", .7), (v(39.2), "whoosh", .5), (v(40.6), "whooshS", .5), (v(41.3), "ding", .7),
           (v(42.9), "whoosh", .6), (v(43.6), "coin", .9), (v(43.7), "popB", .6), (v(45.71) + 0.5, "whooshD", .7), (v(45.71) + 0.6, "popB", .7)]
    sfx.build(ev, END, a + "sfx.wav")
    SR = sfx.SR; n = int(SR * END); mus = np.zeros(n); beat = 60 / 96; rnd = np.random.RandomState(5)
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
        t = b * beat; i = int(t * SR)
        lvl = 0.0 if t < 3.4 else (0.45 if 7.4 < t < 8.4 else (1.25 if CD0 <= t < CD1 else 1.0))
        add(i, kick(), 0.35 * lvl * (b % 2 == 0));
        if b % 4 == 0: add(i, pad(ch[(b // 4) % 4], 4 * beat), 0.06 * lvl)
        add(i, pluck(sc[pat[b % 8]]), 0.05 * lvl)
        if CD0 <= t < CD1: add(int((t + beat / 2) * SR), pluck(sc[pat[(b + 3) % 8]] * 2, 0.2), 0.03)
    with wave.open(a + "music.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mus * 0.9, -1, 1) * 32767).astype(np.int16).tobytes())
    return env

# ---------------- logo drop (same as the app Short) ----------------
def _logo():
    im = Image.open(K + "short24/raw22/logo_new.png").convert("RGBA"); im = im.crop(im.getbbox())
    return with_shadow(im.resize((440, int(im.height * 440 / im.width)), Image.LANCZOS), 14, 16, 0.35, 34)
LOGO = npa(_logo())
def blit_sq(fr, spr, cx, cy, sx, sy, rot, alpha=1.0):
    h0, w0 = spr.shape[:2]; img = cv2.resize(spr, (max(1, int(w0 * sx)), max(1, int(h0 * sy))), interpolation=cv2.INTER_LINEAR)
    blit(fr, img, cx, cy, 1.0, alpha, rot)
def logo_drop(fr, r, x, y, alpha=1.0):
    if r < 0: return
    h = LOGO.shape[0]; fall = 0.42
    if r < fall:
        u = (r / fall) ** 2; yy = -h + (y + h) * u; sx, sy = 0.88, 1.16; rot = -10 * (1 - u)
    else:
        u = r - fall; yy = y; k = math.exp(-u * 3.6) * math.cos(u * 15); sx, sy = 1 + 0.34 * k, 1 - 0.34 * k
        yy += h * (1 - sy) / 2 - 60 * max(0, math.sin(min(u, 0.9) * math.pi / 0.9)) * math.exp(-u * 2) * (u > 0.12)
        rot = 9 * math.exp(-u * 2.2) * math.sin(u * 9) + 3 * math.sin(r * 2.2) * cl((u - 1.0) / 0.5)
        br = 1 + 0.025 * math.sin(r * 3.2) * cl((u - 1.0) / 0.5); sx *= br; sy *= br
    blit_sq(fr, LOGO, x, yy, sx, sy, rot, alpha)
    if fall <= r < fall + 0.7:
        u = (r - fall) / 0.7
        for j in range(10):
            a_ = j * 0.628 + 0.3; rr = 260 * (1 - (1 - u) ** 3)
            blit(fr, SPK, x + math.cos(a_) * rr, y + math.sin(a_) * rr * 0.85, 0.5, 1 - u)
CONF = [(255, 210, 40), (240, 80, 90), (80, 200, 120), (255, 255, 255), (120, 170, 255), (190, 120, 255)]
def confetti(fr, t, t0, x, y, n=60, seed=1):
    u = t - t0
    if not (0 <= u < 1.6): return
    rnd = np.random.RandomState(seed); sh = 1 - cl((u - 1.0) / 0.6)
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi); sp = rnd.uniform(600, 1500); col = CONF[i % 6]
        px = x + math.cos(a) * sp * u; py = y + math.sin(a) * sp * u * 0.7 + 900 * u * u
        rr = rnd.uniform(10, 20) * sh; ang = rnd.uniform(0, 6) + u * rnd.uniform(6, 14)
        pts = np.array([(px + math.cos(ang + q) * rr * (1.6 if j % 2 else 0.7), py + math.sin(ang + q) * rr * (1.6 if j % 2 else 0.7)) for j, q in enumerate((0.6, 2.5, 3.7, 5.6))], np.int32)
        cv2.fillPoly(fr, [pts], col, cv2.LINE_AA)

MAPI = None      # set by museum_map: map scene for the intro
# ---------------- frame ----------------
BAR0 = sprite("bar0", bar_img(False)); BAR1 = sprite("bar1", bar_img(True))
CLK = [sprite(("clk", h), clock_img(h)) for h in HOURS]
PLQ = [sprite(("plq", n), plaque_img(n)) for n in PLAQ]; PLQG = [sprite(("plqg", n), plaque_img(n, True)) for n in PLAQ]
BTN = sprite("btn", button_img()); SPK = sprite("spk", sparkle())
def _pad(n, h=300):
    im = Image.open(M + f"cut/pad_{n}.png").convert("RGBA"); im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS); return with_shadow(im, 8, 12, 0.4, 22)
PAD_L = sprite("padl", _pad("locked")); PAD_B = sprite("padb", _pad("broken"))
def padlock(fr, t, t0, t1, x, y, broken=False):
    if not (t0 <= t < t1): return
    a = fio(t, t0, t1, 0.2); s = ob((t - t0) / 0.35)
    if broken:
        s *= 1 + 0.15 * (1 - ss((t - t0) / 0.3)); rot = 12 * math.exp(-(t - t0) * 5) * math.sin((t - t0) * 40)
        blit(fr, PAD_B, x, y, s, a, rot)
        for j in range(8):
            u = cl((t - t0) / 0.7); ang = j * 0.785
            blit(fr, SPK, x + math.cos(ang) * 230 * u, y - 60 + math.sin(ang) * 180 * u, 0.5, 1 - u)
    else:
        blit(fr, PAD_L, x, y, s * (1 + 0.03 * math.sin(t * 7)), a, rot=4 * math.sin(t * 5))
CODE = "7294"; DIG_T = [v(x) for x in (35.84, 36.56, 37.34, 38.03)]
ORDER = sorted(range(4), key=lambda i: PLAQ[i])       # clock indices in plaque order
def clock_pos(i, t):
    """rearrange into plaque order during «الكودُ هو»"""
    u = ss((t - v(34.9)) / 0.9); tgt = ORDER.index(i)
    x = CX[i] + (CX[tgt] - CX[i]) * u; y = CY - 70 * math.sin(math.pi * u) * (1 if (i % 2) else -0.6)
    return x, y

def frame(t, env):
    sx = sy = 0
    for ts, amp in ((9.85, 22), (10.15, 18), (12.63, 14), (21.6, 10)):
        if ts <= t < ts + 0.4: k = (1 - (t - ts) / 0.4); sx += amp * k * math.sin(t * 90); sy += amp * k * math.cos(t * 77)
    # ---- background
    if t < 3.5:
        cam = (688, 400, 1100); fr = cam_frame(B70, *cam); fr = cv2.GaussianBlur(cv2.resize(fr, (480, 270)), (0, 0), 3)
        fr = (cv2.resize(fr, (W, H)) * 0.55).astype(np.uint8)
    elif t < 7.45:
        cam = track(CAM70, t); fr = cam_frame(B70, *cam, sx, sy)
        if t > 7.1: fr = (fr * (1 - ss((t - 7.1) / 0.35))).astype(np.uint8)
    elif t < 18.7:
        cam = track(CAM71, t)
        if t < 8.4: dk = 0.0
        elif t < 9.0:
            fl = [1, 0, 1, 0.2, 1, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]; dk = fl[min(17, int((t - 8.4) * 30))]
        else: dk = 1.0
        a = cam_frame(B71, *cam, sx, sy)
        if dk >= 1: fr = cam_frame(B71D, *cam, sx, sy)
        elif dk > 0: fr = cv2.addWeighted(a, 1 - dk, cam_frame(B71D, *cam, sx, sy), dk, 0)
        else: fr = a
        if t < 7.75: fr = (fr * ss((t - 7.45) / 0.3)).astype(np.uint8)
    else:
        cam = track(CAM72, t); base = B72
        op = ss((t - v(38.85)) / 0.8)
        if op > 0:                      # door swings open (hinge on the right), light behind
            base = B72.copy(); x0, y0, x1, y1 = 1003 * SB, 240 * SB, 1236 * SB, 652 * SB
            door = B72[y0:y1, x0:x1].copy()
            glow = np.zeros_like(door); glow[:] = (255, 236, 170)
            yy = np.linspace(0, 1, door.shape[0])[:, None, None]; glow = (glow * (0.85 + 0.15 * yy)).astype(np.uint8)
            hh_, ww_ = door.shape[:2]; yy_, xx_ = np.mgrid[0:hh_, 0:ww_]; rr = ww_ / 2
            msk = ((yy_ >= rr) | ((xx_ - rr) ** 2 + (yy_ - rr) ** 2 <= rr * rr)).astype(np.float32)
            msk = cv2.GaussianBlur(msk, (0, 0), 2)[..., None]
            light = np.exp(-(((xx_ - rr) / (rr * 0.9)) ** 2 + ((yy_ - hh_ * 0.55) / (hh_ * 0.6)) ** 2))[..., None]
            glow = np.clip(np.array([150, 110, 60], np.float32) + light * np.array([110, 135, 130], np.float32), 0, 255)
            nw = max(2, int(ww_ * (1 - 0.8 * op))); dd = np.zeros_like(door, dtype=np.float32) + glow
            dd[:, ww_ - nw:] = cv2.resize(door, (nw, hh_)).astype(np.float32) * (1 - 0.4 * op)
            reg = B72[y0:y1, x0:x1].astype(np.float32)
            base[y0:y1, x0:x1] = (reg * (1 - msk) + dd * msk).astype(np.uint8)
        fr = cam_frame(base, *cam, sx, sy)
    if 18.6 <= t < 18.95 and MAPI is None:              # whoosh crossfade 71 -> 72
        prev = cam_frame(B71D, *track(CAM71, t)); u = ss((t - 18.6) / 0.35)
        fr = cv2.addWeighted(prev, 1 - u, cam_frame(B72, *track(CAM72, t)), u, 0)

    if MAPI is not None and 13.5 <= t < 18.95: fr = MAPI(t, fr)
    # ---- world props (hall 1)
    if t >= 18.6:
        pa = cl((v(39.8) - t) / 0.4)
        for i in range(4):
            if pa <= 0: break
            tp = 24.9 + 0.4 * i
            if t < tp: continue
            x, y = clock_pos(i, t); X, Y, k = w2s(cam, x, y); X += sx; Y += sy
            sc = ob((t - tp) / 0.35) * (2 * CR * k) / 400
            glow = 0
            if t >= DIG_T[0] - 0.05:
                j = ORDER.index(i); glow = fio(t, DIG_T[j] - 0.05, DIG_T[j] + 0.55, 0.12)
            blit(fr, CLK[i], X, Y + 20 * sc, sc * (1 + 0.08 * glow), pa)
            tq = 27.5 + 0.3 * PLAQ[i] - 0.3
            if t >= tq:
                px, py, _ = w2s(cam, x, PY + (y - CY)); px += sx; py += sy; s2 = ob((t - tq) / 0.3) * k * 0.75
                pul = 0
                if 29.43 <= t < 31.7: pul = fio(t, 29.6 + 0.5 * (PLAQ[i] - 1), 29.6 + 0.5 * PLAQ[i], 0.08)
                hl = pul > 0.3 or glow > 0.3
                blit(fr, PLQG[i] if hl else PLQ[i], px, py, s2 * (1 + 0.12 * max(pul, glow)), pa)
        if v(40.9) <= t < v(42.9) + 0.01:  # gold button on the floor
            X, Y, k = w2s(cam, 1045, 708); s = ob((t - v(40.9)) / 0.4) * k * 0.28
            blit(fr, BTN, X + sx, Y + sy, s)
            for j in range(3):
                ph = (t * 1.6 + j / 3) % 1; blit(fr, SPK, X + (-60 + 60 * j) * k * 0.4, Y - (30 + 20 * j) * k * 0.4, k * 0.25 * math.sin(math.pi * ph), math.sin(math.pi * ph))
    # flying button -> evidence slot
    if v(42.9) <= t < v(43.65):
        u = ss((t - v(42.9)) / 0.75); X0, Y0, k = w2s(track(CAM72, v(42.9)), 1045, 708)
        X = X0 + (EV_SLOT[0] - X0) * u; Y = Y0 + (EV_SLOT[1] - Y0) * u - 300 * math.sin(math.pi * u)
        blit(fr, BTN, X, Y, k * 0.28 + (0.24 - k * 0.28) * u, 1, rot=360 * u)

    # ---- top bar
    if t >= 18.85:
        a = ss((t - 18.85) / 0.4); yb = -80 * (1 - a)
        blit(fr, BAR1 if t >= v(43.65) else BAR0, W / 2, 65 + yb, 1, a)
        if t >= v(43.6): blit(fr, BTN, EV_SLOT[0], EV_SLOT[1] + yb, 0.24 * ob((t - v(43.6)) / 0.3))
    # 10 halls row (intro)
    if 13.9 <= t < 17.3 and MAPI is None:
        for i in range(10):
            ti = 13.9 + 0.13 * i; a = fio(t, ti, 17.25, 0.2)
            if t >= ti: blit(fr, sprite(("tl", i), lambda: with_shadow(tile_img(i + 1, TILE_COL[i % 6], 120), 6, 8, 0.4, 16)), W / 2 + 585 - i * 130, 560, ob((t - ti) / 0.3), a, rot=4 * math.sin(t * 3 + i))
    # hall banner
    if 18.8 <= t < 21.35:
        a = fio(t, 18.8, 21.35, 0.25); s = ob((t - 18.8) / 0.4)
        blit(fr, sprite("ban1", lambda: fancy("القاعة 1", 120)), W / 2, 420, s, a)
        blit(fr, sprite("ban2", lambda: panel_txt("قاعةُ الساعات", 80)), W / 2, 580, s, a)
    # keypad display
    if t >= 21.55 and t < 24.5:
        blit(fr, sprite(("kp", ""), lambda: keypad_disp("")), W / 2 - 300, 640, ob((t - 21.55) / 0.35), fio(t, 21.55, 24.5))
    if t >= 31.8:
        n = sum(1 for x in DIG_T if t >= x); st = 1 if t >= v(38.8) else 0
        a = fio(t, 31.8, v(40.05), 0.25)
        s = ob((t - 31.8) / 0.35) * (1 + 0.06 * (fio(t, DIG_T[n - 1], DIG_T[n - 1] + 0.25, 0.1) if n else 0))
        blit(fr, sprite(("kp", CODE[:n], st), lambda: keypad_disp(CODE[:n], st)), W / 2, 830, s * (1 + 0.1 * fio(t, v(38.8), v(39.2), 0.1)), a)
    padlock(fr, t, 21.6, 24.45, W / 2 + 190, 560); padlock(fr, t, v(38.8), v(39.95), W / 2, 500, True)
    # stopwatch
    if 33.2 <= t < CD1 + 0.4:
        k10 = 10 if t < CD0 else max(0, 10 - (t - CD0)); n = math.ceil(k10) if t >= CD0 else 10
        key = ("sw", n, round(k10 * 4) / 4)
        if key not in _sc: _sc.clear() if len(_sc) > 400 else None; _sc[key] = npa(stopwatch(n, round(k10 * 4) / 4))
        ph = (t - CD0) % 1 if t >= CD0 else 0
        blit(fr, _sc[key], 205, 430, ob((t - 33.2) / 0.35) * (1 + 0.07 * (1 - ss(ph * 3))), fio(t, 33.2, CD1 + 0.4, 0.2), rot=5 * math.sin(t * 25) if k10 < 3.5 else 0)
    # ---- Tops
    pt, pn = pose_at(t); spr = sprite(("tops", pn), lambda: tops(pn))
    hide_tops = MAPI is not None and 13.75 <= t < 18.75
    e = env[min(len(env) - 1, int(t * FPS))]; bob = -14 * e * abs(math.sin(t * 9))
    pop = ob((t - pt) / 0.3); xs = {True: W - 300}.get(t < 3.5, 230 if t < 24.6 or t >= v(38.8) else 185)
    hs = 1.0 if (t < 24.6 or t >= v(38.8)) else 0.82
    if not hide_tops:
        hh = spr.shape[0] * hs * (0.92 + 0.08 * pop)
        blit(fr, spr, xs, H - hh / 2 + 30 + bob, hs * (0.92 + 0.08 * pop), cl((t - 0.15) / 0.2) if t < 3.5 else 1.0)
    # hook text
    if t < 3.5:
        logo_drop(fr, t - 0.1, 840, 280, 1 - cl((t - 3.25) / 0.2)); confetti(fr, t, 0.52, 840, 300)
        blit(fr, sprite("h1", lambda: fancy("أرسِلْ هذا الفيديو…", 105)), 840, 640, ob((t - 0.6) / 0.35), fio(t, 0.6, 3.45))
        blit(fr, sprite("h2", lambda: fancy("لأذكى صديقٍ لديك!", 125)), 840, 800, ob((t - 1.5) / 0.35) * (1 + 0.04 * math.sin(t * 8)), fio(t, 1.5, 3.45), rot=2 * math.sin(t * 6))
    # captions
    for t0, t1, text, kind in CAPS:
        if t0 <= t < t1:
            s = ob((t - t0) / 0.35) if kind != "cap" else 0.9 + 0.1 * ob((t - t0) / 0.3)
            if kind == "red": s *= 1 + 0.6 * (1 - ss((t - t0) / 0.2))
            blit(fr, sprite(("cap", text, kind), lambda: cap_sprite(text, kind)), W / 2, CAP_Y[kind], s, fio(t, t0, t1, 0.2), rot=-6 if kind == "red" else 0)
    if t > END - 0.6: fr = cv2.addWeighted(fr, cl((END - t) / 0.6), np.full_like(fr, 255), 1 - cl((END - t) / 0.6), 0)
    return fr

if __name__ == "__main__":
    import time
    env = build_audio()
    if len(sys.argv) > 1:                   # stills
        for s in sys.argv[1:]:
            t = float(s); cv2.imwrite(f"/tmp/m_{s}.jpg", cv2.cvtColor(frame(t, env), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 80])
        sys.exit()
    a = M + "audio/"; out = M + "out/Museum_Hall1_preview.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", a + "voice_tl.wav", "-i", a + "sfx.wav", "-i", a + "music.wav", "-filter_complex",
                          "[1]volume=1.0[v];[2]volume=0.8[s];[3]volume=0.55[m];[v][s][m]amix=inputs=3:normalize=0,alimiter=limit=0.95[au]",
                          "-map", "0:v", "-map", "[au]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-shortest", out], stdin=subprocess.PIPE)
    t0 = time.time(); N = int(END * FPS)
    for i in range(N):
        p.stdin.write(frame(i / FPS, env).tobytes())
        if i % 300 == 0: print(i, N, round(time.time() - t0, 1), flush=True)
    p.stdin.close(); p.wait(); print("done", out, round(time.time() - t0, 1))
