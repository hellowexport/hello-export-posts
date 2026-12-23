"""Hellow Export "import and injection moulding" company-profile post, brand-story style (dark navy).

Only profile facts are used: imports products from China (e-commerce and everyday items), makes
plastic products by injection moulding, wholesale and bulk supply for customers and businesses,
Surat Gujarat. The poster does not say which product is imported and which is made by us. Tiles are
our own catalogue cutouts. No numbers, no prices, no certificates, no capacity or delivery claims.

Usage: python3 -I -B scripts/make_twowork.py <out_dir>
Writes poster.jpg (1080x1350, with phone) and google.jpg (1200x900, no phone number).
"""
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_brand import (BASE, SOFT, WHITE, YEL, card, footer, icon_disc, page, para, pill,  # noqa: E402
                        title)
from make_poster import W, font  # noqa: E402
from make_supply import footer_nophone, gbp  # noqa: E402

# One cutout per category. No lunch box (its cutout carries a sticker with third-party style text).
TILES = [
    "penguin-holder.png",
    "sprouting-jar.png",
    "puzzle-ball-toy.png",
    "kawai-water-bottle.png",
    "jaysuing-super-glue.png",
    "portable-bidet.png",
]


def build(phone=True):
    c = page(1, 1, "WHAT WE DO")
    d = ImageDraw.Draw(c)
    y = title(d, (60, 190), [("Import Bhi,", WHITE), ("Moulding Bhi", YEL)], 960, size=100)
    pill(c, (60, y + 10), "Hellow Export  •  Surat, Gujarat", font("SemiBold", 28),
         (255, 255, 255, 34), WHITE, h=58, outline=(140, 207, 238))

    rows = [
        ("box", "IMPORT", "China se import kiye e-commerce aur everyday items."),
        ("tools", "MANUFACTURE", "Injection moulding se bane plastic products."),
        ("layers", "WHOLESALE", "Customers aur businesses ke liye bulk supply."),
    ]
    top, rh, ch = 520, 148, 136
    for i, (ic, t, tx) in enumerate(rows):
        y0 = top + i * rh
        card(c, (60, y0, 1020, y0 + ch))
        icon_disc(c, 144, y0 + ch // 2, 48, ic)
        d = ImageDraw.Draw(c)
        d.text((230, y0 + 18), t, font=font("ExtraBold", 40), fill=YEL)
        para(d, (230, y0 + 72), tx, font("SemiBold", 28), WHITE, 770, 36)

    tw, th, gap, ty = 150, 112, 12, 976
    for i, fn in enumerate(TILES):
        x0 = 60 + i * (tw + gap)
        ImageDraw.Draw(c).rounded_rectangle([x0, ty, x0 + tw, ty + th], radius=22, fill=WHITE)
        im = Image.open(os.path.join(BASE, "products", "cutouts", fn)).convert("RGBA")
        im = im.crop(im.getchannel("A").getbbox())
        r = min((tw - 22) / im.width, (th - 18) / im.height)
        im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
        c.alpha_composite(im, (x0 + (tw - im.width) // 2, ty + (th - im.height) // 2))

    d = ImageDraw.Draw(c)
    d.text((W // 2, 1118), "Hamari range ki ek jhalak", font=font("SemiBold", 26), fill=SOFT, anchor="ma")
    line = "MOQ aur rate ke liye call karein." if phone else "MOQ aur rate hamse poochhiye."
    d.text((W // 2, 1158), line, font=font("ExtraBold", 40), fill=WHITE, anchor="ma")
    (footer if phone else footer_nophone)(c)
    return c.convert("RGB")


if __name__ == "__main__":
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    build(True).save(os.path.join(outdir, "poster.jpg"), "JPEG", quality=93, optimize=True)
    gbp(build(False)).save(os.path.join(outdir, "google.jpg"), "JPEG", quality=93, optimize=True)
    print("ok")
