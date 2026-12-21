"""Border-connected green key: only green touching the image border becomes transparent,
so green windows / plants / lettuce inside the drawing survive."""
import sys, os, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
src, out = sys.argv[1], sys.argv[2]
for f in sorted(os.listdir(src)):
    name = os.path.splitext(f)[0]
    a = np.array(Image.open(os.path.join(src, f)).convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    spill = g - np.maximum(r, b)
    bg = spill > 40
    lab, n = nd.label(bg)
    edge = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
    m = np.isin(lab, list(edge))
    m = nd.binary_dilation(m, iterations=3)
    alpha = 1 - np.clip((spill - 25) / 60, 0, 1)
    alpha = np.where(m, alpha, 1.0)
    g2 = np.minimum(g, np.maximum(r, b) + 4)
    a[..., 1] = np.where(m & (spill > 0), g2, g)
    alpha = np.where(alpha < 0.06, 0, alpha)
    am = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
    im = Image.fromarray(np.dstack([a.clip(0, 255).astype(np.uint8), np.array(am)]), "RGBA")
    bbox = im.getchannel("A").point(lambda v: 255 if v > 30 else 0).getbbox()
    im = im.crop(bbox); im.save(os.path.join(out, name + ".png")); print(name, im.size, bbox)
