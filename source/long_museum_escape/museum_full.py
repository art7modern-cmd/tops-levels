# «اهرب من المتحف!» — joins intro+hall 1, map walk, hall 2 into one preview; museum map scenes.
import sys, math, json, subprocess, wave, time
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, "/home/claude/museum")
import museum1 as A
import museum2 as B
import museum3 as C
from museum1 import W, H, FPS, M, cl, ss, ob, fio, blit, sprite, load, cam_frame, w2s, tops, tile_img, with_shadow, fancy, SB
import sfx

B74 = load("B74")
R = {k: tuple(v) for k, v in json.load(open(M + "in/B74_rooms.json")).items() if k != "note"}
DOORS = {"entrance": (300, 590), 1: (470, 515), 2: (790, 530), 3: (985, 515), 4: (1010, 400), 5: (660, 455), 6: (450, 430),
         7: (465, 300), 8: (590, 220), 9: (760, 205), 10: (900, 265)}
def room(n): return (205, 665) if n == 0 else R[str(n)]
def spot_(n): x, y = room(n); return (x, y + (0 if n == 0 else 28))
def door(n): return DOORS["entrance"] if n == 0 else DOORS[n]
def route(a, b): return [spot_(a), door(a), door(b), spot_(b)]
def along(pts, p):
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; L = sum(seg); d = p * L
    for i, s_ in enumerate(seg):
        if d <= s_ or i == len(seg) - 1:
            u = d / s_ if s_ else 0; return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u), i
        d -= s_
WIDE = (688, 384, 1376)
MARK = sprite("mark", lambda: tops("T08", 170))
def tile_spr(n, col, done): return sprite(("mt", n, col, done), lambda: with_shadow(tile_img(n, col, 120, done), 5, 7, 0.45, 14))

