"""Hellow Export "we supply to <customer>" post, brand-story style (dark navy).

Text only: the customer name is written as plain text, no customer logo is used.
Only facts the owner has given are used: the owner's statement that Hellow Export supplies the
named customer, plus the profile facts used in make_brand.py (import, plastic injection moulding,
wholesale and bulk supply, Surat Gujarat). The poster does NOT say what is supplied.

Usage: python3 -I scripts/make_supply.py <out_dir> <date YYYY-MM-DD> <customer name>
Writes <date>-supply-1.jpg (with phone) and <date>-supply-gbp.jpg (1200x900, no phone number, for Google).
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_brand import (BRAND, FY, SOFT, WHITE, YEL, card, footer, icon_disc, page, para, pill,  # noqa: E402
                        title)
from make_poster import H, NAVY, SKY, W, font, mix, spaced  # noqa: E402
from poster_icons import icon  # noqa: E402


def footer_nophone(canvas):
    d = ImageDraw.Draw(canvas)
    bar = Image.new("RGB", (W, H - FY))
    bd = ImageDraw.Draw(bar)
    for yy in range(bar.height):
        bd.line([(0, yy), (W, yy)], fill=mix((5, 20, 40), (9, 38, 68), yy / bar.height))
    canvas.paste(bar, (0, FY))
    d.rectangle([0, FY, W, FY + 5], fill=YEL)
    spaced(d, (60, FY + 18), "MESSAGE US FOR YOUR BULK ENQUIRY", font("SemiBold", 18), SOFT, sp=3)
    d.text((60, FY + 50), "Hellow Export", font=font("ExtraBold", 52), fill=WHITE)
    pin = icon("pin", 28, SKY)
    fl = font("SemiBold", 28)
    loc = BRAND.get("location", "Surat, Gujarat")
    lw = fl.getlength(loc)
    canvas.alpha_composite(pin, (int(W - 60 - lw - 38), FY + 66))
    d.text((W - 60, FY + 66), loc, font=fl, fill=SOFT, anchor="ra")


def build(customer, phone=True):
    c = page(1, 1, "OUR CUSTOMERS")
    d = ImageDraw.Draw(c)
    y = title(d, (60, 200), [("Hum Supply Karte Hain", WHITE), (customer, YEL)], 960, size=100)
    pill(c, (60, y + 14), "Hellow Export  •  Surat, Gujarat", font("SemiBold", 28),
         (255, 255, 255, 34), WHITE, h=60, outline=(140, 207, 238))
    rows = [
        ("box", "IMPORT", "Imported products from China."),
        ("tools", "MANUFACTURE", "Plastic products made by injection moulding."),
        ("layers", "WHOLESALE", "Bulk supply for businesses. Call for MOQ and rate." if phone
         else "Bulk supply for businesses. Ask us for rates."),
    ]
    top, rh = 560, 172
    for i, (ic, t, tx) in enumerate(rows):
        y0 = top + i * rh
        card(c, (60, y0, 1020, y0 + 150))
        icon_disc(c, 150, y0 + 75, 50, ic)
        d = ImageDraw.Draw(c)
        d.text((230, y0 + 24), t, font=font("ExtraBold", 40), fill=YEL)
        para(d, (230, y0 + 78), tx, font("SemiBold", 28), WHITE, 760, 38)
    d = ImageDraw.Draw(c)
    line = "Bulk requirement? Call or DM us." if phone else "Bulk requirement? Message us."
    d.text((W // 2, 1100), line, font=font("ExtraBold", 40), fill=WHITE, anchor="ma")
    (footer if phone else footer_nophone)(c)
    return c.convert("RGB")


def gbp(poster):
    """1200x900 Google version: poster centred on a plain navy gradient."""
    ys, xs = np.mgrid[0:900, 0:1200]
    t = np.clip((xs * 0.35 + ys) / (1200 * 0.35 + 900), 0, 1)
    arr = np.zeros((900, 1200, 3), np.float32)
    for i, (a, b) in enumerate(zip((7, 26, 50), (14, 62, 102))):
        arr[..., i] = a + (b - a) * t
    bg = Image.fromarray(arr.astype(np.uint8))
    bg.paste(poster.resize((720, 900), Image.LANCZOS), (240, 0))
    return bg


if __name__ == "__main__":
    outdir, date = sys.argv[1], sys.argv[2]
    customer = sys.argv[3]
    os.makedirs(outdir, exist_ok=True)
    build(customer, True).save(os.path.join(outdir, f"{date}-supply-1.jpg"), "JPEG", quality=93, optimize=True)
    gbp(build(customer, False)).save(os.path.join(outdir, f"{date}-supply-gbp.jpg"), "JPEG", quality=93, optimize=True)
    print("ok")
