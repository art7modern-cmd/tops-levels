"""Re-cut of Ahmad's «وين راح الدينار؟» Short into our order:
our lively hook (share button pressed → paper plane loops → lands on the smartest friend, crown drops)
+ his story untouched + our ending (crown, comment bar, «الحل في الفيديو القادم», logo with shine, YouTube pill,
Tops, subscribe + bell with his game buttons, download-the-app line + Google Play badge).
Run from /home/claude/dinar:  python3 /home/claude/kit_short/tools/dinar_fix.py [hook|end t,…]"""
import sys, os, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import short9 as K
from short9 import (W, H, NAVY, WHITE, YEL, cl, ob, oc, ic, io, lerp, bump, with_shadow, put, paste_clip,
                    crown, sparkle, plane, draw_logo, yt_pill, wash)
import short14
from short14 import comment_bar
from PIL import ImageFont
# «خطنا»: Baloo Bhaijaan 2 (the app font) — Omnes is no longer used in the Shorts
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts")
@functools.lru_cache(None)
def bfont(size, w="ExtraBold"): return ImageFont.truetype(os.path.join(FONTS, f"BalooBhaijaan2-{w}.ttf"), size, layout_engine=ImageFont.Layout.RAQM)
@functools.lru_cache(None)
def txt(text, size, fill=WHITE, shadow=True, weight=None):
    stroke = max(5, size // 9); f = bfont(size)
    bb = ImageDraw.Draw(Image.new("RGBA", (10, 10))).textbbox((0, 0), text, font=f, stroke_width=stroke)
    w, h = bb[2] - bb[0] + 60, bb[3] - bb[1] + 52
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((w / 2, h / 2 + 2), text, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=NAVY)
    return with_shadow(im, 9, 9, 0.22, 30) if shadow else im
short14.txt = txt                                   # comment bar in our font
K.font = lambda size: bfont(size)                   # YouTube pill in our font

SRC = "in.mp4"
HOOK_END_SRC, STORY_END_SRC, SRC_END = 5.60, 43.56, 53.63
TEMPO = 1.2
HL = 4.60                                  # new hook length
V1 = (0.15, 3.43); V2 = (3.89, 5.50)       # his hook voice chunks
V1N = 0.12; V2N = 2.97                     # where they start after the speed-up
E0 = HL + (STORY_END_SRC - HOOK_END_SRC)   # ending starts here (new time)
EL = SRC_END - STORY_END_SRC
def R(src_t): return src_t - STORY_END_SRC          # ending-relative time from his timeline
R_SOL, R_LOGO, R_SUB, R_APP = R(45.69), R(47.40), R(48.00), R(49.45)

def grab(t, name):
    if not os.path.exists(name):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(t), "-i", SRC, "-frames:v", "1", name], check=True)
    return Image.open(name).convert("RGBA")
@functools.lru_cache(None)
def house(): return grab(0.0, "f00.png")
@functools.lru_cache(None)
def end_bg():
    im = house().filter(ImageFilter.GaussianBlur(22)); im.alpha_composite(wash((12, 20, 48), 120)); return im
@functools.lru_cache(None)
def icon(name, h):
    im = Image.open(f"cut/{name}.png").convert("RGBA"); return with_shadow(im.resize((int(im.width * h / im.height), h), Image.LANCZOS), 12, 12, 0.3, 30)
@functools.lru_cache(None)
def avatar(name, d=260):
    im = Image.open(f"cut/av_{name}.webp").convert("RGBA").resize((d, d), Image.LANCZOS)
    m = Image.new("L", (d, d), 0); ImageDraw.Draw(m).ellipse((2, 2, d - 3, d - 3), fill=255)
    im.putalpha(Image.fromarray(np.minimum(np.asarray(im.getchannel("A")), np.asarray(m))))
    ring = Image.new("RGBA", (d + 20, d + 20), (0, 0, 0, 0)); ImageDraw.Draw(ring).ellipse((0, 0, d + 19, d + 19), fill=YEL)
    ring.alpha_composite(im, (10, 10)); return with_shadow(ring, 12, 12, 0.4, 30)
@functools.lru_cache(None)
def tops():
    im = Image.open("cut/tops_point.png").convert("RGBA"); h = 560
    return with_shadow(im.resize((int(im.width * h / im.height), h), Image.LANCZOS), 14, 14, 0.35, 34)
