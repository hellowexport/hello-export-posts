"""Hellow Export "who we serve" company-profile post, brand-story style (dark navy).

Only profile facts are used: imports from China, plastic injection moulding, wholesale and bulk
supply, serves customers and businesses, Surat Gujarat. Product tiles are our own catalogue cutouts.

Usage: python3 -I scripts/make_serve.py <out_dir>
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

# No lunch box here: its cutout carries a sticker with third-party style "tested" text.
ITEMS = ["penguin-holder.png", "kawai-water-bottle.png", "whale-soap-holder.png", "lotus-soap-dish.png"]


def build(phone=True):
    c = page(1, 1, "WHO WE SERVE")
    d = ImageDraw.Draw(c)
    y = title(d, (60, 182), [("Hum Kiske Liye", WHITE), ("Kaam Karte Hain?", YEL)], 960, size=100)
    pill(c, (60, y + 8), "Hellow Export  •  Surat, Gujarat", font("SemiBold", 28),
         (255, 255, 255, 34), WHITE, h=58, outline=(140, 207, 238))
    rows = [
        ("smile", "CUSTOMERS", "Ghar, kitchen aur bathroom ke everyday products."),
        ("bag", "SHOPS & BUSINESSES", "Wholesale aur bulk supply. MOQ aur rate ke liye call karein." if phone
         else "Wholesale aur bulk supply. MOQ aur rate hamse poochhiye."),
    ]
    top = 500
    for i, (ic, t, tx) in enumerate(rows):
        y0 = top + i * 212
        card(c, (60, y0, 1020, y0 + 192))
        icon_disc(c, 160, y0 + 96, 58, ic)
        d = ImageDraw.Draw(c)
        d.text((254, y0 + 28), t, font=font("ExtraBold", 44), fill=YEL)
        para(d, (254, y0 + 90), tx, font("SemiBold", 30), WHITE, 730, 40)

    tw, th, gap, ty = 225, 192, 20, 930
    for i, fn in enumerate(ITEMS):
        x0 = 60 + i * (tw + gap)
        ImageDraw.Draw(c).rounded_rectangle([x0, ty, x0 + tw, ty + th], radius=28, fill=WHITE)
        im = Image.open(os.path.join(BASE, "products", "cutouts", fn)).convert("RGBA")
        im = im.crop(im.getchannel("A").getbbox())
        r = min((tw - 30) / im.width, (th - 30) / im.height)
        im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
        c.alpha_composite(im, (x0 + (tw - im.width) // 2, ty + (th - im.height) // 2))

    d = ImageDraw.Draw(c)
    d.text((W // 2, 1148), "Import  •  Injection Moulding  •  Bulk Supply",
           font=font("SemiBold", 30), fill=SOFT, anchor="ma")
    (footer if phone else footer_nophone)(c)
    return c.convert("RGB")


if __name__ == "__main__":
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    build(True).save(os.path.join(outdir, "poster.jpg"), "JPEG", quality=93, optimize=True)
    gbp(build(False)).save(os.path.join(outdir, "google.jpg"), "JPEG", quality=93, optimize=True)
    print("ok")
