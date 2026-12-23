# mid-video wheel: "what is your role on the ship?" viewer pauses, comments, likes, subscribes
from shipkit import *
from PIL import ImageChops
ROLE = [("قبطان", "cap_win", (34, 110, 230)), ("محقّق", "TOPS", (255, 190, 40)), ("طبّاخ", "salem", (240, 70, 80)), ("قطّة", "cat_jump", (120, 80, 220)), ("مهندس", "fadi_ok", (40, 190, 170)), ("ببغاء", "par_wise", (250, 120, 180)), ("لصّ", "thief", (70, 80, 110)), ("بحّار", "saeed", (90, 200, 90))]
HEAD = {"cap_win": (150, 0, 370, 230), "salem": (60, 0, 300, 300), "cat_jump": (50, 0, 320, 220), "fadi_ok": (110, 0, 330, 240), "par_wise": (130, 0, 420, 280), "thief": (720, 0, 1000, 270), "saeed": (50, 0, 230, 190)}
def head(n, h):
    if n == "TOPS": im = Image.open(K + "tops/T12.png").convert("RGBA"); im = im.crop(im.getbbox()); w, H_ = im.size; im = im.crop((0, 0, w, int(H_ * .46)))
    else: im = png(n).crop(HEAD[n])
    im = im.crop(im.getbbox()); return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
