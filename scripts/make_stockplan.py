"""Hellow Export "year-end stock planning" company-profile post, brand-story style (dark navy).

Only profile facts and general buying steps are used: wholesale and bulk supply for shops and
businesses, the six product categories we already show (bathroom, kitchen, toys, drinkware, hardware,
personal care), MOQ differs by product, Surat Gujarat. No numbers, no prices, no discount, stock or
delivery claims. Tiles are our own catalogue cutouts. The poster does not name any product MOQ.

Usage: python3 -I scripts/make_stockplan.py <out_dir>
Writes poster.jpg (1080x1350, with phone) and google.jpg (1200x900, no phone number).
"""
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_brand import (BASE, NAVY, SOFT, WHITE, YEL, card, footer, page, para, pill,  # noqa: E402
                        title)
from make_poster import W, font  # noqa: E402
from make_supply import footer_nophone, gbp  # noqa: E402

# One cutout per category. No lunch box (its cutout carries a sticker with third-party style text).
TILES = [
    ("penguin-holder.png", "Bathroom"),
    ("sprouting-jar.png", "Kitchen"),
    ("puzzle-ball-toy.png", "Toys"),
    ("kawai-water-bottle.png", "Drinkware"),
    ("jaysuing-super-glue.png", "Hardware"),
    ("portable-bidet.png", "Personal care"),
]


def num_disc(canvas, cx, cy, r, n):
    d = ImageDraw.Draw(canvas)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=YEL)
    d.text((cx, cy + 2), str(n), font=font("ExtraBold", int(r * 1.25)), fill=NAVY, anchor="mm")


def build(phone=True):
    c = page(1, 1, "STOCK PLANNING")
    d = ImageDraw.Draw(c)
    y = title(d, (60, 190), [("Naye Saal Ka Stock", WHITE), ("Plan Kar Rahe Hain?", YEL)], 960, size=100)
    pill(c, (60, y + 10), "Hellow Export  •  Surat, Gujarat", font("SemiBold", 28),
         (255, 255, 255, 34), WHITE, h=58, outline=(140, 207, 238))

    rows = [
        ("CATEGORY CHUNEIN", "Bathroom, kitchen, toys, drinkware,\nhardware ya personal care."),
        ("MOQ POOCHEIN", "Har product ka MOQ alag ho sakta hai."),
        ("RATE PAR BAAT KAREIN", "Shops aur businesses ke liye wholesale aur bulk supply."),
    ]
    top, rh, ch = 514, 150, 138
    for i, (t, tx) in enumerate(rows):
        y0 = top + i * rh
        card(c, (60, y0, 1020, y0 + ch))
        num_disc(c, 138, y0 + ch // 2, 44, i + 1)
        d = ImageDraw.Draw(c)
        d.text((212, y0 + 14), t, font=font("ExtraBold", 36), fill=YEL)
        para(d, (212, y0 + 62), tx, font("SemiBold", 27), WHITE, 780, 34)

    tw, th, gap, ty = 150, 112, 12, 976
    for i, (fn, label) in enumerate(TILES):
        x0 = 60 + i * (tw + gap)
        ImageDraw.Draw(c).rounded_rectangle([x0, ty, x0 + tw, ty + th], radius=22, fill=WHITE)
        im = Image.open(os.path.join(BASE, "products", "cutouts", fn)).convert("RGBA")
        im = im.crop(im.getchannel("A").getbbox())
        r = min((tw - 22) / im.width, (th - 18) / im.height)
        im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
        c.alpha_composite(im, (x0 + (tw - im.width) // 2, ty + (th - im.height) // 2))
        ImageDraw.Draw(c).text((x0 + tw // 2, ty + th + 10), label, font=font("SemiBold", 21),
                               fill=SOFT, anchor="ma")

    d = ImageDraw.Draw(c)
    line = "MOQ aur rate ke liye call karein." if phone else "MOQ aur rate hamse poochhiye."
    d.text((W // 2, 1152), line, font=font("ExtraBold", 40), fill=WHITE, anchor="ma")
    (footer if phone else footer_nophone)(c)
    return c.convert("RGB")


if __name__ == "__main__":
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    build(True).save(os.path.join(outdir, "poster.jpg"), "JPEG", quality=93, optimize=True)
    gbp(build(False)).save(os.path.join(outdir, "google.jpg"), "JPEG", quality=93, optimize=True)
    print("ok")
