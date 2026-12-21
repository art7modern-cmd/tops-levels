"""«سباق البلدان + لغز» — the race from short6.py re-timed to the new voice (voice2), with:
 • intro: the 7 countries as big round tokens (like the first shorts) that fly up into the ranking bar,
 • teaser «بعد السباق في لغز!», countdown, the race (Morocco + Egypt swap flags in the crash = the riddle),
 • ending: «والحين… اللغز!» scene with a magnifier over the cast, comment bar + subscribe. No answer shown.
Run from kit_short/short6:  python3 ../tools/short6b.py [t1,t2,...]   (video seconds)"""
import sys, os, math, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import short6 as R
from short6 import W, H, NAVY, WHITE, YEL, RED, cl, ob, oc, ic, io, lerp, bump, put, txt, img, with_shadow, token

GAP2 = 16.68                       # countdown pause after «معك خمس ثواني!» (voice2)
S = lambda x: x + (5 if x > GAP2 else 0)     # raw voice2 second → story second
# old story time → new story time anchors (line starts)
ANCH = [(0, 0), (16.65, 21.80), (17.59, S(17.79)), (18.39, S(18.64)), (20.62, S(20.82)), (22.12, S(22.32)), (23.40, S(23.54)),
        (24.88, S(25.24)), (25.69, S(26.23)), (26.43, S(26.75)), (27.51, S(27.89)), (28.70, S(29.13)), (29.83, S(30.27)),
        (30.97, S(31.45)), (31.73, S(32.25)), (33.54, S(34.13)), (34.66, S(35.25)), (35.71, S(36.39)), (36.34, S(37.01)),
        (37.36, S(38.02)), (38.12, S(38.88)), (39.14, S(39.98)), (39.73, S(40.54)), (40.67, S(41.52)), (42.47, S(43.53)),
        (43.47, S(44.59)), (44.48, S(45.65)), (45.90, S(47.13)), (46.68, S(47.98)), (47.76, S(49.08)), (48.99, S(50.30)),
        (51.73, S(53.05)), (52.84, S(54.17))]
OLD = np.array([a for a, b in ANCH]); NEW = np.array([b for a, b in ANCH])
def old_of(tn):
    if tn >= NEW[-1]: return OLD[-1] + (tn - NEW[-1])
    return float(np.interp(tn, NEW, OLD))
def new_of(to):
    if to >= OLD[-1]: return NEW[-1] + (to - OLD[-1])
    return float(np.interp(to, OLD, NEW))
T_GO = S(17.79); T_READY = 21.80; T_HEROES_END = S(54.17)
END_S = S(63.27) + 1.2
# replays: inserted (new story time) after the lines; content = old story window
INS = [(S(29.00), 23.30, 25.95, 0.75), (S(36.28), 33.35, 34.95, 0.55), (S(40.45), 36.25, 38.65, 0.80), (S(47.86), 43.55, 44.52, 0.33)]
INS = [(ti, a, b, r, (b - a) / r) for ti, a, b, r in INS]
END_V = END_S + sum(i[4] for i in INS)
def v_of(ts): return ts + sum(i[4] for i in INS if i[0] <= ts)

# ---------------------------------------------------------------- intro (new)
NAMED2 = {"syria": 3.57, "palestine": 4.31, "saudi": 5.12, "egypt": 6.07, "iraq": 6.75, "algeria": 7.54, "morocco": 8.37}
GRID = {"syria": (880, 760), "palestine": (650, 760), "saudi": (420, 760), "egypt": (190, 760),
        "iraq": (770, 1060), "algeria": (540, 1060), "morocco": (310, 1060)}
FLY0, FLY1 = 9.36, 10.05
TEASE = 10.20

@functools.lru_cache(None)
def big_q():
    return txt("؟", 420, YEL, None, 10, 0)

@functools.lru_cache(None)
def magnifier():
    im = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(190, 190), (285, 285)], fill=NAVY, width=44); d.line([(195, 195), (280, 280)], fill=(150, 95, 50), width=28)
    d.ellipse((15, 15, 205, 205), fill=(210, 235, 255, 110), outline=NAVY, width=18)
    d.ellipse((24, 24, 196, 196), outline=(240, 240, 250), width=8)
    d.arc((45, 45, 170, 170), 200, 260, fill=WHITE, width=12)
    return with_shadow(im)

@functools.lru_cache(None)
def dim(a): return Image.new("RGBA", (W, H), (12, 20, 48, a))

def tops2(cv, t):
    if t < 0.3 or t >= T_READY - 0.1: return
    pose = "T13" if t < FLY0 else ("T22" if t < 14.16 else ("T12" if t < GAP2 else "T28"))
    im = img(pose); s = 340 / im.height * ob((t - 0.3) / 0.45) * bump(t, FLY0, 0.3, 0.06) * (1 - ic((t - T_READY + 0.4) / 0.3))
    put(cv, ("tops", pose), with_shadow(im), 125, 1915 - im.height * s / 2, s, 1)

