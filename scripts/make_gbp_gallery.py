"""Clean product photos (1200x900, white background, no text) for the Google Business Profile photo gallery."""
import os
from PIL import Image, ImageDraw, ImageFilter

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..") + "/"
OUT = REPO + "gbp-gallery/"
os.makedirs(OUT, exist_ok=True)
W, H = 1200, 900


def photo(name, src, crop=None, box=(980, 740), cutout=True):
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    for y in range(H):  # very soft vertical tint so the shot does not look flat
        t = y / H
        c = int(255 - 9 * t)
        d.line([(0, y), (W, y)], fill=(c, c, 255 - int(5 * t)))
    im = Image.open(REPO + src).convert("RGBA")
    if crop:
        im = im.crop(crop)
    if cutout:
        im = im.crop(im.getbbox())
    s = min(box[0] / im.width, box[1] / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    px, py = (W - im.width) // 2, (H - im.height) // 2
    if cutout:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        sh.putalpha(im.getchannel("A").point(lambda v: int(v * 0.28)))
        sh = sh.filter(ImageFilter.GaussianBlur(14))
        img.paste(sh, (px + 8, py + 16), sh)
        img.paste(im, (px, py), im)
    else:
        img.paste(im.convert("RGB"), (px, py))
    img.save(OUT + name, quality=92)


if __name__ == "__main__":
    c = "products/cutouts/"
    photo("gallery-01-steel-lunch-box.jpg", c + "steel-lunch-box.png")
    photo("gallery-02-lotus-soap-dish.jpg", c + "lotus-soap-dish.png", box=(700, 760))
    photo("gallery-03-penguin-toothbrush-holder.jpg", c + "penguin-holder.png")
    photo("gallery-04-whale-soap-holder.jpg", c + "whale-soap-holder.png", box=(640, 780))
    photo("gallery-05-wall-shelf-soap-dish.jpg", c + "bathroom-shelf-soap-dish.png")
    photo("gallery-06-portable-bidet.jpg", c + "portable-bidet.png")
    photo("gallery-07-super-glue.jpg", c + "jaysuing-super-glue.png", box=(620, 780))
    photo("gallery-08-puzzle-ball-toy.jpg", "products/white/puzzle-ball-toy.jpg", crop=(0, 20, 1210, 680), cutout=False, box=(1100, 800))
    photo("gallery-09-clear-cup-squeeze-bulb.jpg", "products/white/clear-cup-with-bulb.jpg", crop=(270, 350, 1380, 1290), cutout=False, box=(900, 800))
    photo("gallery-10-kawai-water-bottle.jpg", "products/edited/square-water-bottle.jpg", crop=(150, 300, 1200, 1380), cutout=False, box=(800, 840))
    print("ok")
