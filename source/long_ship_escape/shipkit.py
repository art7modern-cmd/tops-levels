# shared engine for the ship rooms 3-10 (timing, voice placement, map walk, bar, tags, render, mix)
import sys, math, subprocess, wave, time, json, os, re
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/home/claude/museum")
import museum1 as A, ship1 as S
from ship1 import (W, H, FPS, K, M, WHITE, GOLD, RED, GREEN, NAVY, cl, ss, ob, fio, with_shadow, npa, sprite, blit, load, cam_frame, w2s, track, confetti, tile_img, font, SB, L, cimg, HB, HBX, SPK, CLOTH, EV, MAP, MARK, ROOM, COLS, watch, hud, draw_tops)
fancy, txt, panel_txt = A.fancy, A.txt, A.panel_txt
LANG = os.environ.get("LANG_V", "ar"); MAPD = 2.75; ARW = "/home/claude/ship/w/"
def png(n): return Image.open(M + f"cut/{n}.png").convert("RGBA")
def make_timing(room, asr):
    s = [tuple(map(float, m)) for m in re.findall(r'^([\d.]+)-([\d.]+) ', open(ARW + asr).read(), re.M)]; a = [x for q in s for x in q]
    json.dump(dict(ref=a, voice=a), open(M + f"ship{room}_timing_ar.json", "w"))
