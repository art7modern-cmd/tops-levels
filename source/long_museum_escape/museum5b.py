# hall 5 with a moving opening (his AI clip), the thief's shadow, and the mummy cat — then the hall-5 puzzle as before
import sys, math, subprocess, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, "/home/claude/museum")
import museum1 as A
import museum5 as E
from museum1 import W, H, FPS, M, cl, ss, ob, fio, with_shadow, fancy, panel_txt, sprite, blit, cam_frame, w2s, track, tops
import sfx

T_IN = 11.46; G1 = T_IN - 2.9                      # new intro length; the old hall resumes at its t = 2.9
END = E.END + G1
CLIP = M + "in/B77_clip.mp4"; T_CLIP = 7.2
CAM_IN = [(7.2, 685, 385, 765), (8.6, 685, 390, 760), (9.3, 700, 430, 560), (10.8, 700, 430, 560), (T_IN, 688, 384, 1376)]
CATW = (702, 392)

def cat(name, h):
    im = Image.open(M + f"cut/{name}.png").convert("RGBA"); im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS); return with_shadow(im, 8, 10, 0.35, 18)
CAT_BOO = sprite("cat_boo", cat("cat_boo", 520)); CAT_SIT = sprite("cat_sit", cat("cat_sit", 460))
def shadow_man(h=420, ph=0.0):
    """the thief's silhouette: tall man in a suit carrying a bag, walking"""
    S = 2; w = int(h * 0.55); im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = w * S / 2; col = (8, 10, 22, 235)
    hh = h * S; sw = math.sin(ph) * 0.12
    d.ellipse((c - hh * .07, 0, c + hh * .07, hh * .15), fill=col)                                  # head
    d.polygon([(c - hh * .13, hh * .17), (c + hh * .13, hh * .17), (c + hh * .11, hh * .55), (c - hh * .11, hh * .55)], fill=col)   # jacket
    for sgn in (-1, 1):                                                                              # legs
        a = sgn * sw; x0 = c + sgn * hh * .05
        d.polygon([(x0 - hh * .045, hh * .53), (x0 + hh * .045, hh * .53), (x0 + hh * .045 + a * hh * .5, hh * .97), (x0 - hh * .045 + a * hh * .5, hh * .97)], fill=col)
        d.ellipse((x0 - hh * .05 + a * hh * .5, hh * .94, x0 + hh * .09 + a * hh * .5, hh), fill=col)
    d.polygon([(c + hh * .12, hh * .2), (c + hh * .17, hh * .2), (c + hh * .2 - sw * hh * .3, hh * .5), (c + hh * .15 - sw * hh * .3, hh * .5)], fill=col)  # arm
    d.rounded_rectangle((c + hh * .1 - sw * hh * .3, hh * .48, c + hh * .3 - sw * hh * .3, hh * .64), radius=int(hh * .02), fill=col)   # bag
    im = im.resize((w, h), Image.LANCZOS); return im.filter(ImageFilter.GaussianBlur(1.2))

class Clip:
    def __init__(self):
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", CLIP, "-vf", f"scale={W}:{H}:flags=lanczos,fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.i = -1; self.last = None
    def get(self, n):
        while self.i < n:
            b = self.p.stdout.read(W * H * 3)
            if len(b) < W * H * 3: break
            self.last = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy(); self.i += 1
        return self.last.copy()
def clip_still(t):
    out = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", CLIP, "-frames:v", "1", "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(out, np.uint8).reshape(H, W, 3).copy()
CL = None

def cat_on(t, fr, cam):
    """the mummy cat stays sitting on the sarcophagus for the rest of the hall"""
    X, Y, k = w2s(cam, *CATW); bl = abs(math.sin(t * 2.2)) ** 30
    blit(fr, CAT_SIT, X, Y - CAT_SIT.shape[0] * k * 0.2 / 2 * 0.0, k * 0.2 * (1 + 0.02 * math.sin(t * 3)), 1, rot=4 * math.sin(t * 1.7))
E.PRE = lambda t, fr, cam: cat_on(t + G1, fr, cam)

