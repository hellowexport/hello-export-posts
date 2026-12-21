"""Hellow Export "what is injection moulding" company-profile post, brand-story style (dark navy).

Only profile facts and the general moulding process are used: plastic products made by injection
moulding, wholesale and bulk supply, Surat Gujarat. The drawing is a simple diagram of the general
process, not a picture of any particular machine or factory. No numbers, capacity or product claims.

Usage: python3 -I -B scripts/make_mould_explain.py <out_dir>
Writes poster.jpg (1080x1350, with phone) and google.jpg (1200x900, no phone number).
"""
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_brand import SOFT, WHITE, YEL, card, footer, page, para, pill, title  # noqa: E402
from make_poster import GREY, NAVY, SKY, TEAL, W, font  # noqa: E402
from make_supply import footer_nophone, gbp  # noqa: E402

STEEL = (176, 192, 210)
PALE = (226, 238, 248)
ORANGE = (242, 135, 45)
GRAINS = [(26, 94, 165), (255, 201, 40), (3, 134, 186), (222, 72, 62)]


def diagram(w=960, h=308):
    """Hopper -> heated barrel with screw -> mould -> finished part. Drawn at 3x, then shrunk."""
    k = 3
    im = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def s(*v):
        return [x * k for x in v]

    def rect(box, r=0, fill=None, outline=NAVY, width=4):
        d.rounded_rectangle(s(*box), radius=r * k, fill=fill, outline=outline, width=width * k)

    def poly(pts, fill, outline=NAVY, width=4):
        p = [(x * k, y * k) for x, y in pts]
        d.polygon(p, fill=fill)
        d.line(p + p[:2], fill=outline, width=width * k, joint="curve")

    rect((0, 0, w - 1, h - 1), 34, fill=WHITE, outline=None, width=0)

    # hopper with granules
    poly([(92, 42), (288, 42), (216, 126), (164, 126)], PALE)
    n = 0
    for row, (y, x0, x1) in enumerate(((54, 116, 268), (70, 128, 256), (86, 144, 242), (102, 158, 228))):
        x = x0 + (row % 2) * 6
        while x <= x1:
            d.ellipse(s(x - 7, y - 7, x + 7, y + 7), fill=GRAINS[n % 4])
            x += 17
            n += 1
    rect((170, 124, 210, 156), 0, fill=PALE)

    # drive, barrel, screw, heaters, nozzle
    rect((46, 140, 104, 232), 10, fill=NAVY)
    rect((100, 152, 540, 220), 12, fill=PALE)
    d.line(s(104, 186, 524, 186), fill=STEEL, width=16 * k)
    for x in range(126, 520, 30):
        d.line(s(x, 204, x + 18, 168), fill=NAVY, width=5 * k)
    for x in (236, 330, 424):
        rect((x, 134, x + 62, 152), 5, fill=ORANGE, width=3)
        rect((x, 220, x + 62, 238), 5, fill=ORANGE, width=3)
    poly([(540, 164), (586, 180), (586, 192), (540, 208)], STEEL)

    # mould: two halves, sprue and cavity filled with plastic
    rect((586, 100, 662, 272), 10, fill=STEEL)
    rect((662, 100, 738, 272), 10, fill=STEEL)
    d.line(s(590, 186, 634, 186), fill=ORANGE, width=10 * k)
    poly([(621, 146), (703, 146), (689, 236), (635, 236)], ORANGE, width=3)  # same shape as the part
    rect((613, 132, 711, 150), 8, fill=ORANGE, width=3)
    d.line(s(662, 100, 662, 132), fill=NAVY, width=4 * k)
    d.line(s(662, 236, 662, 272), fill=NAVY, width=4 * k)

    # arrow
    d.line(s(756, 186, 796, 186), fill=NAVY, width=11 * k)
    d.polygon(s(792, 166, 822, 186, 792, 206), fill=NAVY)

    # finished part (a plain tub)
    poly([(842, 146), (924, 146), (910, 236), (856, 236)], TEAL)
    rect((834, 132, 932, 150), 8, fill=TEAL)

    # step numbers
    for num, (cx, cy) in zip("1234", ((322, 62), (188, 258), (662, 60), (883, 92))):
        d.ellipse(s(cx - 25, cy - 25, cx + 25, cy + 25), fill=YEL, outline=NAVY, width=3 * k)
        d.text((cx * k, cy * k), num, font=font("ExtraBold", 30 * k), fill=NAVY, anchor="mm")

    d.text(((w // 2 + 40) * k, 286 * k), "Samjhane ke liye simple diagram",
           font=font("SemiBold", 19 * k), fill=GREY, anchor="mm")
    return im.resize((w, h), Image.LANCZOS)


STEPS = [
    ("Granules", "Plastic ke chhote daane hopper mein daale jaate hain."),
    ("Melt aur Inject", "Daane garam hokar pighalte hain aur mould mein jaate hain."),
    ("Cooling", "Mould ke andar plastic thanda hokar shape leta hai."),
    ("Product Bahar", "Mould khulta hai aur tayyar piece bahar aata hai."),
]


def build(phone=True):
    c = page(1, 1, "PLASTIC MANUFACTURING")
    d = ImageDraw.Draw(c)
    y = title(d, (60, 180), [("Injection Moulding", WHITE), ("Kya Hota Hai?", YEL)], 960, size=102)
    pill(c, (60, y + 8), "Hellow Export  •  Surat, Gujarat", font("SemiBold", 28),
         (255, 255, 255, 34), WHITE, h=56, outline=(140, 207, 238))
    c.alpha_composite(diagram(), (60, 494))

    cw, ch = 473, 150
    for i, (t, tx) in enumerate(STEPS):
        x0 = 60 + (i % 2) * (cw + 14)
        y0 = 812 + (i // 2) * (ch + 10)
        card(c, (x0, y0, x0 + cw, y0 + ch), radius=28)
        d = ImageDraw.Draw(c)
        d.ellipse([x0 + 20, y0 + 20, x0 + 68, y0 + 68], fill=YEL)
        d.text((x0 + 44, y0 + 45), str(i + 1), font=font("ExtraBold", 28), fill=NAVY, anchor="mm")
        d.text((x0 + 84, y0 + 44), t, font=font("ExtraBold", 31), fill=YEL, anchor="lm")
        para(d, (x0 + 22, y0 + 80), tx, font("SemiBold", 23), WHITE, cw - 40, 31)

    d = ImageDraw.Draw(c)
    d.text((W // 2, 1134), "Wholesale aur Bulk Supply", font=font("ExtraBold", 36), fill=WHITE, anchor="ma")
    d.text((W // 2, 1184), "MOQ aur rate ke liye call karein" if phone else "MOQ aur rate hamse poochhiye",
           font=font("SemiBold", 25), fill=SKY if phone else SOFT, anchor="ma")
    (footer if phone else footer_nophone)(c)
    return c.convert("RGB")


if __name__ == "__main__":
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    build(True).save(os.path.join(outdir, "poster.jpg"), "JPEG", quality=93, optimize=True)
    gbp(build(False)).save(os.path.join(outdir, "google.jpg"), "JPEG", quality=93, optimize=True)
    print("ok")
