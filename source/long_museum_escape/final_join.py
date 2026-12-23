# the full long video: intro + 10 halls, map walk between halls, his theme under everything
import sys, subprocess, time, wave
import numpy as np
sys.path.insert(0, "/home/claude/museum")
import museum1 as A
import museum_full as MF          # sets A.MAPI (map in the intro), walk_frame, walk_audio
import museum2 as B, museum3 as C, museum4 as D, museum5b as E5, museum6 as F, museum7 as G7, museum8 as H8, museum9 as N9, museum10 as Z
from museum1 import W, H, FPS, M
a = M + "audio/"

A.CAPS = [c for c in A.CAPS if not c[2].startswith("يتبع")]; A.END = A.v(45.71) + 0.8
envs = {}
envs[1] = A.build_audio(); envs[2] = B.build_audio(); envs[3] = C.build_audio(); envs[4] = D.build_audio()
envs[5] = E5.build_audio(); sh = int(E5.G1 * FPS); E5._env["e"] = np.concatenate([envs[5][sh:], np.zeros(sh)])
envs[6] = F.build_audio(); envs[7] = G7.build_audio(); envs[8] = H8.build_audio(); envs[9] = N9.build_audio(); envs[10] = Z.build_audio()
MF.walk_audio(a + "sfxW.wav", a + "musicW.wav")
BAR9 = A.sprite("bar9done", lambda: H8.bar8([1, 2, 3, 4, 5, 6, 7, 8, 9], 10, 8))
WALKBAR = {1: B.BAR_A, 2: B.BAR_C, 3: C.BAR_C, 4: D.BAR_C, 5: E5.E.BAR_C, 6: F.BAR_C, 7: G7.BAR_C, 8: H8.BAR_C, 9: BAR9}
HALLS = [(A, "voice_tl", "sfx"), (B, "voice2_tl", "sfx2"), (C, "voice3_tl", "sfx3"), (D, "voice4_tl", "sfx4"), (E5, "voice5b_tl", "sfx5b"),
         (F, "voice6_tl", "sfx6"), (G7, "voice7_tl", "sfx7"), (H8, "voice8_tl", "sfx8"), (N9, "voice9_tl", "sfx9"), (Z, "voice10_tl", "sfx10")]
NW = int(MF.MAPD * FPS)

# timeline
segs = []; t = 0.0
for i, (mod, vo, sf) in enumerate(HALLS):
    n = int(mod.END * FPS); segs.append(("hall", i + 1, t, n)); t += n / FPS
    if i < 9: segs.append(("walk", i + 1, t, NW)); t += NW / FPS
TOTAL = t; print("total", round(TOTAL, 1), "s")

# audio: voice + sfx per segment, concatenated; his theme loops underneath the whole video
def pad(src, dur, out):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af", f"apad=whole_dur={dur},atrim=0:{dur},aresample=44100,aformat=channel_layouts=mono", out], check=True)
sil = a + "silW.wav"; subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", str(MF.MAPD), sil], check=True)
parts = []
for k, (kind, h, t0, n) in enumerate(segs):
    dur = n / FPS; out = a + f"fj_{k:02d}.wav"
    if kind == "hall":
        mod, vo, sf = HALLS[h - 1]; v_ = a + f"fjv_{k}.wav"; s_ = a + f"fjs_{k}.wav"; pad(a + vo + ".wav", dur, v_); pad(a + sf + ".wav", dur, s_)
    else:
        v_ = sil; s_ = a + f"fjs_{k}.wav"; pad(a + "sfxW.wav", dur, s_)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", v_, "-i", s_, "-filter_complex", f"[0]volume=1.0[v];[1]volume=0.8[s];[v][s]amix=inputs=2:normalize=0:duration=longest,apad=whole_dur={dur},atrim=0:{dur}[o]",
                    "-map", "[o]", "-ar", "44100", "-ac", "1", out], check=True); parts.append(out)
with open(a + "fj_list.txt", "w") as f:
    for p in parts: f.write(f"file '{p}'\n")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", a + "fj_list.txt", "-c", "pcm_s16le", a + "fj_vs.wav"], check=True)
# theme volume: low under talk, up on the map walks and the hall-10 recap/outro
loud = [(t0, t0 + n / FPS) for kind, h, t0, n in segs if kind == "walk"]
t10 = [s for s in segs if s[0] == "hall" and s[1] == 10][0][2]; loud.append((t10 + Z.T_RE - 0.5, TOTAL))
expr = "+".join([f"between(t,{x0:.2f},{x1:.2f})" for x0, x1 in loud])
subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", a + "theme.mp3", "-t", str(TOTAL), "-af",
                f"volume='if({expr},0.85,0.28)':eval=frame,afade=t=in:d=1.5,afade=t=out:st={TOTAL - 1.5}:d=1.5", "-ar", "44100", "-ac", "1", a + "fj_theme.wav"], check=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a + "fj_vs.wav", "-i", a + "fj_theme.wav", "-filter_complex",
                "[1]volume=0.6[m];[0][m]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[o]", "-map", "[o]", a + "fj_full.wav"], check=True)

out = M + "out/Museum_FULL.mp4"
p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-i", a + "fj_full.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-maxrate", "5M", "-bufsize", "10M",
                      "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                      "-c:a", "aac", "-b:a", "160k", "-shortest", out], stdin=subprocess.PIPE)
t0 = time.time(); done = 0; ALL = sum(s[3] for s in segs)
for kind, h, ts, n in segs:
    if kind == "hall":
        mod = HALLS[h - 1][0]; env = envs[h]
        if h == 5: E5.CL = E5.Clip()
        for i in range(n): p.stdin.write(mod.frame(i / FPS, env).tobytes())
    else:
        for i in range(n): p.stdin.write(MF.walk_frame(i / FPS, h, h + 1, set(range(1, h + 1)), WALKBAR[h]).tobytes())
    done += n; print(kind, h, "done", round(time.time() - t0), "s", f"{100 * done / ALL:.0f}%", flush=True)
    if len(A._sc) > 3000: pass
p.stdin.close(); p.wait(); print("FINISHED", out, round(time.time() - t0))
