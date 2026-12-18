"""Hellow Export "bathroom range" company-profile post (category roundup, one category), brand-story style (dark navy).

Only catalog facts are used, from the bathroom products in catalog.json:
  penguin toothbrush holder (wall-mounted, colours Black / Blue / Pink),
  whale soap holder (wall mounted, drain holes, colours Teal / Peach / White / Blue),
  lotus dual layer soap dish (dual layer, hollow drainage design).
Photos are our own catalogue cutouts. The wall shelf and soap dish cutout is left out on purpose
(faint lettering on the prop bottles). No numbers, prices, MOQ or capacity claims.

Usage: python3 -I scripts/make_bathroom.py <out_dir>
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
    ("PENGUIN", "Toothbrush holder\nBlack, Blue, Pink", "penguin-holder.png"),
    ("WHALE", "Soap holder\nTeal, Peach, White, Blue", "whale-soap-holder.png"),
    ("LOTUS", "Dual layer soap dish\nDrainage design", "lotus-soap-dish.png"),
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
    d.text((x0 + tw // 2, y0 + ih + 18), label, font=font("ExtraBold", 34), fill=YEL, anchor="ma")
    para(d, (x0 + tw // 2, y0 + ih + 66), sub, font("SemiBold", 23), SOFT, tw - 12, 31, anchor="m")


def build(phone=True):
    c = page(1, 1, "BATHROOM RANGE")
    d = ImageDraw.Draw(c)
    y = title(d, (60, 182), [("Bathroom Ke Liye", WHITE), ("Hamari Range", YEL)], 960, size=104)
    pill(c, (60, y + 12), "Hellow Export  •  Surat, Gujarat", font("SemiBold", 28),
         (255, 255, 255, 34), WHITE, h=58, outline=(140, 207, 238))

    gap, cols = 18, 3
    tw = (960 - gap * (cols - 1)) // cols
    ih, top = 330, 504
    for i, (label, sub, fn) in enumerate(TILES):
        tile(c, 60 + i * (tw + gap), top, tw, ih, label, sub, fn)

    d = ImageDraw.Draw(c)
    pill(c, (W // 2, 990), "Wall mounted  •  Drainage wale designs", font("SemiBold", 28),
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
