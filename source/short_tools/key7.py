import sys
sys.path.insert(0, "/home/claude/kit_short/tools")
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
def key(path):
    a = np.array(Image.open(path).convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    spill = g - np.maximum(r, b)
    bg = spill > 40
    lab, n = nd.label(bg)
    edge = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
    m = nd.binary_dilation(np.isin(lab, list(edge)) | nd.binary_opening(spill > 90, iterations=2), iterations=3)
    alpha = 1 - np.clip((spill - 25) / 60, 0, 1); alpha = np.where(m, alpha, 1.0)
    a[..., 1] = np.where(m & (spill > 0), np.minimum(g, np.maximum(r, b) + 4), g)
    alpha = np.where(alpha < 0.06, 0, alpha)
    am = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
    return Image.fromarray(np.dstack([a.clip(0, 255).astype(np.uint8), np.array(am)]), "RGBA")
def split(im, names, merge=10, minpx=6000):
    A = np.array(im.getchannel("A")) > 30
    lab, n = nd.label(nd.binary_dilation(A, iterations=merge))
    objs = nd.find_objects(lab)
    big = sorted([s for i, s in enumerate(objs) if (lab[s] == i + 1).sum() > minpx], key=lambda s: s[1].start)
    assert len(big) == len(names), (len(big), big)
    for nm, s in zip(names, big):
        c = im.crop((s[1].start, s[0].start, s[1].stop, s[0].stop))
        c = c.crop(c.getchannel("A").point(lambda v: 255 if v > 30 else 0).getbbox()); c.save(f"cut/{nm}.png"); print(nm, c.size)
split(key("raw/E137.jpg"), ["wife", "maid", "butler"])
split(key("raw/E138.jpg"), ["portrait_src", "candle"], merge=14)
