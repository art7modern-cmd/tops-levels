"""Make palestine_sw (holding Iraq's flag) and iraq_sw (holding Palestine's flag) by repainting the cloth pixels."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd
FONT = "/home/claude/kit_short/fonts/Omnes.ttf"
def flat(kind, w=600, h=400):
    im = Image.new("RGB", (w, h), (255, 255, 255)); d = ImageDraw.Draw(im)
    if kind == "iraq":
        d.rectangle((0, 0, w, h / 3), fill=(206, 17, 38)); d.rectangle((0, 2 * h / 3, w, h), fill=(20, 20, 20))
        f = ImageFont.truetype(FONT, int(h * 0.2), layout_engine=ImageFont.Layout.RAQM)
        d.text((w / 2, h / 2 + 4), "الله أكبر", font=f, fill=(0, 122, 61), anchor="mm")
    elif kind == "egypt":
        d.rectangle((0, 0, w, h / 3), fill=(206, 17, 38)); d.rectangle((0, 2 * h / 3, w, h), fill=(20, 20, 20))
        cx, cy, G, O = w / 2, h / 2, (212, 165, 50), (150, 105, 30)
        d.polygon([(cx - 70, cy - 40), (cx - 18, cy - 10), (cx - 22, cy + 40), (cx - 60, cy + 10)], fill=G, outline=O)
        d.polygon([(cx + 70, cy - 40), (cx + 18, cy - 10), (cx + 22, cy + 40), (cx + 60, cy + 10)], fill=G, outline=O)
        d.rounded_rectangle((cx - 22, cy - 30, cx + 22, cy + 42), radius=10, fill=G, outline=O, width=3)
        d.ellipse((cx - 14, cy - 58, cx + 14, cy - 28), fill=G, outline=O, width=3)
        d.polygon([(cx - 26, cy + 42), (cx + 26, cy + 42), (cx, cy + 62)], fill=G, outline=O)
    elif kind == "morocco":
        d.rectangle((0, 0, w, h), fill=(193, 39, 45))
        import math
        R = h * 0.26; pts = [(w / 2 + R * math.sin(math.radians(i * 144)), h / 2 - R * math.cos(math.radians(i * 144))) for i in range(6)]
        d.line(pts, fill=(0, 98, 51), width=int(h * 0.045), joint="curve")
    else:  # palestine, hoist on the RIGHT (pole side)
        d.rectangle((0, 0, w, h / 3), fill=(20, 20, 20)); d.rectangle((0, 2 * h / 3, w, h), fill=(0, 135, 70))
        d.polygon([(w, 0), (w, h), (w - w * 0.36, h / 2)], fill=(220, 40, 45))
    return np.array(im).astype(np.float32)
def make(src, out, kind, pole, ymax, height_l, height_r, extra_excl=None):
    im = Image.open(f"cut/{src}.png").convert("RGBA"); a = np.array(im).astype(np.float32)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    H, W = al.shape; yy, xx = np.mgrid[0:H, 0:W]
    px = pole[0] + (yy - pole[1]) * pole[2]
    region = (xx < px - 4) & (yy < ymax) & (al > 200)
    cream = (r - b > 18) & (g > 140)                      # hijab / skin / keffiyeh tan / pole
    mask = region & ~cream
    if extra_excl is not None: mask &= ~extra_excl(xx, yy)
    lab, n = nd.label(mask); sizes = nd.sum(mask, lab, range(1, n + 1))
    mask = lab == (1 + int(np.argmax(sizes)))
    mask = nd.binary_fill_holes(mask)
    inner = nd.binary_erosion(mask, iterations=3)
    cols = [x for x in range(W) if mask[:, x].any()]
    tops = np.array([np.where(mask[:, x])[0].min() for x in cols]); bots = np.array([np.where(mask[:, x])[0].max() for x in cols])
    keep = slice(2, -6)                                              # ignore the ragged ends for the fit
    ft = np.polyfit(np.array(cols)[keep], tops[keep], 3); fb = np.polyfit(np.array(cols)[keep], bots[keep], 3)
    F = flat(kind); fh, fw = F.shape[:2]
    out_a = a.copy()
    ys, xs = np.where(nd.binary_dilation(inner, iterations=1) & mask)
    plx = pole[0] + (ys - pole[1]) * pole[2]
    u = np.clip((plx - xs) / np.maximum(plx, 1), 0, 0.999)
    tt, bb = np.polyval(ft, xs), np.polyval(fb, xs)
    v = np.clip((ys - tt) / np.maximum(bb - tt, 10), 0, 0.999)
    col = F[(v * fh).astype(int), ((1 - u) * fw).astype(int)]
    out_a[ys, xs, :3] = col
    Image.fromarray(out_a.astype(np.uint8), "RGBA").save(f"cut/{out}.png")
    Image.fromarray((mask * 255).astype(np.uint8)).save(f"/tmp/mask_{out}.png")
    print(out, mask.sum())
make("egypt", "egypt_sw", "morocco", (97, 42, 0.464), 168, 76, 74)
make("morocco", "morocco_sw", "egypt", (97, 72, 0.46), 200, 76, 76)
