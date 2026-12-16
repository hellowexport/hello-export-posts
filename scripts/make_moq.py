"""Hellow Export "bulk supply and how MOQ works" company-profile post, brand-story style (dark navy).

Only profile facts and the general meaning of MOQ are used: wholesale and bulk supply, customers and
businesses, Surat Gujarat. No numbers, no prices, no discount or delivery claims. The poster does not
name any product MOQ: the catalog gives those product by product, so it says "call for MOQ and rate".

Usage: python3 -I scripts/make_moq.py <out_dir>
Writes poster.jpg (1080x1350, with phone) and google.jpg (1200x900, no phone number).
"""
import os
import sys

from PIL import ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_brand import (SOFT, WHITE, YEL, card, footer, icon_disc, page, para, pill,  # noqa: E402
                        title)
from make_poster import W, font  # noqa: E402
from make_supply import footer_nophone, gbp  # noqa: E402


def build(phone=True):
    c = page(1, 1, "BULK SUPPLY & MOQ")
    d = ImageDraw.Draw(c)
    y = title(d, (60, 200), [("Bulk Supply Mein", WHITE), ("MOQ Kya Hota Hai?", YEL)], 960, size=100)
    pill(c, (60, y + 14), "Hellow Export  •  Surat, Gujarat", font("SemiBold", 28),
         (255, 255, 255, 34), WHITE, h=60, outline=(140, 207, 238))
    rows = [
        ("layers", "BULK SUPPLY", "Shops aur businesses ke liye ek saath zyada quantity mein supply."),
        ("box", "MOQ", "Minimum Order Quantity: ek order mein kam se kam kitni quantity leni hoti hai."),
        ("check", "HAR PRODUCT KA ALAG", "Product ke hisaab se MOQ alag ho sakta hai."),
    ]
    top, rh = 560, 172
    for i, (ic, t, tx) in enumerate(rows):
        y0 = top + i * rh
        card(c, (60, y0, 1020, y0 + 150))
        icon_disc(c, 150, y0 + 75, 50, ic)
        d = ImageDraw.Draw(c)
        d.text((230, y0 + 20), t, font=font("ExtraBold", 38), fill=YEL)
        para(d, (230, y0 + 70), tx, font("SemiBold", 27), WHITE, 760, 36)
    d = ImageDraw.Draw(c)
    line = "MOQ aur rate ke liye call karein." if phone else "MOQ aur rate hamse poochhiye."
    d.text((W // 2, 1100), line, font=font("ExtraBold", 40), fill=WHITE, anchor="ma")
    (footer if phone else footer_nophone)(c)
    return c.convert("RGB")


if __name__ == "__main__":
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    build(True).save(os.path.join(outdir, "poster.jpg"), "JPEG", quality=93, optimize=True)
    gbp(build(False)).save(os.path.join(outdir, "google.jpg"), "JPEG", quality=93, optimize=True)
    print("ok")
