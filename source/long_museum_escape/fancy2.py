from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
FONT = "/home/claude/kit_short/fonts/Lalezar-Regular.ttf"
def lerp(a, b, u): return tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(len(a)))
def fancy(text, size):
    text = text.replace("…", "..."); f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
    s1 = max(2, size // 20); s3 = max(2, size // 32); dep = 0
    bb = ImageDraw.Draw(Image.new("L", (8, 8))).textbbox((0, 0), text, font=f, stroke_width=s1 + s3)
    w, h = bb[2] - bb[0] + 40, bb[3] - bb[1] + 40 + dep; w += dep // 2; x, y = w / 2, (h - dep) / 2
    def mask(stroke, dy=0):
        m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).text((x - dy * 0.25, y + dy), text, font=f, fill=255, anchor="mm", stroke_width=stroke, stroke_fill=255); return m
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # yellow outer outline around the whole block (face + extrusion)
    yel = Image.new("L", (w, h), 0)
    for k in [0]: yel = ImageChops.lighter(yel, mask(s1 + s3, k))
    im.paste((255, 222, 30, 255), (0, 0), yel)
    # 3D extrusion: red -> dark maroon going down
    for k in range(dep, 0, -1):
        im.paste(lerp((150, 15, 20, 255), (70, 8, 10, 255), k / dep) , (0, 0), mask(s1, k))
    # red rim on the face
    rim = Image.composite(Image.new('RGBA', (w, h), (170, 20, 25, 255)), Image.new('RGBA', (w, h), (235, 45, 40, 255)), Image.linear_gradient('L').resize((w, h)))
    im.paste(rim, (0, 0), mask(s1))
    # white face with a soft vertical shade
    face = mask(0); g = Image.linear_gradient("L").resize((w, h))
    top = Image.new("RGBA", (w, h), (255, 255, 255, 255)); bot = Image.new("RGBA", (w, h), (255, 225, 225, 255))
    fill = Image.composite(bot, top, g.point(lambda p: max(0, p - 110) * 2))
    im.paste(fill, (0, 0), face)
    return im
if __name__ == "__main__":
    ref = Image.open("/mnt/user-data/uploads/468d84ec-image.png").convert("RGBA")
    a = fancy("مَن سيموتُ أولاً", 150); b = fancy("اهربْ من المتحف!", 150)
    W = max(ref.width, a.width, b.width) + 40; sh = Image.new("RGBA", (W, ref.height + a.height + b.height + 60), (40, 50, 90, 255))
    sh.alpha_composite(ref, (20, 10)); sh.alpha_composite(a, (20, ref.height + 20)); sh.alpha_composite(b, (20, ref.height + a.height + 40))
    sh.convert("RGB").save("/tmp/fancy.jpg", quality=88)