INTRO_TITLES = [(0.0, 2.45, "السباق الكبير…", 110, YEL, 330), (1.51, 2.45, "مين بيفوز؟", 100, WHITE, 460),
                (2.61, 9.25, "سبع دول:", 96, WHITE, 330), (9.36, 10.10, "وانتبهوا…", 120, WHITE, 330),
                (10.20, 14.05, "بعد السباق… في لغز!", 92, YEL, 330), (12.22, 14.05, "ركّزوا زين في كل شي!", 80, WHITE, 460),
                (14.16, GAP2 + 5, "اختار بلدك!", 116, YEL, 330), (15.27, GAP2 + 5, "معك خمس ثواني!", 84, WHITE, 460),
                (T_READY, T_GO - 0.1, "استعدّوا…", 124, WHITE, 400)]
END_TITLES = [(S(54.45), S(55.10), "والحين…", 124, WHITE, 330), (S(55.28), S(56.05), "اللغز!", 190, YEL, 330),
              (S(56.15), S(59.85), "في السباق صار شي غلط…", 80, WHITE, 330), (S(58.14), S(59.85), "شي صغير مو مزبوط!", 84, YEL, 460),
              (S(59.97), END_S, "شفته؟", 150, YEL, 330)]
def titles(cv, t, items):
    for a, b, text, size, fill, y in items:
        if a <= t <= b + 0.2:
            put(cv, ("T", text, size, fill, None), txt(text, size, fill), 540, y, ob((t - a) / 0.35), 1 - cl((t - b) / 0.2))

def intro(t):
    to = old_of(t)
    cv = R.frame(to, ui=False)
    # dim while the tokens / teaser are on
    da = cl((t - 2.5) / 0.4) * (1 - cl((t - 14.0) / 0.4))
    if da > 0: cv.alpha_composite(dim(int(140 * da)))
    # ranking bar: panel fades in as the tokens arrive, chips live from FLY1
    if t >= FLY0:
        R.hud(cv, max(9.0, min(to, 16.4)))
    # big tokens, then flying up into their slots
    for k in R.KEYS:
        a = NAMED2[k]
        if t < a or t >= FLY1 + 0.02: continue
        gx, gy = GRID[k]
        s = 1.75 * ob((t - a) / 0.4) * bump(t, a, 0.3, 0.12); x, y = gx, gy + 8 * math.sin(t * 3 + gx)
        if t >= FLY0:
            u = io((t - FLY0 - 0.06 * R.KEYS.index(k)) / 0.55)
            slot = R.SLOT_X[R.KEYS.index(k)]; x, y, s = lerp(gx, slot, u), lerp(gy, 104, u), lerp(1.75, 1.0, u)
        put(cv, ("tok", k, False), token(k), x, y, s, 1)
        if t < FLY0:
            put(cv, ("np2", k), txt(R.AR[k], 54, WHITE, R.COL[k], 26, 6), gx, gy + 150, ob((t - a - 0.1) / 0.35), 1)
    # teaser: big question mark + magnifier
    if TEASE <= t < 14.3:
        o = 1 - cl((t - 14.0) / 0.3)
        put(cv, ("bq",), big_q(), 540, 860, ob((t - TEASE) / 0.45) * (1 + 0.05 * math.sin(t * 5)), o, rot=8 * math.sin(t * 2.5))
        put(cv, ("mag",), magnifier(), 540 + 230 * math.cos(t * 1.6), 980 + 120 * math.sin(t * 2.1), 0.9 * ob((t - 10.6) / 0.4), o, rot=-15)
    titles(cv, t, INTRO_TITLES)
    if 15.27 <= t < GAP2 + 5.3:
        rem = max(0.0, GAP2 + 5 - max(t, GAP2)); n = min(5, math.ceil(rem - 1e-6)) if t >= GAP2 else 5
        frac = int(round(rem / 5 * 60)); s = ob((t - 15.27) / 0.4) * (bump(t, GAP2 + 5 - n, 0.25, 0.1) if GAP2 <= t < GAP2 + 5 else 1)
        put(cv, ("cd", n, frac), R.countdown_img(n, frac), 540, 680, s, 1 - cl((t - GAP2 - 5) / 0.25))
    tops2(cv, t)
    return cv

def ending(t):
    to = old_of(t)
    cv = R.frame(to, ui=True, title_max=52.0, cta=False)
    if t < S(54.45): return cv
    da = cl((t - S(54.45)) / 0.4)
    cv.alpha_composite(dim(int(95 * da)))
    titles(cv, t, END_TITLES)
    # magnifier sweeping over the cast
    if t >= S(55.28):
        u = t - S(55.28)
        put(cv, ("mag",), magnifier(), 540 + 330 * math.sin(u * 1.3), 1330 + 170 * math.sin(u * 2.2), 1.05 * ob(u / 0.4), 1, rot=-15)
        put(cv, ("bq2",), txt("؟", 200, YEL), 860, 820, ob((u - 0.2) / 0.4) * (1 + 0.06 * math.sin(t * 5)), 1, rot=10 * math.sin(t * 2))
        put(cv, ("bq3",), txt("؟", 150, WHITE), 220, 900, ob((u - 0.45) / 0.4) * (1 + 0.06 * math.sin(t * 5 + 1)), 1, rot=-10 * math.sin(t * 2))
    if t >= S(60.62):
        put(cv, ("cbar2",), R.comment_bar("اكتب الغلط في التعليقات"), 540, 490 + 6 * math.sin(t * 3), ob((t - S(60.62)) / 0.4) * 0.92, 1)
    if t >= S(62.38):
        S0 = S(62.38); done = t >= S0 + 0.6
        put(cv, ("sub", done), R.sub_btn(done), 470, 670, ob((t - S0) / 0.35) * bump(t, S0 + 0.6, 0.3, 0.15), 1)
        on = t >= S0 + 0.9
        put(cv, ("bell", on), R.bell(on), 760, 668, 0.55 * ob((t - S0) / 0.4), 1, rot=(14 * math.sin(t * 22) * cl(1 - (t - S0 - 0.9) / 1.0)) if on else 0)
    return cv

