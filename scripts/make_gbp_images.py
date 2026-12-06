"""Hellow Export Google Business Profile post images (1200x900, 4:3). No phone number in the image (Google policy)."""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..") + "/"
OUT = REPO + "gbp/"
os.makedirs(OUT, exist_ok=True)
W, H = 1200, 900
NAVY = (14, 42, 71); NAVY2 = (10, 72, 112); SKY = (140, 207, 238); YEL = (255, 200, 40)
FD = "/usr/share/fonts/opentype/inter/Inter-"
def F(w, s): return ImageFont.truetype(FD + w + ".otf", s)
def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
LOGO = Image.open(REPO + "brand/hellow-export-logo.jpg").convert("RGB")


def card(name, src, title, sub, white_bg=False, crop=None, box=(1040, 560)):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=mix((246, 250, 253), (214, 232, 244), y / H))
    im = Image.open(REPO + src).convert("RGBA")
    if crop:
        im = im.crop(crop)
    if white_bg:  # make near-white background transparent-ish by multiply onto the light card
        rgb = im.convert("RGB")
        bg = Image.new("RGB", rgb.size, (255, 255, 255))
        im = rgb
    else:
        im = im.crop(im.getbbox())
    s = min(box[0] / im.width, box[1] / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    px, py = (W - im.width) // 2, 40 + (box[1] - im.height) // 2 + 20
    if not white_bg:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        sh.putalpha(im.getchannel("A").point(lambda v: int(v * 0.30)))
        sh = sh.filter(ImageFilter.GaussianBlur(12))
        img.paste(sh, (px + 8, py + 14), sh)
        img.paste(im, (px, py), im)
    else:
        from PIL import ImageChops
        img.paste(im.convert("RGB"), (px, py))
    # bottom navy band
    bh = 200
    band = Image.new("RGB", (W, bh))
    bd = ImageDraw.Draw(band)
    for x in range(W):
        bd.line([(x, 0), (x, bh)], fill=mix(NAVY2, NAVY, x / W))
    img.paste(band, (0, H - bh))
    d = ImageDraw.Draw(img)
    lh = 150
    lg = LOGO.resize((int(LOGO.width * lh / LOGO.height), lh), Image.LANCZOS)
    d.rounded_rectangle([40, H - bh + 25, 40 + lg.width + 20, H - bh + 25 + lh + 0], radius=18, fill=(255, 255, 255))
    img.paste(lg, (50, H - bh + 25))
    tx = 40 + lg.width + 60
    d.text((tx, H - bh + 38), title, font=F("ExtraBold", 50), fill=(255, 255, 255))
    d.text((tx, H - bh + 106), sub, font=F("Bold", 32), fill=YEL)
    d.text((tx, H - bh + 152), "Hellow Export  •  Surat, Gujarat", font=F("SemiBold", 26), fill=SKY)
    img.save(OUT + name, quality=90)


if __name__ == "__main__":
    c = "products/cutouts/"
    card("gbp-01-steel-lunch-box.jpg", c + "steel-lunch-box.png", "Steel Tray Lunch Box", "3 Compartments • Clip Lock")
    card("gbp-02-lotus-soap-dish.jpg", c + "lotus-soap-dish.png", "Lotus Dual Layer Soap Dish", "Keep Your Soap Dry & Tidy", box=(900, 560))
    card("gbp-03-penguin-toothbrush-holder.jpg", c + "penguin-holder.png", "Penguin Toothbrush Holder", "Neat Bathroom Organizer")
    card("gbp-04-whale-soap-holder.jpg", c + "whale-soap-holder.png", "Whale Soap Holder", "Wall Mounted • Drain Holes", box=(800, 560))
    card("gbp-05-wall-shelf-soap-dish.jpg", c + "bathroom-shelf-soap-dish.png", "Bathroom Wall Shelf & Soap Dish", "Neat, Clean & Organised")
    card("gbp-06-portable-bidet.jpg", c + "portable-bidet.png", "Portable Bidet 500 ML", "Two Nozzles • Travel Pouch")
    card("gbp-07-super-glue.jpg", c + "jaysuing-super-glue.png", "Jaysuing Universal Super Glue", "Multipurpose Adhesive", box=(700, 560))
    card("gbp-08-puzzle-ball-toy.jpg", "products/white/puzzle-ball-toy.jpg", "Colourful Puzzle Ball Toy", "Kids Toy • 3 Colour Combos",
         white_bg=True, crop=(0, 20, 1210, 680))
    card("gbp-09-clear-cup-squeeze-bulb.jpg", "products/white/clear-cup-with-bulb.jpg", "Clear Cup with Squeeze Bulb", "Clear Body • Soft Rim",
         white_bg=True, crop=(270, 350, 1380, 1290))
    print("ok")
