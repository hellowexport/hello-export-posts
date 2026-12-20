"""Hellow Export "toys, hardware and personal care range" company-profile post (category roundup), brand-story style (dark navy).

Only catalog facts are used:
  puzzle ball toy: interlocking coloured plastic parts, three colour combinations (Yellow/Red, Green/Blue, Blue/Green),
  Jaysuing Universal Super Glue: small squeeze bottle with a pointed nozzle, packed in a green and white box,
  Portable Bidet 500 ML: teal ribbed body, long white nozzle, spare nozzle cap and grey drawstring pouch.
Photos are our own catalogue cutouts. No numbers beyond what is printed on the pack, no prices, MOQ,
material, safety or capacity claims.

Usage: python3 -I scripts/make_toys_hardware.py <out_dir>
Writes poster.jpg (1080x1350, with phone) and google.jpg (1200x900, no phone number).
"""
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_brand import SOFT, WHITE, YEL, footer, page, para, pill, title  # noqa: E402
from make_poster import BASE, W, font  # noqa: E402
from make_supply import footer_nophone, gbp  # noqa: E402

# (label, description lines, cutout file)
TILES = [
    ("PUZZLE BALL", "Interlocking parts\n3 colour combos", "puzzle-ball-toy.png"),
    ("SUPER GLUE", "Squeeze bottle\nPointed nozzle", "jaysuing-super-glue.png"),
    ("PORTABLE BIDET", "500 ML, ribbed body\nNozzle cap, pouch", "portable-bidet.png"),
]


def tile(c, x0, y0, tw, ih, label, sub, fn):
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([x0, y0, x0 + tw, y0 + ih], radius=28, fill=WHITE)
    im = Image.open(os.path.join(BASE, "products", "cutouts", fn)).convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    r = min((tw - 34) / im.width, (ih - 34) / im.height)
    im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
    c.alpha_composite(im, (x0 + (tw - im.width) // 2, y0 + (ih - im.height) // 2))
    d = ImageDraw.Draw(c)
    d.text((x0 + tw // 2, y0 + ih + 18), label, font=font("ExtraBold", 30), fill=YEL, anchor="ma")
    para(d, (x0 + tw // 2, y0 + ih + 66), sub, font("SemiBold", 23), SOFT, tw - 12, 31, anchor="m")


def build(phone=True):
    c = page(1, 1, "TOYS, HARDWARE & CARE")
    d = ImageDraw.Draw(c)
    y = title(d, (60, 182), [("Toys, Hardware", WHITE), ("Aur Personal Care", YEL)], 960, size=104)
    pill(c, (60, y + 12), "Hellow Export  •  Surat, Gujarat", font("SemiBold", 28),
         (255, 255, 255, 34), WHITE, h=58, outline=(140, 207, 238))

    gap, cols = 18, 3
    tw = (960 - gap * (cols - 1)) // cols
    ih, top = 330, 504
    for i, (label, sub, fn) in enumerate(TILES):
        tile(c, 60 + i * (tw + gap), top, tw, ih, label, sub, fn)

    d = ImageDraw.Draw(c)
    pill(c, (W // 2, 990), "Toys  •  Hardware  •  Personal care", font("SemiBold", 28),
         (255, 255, 255, 34), WHITE, h=58, anchor="m", outline=(140, 207, 238))
    d.text((W // 2, 1096), "Wholesale aur Bulk Supply", font=font("ExtraBold", 40), fill=WHITE, anchor="ma")
    d.text((W // 2, 1152), "MOQ aur rate ke liye call karein" if phone else "MOQ aur rate hamse poochhiye",
           font=font("SemiBold", 27), fill=SOFT, anchor="ma")
    (footer if phone else footer_nophone)(c)
    return c.convert("RGB")


if __name__ == "__main__":
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    build(True).save(os.path.join(outdir, "poster.jpg"), "JPEG", quality=93, optimize=True)
    gbp(build(False)).save(os.path.join(outdir, "google.jpg"), "JPEG", quality=93, optimize=True)
    print("ok")
