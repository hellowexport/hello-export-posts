"""Hellow Export "category roundup" company-profile post, brand-story style (dark navy).

Only catalog facts are used: the categories in catalog.json (bathroom, kitchen, toys, drinkware,
hardware, personal care) and one or two product names for each. Photos are our own catalogue cutouts.
Skipped on purpose: lunch box (sticker with unverified "tested" text), super glue (third-party brand
printed on bottle and box, so Hardware gets an icon tile instead), bathroom shelf (faint lettering
on a prop bottle). No numbers, prices, MOQ or capacity claims.

Usage: python3 -I scripts/make_range.py <out_dir>
Writes poster.jpg (1080x1350, with phone) and google.jpg (1200x900, no phone number).
"""
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_brand import SOFT, WHITE, YEL, footer, icon_disc, page, para, pill, title  # noqa: E402
from make_poster import BASE, NAVY, W, font  # noqa: E402
from make_supply import footer_nophone, gbp  # noqa: E402

# (label, products line, cutout file or None for an icon tile)
TILES = [
    ("BATHROOM", "Soap dish,\ntoothbrush holder", "penguin-holder.png"),
    ("KITCHEN", "Lunch box, sprouting jar", "sprouting-jar.png"),
    ("TOYS", "Puzzle ball toy", "puzzle-ball-toy.png"),
    ("DRINKWARE", "Water bottle", "kawai-water-bottle.png"),
    ("HARDWARE", "Super glue", None),
    ("PERSONAL CARE", "Portable bidet", "portable-bidet.png"),
]


def tile(c, x0, y0, tw, ih, label, sub, fn):
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([x0, y0, x0 + tw, y0 + ih], radius=28, fill=WHITE)
    if fn:
        im = Image.open(os.path.join(BASE, "products", "cutouts", fn)).convert("RGBA")
        im = im.crop(im.getchannel("A").getbbox())
        r = min((tw - 30) / im.width, (ih - 26) / im.height)
        im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
        c.alpha_composite(im, (x0 + (tw - im.width) // 2, y0 + (ih - im.height) // 2))
    else:
        icon_disc(c, x0 + tw // 2, y0 + ih // 2, 62, "tools", fill=NAVY, col=YEL)
    d = ImageDraw.Draw(c)
    d.text((x0 + tw // 2, y0 + ih + 14), label, font=font("ExtraBold", 31), fill=YEL, anchor="ma")
    para(d, (x0 + tw // 2, y0 + ih + 56), sub, font("SemiBold", 22), SOFT, tw - 20, 28, anchor="m")


def build(phone=True):
    c = page(1, 1, "OUR RANGE")
    d = ImageDraw.Draw(c)
    y = title(d, (60, 182), [("Hamari Range Mein", WHITE), ("Kya Kya Milta Hai?", YEL)], 960, size=104)
    pill(c, (60, y + 12), "Hellow Export  •  Surat, Gujarat", font("SemiBold", 28),
         (255, 255, 255, 34), WHITE, h=58, outline=(140, 207, 238))

    gap, cols = 18, 3
    tw = (960 - gap * (cols - 1)) // cols
    ih, rowh, top = 172, 298, 504
    for i, (label, sub, fn) in enumerate(TILES):
        x0 = 60 + (i % cols) * (tw + gap)
        y0 = top + (i // cols) * rowh
        tile(c, x0, y0, tw, ih, label, sub, fn)

    d = ImageDraw.Draw(c)
    d.text((W // 2, 1104), "Wholesale aur Bulk Supply", font=font("ExtraBold", 40), fill=WHITE, anchor="ma")
    d.text((W // 2, 1160), "MOQ aur rate ke liye call karein" if phone else "MOQ aur rate hamse poochhiye",
           font=font("SemiBold", 27), fill=SOFT, anchor="ma")
    (footer if phone else footer_nophone)(c)
    return c.convert("RGB")


if __name__ == "__main__":
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    build(True).save(os.path.join(outdir, "poster.jpg"), "JPEG", quality=93, optimize=True)
    gbp(build(False)).save(os.path.join(outdir, "google.jpg"), "JPEG", quality=93, optimize=True)
    print("ok")
