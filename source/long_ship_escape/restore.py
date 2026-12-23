# يرجّع مجلّد الشغل بمحادثة جديدة:  python3 restore.py <مجلّد ملفات السفينة من الصفحة> <مجلّد الـkit>
# files page folder: ship/{in,cut,audio,snd}; kit folder: fonts/, tops/, brand/, tiles as in the museum files page
import sys, os, shutil, glob, subprocess
src, kit = sys.argv[1:3]; M = "/home/claude/museum/"; K = "/home/claude/kit_short/"; S = "/home/claude/snd/"; here = os.path.dirname(os.path.abspath(__file__))
for d in (M + "in", M + "cut", M + "audio", M + "out", K + "fonts", K + "tools", K + "tops", K + "short21/raw22", K + "short24/raw22", S): os.makedirs(d, exist_ok=True)
for d in ("in", "cut", "audio"):
    for f in glob.glob(f"{src}/{d}/*"): shutil.copy(f, M + d)
for f in glob.glob(here + "/*.py") + glob.glob(here + "/*.json"): shutil.copy(f, M)
shutil.copy(here + "/../long_museum_escape/museum1.py", M); shutil.copy(here + "/../short_tools/sfx.py", K + "tools")
for f in glob.glob(src + "/snd/*.mp3"): subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f, S + os.path.basename(f)[:-4] + ".wav"], check=True)
for f in glob.glob(kit + "/fonts/*.ttf"): shutil.copy(f, K + "fonts")
for f in glob.glob(kit + "/tops/*.png"): shutil.copy(f, K + "tops")
shutil.copy(kit + "/brand/stopwatch.png", K + "short21/raw22"); shutil.copy(kit + "/brand/ic_x.png", K + "short21/raw22")
for n in ("ic_check", "logo_new"): shutil.copy(kit + f"/brand/{n}.png", K + "short24/raw22")
for b in ("B70", "B71", "B72"): shutil.copy(M + "in/bridge.jpg", M + f"in/{b}.jpg")          # museum1 loads these; not used by the ship
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", M + "in/ship_clip.mp4", "-t", "8", "-vf", "fps=30,scale=1920:1080:flags=lanczos", "-q:v", "2", M + "in/clip_%03d.jpg"], check=True)
print("ready:", M)