class Room:
    def __init__(s, n, cuts):
        s.n = n; s.cuts = cuts; t = json.load(open(M + f"ship{n}_timing_{LANG}.json")); s.R = t["ref"] + [120]; s.V = t["voice"] + [t["voice"][-1] + 120 - t["ref"][-1]]
    def vw(s, x): return float(np.interp(x, s.R, s.V))
    def v(s, x): return s.vw(x) + sum(g for c, g in s.cuts if x >= c)
    def voice(s, END):
        a = M + "audio/"; subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a + f"ship{s.n}.mp3", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100", "-ac", "1", "-ar", "44100", a + "vn.wav"], check=True)
        with wave.open(a + "vn.wav") as w: r = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        SR = 44100; x = np.zeros(int(END * SR), np.float32); cs = [0.0] + [s.vw(c) for c, _ in s.cuts if c > 0] + [len(r) / SR]; g = 0
        for i, (p, q) in enumerate(zip(cs, cs[1:])):
            g += s.cuts[i][1]; y = r[int(p * SR):int(q * SR)]; o = int((p + g) * SR); x[o:o + len(y)] = y[:max(0, len(x) - o)]
        with wave.open(a + f"sv{s.n}.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
        h = 1470; env = np.array([np.sqrt(np.mean(x[i * h:(i + 1) * h] ** 2) + 1e-9) if i * h < len(x) else 0 for i in range(int(END * FPS) + 2)]); S.ENV = np.convolve(env / env.max(), np.ones(3) / 3, "same")
def bar(cur, done):
    im = Image.new("RGBA", (W, 130), (0, 0, 0, 0)); Q = 2; sty = dict(fill=(18, 30, 70, 215), outline=(255, 210, 90, 230), width=3 * Q)
    p = Image.new("RGBA", (860 * Q, 96 * Q), (0, 0, 0, 0)); ImageDraw.Draw(p).rounded_rectangle((0, 0, 860 * Q - 1, 96 * Q - 1), radius=36 * Q, **sty); p = p.resize((860, 96), Image.LANCZOS)
    for i in range(1, 11): p.alpha_composite(tile_img(i, COLS[(i - 1) % 6] if i == cur or i in done else "grey", 66, i in done), (int(860 - 108 - (i - 1) * 76), 14))
    im.alpha_composite(p, (W - 890, 18)); q = Image.new("RGBA", (856 * Q, 96 * Q), (0, 0, 0, 0)); d = ImageDraw.Draw(q); d.rounded_rectangle((0, 0, 856 * Q - 1, 96 * Q - 1), radius=48 * Q, **sty)
    for i in range(8): x0 = (36 + i * 84) * Q; d.rounded_rectangle((x0, 16 * Q, x0 + 66 * Q, 80 * Q), radius=14 * Q, outline=(255, 255, 255, 150), width=3 * Q, fill=(255, 255, 255, 25))
    q = q.resize((856, 96), Image.LANCZOS); t_ = txt("الأدلّة", 46, GOLD, stroke=0, shadow=False); q.alpha_composite(t_, (856 - t_.width - 18, (96 - t_.height) // 2 + 2)); im.alpha_composite(q, (30, 18)); return im
def slot(i): return (EV[0] + 84 * (i - 1), EV[1])
def key20():
    im = cimg("key", 520, False); k = 520 / 334; ImageDraw.Draw(im).text((284 * k, 180 * k), "20", font=ImageFont.truetype(K + "fonts/Omnes-black.ttf", int(74 * k)), fill=NAVY + (255,), anchor="mm"); return with_shadow(im, 8, 12, .4, 24)
KEY = sprite("key20", key20)
EVID = [(CLOTH, .14), (KEY, .13)]                 # evidence sprites in order; rooms append theirs
def tag(name, say, col, w=366):
    Q = 2; h = 128; im = Image.new("RGBA", (w * Q, h * Q), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((3, 3, w * Q - 4, h * Q - 4), radius=28 * Q, fill=(255, 255, 255, 250), outline=NAVY + (255,), width=5 * Q)
    d.text((w * Q / 2, 38 * Q), L(name), font=font(54 * Q), fill=col, anchor="mm"); z = 40 * Q
    while d.textlength(L(say), font=font(z)) > (w - 36) * Q: z -= 2
    d.text((w * Q / 2, 92 * Q), L(say), font=font(z), fill=NAVY + (255,), anchor="mm"); return with_shadow(im.resize((w, h), Image.LANCZOS), 5, 8, .35, 16)
def ring(fr, X, Y, rx, ry, u, col=(240, 30, 40)):
    if u <= 0: return
    n = max(2, int(60 * min(1, u))); p = np.array([(X + rx * (1 + .03 * math.sin(3 * a)) * math.cos(a), Y + ry * (1 + .04 * math.cos(2 * a)) * math.sin(a)) for a in np.linspace(-1.9, -1.9 + 6.6 * min(1, u), n)], np.int32)
    cv2.polylines(fr, [p], False, (255, 255, 255), 22, cv2.LINE_AA); cv2.polylines(fr, [p], False, col, 13, cv2.LINE_AA)
DX = {1: 1085, 2: 686, 3: 463, 4: 913, 5: 300, 6: 463, 7: 688, 8: 300, 9: 913, 10: 1085}
def spot(n): x, y = ROOM[n]; return (x, y + 15)
def walk(t, a, b, lvl):
    top = lambda n: ROOM[n][1] < 386; dy = lambda n: 345 if top(n) else 428
    P = [spot(a), (DX[a], dy(a)), (DX[a], 386), (DX[b], 386), (DX[b], dy(b)), spot(b)]
    def along(p):
        seg = [math.dist(q, r) for q, r in zip(P, P[1:])]; d = p * sum(seg)
        for i, s in enumerate(seg):
            if d <= s or i == len(seg) - 1: u = min(1, d / s) if s else 0; return P[i][0] + (P[i + 1][0] - P[i][0]) * u, P[i][1] + (P[i + 1][1] - P[i][1]) * u, i
            d -= s
    z = ss((t - 2.25) / .7); bx, by = ROOM[b]; ty = min(max(by - 30, 125), 643); cam = (688 + (min(max(bx, 220), 1156) - 688) * z, 384 + (ty - 384) * z, 1376 - 940 * z); sy = 6 * math.sin(t * 1.6); fr = cam_frame(MAP, *cam, 0, sy); p = ss((t - .7) / 1.4); k = w2s(cam, 0, 0)[2]; mx, my, si = along(p); C = lambda q: tuple(int(c) for c in w2s(cam, *q)[:2])
    q = [C(P[i]) for i in range(si + 1)] + [C((mx, my))]
    for c, d in zip(q, q[1:]): cv2.line(fr, c, d, (233, 50, 110), int(9 * k / 1.4), cv2.LINE_AA)
    for n in range(1, 11):
        X, Y, _ = w2s(cam, *ROOM[n]); s = .72 * k / 1.4 * (1 + (.1 * math.sin(t * 9) if n == b else 0)); blit(fr, sprite(("mm", n, n < b, n == b), lambda: with_shadow(tile_img(n, COLS[(n - 1) % 6] if n <= b else "grey", 120, n < b), 5, 7, .45, 14)), X, Y - 10 + sy, s)
    w_ = 0 < p < 1; X, Y, _ = w2s(cam, mx, my); blit(fr, MARK, X, Y - 62 * k / 1.4 + sy - (abs(math.sin(t * 14)) * 12 if w_ else 0), k / 1.4 * .85, 1, rot=5 * math.sin(t * 14) if w_ else 0)
    hud(fr, t, 1, lvl); return fr
def heart_loss(fr, t, t0, c0, t1, y=500):
    if not t0 <= t < t1: return
    lost = t >= c0; blit(fr, HBX if lost else HB, W / 2, y, 1.9 * ob((t - t0) / .35) * (1 + .3 * math.exp(-(t - c0) * 8) * lost + .04 * math.sin(t * 8)), fio(t, t0, t1, .2), rot=12 * math.exp(-(t - c0) * 5) * math.sin((t - c0) * 40) if lost else 0)
def top_ui(fr, t, room, solved_t, n_ev, new_ev_t, lvl):
    """bar, hearts, evidence so far; new evidence lands at new_ev_t"""
    blit(fr, sprite(("bar", room, t >= solved_t), lambda: npa_bar(room, t >= solved_t)), W / 2, 65)
    for i in range(n_ev + (1 if new_ev_t and t >= new_ev_t else 0)):
        sp, sc = EVID[i]; blit(fr, sp, *slot(i + 1), sc * (ob((t - new_ev_t) / .3) if i == n_ev else 1))
    hud(fr, t, 1, lvl)
def npa_bar(room, solved): return bar(room, set(range(1, room)) | ({room} if solved else set()))
def fly(fr, t, t0, spr, x, y, s, i):
    """evidence flies into slot i in .75s"""
    z = ss((t - t0) / .75); X, Y = slot(i); blit(fr, spr, x + (X - x) * z, y + (Y - y) * z - 200 * math.sin(math.pi * z), s + (EVID[i - 1][1] - s) * z, 1, rot=360 * z)
def sparkles(fr, t, x, y, rx, ry, n=6):
    for j in range(n): ph = (t * 1.2 + j / n) % 1; an = j * 2 * math.pi / n; blit(fr, SPK, x + math.cos(an) * rx, y + math.sin(an) * ry, .9 * math.sin(math.pi * ph), math.sin(math.pi * ph))
def banner(fr, t, b0, tn, b1, n, name):
    if b0 <= t < b1:
        a = fio(t, b0, b1, .22); blit(fr, sprite(("bn", n), lambda: fancy(f"الغرفة {n}", 150)), W / 2, 400, ob((t - b0) / .4), a)
        if t >= tn: blit(fr, sprite(("bn2", n), lambda: panel_txt(name, 92)), W / 2, 585, ob((t - tn) / .35), a)
def captions(fr, t, CAPS):
    for t0, t1, s_, kind, y in CAPS:
        if t0 <= t < t1:
            u = ob((t - t0) / .35) if kind != "cap" else .9 + .1 * ob((t - t0) / .3)
            if kind == "red": u *= 1 + .5 * (1 - ss((t - t0) / .2))
            spr = sprite(("cap", s_, kind), lambda: A.cap_sprite(s_, kind)); blit(fr, spr, W / 2, y, u * min(1, 1560 / spr.shape[1]), fio(t, t0, t1, .2), rot=-4 if kind == "red" else 0)
def compose(t, END, walkf, scene, CAPS):
    fr = walkf(t) if t < MAPD else scene(t)
    if MAPD <= t < MAPD + .3: fr = S.sq(fr, walkf(t), ss((t - MAPD) / .3))
    captions(fr, t, CAPS)
    if t < .3 or t > END - .5: u = cl(t / .3) if t < 1 else cl((END - t) / .5); fr = cv2.addWeighted(fr, u, np.full_like(fr, 255), 1 - u, 0)
    return fr
def grid(ts, out="/tmp/g"):
    f = [cv2.resize(cv2.imread(f"/tmp/s_{s}.jpg"), (640, 360), interpolation=cv2.INTER_AREA) for s in ts]
    while len(f) % 3: f.append(np.zeros_like(f[0]))
    r = [np.hstack(f[i:i + 3]) for i in range(0, len(f), 3)]; cv2.imwrite(out + "1.jpg", np.vstack(r[:4]))
    if r[4:]: cv2.imwrite(out + "2.jpg", np.vstack(r[4:]))
def main(room, frame, END):
    """still t1 t2 .. | part i n | all  (two processes)"""
    m = sys.argv[1]
    if m == "still":
        room.voice(END); ts = sys.argv[2:]
        for s in ts: cv2.imwrite(f"/tmp/s_{s}.jpg", cv2.cvtColor(cv2.resize(frame(float(s)), (960, 540), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2BGR))
        grid(ts)
    elif m == "part":
        i, n = int(sys.argv[2]), int(sys.argv[3]); room.voice(END) if i == 0 else time.sleep(5)
        if i: room.voice.__func__; x = None
        if S.ENV is None:
            with wave.open(M + f"audio/sv{room.n}.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
            h = 1470; env = np.array([np.sqrt(np.mean(x[j * h:(j + 1) * h] ** 2) + 1e-9) if j * h < len(x) else 0 for j in range(int(END * FPS) + 2)]); S.ENV = np.convolve(env / env.max(), np.ones(3) / 3, "same")
        N = int(END * FPS); a, b = N * i // n, N * (i + 1) // n; t0 = time.time(); cv2.setNumThreads(1)
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-threads", "1", "-pix_fmt", "yuv420p", "-vf", "scale=out_color_matrix=bt709", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", M + f"out/p{room.n}_{i}.mp4"], stdin=subprocess.PIPE)
        for j in range(a, b): p.stdin.write(frame(j / FPS).tobytes())
        p.stdin.close(); p.wait(); print("done", a, b, round(time.time() - t0))
    elif m == "all":
        ps = [subprocess.Popen([sys.executable, sys.argv[0], "part", str(i), "2"]) for i in (0, 1)]; [p.wait() for p in ps]
        open(M + f"out/l{room.n}.txt", "w").write("".join(f"file 'p{room.n}_{i}.mp4'\n" for i in (0, 1))); subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", M + f"out/l{room.n}.txt", "-c", "copy", M + f"out/r{room.n}.mp4"], check=True)
def sound(room, END, ev, amb_pts, music_off):
    """his own sounds only: events + sea ambience + Fun Story, muxed on out/r{n}.mp4"""
    src = open(M + "ship1_mix.py", encoding="utf8").read(); ns = {}; SR = 44100; N = int(END * SR); D = "/home/claude/snd/"
    code = src[src.index("def rd(f)"):src.index("fx=v(9.0)")]; exec("import subprocess\nimport numpy as np\nSR=44100;D='/home/claude/snd/';N=%d\n" % N + code, ns)
    for e in ev: ns["put"](*e)
    c = ns["rd"]("clip.wav")[int(.4 * SR):int(7.9 * SR)]; c = c / abs(c).max(); F = int(1.2 * SR); Lc = len(c) - F; w = np.ones(len(c)); w[:F] = np.sin(np.linspace(0, np.pi / 2, F)); w[-F:] = np.cos(np.linspace(0, np.pi / 2, F)); amb = np.zeros(N + len(c) * 2)
    for i in range(0, N, Lc): amb[i:i + len(c)] += c * w
    o = ns["out"][:N] + amb[:N] * np.interp(np.arange(N) / SR, *zip(*amb_pts)); a = M + "audio/"
    with wave.open(a + "sx.wav", "wb") as q: q.setnchannels(1); q.setsampwidth(2); q.setframerate(SR); q.writeframes((np.clip(o, -1, 1) * 32767).astype(np.int16).tobytes())
    out = M + f"out/Ship_Room{room.n}.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", M + f"out/r{room.n}.mp4", "-i", a + f"sv{room.n}.wav", "-i", a + "sx.wav", "-i", D + "f033.wav", "-filter_complex",
        f"[1]aformat=channel_layouts=stereo,asplit[v][k];[2]aformat=channel_layouts=stereo,volume=0.8[s];[3]atrim={music_off}:{END + music_off},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=stereo,volume=0.17,afade=t=in:d=0.4,afade=t=out:st={END - 1.5}:d=1.5[m];[m][k]sidechaincompress=threshold=0.03:ratio=4:attack=30:release=450[md];[v][s][md]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=0.9:level=false,aresample=48000[o]",
        "-map", "0:v", "-map", "[o]", "-t", str(END), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    r = subprocess.run(["ffmpeg", "-i", a + f"sv{room.n}.wav", "-af", "silencedetect=n=-38dB:d=0.8", "-f", "null", "-"], capture_output=True, text=True).stderr; print("voice silences", re.findall(r"silence_(?:start|end): ([\d.]+)", r)); print(out)
