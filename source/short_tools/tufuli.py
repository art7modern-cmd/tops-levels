"""Text in the Tufuli Arabic font (../fonts/Tufuli.ttf) with a thin navy stroke.
The DEMO font has no punctuation (! ؟ … ، « » . :), so those characters are drawn with Omnes in the same line."""
import os, functools
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from fontTools.ttLib import TTFont
HERE = os.path.dirname(os.path.abspath(__file__))
FT = os.path.join(HERE, "..", "fonts", "Tufuli.ttf"); FO = os.path.join(HERE, "..", "fonts", "Omnes.ttf")
CM = set(TTFont(FT).getBestCmap())
NAVY = (22, 32, 72)
@functools.lru_cache(None)
def tf(size): return ImageFont.truetype(FT, size, layout_engine=ImageFont.Layout.RAQM)
@functools.lru_cache(None)
def of(size): return ImageFont.truetype(FO, int(size * 0.92), layout_engine=ImageFont.Layout.RAQM)
def runs(text):
    out = []
    for c in text:
        ok = ord(c) in CM or c == " "
        if c == " " and out: ok = out[-1][0]
        if out and out[-1][0] == ok: out[-1][1] += c
        else: out.append([ok, c])
    return out
def stroke_of(size): return max(3, round(size / 16))
@functools.lru_cache(None)
def line(text, size, fill=(255, 255, 255), stroke=None, sfill=NAVY):
    """one RTL line, cropped tight to the ink (stroke included)"""
    st = stroke_of(size) if stroke is None else stroke
    rs = [(tf(size) if ok else of(size), s) for ok, s in runs(text)]
    wid = sum(f.getlength(s, direction="rtl") for f, s in rs)
    cw, ch = int(wid + 4 * st + 80), int(size * 2.4 + 4 * st)
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x, base = cw - 2 * st - 40, int(size * 1.55)
    for f, s in rs:
        d.text((x, base), s, font=f, anchor="rs", direction="rtl", fill=fill, stroke_width=st, stroke_fill=sfill)
        x -= f.getlength(s, direction="rtl")
    bb = im.getchannel("A").getbbox()
    return im.crop(bb) if bb else im
def asc(size):
    """height from the top of tall letters to the baseline, for even line spacing"""
    return tf(size).getmetrics()[0]
