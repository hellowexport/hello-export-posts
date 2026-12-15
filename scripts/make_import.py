"""Hellow Export "what we import" company-profile post, brand-story style (dark navy).

Only profile facts are used: imports from China (e-commerce and everyday items), wholesale and bulk
supply, customers and businesses, Surat Gujarat. The product tiles are our own catalogue cutouts and
are labelled as a glimpse of the range: the catalog does not say which of them are imported.

Usage: python3 -I scripts/make_import.py <out_dir>
Writes poster.jpg (1080x1350, with phone) and google.jpg (1200x900, no phone number).
"""
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_brand import (BASE, SKY, SOFT, WHITE, YEL, card, footer, icon_disc, page, para, pill,  # noqa: E402
                        title)
from make_poster import W, font, spaced  # noqa: E402
from make_supply import footer_nophone, gbp  # noqa: E402

# Not used: lunch box (sticker with unverified "tested" text), super glue (third-party brand),
# bathroom shelf (faint third-party lettering left on a prop bottle).
ITEMS = ["puzzle-ball-toy.png", "sprouting-jar.png", "portable-bidet.png", "clear-cup-with-bulb.png"]


def build(phone=True):
    c = page(1, 1, "WHAT WE IMPORT")
    d = ImageDraw.Draw(c)
    y = title(d, (60, 182), [("Hum China Se", WHITE), ("Kya Import Karte Hain?", YEL)], 960, size=104)
    pill(c, (60, y + 12), "Hellow Export  •  Surat, Gujarat", font("SemiBold", 28),
         (255, 255, 255, 34), WHITE, h=58, outline=(140, 207, 238))

    cols = [
        ("bag", "E-COMMERCE", "Online bikne wale products."),
        ("box", "EVERYDAY ITEMS", "Roz ke istemal ki cheezein."),
    ]
    top, cw, ch = 500, 470, 306
    for i, (ic, t, tx) in enumerate(cols):
        x0 = 60 + i * (cw + 20)
        card(c, (x0, top, x0 + cw, top + ch))
        icon_disc(c, x0 + cw // 2, top + 82, 56, ic)
        d = ImageDraw.Draw(c)
        d.text((x0 + cw // 2, top + 158), t, font=font("ExtraBold", 40), fill=YEL, anchor="ma")
        para(d, (x0 + cw // 2, top + 222), tx, font("SemiBold", 28), WHITE, cw - 50, 38, anchor="m")

    d = ImageDraw.Draw(c)
    spaced(d, (W // 2, 838), "HAMARI RANGE KI EK JHALAK", font("SemiBold", 22), SKY, sp=4, anchor="m")
    tw, th, gap, ty = 225, 212, 20, 880
    for i, fn in enumerate(ITEMS):
        x0 = 60 + i * (tw + gap)
        ImageDraw.Draw(c).rounded_rectangle([x0, ty, x0 + tw, ty + th], radius=28, fill=WHITE)
        im = Image.open(os.path.join(BASE, "products", "cutouts", fn)).convert("RGBA")
        im = im.crop(im.getchannel("A").getbbox())
        r = min((tw - 26) / im.width, (th - 26) / im.height)
        im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
        c.alpha_composite(im, (x0 + (tw - im.width) // 2, ty + (th - im.height) // 2))

    d = ImageDraw.Draw(c)
    d.text((W // 2, 1122), "Wholesale aur Bulk Supply", font=font("ExtraBold", 40), fill=WHITE, anchor="ma")
    d.text((W // 2, 1176), "MOQ aur rate ke liye call karein" if phone else "MOQ aur rate hamse poochhiye",
           font=font("SemiBold", 27), fill=SOFT, anchor="ma")
    (footer if phone else footer_nophone)(c)
    return c.convert("RGB")


if __name__ == "__main__":
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    build(True).save(os.path.join(outdir, "poster.jpg"), "JPEG", quality=93, optimize=True)
    gbp(build(False)).save(os.path.join(outdir, "google.jpg"), "JPEG", quality=93, optimize=True)
    print("ok")