WR = 440
def wheel():
    q = 2; n = (2 * WR + 60) * q; c = n / 2; r = WR * q; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse((c - r - 24 * q, c - r - 24 * q, c + r + 24 * q, c + r + 24 * q), fill=NAVY + (255,)); d.ellipse((c - r - 14 * q, c - r - 14 * q, c + r + 14 * q, c + r + 14 * q), fill=(255, 205, 70, 255))
    for i, (nm, k_, col) in enumerate(ROLE): d.pieslice((c - r, c - r, c + r, c + r), -90 - 22.5 + 45 * i, -90 + 22.5 + 45 * i, fill=col + (255,), outline=(255, 255, 255, 255), width=6 * q)
    for i, (nm, k_, col) in enumerate(ROLE):
        ly = Image.new("RGBA", (n, n), (0, 0, 0, 0)); h = head(k_, 165 * q); ly.alpha_composite(h, (int(c - h.width / 2), int(c - r + 92 * q))); ImageDraw.Draw(ly).text((c, c - r + 52 * q), L(nm), font=font(66 * q), fill=(255, 255, 255, 255), anchor="mm", stroke_width=5 * q, stroke_fill=NAVY + (255,)); im = Image.alpha_composite(im, ly.rotate(-45 * i, resample=Image.BICUBIC))
    for i in range(24): a = i * math.pi / 12; x, y = c + (r + 5 * q) * math.cos(a), c + (r + 5 * q) * math.sin(a); d2 = ImageDraw.Draw(im); d2.ellipse((x - 7 * q, y - 7 * q, x + 7 * q, y + 7 * q), fill=(255, 255, 255, 255) if i % 2 else (240, 60, 80, 255))
    d = ImageDraw.Draw(im); e = 66 * q; d.ellipse((c - e, c - e, c + e, c + e), fill=(255, 205, 70, 255), outline=NAVY + (255,), width=9 * q); d.text((c, c + 2 * q), "؟", font=font(96 * q), fill=NAVY + (255,), anchor="mm"); return im.resize((n // q, n // q), Image.LANCZOS)
WH = sprite("wheel", wheel)
def pointer():
    q = 3; im = Image.new("RGBA", (110 * q, 130 * q), (0, 0, 0, 0)); d = ImageDraw.Draw(im); p = [(10 * q, 12 * q), (100 * q, 12 * q), (55 * q, 120 * q)]; d.line(p + p[:2], fill=NAVY + (255,), width=16 * q, joint="curve"); d.polygon(p, fill=(255, 50, 70, 255)); return with_shadow(im.resize((110, 130), Image.LANCZOS), 4, 8, .4, 14)
PTR = sprite("ptr", pointer)
def card(i):
    q = 2; nm, k_, col = ROLE[i]; w, h = 620, 700; im = Image.new("RGBA", (w * q, h * q), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((4, 4, w * q - 5, h * q - 5), radius=54 * q, fill=col + (255,), outline=(255, 255, 255, 255), width=12 * q)
    d.text((w * q / 2, 72 * q), L("أنتَ:"), font=font(76 * q), fill=(255, 255, 255, 255), anchor="mm", stroke_width=5 * q, stroke_fill=NAVY + (255,)); hh = head(k_, 380 * q)
    if hh.width > 540 * q: hh = hh.resize((540 * q, int(hh.height * 540 * q / hh.width)), Image.LANCZOS)
    im.alpha_composite(hh, (int(w * q / 2 - hh.width / 2), int(530 * q - hh.height))); d = ImageDraw.Draw(im); d.rounded_rectangle((30 * q, 530 * q, (w - 30) * q, (h - 30) * q), radius=40 * q, fill=NAVY + (255,)); d.text((w * q / 2, 602 * q), L(nm) + "!", font=font(128 * q), fill=(255, 214, 80, 255), anchor="mm"); return with_shadow(im.resize((w, h), Image.LANCZOS), 8, 14, .4, 26)
CD = [sprite(("cd", i), lambda i=i: card(i)) for i in range(8)]
def pill(text, col, icon):
    q = 2; w, h = 620, 190; im = Image.new("RGBA", (w * q, h * q), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((3, 3, w * q - 4, h * q - 4), radius=95 * q, fill=col, outline=(255, 255, 255, 255), width=9 * q); cx, cy = (w - 105) * q, 95 * q
    if icon == "like":
        s = q; d.rounded_rectangle((cx - 52 * s, cy - 8 * s, cx - 26 * s, cy + 48 * s), radius=6 * s, fill=(255, 255, 255, 255)); d.polygon([(cx - 18 * s, cy - 4 * s), (cx + 2 * s, cy - 54 * s), (cx + 20 * s, cy - 48 * s), (cx + 14 * s, cy - 10 * s), (cx + 50 * s, cy - 10 * s), (cx + 44 * s, cy + 46 * s), (cx - 18 * s, cy + 46 * s)], fill=(255, 255, 255, 255)); d.line([(cx + 2 * s, cy - 54 * s), (cx + 20 * s, cy - 48 * s)], fill=(255, 255, 255, 255), width=14 * s)
    elif icon == "bell":
        s = q; d.pieslice((cx - 40 * s, cy - 52 * s, cx + 40 * s, cy + 28 * s), 180, 360, fill=(255, 255, 255, 255)); d.polygon([(cx - 40 * s, cy - 12 * s), (cx + 40 * s, cy - 12 * s), (cx + 54 * s, cy + 32 * s), (cx - 54 * s, cy + 32 * s)], fill=(255, 255, 255, 255)); d.ellipse((cx - 13 * s, cy + 30 * s, cx + 13 * s, cy + 54 * s), fill=(255, 255, 255, 255))
    else:
        s = q; d.rounded_rectangle((cx - 52 * s, cy - 44 * s, cx + 52 * s, cy + 26 * s), radius=26 * s, fill=(255, 255, 255, 255)); d.polygon([(cx - 26 * s, cy + 18 * s), (cx + 6 * s, cy + 18 * s), (cx - 30 * s, cy + 54 * s)], fill=(255, 255, 255, 255))
        for j in (-1, 0, 1): d.ellipse((cx + (j * 26 - 7) * s, cy - 16 * s, cx + (j * 26 + 7) * s, cy - 2 * s), fill=col)
    d.text(((w - 190) * q / 2 + 15 * q, 97 * q), L(text), font=font(92 * q), fill=(255, 255, 255, 255), anchor="mm"); return with_shadow(im.resize((w, h), Image.LANCZOS), 6, 10, .4, 20)
P_LIKE, P_SUB, P_COM = sprite("pl", lambda: pill("إعجاب", (24, 119, 242, 255), "like")), sprite("ps", lambda: pill("اشتراك", (230, 30, 40, 255), "bell")), sprite("pc", lambda: pill("اكتبْ دورَك", (20, 150, 90, 255), "com"))
def rays(t, c1=(28, 60, 150), c2=(38, 78, 184)):
    fr = np.empty((H // 2, W // 2, 3), np.uint8); fr[:] = c1
    for i in range(12): a = i * math.pi / 6 + t * .15; cv2.fillPoly(fr, [np.array([(W / 4, 270), (W / 4 + 1400 * math.cos(a), 270 + 1400 * math.sin(a)), (W / 4 + 1400 * math.cos(a + .26), 270 + 1400 * math.sin(a + .26))], np.int32)], c2, cv2.LINE_AA)
    return cv2.resize(fr, (W, H))
WX, WY = 560, 560
def draw(fr, t, ang, cardon, a_in):
    blit(fr, WH, WX, WY, a_in, 1, rot=-ang); blit(fr, PTR, WX, WY - WR - 28, a_in, 1, rot=7 * math.sin(ang * .5)); i = int(round((-ang % 360) / 45)) % 8
    if cardon > 0: blit(fr, CD[i], 1400, 590, cardon)
    return i
if __name__ == "__main__":
    fr = rays(1); draw(fr, 1, 100, 1, 1); f2 = rays(2); [blit(f2, p, 960, 300 + 230 * i) for i, p in enumerate((P_COM, P_LIKE, P_SUB))]
    cv2.imwrite("/tmp/wh.jpg", cv2.cvtColor(cv2.resize(np.hstack([fr, f2]), (1920, 540), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2BGR))
