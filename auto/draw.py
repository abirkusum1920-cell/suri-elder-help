"""ছবি আঁকা (নিজেদের আঁকা সরল ছবি, বাইরের কোনো ছবি নয়)।"""
import os
from PIL import Image, ImageDraw, ImageFont

NAVY, CREAM, RUST, GOLD = "#1F3A5F", "#FBF6EC", "#B5461F", "#E9B44C"
SKIN, WHITE, GREEN, BLUE, GREY = "#C98E65", "#FFFFFF", "#3E8E5A", "#4A90C8", "#9AA5B1"


def font(size, bold=True):
    name = "Bold" if bold else "Regular"
    for p in (f"/usr/share/fonts/truetype/noto/NotoSansBengali-{name}.ttf",
              "/usr/share/fonts/truetype/freefont/FreeSerif.ttf"):  # Bold ফাইলে বাংলা অক্ষর নেই
        if os.path.exists(p):
            return ImageFont.truetype(p, size, layout_engine=ImageFont.Layout.RAQM)
    raise RuntimeError("বাংলা ফন্ট পাওয়া যায়নি")


def latin(size):
    """ইংরেজি লেখার ফন্ট — বাংলা ফন্টে (Noto Sans Bengali) ইংরেজি অক্ষর নেই।"""
    for p in ("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    raise RuntimeError("ইংরেজি ফন্ট পাওয়া যায়নি")


def wrap(d, text, f, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and d.textlength(t, font=f) > width:
            lines.append(cur)
            cur = w
        else:
            cur = t
    return lines + [cur]


def center(d, y, text, f, fill, W, width=None, gap=1.35):
    for line in wrap(d, text, f, width or W - 120):
        d.text((W / 2, y), line, font=f, fill=fill, anchor="ma")
        y += int(f.size * gap)
    return y


def heart(d, cx, cy, s, fill=RUST):
    d.ellipse([cx - s, cy - s * .8, cx, cy + s * .2], fill=fill)
    d.ellipse([cx, cy - s * .8, cx + s, cy + s * .2], fill=fill)
    d.polygon([(cx - s * .96, cy - s * .12), (cx + s * .96, cy - s * .12), (cx, cy + s)], fill=fill)


def house(d, cx, cy, s, fill=NAVY, door=RUST):
    d.polygon([(cx - s, cy - s * .1), (cx, cy - s), (cx + s, cy - s * .1)], fill=RUST)
    d.rectangle([cx - s * .72, cy - s * .15, cx + s * .72, cy + s * .75], fill=fill)
    heart(d, cx, cy + s * .25, s * .25, door)


def elder(d, cx, cy, s):
    d.rounded_rectangle([cx - s * .62, cy - s * .05, cx + s * .48, cy + s], radius=int(s * .35), fill=NAVY)
    d.ellipse([cx - s * .42, cy - s * .9, cx + s * .28, cy - s * .12], fill=WHITE, outline=GREY, width=6)
    d.ellipse([cx - s * .34, cy - s * .7, cx + s * .2, cy - s * .06], fill=SKIN)
    for x in (cx - s * .2, cx + s * .06):
        d.ellipse([x - s * .1, cy - s * .5, x + s * .1, cy - s * .32], outline=NAVY, width=7)
        d.ellipse([x - 7, cy - s * .41 - 7, x + 7, cy - s * .41 + 7], fill=NAVY)
    d.line([cx - s * .1, cy - s * .41, cx - s * .04, cy - s * .41], fill=NAVY, width=7)
    d.arc([cx - s * .2, cy - s * .36, cx + s * .06, cy - s * .18], 20, 160, fill=NAVY, width=7)
    d.arc([cx + s * .55, cy + s * .05, cx + s * .85, cy + s * .35], 180, 360, fill=RUST, width=20)
    d.line([cx + s * .85, cy + s * .2, cx + s * .85, cy + s], fill=RUST, width=20)


def icon(d, kind, cx, cy, s):
    if kind == "elder":
        elder(d, cx, cy, s)
    elif kind == "home":
        house(d, cx, cy + s * .1, s)
    elif kind == "away":
        for x, h in ((-.95, 1.1), (-.45, 1.65), (.1, 1.3), (.6, .9)):
            d.rectangle([cx + x * s, cy + s * .8 - h * s, cx + (x + .4) * s, cy + s * .8], fill=NAVY)
            for r in range(int(h * 4)):
                for c in (0, 1):
                    wx, wy = cx + (x + .08 + c * .16) * s, cy + s * .7 - (r + 1) * s * .2
                    d.rectangle([wx, wy, wx + s * .08, wy + s * .09], fill=GOLD)
        d.line([cx - s, cy + s * .8, cx + s, cy + s * .8], fill=RUST, width=14)
    elif kind == "medicine":
        d.rounded_rectangle([cx - s * .55, cy - s * .55, cx + s * .25, cy + s * .8], radius=40, fill=RUST)
        d.rounded_rectangle([cx - s * .4, cy - s * .85, cx + s * .1, cy - s * .55], radius=15, fill=NAVY)
        d.rectangle([cx - s * .45, cy - s * .15, cx + s * .15, cy + s * .45], fill=WHITE)
        d.rectangle([cx - s * .22, cy - s * .06, cx - s * .08, cy + s * .36], fill=RUST)
        d.rectangle([cx - s * .36, cy + s * .08, cx + s * .06, cy + s * .22], fill=RUST)
        d.rounded_rectangle([cx + s * .35, cy + s * .5, cx + s * .95, cy + s * .8], radius=int(s * .15), fill=GOLD)
        d.rounded_rectangle([cx + s * .65, cy + s * .5, cx + s * .95, cy + s * .8], radius=int(s * .15), fill=NAVY)
    elif kind == "bag":
        for x, y, col, r in ((-.35, -.3, GREEN, .3), (.05, -.45, RUST, .27), (.38, -.25, GOLD, .25)):
            d.ellipse([cx + (x - r) * s, cy + (y - r) * s, cx + (x + r) * s, cy + (y + r) * s], fill=col)
        d.arc([cx - s * .4, cy - s * .65, cx + s * .4, cy + s * .2], 180, 360, fill=NAVY, width=24)
        d.polygon([(cx - s * .75, cy - s * .2), (cx + s * .75, cy - s * .2), (cx + s * .55, cy + s * .85),
                   (cx - s * .55, cy + s * .85)], fill=NAVY)
        heart(d, cx, cy + s * .3, s * .2)
    elif kind == "bill":
        d.rounded_rectangle([cx - s * .65, cy - s * .9, cx + s * .5, cy + s * .85], radius=30, fill=WHITE,
                            outline=NAVY, width=14)
        for i in range(5):
            y = cy - s * .6 + i * s * .22
            d.line([cx - s * .45, y, cx + s * (.3 if i % 2 == 0 else .1), y], fill=GREY, width=18)
        d.ellipse([cx + s * .15, cy + s * .2, cx + s * .95, cy + s], fill=GOLD)
        d.polygon([(cx + s * .6, cy + s * .3), (cx + s * .38, cy + s * .65), (cx + s * .53, cy + s * .65),
                   (cx + s * .48, cy + s * .9), (cx + s * .74, cy + s * .53), (cx + s * .58, cy + s * .53)], fill=NAVY)
    elif kind == "hospital":
        d.rectangle([cx - s * .8, cy - s * .45, cx + s * .8, cy + s * .8], fill=NAVY)
        d.rounded_rectangle([cx - s * .32, cy - s * .9, cx + s * .32, cy - s * .26], radius=20, fill=WHITE,
                            outline=RUST, width=10)
        d.rectangle([cx - s * .08, cy - s * .8, cx + s * .08, cy - s * .36], fill=RUST)
        d.rectangle([cx - s * .22, cy - s * .66, cx + s * .22, cy - s * .50], fill=RUST)
        for x in (-.6, -.3, .12, .42):
            for y in (-.1, .25):
                d.rectangle([cx + x * s, cy + y * s, cx + (x + .18) * s, cy + (y + .2) * s], fill=GOLD)
        d.rectangle([cx - s * .15, cy + s * .5, cx + s * .15, cy + s * .8], fill=CREAM)
    elif kind == "water":
        d.rounded_rectangle([cx - s * .55, cy - s * .55, cx + s * .55, cy + s * .85], radius=70, fill=BLUE)
        d.rectangle([cx - s * .22, cy - s * .82, cx + s * .22, cy - s * .5], fill=BLUE)
        d.rectangle([cx - s * .27, cy - s * .95, cx + s * .27, cy - s * .8], fill=NAVY)
        for y in (-.15, .4):
            d.line([cx - s * .55, cy + y * s, cx + s * .55, cy + y * s], fill=WHITE, width=16)
    elif kind == "rain":
        for x, y, r in ((-.4, -.4, .35), (.05, -.6, .42), (.45, -.38, .33)):
            d.ellipse([cx + (x - r) * s, cy + (y - r) * s, cx + (x + r) * s, cy + (y + r) * s], fill=GREY)
        d.rounded_rectangle([cx - s * .75, cy - s * .45, cx + s * .78, cy - s * .05], radius=int(s * .2), fill=GREY)
        for i in range(5):
            x = cx - s * .6 + i * s * .3
            for y in (.15, .55):
                d.line([x, cy + y * s, x - s * .1, cy + (y + .25) * s], fill=BLUE, width=20)
    elif kind == "phone":
        d.rounded_rectangle([cx - s * .5, cy - s * .9, cx + s * .5, cy + s * .9], radius=60, fill=NAVY)
        d.rounded_rectangle([cx - s * .42, cy - s * .74, cx + s * .42, cy + s * .7], radius=20, fill=CREAM)
        house(d, cx, cy - s * .08, s * .32)
        d.ellipse([cx - s * .09, cy + s * .42, cx + s * .09, cy + s * .6], fill=GREEN)
        for r in (.68, .85):
            d.arc([cx - s * r - s * .1, cy - s * r, cx + s * r - s * .1, cy + s * r], 150, 210, fill=RUST, width=16)
            d.arc([cx - s * r + s * .1, cy - s * r, cx + s * r + s * .1, cy + s * r], 330, 30, fill=RUST, width=16)


def header(d, W):
    d.rectangle([0, 0, W, 190], fill=NAVY)
    d.text((W / 2, 40), "Suri Elder Help", font=latin(70), fill=CREAM, anchor="ma")
    d.text((W / 2, 130), "সিউড়ির বয়স্ক মানুষদের পাশে", font=font(34, False), fill=GOLD, anchor="ma")


def scene(kind, caption, path):
    W, H = 1080, 1920
    im = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(im)
    header(d, W)
    d.ellipse([140, 320, 940, 1120], fill="#F0E4CC")
    icon(d, kind, 540, 720, 300)
    center(d, 1200, caption, font(62), NAVY, W, 900, 1.45)
    d.text((W / 2, 1680), "কর্ণধার: পার্থসারথি দাস", font=font(40), fill=RUST, anchor="ma")
    im.save(path)


SERVICES = [("bag", "বাজার"), ("medicine", "ওষুধ"), ("water", "খাবার জল"),
            ("bill", "বিল জমা"), ("hospital", "ডাক্তার দেখানো"), ("home", "অন্য দরকারি কাজ")]


def services_card(path):
    """সব কাজ একসাথে — যাতে কেউ না ভাবে শুধু একটা কাজ হয়।"""
    W, H = 1080, 1920
    im = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(im)
    header(d, W)
    center(d, 260, "শুধু একটা কাজ নয়", font(72), RUST, W)
    for i, (kind, label) in enumerate(SERVICES):
        cx, cy = 290 + (i % 2) * 500, 580 + (i // 2) * 390
        d.ellipse([cx - 140, cy - 140, cx + 140, cy + 140], fill="#F0E4CC")
        icon(d, kind, cx, cy, 100)
        d.text((cx, cy + 160), label, font=font(46), fill=NAVY, anchor="ma")
    center(d, 1650, "ঘরের যেকোনো দরকারি কাজে ডাকুন", font(48), NAVY, W)
    d.text((540, 1780), "কর্ণধার: পার্থসারথি দাস", font=font(38), fill=RUST, anchor="ma")
    im.save(path)


def end_card(path):
    W, H = 1080, 1920
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    house(d, 540, 500, 250, fill=CREAM)
    d.text((540, 800), "Suri Elder Help", font=latin(90), fill=CREAM, anchor="ma")
    d.text((540, 990), "ফোন করুন", font=font(56), fill=GOLD, anchor="ma")
    d.text((540, 1080), "9832899309", font=font(110), fill=WHITE, anchor="ma")
    center(d, 1290, "ফোন নম্বর ও লিংক বায়োতে দেওয়া আছে", font(50), CREAM, W, 900)
    d.text((540, 1460), "শেয়ার করুন, ফলো করুন", font=font(60), fill=GOLD, anchor="ma")
    d.text((540, 1600), "কর্ণধার: পার্থসারথি দাস", font=font(52), fill=GOLD, anchor="ma")
    im.save(path)


def post_image(kind, title, service, path):
    W, H = 1080, 1350
    im = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(im)
    header(d, W)
    y = center(d, 230, title, font(62), RUST, W, 980, 1.35)
    d.ellipse([360, 420, 720, 780], fill="#F0E4CC")
    icon(d, kind, 540, 600, 135)
    center(d, 805, service, font(40, False), NAVY, W, 940, 1.4)
    d.text((540, 960), "বাজার, ওষুধ, খাবার জল, বিল জমা,", font=font(40), fill=RUST, anchor="ma")
    d.text((540, 1022), "ডাক্তার দেখানো ও অন্য দরকারি কাজ", font=font(40), fill=RUST, anchor="ma")
    d.rectangle([0, 1100, W, H], fill=NAVY)
    d.text((540, 1125), "ফোন: 9832899309", font=font(64), fill=WHITE, anchor="ma")
    d.text((540, 1215), "কাজ শুরুর আগে খরচ জানিয়ে দেওয়া হয়", font=font(32, False), fill=CREAM, anchor="ma")
    d.text((540, 1275), "কর্ণধার: পার্থসারথি দাস", font=font(36), fill=GOLD, anchor="ma")
    im.save(path)