@functools.lru_cache(None)
def gplay():
    im = grab(52.0, "f52.png").crop((278, 1298, 802, 1414))
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=52, fill=255)
    im.putalpha(m); return with_shadow(im, 10, 10, 0.35, 24)
@functools.lru_cache(None)
def sub_pill(done, h=170):
    src = Image.open("cut/ic_sub.png").convert("RGBA"); k = h / src.height; src = src.resize((int(src.width * k), h), Image.LANCZOS)
    t = txt("مشترك" if done else "اشترك", 66, WHITE, shadow=False, weight="black")
    L, Rr = int(src.width * 0.42), int(src.width * 0.22); w = L + t.width + Rr - 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); im.paste(src.crop((0, 0, L, h)), (0, 0))
    im.paste(src.crop((L, 0, L + 1, h)).resize((w - L - Rr, h)), (L, 0)); im.paste(src.crop((src.width - Rr, 0, src.width, h)), (w - Rr, 0))
    if done:
        a = im.getchannel("A"); g = ImageEnhance.Color(im.convert("RGB")).enhance(0.0).convert("RGBA"); g.putalpha(a); im = g
    im.alpha_composite(t, (L - 30, (h - t.height) // 2 - 4)); return with_shadow(im, 12, 12, 0.3, 30)
def title(cv, key, text, size, fill, y, a, b, t):
    if a <= t <= b + 0.2:
        put(cv, ("T", key), txt(text, size, fill), 540, y, ob((t - a) / 0.3) * bump(t, a + 0.3, 0.25, 0.06), 1 - cl((t - b) / 0.2))

# ------------------------------------------------------------------ the hook
SHARE = (540, 1020); FRIEND = (720, 1430)
def plane_pos(t):
    """loop-the-loop around the share button, then a swoop down onto the friend"""
    t0, t1, t2 = 0.95, 2.05, 2.97
    if t < t1:
        u = io((t - t0) / (t1 - t0)); a = math.pi / 2 + 2 * math.pi * u                  # one full loop, starting above the button
        r = lerp(60, 300, min(1, u * 3))
        return SHARE[0] + r * math.cos(a) * 1.15, SHARE[1] - 120 - r * math.sin(a)
    u = ic((t - t1) / (t2 - t1)); p0 = plane_pos(t1 - 1e-4); c = (980, 700)
    x = (1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * c[0] + u * u * FRIEND[0]
    y = (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * c[1] + u * u * FRIEND[1]
    return x, y
def hook_frame(t):
    z = 1.0 + 0.04 * t + (0.0 if t < 4.1 else 0.9 * ic((t - 4.1) / 0.5))                   # slow push, then dive into the living room
    hs = house(); cx, cy = 540, lerp(960, 520, cl((t - 4.1) / 0.5))
    w, h = W / z, H / z; cv = hs.crop((int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))).resize((W, H), Image.BICUBIC)
    cv.alpha_composite(wash((12, 20, 48), int(70 * (1 - cl((t - 4.0) / 0.4)))))
    o = 1 - cl((t - 4.05) / 0.2)
    title(cv, "h1", "أرسِلْ هذا الفيديو…", 96, WHITE, 300, 0.0, 4.1, t)
    title(cv, "h2", "لأذكى صديقٍ لديك!", 112, YEL, 440, V2N, 4.1, t)
    # share button: pops, wiggles, gets pressed, shrinks away once the plane is gone
    if t < 3.3:
        sc = ob((t - 0.1) / 0.35) * (1 - 0.18 * math.sin(math.pi * cl((t - 0.82) / 0.18))) * (1 - ic((t - 2.9) / 0.35))
        put(cv, ("sh",), icon("ic_share", 300), *SHARE, sc, o, rot=(6 * math.sin(t * 9)) if t < 0.82 else 0)
        if 0.82 <= t < 1.3:                                                                 # press ring
            u = (t - 0.82) / 0.48
            put(cv, ("ring", int(u * 12)), ring_img(), *SHARE, 1 + 1.2 * u, 1 - u)
    # the flying message with a dotted trail
    if 0.95 <= t < 3.0:
        for k in range(1, 14):
            tt = t - k * 0.045
            if tt > 0.95:
                x, y = plane_pos(tt); put(cv, ("dot",), dot(), x, y, 1.5 * (1 - k / 16), 0.9 * (1 - k / 14))
        x, y = plane_pos(t); x2, y2 = plane_pos(t + 0.02)
        ang = math.degrees(math.atan2(-(y2 - y), x2 - x)) - 20
        put(cv, ("pl", int(ang) // 3), plane(), x, y, 0.95, 1, rot=ang)
    # the smartest friend: pops, gets hit, crown drops on him
    if 2.45 <= t:
        sc = ob((t - 2.45) / 0.35) * bump(t, 2.97, 0.3, 0.18)
        put(cv, ("fr",), avatar("tops"), *FRIEND, 1.2 * sc, o, rot=4 * math.sin(t * 6))
        if t >= 3.0:
            u = oc((t - 3.0) / 0.35)
            put(cv, ("cr",), crown(), FRIEND[0] + 10, lerp(FRIEND[1] - 520, FRIEND[1] - 215, u), 0.6, o, rot=-10 + 6 * math.sin(t * 5))
        if 2.97 <= t < 3.7:
            u = (t - 2.97) / 0.7
            for i in range(10):
                a = i * 0.628 + 0.3
                put(cv, ("sp",), sparkle(), FRIEND[0] + math.cos(a) * 260 * oc(u), FRIEND[1] + math.sin(a) * 260 * oc(u), 0.6, 1 - u)
    if t >= 4.35: cv.alpha_composite(wash((255, 255, 255), int(255 * cl((t - 4.35) / 0.25))))
    return cv
@functools.lru_cache(None)
def ring_img():
    im = Image.new("RGBA", (360, 360), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse((10, 10, 350, 350), outline=WHITE, width=16); return im
@functools.lru_cache(None)
def dot():
    im = Image.new("RGBA", (30, 30), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse((4, 4, 26, 26), fill=WHITE, outline=NAVY, width=4); return im

# ------------------------------------------------------------------ the ending
def end_frame(r):
    cv = end_bg().copy(); t = r
    if r < R_LOGO:
        o = 1 - cl((r - R_LOGO + 0.25) / 0.25)
        title(cv, "e1", "اكتُبْ جوابَك…", 96, WHITE, 300, 0.0, R_SOL - 0.15, r)
        title(cv, "e2", "في التعليقات!", 112, YEL, 440, 0.25, R_SOL - 0.15, r)
        title(cv, "e3", "والحلُّ…", 96, WHITE, 300, R_SOL, R_LOGO - 0.2, r)
        title(cv, "e4", "في الفيديو القادم!", 108, YEL, 440, R_SOL + 0.2, R_LOGO - 0.2, r)
        put(cv, ("crown",), crown(), 540, 760, 0.85 * ob((r - 0.05) / 0.4), o, rot=4 * math.sin(r * 4))
        for i in range(8):
            a = i * 0.785 + r * 1.5
            put(cv, ("spk",), sparkle(), 540 + math.cos(a) * 280, 760 + math.sin(a) * 190, 0.5 * ob((r - 0.1 - 0.04 * i) / 0.3), o)
        put(cv, ("cbar",), comment_bar(), 540, 1110 + 6 * math.sin(r * 3), ob((r - 0.35) / 0.4) * 0.92, o)
        put(cv, ("icom",), icon("ic_comment", 230), 540, 1400 + 12 * math.sin(r * 5), ob((r - 0.55) / 0.4) * bump(r, 1.3, 0.3, 0.15), o)
        return cv
    u = r - R_LOGO
    cv.alpha_composite(wash((12, 20, 48), int(60 * cl(u / 0.4))))
    draw_logo(cv, r, R_LOGO, 540, 450)
    put(cv, ("ytp",), yt_pill(), 540, 740, ob((u - 0.4) / 0.4), 1)
    if r >= R_SUB:
        done = r >= R_SUB + 0.7; b_ = 1 + 0.15 * math.sin(math.pi * cl((r - R_SUB - 0.7) / 0.3))
        put(cv, ("sub", done), sub_pill(done), 590, 930, ob((r - R_SUB) / 0.35) * b_, 1)
        onb = r >= R_SUB + 1.0
        put(cv, ("bell",), icon("ic_bell", 170), 945, 930, ob((r - R_SUB - 0.15) / 0.4) * bump(r, R_SUB + 1.0, 0.3, 0.2), 1,
            rot=(16 * math.sin(r * 22) * cl(1 - (r - R_SUB - 1.0) / 1.2)) if onb else 0)
    if r >= R_APP:
        put(cv, ("app",), txt("حمِّلْ تطبيقَ ألغاز توبس", 84, YEL), 540, 1110, ob((r - R_APP) / 0.35), 1)
        put(cv, ("gp",), gplay(), 540, 1240, ob((r - R_APP - 0.25) / 0.35) * bump(r, R_APP + 1.2, 0.3, 0.08), 1)
    im = tops(); put(cv, ("tops",), im, 200, 1900 - im.height / 2, ob(u / 0.45), 1)
    return cv

def render(fn, n, path):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        im = fn(i / 30).convert("RGB"); assert im.size == (W, H); p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()

sfx = K.sfx; SR = sfx.SR
sfx.FX.update(thud=sfx.thud)
def run(*a): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)

if __name__ == "__main__":
    if len(sys.argv) == 3:
        f = hook_frame if sys.argv[1] == "hook" else end_frame
        for tt in map(float, sys.argv[2].split(",")): f(tt).convert("RGB").save(f"ref/{sys.argv[1]}_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    NH, NE = int(round(HL * 30)), int(round(EL * 30))
    render(hook_frame, NH, "out/hook.mp4"); render(end_frame, NE, "out/end.mp4")
    # story: his picture & sound untouched, starting from a white flash
    run("-ss", str(HOOK_END_SRC), "-to", str(STORY_END_SRC), "-i", SRC, "-vf", "fade=in:st=0:d=0.25:color=white,fps=30,format=yuv420p",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-af", "aresample=44100", "-ac", "2", "-c:a", "pcm_s16le", "out/story.mov")
    # hook sound: his two hook lines, 1.2× faster, + our effects
    run("-i", SRC, "-filter_complex",
        f"[0:a]atrim={V1[0]}:{V1[1]},asetpts=N/SR/TB,atempo={TEMPO},adelay={int(V1N*1000)}|{int(V1N*1000)}[a];"
        f"[0:a]atrim={V2[0]}:{V2[1]},asetpts=N/SR/TB,atempo={TEMPO},adelay={int(V2N*1000)}|{int(V2N*1000)}[b];"
        f"[a][b]amix=inputs=2:normalize=0,apad,atrim=0:{HL},aresample=44100[o]", "-map", "[o]", "-ac", "2", "out/hook_voice.wav")
    sfx.build([(0.0, "whooshS", .6), (0.1, "popB", .8), (0.82, "click", 1.0), (0.95, "whoosh", .7), (1.5, "whooshS", .5),
               (2.1, "whooshS", .6), (2.45, "popS", .7), (2.97, "pop", .9), (3.0, "coin", .9), (3.3, "ding", .5), (4.1, "whooshD", .8)],
              HL, "out/hook_fx.wav")
    sfx.build([(0.05, "coin", .8), (0.35, "popB", .8), (0.55, "pop", .6), (R_SOL, "popS", .6), (R_LOGO, "popB", .8),
               (R_LOGO + 0.4, "pop", .6), (R_SUB, "popB", .8), (R_SUB + 0.7, "click", .9), (R_SUB + 1.0, "chime", .9),
               (R_APP, "popB", .7), (R_APP + 0.25, "pop", .6)], EL, "out/end_fx.wav")
    run("-i", "out/hook_voice.wav", "-i", "out/hook_fx.wav", "-filter_complex",
        "[1:a]volume=0.5,aresample=44100,aformat=channel_layouts=stereo[s];[0:a][s]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[o]",
        "-map", "[o]", "out/hook_a.wav")
    run("-ss", str(STORY_END_SRC), "-i", SRC, "-i", "out/end_fx.wav", "-filter_complex",
        "[0:a]aresample=44100,aformat=channel_layouts=stereo,apad[v];[1:a]volume=0.45,aresample=44100,aformat=channel_layouts=stereo[s];"
        f"[v][s]amix=inputs=2:duration=shortest:normalize=0,atrim=0:{EL},alimiter=limit=0.95[o]", "-map", "[o]", "out/end_a.wav")
    run("-i", "out/hook.mp4", "-i", "out/hook_a.wav", "-i", "out/story.mov", "-i", "out/end.mp4", "-i", "out/end_a.wav",
        "-filter_complex", "[0:v][1:a][2:v][2:a][3:v][4:a]concat=n=3:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", "out/Dinar_fixed_preview.mp4")
