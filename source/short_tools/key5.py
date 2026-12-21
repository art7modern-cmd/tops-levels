"""Key the green sheets for short5 and split them into elements (sorted top row first, then x)."""
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
def key(path):
    a = np.array(Image.open(path).convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    spill = g - np.maximum(r, b)
    alpha = 1 - np.clip((spill - 25) / 60, 0, 1)
    a[..., 1] = np.where(spill > 0, np.minimum(g, np.maximum(r, b) + 4), g)
    alpha = np.where(alpha < 0.06, 0, alpha)
    am = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
    return Image.fromarray(np.dstack([a.clip(0, 255).astype(np.uint8), np.array(am)]), "RGBA")
def split(im, names, merge=14, minpx=6000):
    A = np.array(im.getchannel("A")) > 30
    lab, n = nd.label(nd.binary_dilation(A, iterations=merge))
    objs = nd.find_objects(lab)
    big = [s for i, s in enumerate(objs) if (lab[s] == i + 1).sum() > minpx]
    big.sort(key=lambda s: (s[0].start > im.height * 0.38, s[1].start))
    assert len(big) == len(names), (len(big), big)
    for nm, s in zip(names, big):
        c = im.crop((s[1].start, s[0].start, s[1].stop, s[0].stop))
        c = c.crop(c.getchannel("A").point(lambda v: 255 if v > 30 else 0).getbbox()); c.save(f"cut/{nm}.png"); print(nm, c.size, s[1].start, s[0].start)
split(key("raw/E132.jpg"), ["planet_b", "planet_g", "crystal", "dress_r", "dress_b", "dress_y"], merge=8)
split(key("raw/E133.jpg"), ["saad", "majed", "nasser", "sara", "lama", "reem"])
