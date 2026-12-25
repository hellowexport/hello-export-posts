"""Hellow Export Christmas and New Year greeting post, brand-story style (dark navy).

Only profile facts are used: import, plastic injection moulding, wholesale and bulk supply for
customers and businesses, Surat Gujarat. The decoration (snowflakes and sparkles) is drawn in code.
No numbers, no prices, no certificates, no capacity or delivery claims, no customer names.

Usage: python3 -I -B scripts/make_greeting.py <out_dir>
Writes poster.jpg (1080x1350, with phone) and google.jpg (1200x900, no phone number).
"""
import math
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_brand import (NAVY, SOFT, WHITE, YEL, card, footer, icon_disc, page, para, pill,  # noqa: E402
                        title)
from make_poster import H, W, font  # noqa: E402
from make_supply import footer_nophone, gbp  # noqa: E402


def snowflake(layer, cx, cy, r, col, width=4):
    d = ImageDraw.Draw(layer)
    for k in range(6):
        a = math.radians(60 * k)
        ex, ey = cx + r * math.cos(a), cy + r * math.sin(a)
        d.line([(cx, cy), (ex, ey)], fill=col, width=width)
        for t in (0.55, 0.8):
            bx, by = cx + r * t * math.cos(a), cy + r * t * math.sin(a)
            for s in (-1, 1):
                b = a + s * math.radians(40)
                d.line([(bx, by), (bx + r * 0.22 * math.cos(b), by + r * 0.22 * math.sin(b))], fill=col, width=width)


def sparkle(layer, cx, cy, r, col):
    d = ImageDraw.Draw(layer)
    pts = []
    for k in range(8):
        a = math.radians(45 * k - 90)
        rr = r if k % 2 == 0 else r * 0.22
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=col)


def decorate(canvas):
    """Snowflakes and sparkles kept in the margins, clear of the text blocks."""
    lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    flakes = [(992, 300, 34), (800, 500, 30), (110, 1180, 26), (975, 1178, 26), (560, 1186, 18)]
    for x, y, r in flakes:
        snowflake(lay, x, y, r, (255, 255, 255, 120), width=3)
    for x, y, r in [(992, 206, 20), (640, 504, 14), (250, 1186, 14), (800, 1190, 12), (40, 880, 11)]:
        sparkle(lay, x, y, r, (255, 201, 40, 235))
    canvas.alpha_composite(lay)


def build(phone=True):
    c = page(1, 1, "SEASON'S GREETINGS")
    decorate(c)
    d = ImageDraw.Draw(c)
    y = title(d, (60, 190), [("Merry Christmas", WHITE), ("& Happy New Year", YEL)], 900, size=96)
    pill(c, (60, y + 10), "Hellow Export  •  Surat, Gujarat", font("SemiBold", 28),
         (255, 255, 255, 34), WHITE, h=58, outline=(140, 207, 238))

    top, bot = 560, 860
    card(c, (60, top, 1020, bot))
    d = ImageDraw.Draw(c)
    d.text((W // 2, top + 34), "Aap sabko dher saari shubhkamnayein", font=font("ExtraBold", 44),
           fill=YEL, anchor="ma")
    para(d, (W // 2, top + 112),
         "Hellow Export ki team ki taraf se\nChristmas aur Naye Saal ki badhai.\n"
         "Aapke bharose ke liye shukriya.",
         font("SemiBold", 35), WHITE, 860, 50, anchor="m")

    tags = [("box", "IMPORT"), ("tools", "MANUFACTURE"), ("layers", "WHOLESALE")]
    tf = font("ExtraBold", 28)
    widths = [int(98 + tf.getlength(t) + 28) for _, t in tags]
    gap = (960 - sum(widths)) // 2
    ty, x0 = 896, 60
    for (ic, t), cw in zip(tags, widths):
        card(c, (x0, ty, x0 + cw, ty + 104), radius=52)
        icon_disc(c, x0 + 54, ty + 52, 35, ic)
        ImageDraw.Draw(c).text((x0 + 98, ty + 52), t, font=tf, fill=WHITE, anchor="lm")
        x0 += cw + gap

    d = ImageDraw.Draw(c)
    line = "Naye saal ki bulk requirement? Call ya DM karein." if phone else \
        "Naye saal ki bulk requirement? Message karein."
    d.text((W // 2, 1050), line, font=font("ExtraBold", 38), fill=WHITE, anchor="ma")
    (footer if phone else footer_nophone)(c)
    return c.convert("RGB")


if __name__ == "__main__":
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    build(True).save(os.path.join(outdir, "poster.jpg"), "JPEG", quality=93, optimize=True)
    gbp(build(False)).save(os.path.join(outdir, "google.jpg"), "JPEG", quality=93, optimize=True)
    print("ok")
