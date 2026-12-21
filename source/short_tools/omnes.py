"""Omnes Arabic in several weights (../fonts/Omnes-<weight>.ttf) so text has a hierarchy:
black = main hooks / answers / numbers, bold = lead-in lines and boxes, semi-bold = riddle text on cards, medium = small labels."""
import os, functools
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, "..", "fonts")
NAVY = (22, 32, 72)
@functools.lru_cache(None)
def font(size, weight="black"):
    return ImageFont.truetype(os.path.join(FD, f"Omnes-{weight}.ttf"), size, layout_engine=ImageFont.Layout.RAQM)
def stroke_of(size, weight): return max(4, round(size / (10 if weight == "black" else 12)))
@functools.lru_cache(None)
def line(text, size, fill=(255, 255, 255), weight="black", stroke=None, sfill=NAVY, tight=True):
    """one line, cropped tight to the ink (stroke included); tight=False keeps a fixed height with the baseline
    at the same place, so stacked lines are evenly spaced"""
    st = stroke_of(size, weight) if stroke is None else stroke; f = font(size, weight)
    if not tight:
        a_, d_ = f.getmetrics(); w = int(f.getlength(text)) + 4 * st + 40; h = a_ + d_ + 2 * st
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((w / 2, st + a_), text, font=f, anchor="ms", fill=fill, stroke_width=st, stroke_fill=sfill)
        b2 = im.getchannel("A").getbbox()
        return im.crop((b2[0], 0, b2[2], h)) if b2 else im
    bb = ImageDraw.Draw(Image.new("RGBA", (8, 8))).textbbox((0, 0), text, font=f, stroke_width=st)
    im = Image.new("RGBA", (bb[2] - bb[0] + 20, bb[3] - bb[1] + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - bb[0], 10 - bb[1]), text, font=f, fill=fill, stroke_width=st, stroke_fill=sfill)
    b2 = im.getchannel("A").getbbox(); return im.crop(b2) if b2 else im
def asc(size, weight="black"): return font(size, weight).getmetrics()[0]