def story_frame(t):
    if t < T_READY: return intro(t)
    if t < T_GO:
        cv = R.frame(old_of(t), ui=False)
        R.hud(cv, 16.4); titles(cv, t, INTRO_TITLES); return cv
    if t < T_HEROES_END + 0.2: return R.frame(old_of(t), ui=True, title_max=52.0, cta=False)
    return ending(t)

def frame_v(tv):
    off = 0.0
    for ti, a, b, r, dur in INS:
        if tv < ti + off: break
        if tv < ti + off + dur:
            u = tv - (ti + off); ts = a + u * r
            cv = R.frame(ts, hud_t=old_of(ti), replay=True)
            f = max(1 - u / 0.18, 1 - (dur - u) / 0.18)
            if f > 0: cv.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(220 * f))))
            return cv
        off += dur
    return story_frame(tv - off)

def render(path):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-color_primaries", "bt709",
           "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(round(END_V * 30))):
        p.stdin.write(frame_v(i / 30).convert("RGB").tobytes())
    p.stdin.close(); p.wait()

def build_audio():
    sfx = R.sfx
    ev = [(0.1, "whooshS", .6), (1.51, "popB", .7), *[(NAMED2[k], "pop", .85) for k in R.KEYS],
          (FLY0, "whoosh", .8), (TEASE, "drum", .8), (TEASE + 0.05, "boing", .6), (12.22, "pop", .6), (14.16, "ding", .5),
          (15.27, "popB", .8), *[(GAP2 + i, "tick", 1.0) for i in range(5)], (GAP2 + 5, "ding", .6), (T_READY, "drum", .6)]
    ev += [(new_of(t), n, vol) for t, n, vol in R.EVENTS if 17.0 <= t < 53.0]
    ev += [(S(54.45), "drum", .8), (S(55.28), "rattle", .8), (S(55.3), "popB", .9), (S(56.15), "whooshS", .6),
           (S(58.14), "pop", .6), (S(59.97), "popB", .9), (S(60.62), "popB", .9), (S(60.72), "ding", .5),
           (S(62.38), "popB", .8), (S(62.98), "click", .9), (S(63.28), "ding", .7)]
    EV = [(v_of(t), n, vol) for t, n, vol in ev]
    off = 0.0
    for ti, a, b, r, dur in INS:
        st = ti + off
        EV += [(st, "whooshD", .7), (st + 0.05, "click", .6), (st + dur - 0.15, "whooshS", .6)]
        EV += [(st + (te - a) / r, n, vol * 0.7) for te, n, vol in R.EVENTS if a <= te < b and n != "cheer"]
        off += dur
    sfx.build(EV, END_V, "out/Short6b_SFX.wav")
    # voice: countdown gap + replay pauses
    pts = [(GAP2, 5.0)] + [(ti - 5, dur) for ti, a, b, r, dur in INS]       # raw voice2 seconds
    flt, parts, prev = [], [], 0.0
    for j, (at, dur) in enumerate(pts):
        flt.append(f"[0:a]atrim={prev}:{at},asetpts=N/SR/TB[p{j}];anullsrc=r=44100:cl=mono,atrim=0:{dur:.3f}[s{j}]"); parts += [f"[p{j}]", f"[s{j}]"]; prev = at
    flt.append(f"[0:a]atrim={prev},asetpts=N/SR/TB[pz]"); parts.append("[pz]")
    flt.append("".join(parts) + f"concat=n={len(parts)}:v=0:a=1[o]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "audio/voice2.mp3", "-filter_complex", ";".join(flt),
                    "-map", "[o]", "-ar", "44100", "-ac", "1", "-b:a", "192k", "audio/voice2_long.mp3"], check=True)

if __name__ == "__main__":
    if len(sys.argv) == 2:
        for tt in map(float, sys.argv[1].split(",")): frame_v(tt).convert("RGB").save(f"ref/n_{tt:05.2f}.jpg", quality=80)
        sys.exit()
    render("out/short6b_raw.mp4")
    build_audio()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/short6b_raw.mp4", "-i", "audio/voice2_long.mp3",
                    "-i", "out/Short6b_SFX.wav", "-filter_complex",
                    "[1:a]apad[v];[2:a]volume=0.45[s];[v][s]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "out/Short6_CountryRace_Riddle_preview.mp4"], check=True)