def map_scene(t, cam, done, cur, pts=None, p=0.0, pops=None, glow_cur=0.0):
    fr = cam_frame(B74, *cam)
    if pts:                                   # path: trail (gold) + rest (dotted white)
        S = [w2s(cam, x, y)[:2] for x, y in pts]; k = w2s(cam, 0, 0)[2]; lw = max(3, int(5 * k / 1.4))
        (mx, my), si = along(pts, p); Ms = w2s(cam, mx, my)[:2]
        seq = S[:si + 1] + [Ms]
        for a_, b_ in zip(seq, seq[1:]): cv2.line(fr, (int(a_[0]), int(a_[1])), (int(b_[0]), int(b_[1])), (255, 205, 60), lw + 4, cv2.LINE_AA)
        rest = [Ms] + S[si + 1:]
        for a_, b_ in zip(rest, rest[1:]):
            L = math.dist(a_, b_); n = int(L / (lw * 4)) + 1
            for j in range(n):
                u = j / n; cv2.circle(fr, (int(a_[0] + (b_[0] - a_[0]) * u), int(a_[1] + (b_[1] - a_[1]) * u)), lw // 2 + 2, (255, 255, 255), -1, cv2.LINE_AA)
    k = w2s(cam, 0, 0)[2]
    for n in range(1, 11):
        x, y = room(n); X, Y, _ = w2s(cam, x, y - 55)
        col = A.TILE_COL[(n - 1) % 6] if (n in done or n == cur) else "grey"
        sc = k / 1.4 * 0.62
        if pops is not None:
            if t < pops[n - 1]: continue
            sc *= ob((t - pops[n - 1]) / 0.3)
        if n == cur: sc *= 1 + 0.12 * glow_cur * (0.5 + 0.5 * math.sin(t * 9))
        if n == cur and glow_cur > 0: cv2.circle(fr, (int(X), int(Y)), int(62 * k / 1.4 * (1 + 0.1 * math.sin(t * 9))), (255, 225, 90), max(3, int(4 * k / 1.4)), cv2.LINE_AA)
        blit(fr, tile_spr(n, col, n in done), X, Y, sc)
    # Tops marker
    mx, my = along(pts, p)[0] if pts else spot_(0 if not done else max(done))
    X, Y, _ = w2s(cam, mx, my); walking = pts is not None and 0 < p < 1
    hop = -abs(math.sin(t * 14)) * 10 * k / 1.4 if walking else 0
    cv2.ellipse(fr, (int(X), int(Y + 4)), (int(26 * k / 1.4), int(9 * k / 1.4)), 0, 0, 360, (20, 20, 40), -1, cv2.LINE_AA)
    blit(fr, MARK, X, Y - MARK.shape[0] * 0.5 * k / 1.4 * 0.75 + hop, k / 1.4 * 0.75, 1, rot=6 * math.sin(t * 14) if walking else 0)
    return fr

# ---- intro (inside hall 1): 13.5 → 18.95
POPS = [13.9 + 0.28 * i for i in range(10)]
def intro_map(t, fr):
    if t < 18.0: cam = WIDE
    else:
        u = ss((t - 18.0) / 0.6); x, y = room(1); cam = (688 + (x - 688) * u, 384 + (y - 384) * u, 1376 + (420 - 1376) * u)
    pts = route(0, 1); p = ss((t - 17.6) / 0.8)
    m = map_scene(t, cam, set(), 1, pts if t >= 17.6 else None, p, POPS, glow_cur=cl((t - 16.6) / 0.3))
    if t < 13.8: return cv2.addWeighted(fr, 1 - ss((t - 13.5) / 0.3), m, ss((t - 13.5) / 0.3), 0)
    if t >= 18.6: u = ss((t - 18.6) / 0.35); return cv2.addWeighted(m, 1 - u, fr, u, 0)
    return m
A.MAPI = intro_map

# ---- walk between halls
MAPD = 4.6
def walk_frame(t, a, b, done, bar):
    p = ss((t - 1.0) / 1.9)
    if t < 3.4: cam = WIDE
    else:
        u = ss((t - 3.4) / 1.0); x, y = room(b); cam = (688 + (x - 688) * u, 384 + (y - 384) * u, 1376 + (420 - 1376) * u)
    fr = map_scene(t, cam, done, b, route(a, b), p, None, glow_cur=cl((t - 2.9) / 0.3))
    if t < 0.4: fr = cv2.addWeighted(fr, ss(t / 0.4), np.full_like(fr, 255), 1 - ss(t / 0.4), 0)
    if 0.45 <= t < 1.2:                         # ✓ pops on the solved hall
        X, Y, k = w2s(cam, room(a)[0], room(a)[1] - 45); blit(fr, sprite("ck", lambda: Image.open(A.K + "short24/raw22/ic_check.png").convert("RGBA")), X + 40, Y - 30, 0.6 * ob((t - 0.45) / 0.3), fio(t, 0.45, 1.2, 0.15))
    blit(fr, bar, W / 2, 65)
    if 2.9 <= t < MAPD - 0.3:
        blit(fr, sprite(("wk", b), lambda: fancy(f"القاعة {b}", 110)), W / 2, 230, ob((t - 2.9) / 0.35), fio(t, 2.9, MAPD - 0.3, 0.2))
    if t > MAPD - 0.45: u = cl((t - (MAPD - 0.45)) / 0.45); fr = cv2.addWeighted(fr, 1 - u, np.full_like(fr, 255), u, 0)
    return fr
def walk_audio(path_sfx, path_mus):
    sfx.FX.update(thud=sfx.thud, tick=sfx.lock_tick, chime=sfx.FX["ding"])
    ev = [(0.1, "whooshS", .6), (0.45, "right", .7), (0.5, "popS", .6)] + [(1.0 + 0.24 * i, "click", .35) for i in range(8)]
    ev += [(2.9, "popB", .8), (2.95, "chime", .7), (3.4, "whooshD", .7), (MAPD - 0.4, "whoosh", .6)]
    sfx.build(ev, MAPD, path_sfx); B.music(path_mus, MAPD, 99, 99)

if __name__ == "__main__":
    a = M + "audio/"
    A.CAPS = [c for c in A.CAPS if not c[2].startswith("يتبع")]; A.END = A.v(45.71) + 0.8
    env1 = A.build_audio(); env2 = B.build_audio(); env3 = C.build_audio(); walk_audio(a + "sfxW.wav", a + "musicW.wav")
    if len(sys.argv) > 1:                       # stills: h1:t / w:t / h2:t
        for s in sys.argv[1:]:
            part, tt = s.split(":"); tt = float(tt)
            f = A.frame(tt, env1) if part == "h1" else (walk_frame(tt, 1, 2, {1}, B.BAR_A) if part == "w" else B.frame(tt, env2))
            cv2.imwrite(f"/tmp/f_{s.replace(':', '_')}.jpg", cv2.cvtColor(f, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 80])
        sys.exit()
    def mix(v, s, m, out, dur):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", v, "-i", s, "-i", m, "-filter_complex",
                        f"[0]volume=1.0[v];[1]volume=0.8[s];[2]volume=0.55[m];[v][s][m]amix=inputs=3:normalize=0:duration=longest,apad=whole_dur={dur},atrim=0:{dur},aresample=44100,aformat=channel_layouts=mono[o]",
                        "-map", "[o]", out], check=True)
    sil = a + "silW.wav"; subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", str(MAPD), sil], check=True)
    N1, NW, N2, N3 = int(A.END * FPS), int(MAPD * FPS), int(B.END * FPS), int(C.END * FPS)
    mix(a + "voice_tl.wav", a + "sfx.wav", a + "music.wav", a + "p1.wav", N1 / FPS)
    mix(sil, a + "sfxW.wav", a + "musicW.wav", a + "pW.wav", NW / FPS)
    mix(a + "voice2_tl.wav", a + "sfx2.wav", a + "music2.wav", a + "p2.wav", N2 / FPS)
    mix(a + "voice3_tl.wav", a + "sfx3.wav", a + "music3.wav", a + "p3.wav", N3 / FPS)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a + "p1.wav", "-i", a + "pW.wav", "-i", a + "p2.wav", "-i", a + "pW.wav", "-i", a + "p3.wav", "-filter_complex",
                    "[0][1][2][3][4]concat=n=5:v=0:a=1,alimiter=limit=0.95[o]", "-map", "[o]", a + "full.wav"], check=True)
    out = M + "out/Museum_Halls1-3.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", a + "full.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-maxrate", "6M", "-bufsize", "12M", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-shortest", out], stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(N1): p.stdin.write(A.frame(i / FPS, env1).tobytes())
    for i in range(NW): p.stdin.write(walk_frame(i / FPS, 1, 2, {1}, B.BAR_A).tobytes())
    for i in range(N2): p.stdin.write(B.frame(i / FPS, env2).tobytes())
    for i in range(NW): p.stdin.write(walk_frame(i / FPS, 2, 3, {1, 2}, B.BAR_C).tobytes())
    for i in range(N3): p.stdin.write(C.frame(i / FPS, env3).tobytes())
    p.stdin.close(); p.wait(); print("done", out, round(time.time() - t0, 1), (N1 + 2 * NW + N2 + N3) / FPS)