def intro(t, env):
    sx = sy = 0
    if t < T_CLIP + 0.3:
        fr = CL.get(int(t * FPS)) if CL else clip_still(min(t, 7.9))
        if 3.6 <= t < 5.8:                      # the shadow walks past behind the statues
            u = (t - 3.6) / 2.2; x = W * (0.40 + 0.24 * u); bob = -6 * abs(math.sin(u * 18))
            blit(fr, npa_cache(("shm", int(u * 18) % 6), lambda: shadow_man(400, (int(u * 18) % 6) / 6 * 2 * math.pi)), x, H * 0.37 + bob, 1, 0.85 * fio(t, 3.6, 5.8, 0.25))
        if t >= T_CLIP - 0.25:
            u = ss((t - (T_CLIP - 0.25)) / 0.5); st = cam_frame(E.B77, *track(CAM_IN, t)); fr = cv2.addWeighted(fr, 1 - u, st, u, 0)
        cam = track(CAM_IN, t)
    else:
        if 8.7 <= t < 9.6: sx = 7 * math.sin(t * 70); sy = 4 * math.cos(t * 53)
        cam = track(CAM_IN, t); fr = cam_frame(E.B77, *cam, sx, sy)
    if t >= T_CLIP:                              # the cat: pops out, then sits
        X, Y, k = w2s(cam, *CATW)
        if t < 10.7:
            if t >= 9.55:
                u = ob((t - 9.55) / 0.4); blit(fr, CAT_BOO, X + sx, Y + sy - 60 * k * (u - 0.4), k * 0.27 * (0.4 + 0.6 * u), 1, rot=-8 * math.sin(t * 14))
        else:
            cat_on(t, fr, cam)
    blit(fr, E.BAR_A, W / 2, 65)
    if 0.3 <= t < 3.0:
        a = fio(t, 0.3, 3.0, 0.25); s = ob((t - 0.3) / 0.4)
        blit(fr, sprite("b5a", lambda: fancy("القاعة 5", 120)), W / 2, 400, s, a)
        blit(fr, sprite("b5b", lambda: panel_txt("قاعةُ الفراعنة", 80)), W / 2, 560, s, a)
    if 7.25 <= t < 8.8: blit(fr, sprite("who", lambda: fancy("مَن هناك؟!", 130)), W / 2, 240, ob((t - 7.25) / 0.35) * (1 + 0.05 * math.sin(t * 20)), fio(t, 7.25, 8.8, 0.2), rot=3 * math.sin(t * 9))
    if 9.6 <= t < 11.3: blit(fr, sprite("catcap", lambda: panel_txt("قطّةٌ محنّطة… أخافتني!", 56)), W / 2, 1000, 0.9 + 0.1 * ob((t - 9.6) / 0.3), fio(t, 9.6, 11.3, 0.2))
    if t >= 7.25:
        pn = "T18" if t < 11.0 else "T20"; pt = 7.25 if pn == "T18" and t < 9.55 else (9.55 if pn == "T18" else 11.0)
        spr = sprite(("tops", pn), lambda: tops(pn)); pop = ob((t - pt) / 0.3); jump = -60 * math.sin(math.pi * cl((t - pt) / 0.45)) if pn == "T18" else 0
        blit(fr, spr, 230, H - spr.shape[0] * (0.92 + 0.08 * pop) / 2 + 30 + jump, 0.92 + 0.08 * pop)
    if t < 0.4: fr = cv2.addWeighted(fr, ss(t / 0.4), np.full_like(fr, 255), 1 - ss(t / 0.4), 0)
    return fr
def npa_cache(key, make): return sprite(key, make)

def build_audio():
    a = M + "audio/"; c = E.CUT
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a + "voice5.mp3", "-filter_complex",
                    f"[0]atrim=0:2.9,asetpts=PTS-STARTPTS[x];[0]atrim=2.9:{c},asetpts=PTS-STARTPTS,adelay={int((2.9 + G1) * 1000)}:all=1[y];"
                    f"[0]atrim={c},asetpts=PTS-STARTPTS,adelay={int((c + G1 + E.G) * 1000)}:all=1[z];"
                    f"[x][y][z]amix=inputs=3:duration=longest:normalize=0,apad=whole_dur={END},atrim=0:{END}[o]",
                    "-map", "[o]", "-ar", "44100", "-ac", "1", a + "voice5b_tl.wav"], check=True)
    with wave.open(a + "voice5b_tl.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    hop = 44100 // FPS; env = np.nan_to_num(np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-9) if i * hop < len(x) else 0 for i in range(int(END * FPS) + 2)]))
    env = np.convolve(env / (env.max() + 1e-9), np.ones(3) / 3, "same")
    got = {}; real = sfx.build; sfx.build = lambda ev, L, p: got.setdefault("ev", ev); musr = E.B.music; E.B.music = lambda *a_: None
    E.build_audio(); sfx.build = real; E.B.music = musr
    ev = [(t_ + (G1 if t_ >= 2.9 else 0), n, g) for t_, n, g in got["ev"] if t_ >= 2.9]
    ev += [(0.05, "whooshD", .7), (0.3, "popB", .8), (0.35, "chime", .6), (3.65, "drum", .7), (3.7, "rise", .5)] + [(3.7 + 0.37 * i, "click", .35) for i in range(6)]
    ev += [(7.25, "boing", .8), (7.3, "popB", .8), (8.75, "rattle", .9), (9.1, "rattle", .8), (9.55, "boing", .9), (9.58, "pop", .9), (9.6, "wrong", .4), (10.7, "popS", .6), (11.0, "chime", .5)]
    sfx.build(ev, END, a + "sfx5b.wav"); E.B.music(a + "music5b.wav", END, E.CD0 + G1, E.CD1 + G1)
    return env

def frame(t, env):
    return intro(t, env) if t < T_IN else E.frame(t - G1, env_old(t))
_env = {}
def env_old(t): return _env["e"]

if __name__ == "__main__":
    import time
    env = build_audio()
    # old hall frames read the voice envelope by their own time: shift the envelope so E.frame(t - G1) sees the new one
    sh = int(G1 * FPS); _env["e"] = np.concatenate([env[sh:], np.zeros(sh)])
    if len(sys.argv) > 1:
        for s in sys.argv[1:]: cv2.imwrite(f"/tmp/u_{s}.jpg", cv2.cvtColor(frame(float(s), env), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 80])
        sys.exit()
    CL = Clip()
    a = M + "audio/"; out = M + "out/Museum_Hall5.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", a + "voice5b_tl.wav", "-i", a + "sfx5b.wav", "-i", a + "music5b.wav", "-filter_complex",
                          "[1]volume=1.0[v];[2]volume=0.8[s];[3]volume=0.55[m];[v][s][m]amix=inputs=3:normalize=0,alimiter=limit=0.95[au]",
                          "-map", "0:v", "-map", "[au]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-maxrate", "6M", "-bufsize", "12M",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "160k", "-shortest", out], stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(int(END * FPS)): p.stdin.write(frame(i / FPS, env).tobytes())
    p.stdin.close(); p.wait(); print("done", out, round(time.time() - t0, 1))
