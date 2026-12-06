"""Hellow Export brand-story posts (about us, plastic injection moulding steps, how to order).

Dark navy style that matches the Facebook cover (navy, yellow phone pill, white logo card).
1080x1350 JPEG slides for carousels. Only facts the owner has given are used:
import (from China, per the owner's bio), plastic manufacturing / injection moulding,
wholesale and bulk supply, Surat Gujarat, phone number. The moulding steps are the general process.

Usage: python3 -I scripts/make_brand.py <out_dir> <date YYYY-MM-DD> [work]
"work" builds only the owner-photo carousel <date>-work-1..4.jpg (needs posts/<date>-owner-*.jpg).
Otherwise writes <date>-about-1..5.jpg, <date>-mould-1..6.jpg and <date>-order-1.jpg
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_poster import BASE, H, NAVY, SKY, W, font, logo_img, mix, spaced  # noqa: E402
from poster_icons import icon  # noqa: E402

YEL = (255, 201, 40)
WHITE = (255, 255, 255)
SOFT = (200, 225, 244)
DEEP = (7, 26, 50)
MID = (14, 62, 102)
POSTS = os.path.join(BASE, "posts")
CAT = json.load(open(os.path.join(BASE, "catalog.json")))
BRAND = CAT["brand"]
FY = 1226


# ------------------------------------------------------------------ helpers
def dark_bg():
    ys, xs = np.mgrid[0:H, 0:W]
    t = np.clip((xs * 0.35 + ys) / (W * 0.35 + H), 0, 1) ** 1.1
    arr = np.zeros((H, W, 3), np.float32)
    for i in range(3):
        arr[..., i] = DEEP[i] + (MID[i] - DEEP[i]) * t
    img = Image.fromarray(arr.astype(np.uint8)).convert("RGBA")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.ellipse([560, -140, 1260, 560], fill=(40, 130, 200, 46))
    ld.ellipse([-260, 700, 420, 1380], fill=(20, 100, 170, 38))
    lay = lay.filter(ImageFilter.GaussianBlur(60))
    img.alpha_composite(lay)
    return img


def fit_cover(img, w, h, focus=(0.5, 0.5)):
    r = max(w / img.width, h / img.height)
    im = img.resize((max(w, round(img.width * r)), max(h, round(img.height * r))), Image.LANCZOS)
    x = int((im.width - w) * focus[0])
    y = int((im.height - h) * focus[1])
    return im.crop((x, y, x + w, y + h))


def frame(canvas, img, box, radius=34):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    im = fit_cover(img.convert("RGB"), w, h)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius, fill=255)
    sh = Image.new("RGBA", (w + 160, h + 160), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([80, 96, 80 + w, 96 + h], radius, fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(26))
    canvas.alpha_composite(sh, (x0 - 80, y0 - 80))
    canvas.paste(im, (x0, y0), mask)
    ImageDraw.Draw(canvas).rounded_rectangle([x0, y0, x1 - 1, y1 - 1], radius, outline=(255, 255, 255, 120), width=3)


def wrap(text, fnt, maxw):
    out = []
    for para in text.split("\n"):
        line = ""
        for wd in para.split():
            test = (line + " " + wd).strip()
            if fnt.getlength(test) <= maxw:
                line = test
            else:
                out.append(line)
                line = wd
        out.append(line)
    return out


def para(d, xy, text, fnt, fill, maxw, lh, anchor="l"):
    x, y = xy
    for ln in wrap(text, fnt, maxw):
        if anchor == "m":
            d.text((x, y), ln, font=fnt, fill=fill, anchor="ma")
        else:
            d.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def title(d, xy, lines, maxw, size=84, anchor="l"):
    """lines: [(text, colour)] each auto-fitted to maxw. Returns bottom y."""
    x, y = xy
    for text, col in lines:
        s = size
        f = font("ExtraBold", s)
        while f.getlength(text) > maxw and s > 30:
            s -= 2
            f = font("ExtraBold", s)
        d.text((x, y), text, font=f, fill=col, anchor="ma" if anchor == "m" else "la")
        y += int(s * 1.14)
    return y


def pill(canvas, xy, text, fnt, fill, txt, pad=26, h=56, anchor="l", outline=None):
    x, y = xy
    w = int(fnt.getlength(text) + pad * 2)
    if anchor == "m":
        x -= w // 2
    lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=fill, outline=outline, width=2 if outline else 0)
    canvas.alpha_composite(lay)
    ImageDraw.Draw(canvas).text((x + w // 2, y + h // 2 + 1), text, font=fnt, fill=txt, anchor="mm")
    return w


def icon_disc(canvas, cx, cy, r, name, fill=YEL, col=NAVY):
    d = ImageDraw.Draw(canvas)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    ic = icon(name, int(r * 1.15), col)
    canvas.alpha_composite(ic, (int(cx - ic.width / 2), int(cy - ic.height / 2)))


def card(canvas, box, radius=36, alpha=26):
    lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle(box, radius, fill=(255, 255, 255, alpha), outline=(255, 255, 255, 70), width=2)
    canvas.alpha_composite(lay)


def page(idx, total, kicker):
    canvas = dark_bg()
    d = ImageDraw.Draw(canvas)
    logo = logo_img(86)
    cw, ch = logo.width + 52, 116
    d.rounded_rectangle([48, 34, 48 + cw, 34 + ch], radius=28, fill=WHITE)
    canvas.paste(logo, (48 + 26, 34 + (ch - logo.height) // 2))
    spaced(d, (W - 56, 52), kicker, font("SemiBold", 22), SKY, sp=3, anchor="r")
    if total > 1:
        spaced(d, (W - 56, 90), f"{idx:02d} / {total:02d}", font("ExtraBold", 26), YEL, sp=2, anchor="r")
    return canvas


def footer(canvas):
    d = ImageDraw.Draw(canvas)
    bar = Image.new("RGB", (W, H - FY))
    bd = ImageDraw.Draw(bar)
    for yy in range(bar.height):
        bd.line([(0, yy), (W, yy)], fill=mix((5, 20, 40), (9, 38, 68), yy / bar.height))
    canvas.paste(bar, (0, FY))
    d.rectangle([0, FY, W, FY + 5], fill=YEL)
    spaced(d, (60, FY + 18), BRAND["cta_label"], font("SemiBold", 18), SOFT, sp=3)
    f = font("ExtraBold", 42)
    w = int(f.getlength(BRAND["phone"]) + 64)
    d.rounded_rectangle([60, FY + 46, 60 + w, FY + 106], radius=30, fill=YEL)
    d.text((60 + w // 2, FY + 77), BRAND["phone"], font=f, fill=NAVY, anchor="mm")
    spaced(d, (W - 60, FY + 28), BRAND["handle"], font("ExtraBold", 32), WHITE, sp=0, anchor="r")
    pin = icon("pin", 28, SKY)
    fl = font("SemiBold", 24)
    loc = BRAND.get("location", "Surat, Gujarat")
    lw = fl.getlength(loc)
    canvas.alpha_composite(pin, (int(W - 60 - lw - 38), FY + 74))
    d.text((W - 60, FY + 74), loc, font=fl, fill=SOFT, anchor="ra")


def save(canvas, name, outdir):
    path = os.path.join(outdir, name)
    canvas.convert("RGB").save(path, "JPEG", quality=93, optimize=True)
    print(path)


def load(name):
    return Image.open(os.path.join(POSTS, name)).convert("RGB")


# ------------------------------------------------------------------ posts
def about(date, outdir):
    front = load("2026-12-06-factory-3-building-front.jpg")
    side = load("2026-12-06-factory-2-building-side.jpg")
    N = 5

    # 1 cover
    c = page(1, N, "ABOUT US")
    d = ImageDraw.Draw(c)
    y = title(d, (60, 200), [("Welcome to", WHITE), ("Hellow Export", YEL)], 960, size=96)
    pill(c, (60, y + 14), "Import  •  Plastic Manufacturing  •  Wholesale", font("SemiBold", 27), (255, 255, 255, 34), WHITE, h=60, outline=(140, 207, 238))
    frame(c, front, (60, 560, 1020, 1100))
    d.text((W // 2, 1138), "Swipe to know more   →", font=font("SemiBold", 28), fill=SOFT, anchor="ma")
    footer(c)
    save(c, f"{date}-about-1.jpg", outdir)

    # 2 what we do
    c = page(2, N, "ABOUT US")
    d = ImageDraw.Draw(c)
    y = title(d, (60, 190), [("What We Do", WHITE)], 960, size=88)
    d.rectangle([64, y + 2, 64 + 150, y + 10], fill=YEL)
    rows = [
        ("box", "IMPORT", "Imported products from China, including e-commerce and everyday items."),
        ("tools", "MANUFACTURE", "Plastic products made by injection moulding."),
        ("layers", "WHOLESALE", "Bulk supply for businesses. Call for MOQ and rate."),
    ]
    top = 330
    for i, (ic, t, tx) in enumerate(rows):
        y0 = top + i * 295
        card(c, (60, y0, 1020, y0 + 262))
        icon_disc(c, 160, y0 + 131, 66, ic)
        d = ImageDraw.Draw(c)
        d.text((260, y0 + 52), t, font=font("ExtraBold", 48), fill=YEL)
        para(d, (260, y0 + 118), tx, font("SemiBold", 31), WHITE, 720, 42)
    footer(c)
    save(c, f"{date}-about-2.jpg", outdir)

    # 3 who we serve
    c = page(3, N, "ABOUT US")
    d = ImageDraw.Draw(c)
    y = title(d, (60, 190), [("Who We Serve", WHITE)], 960, size=88)
    d.rectangle([64, y + 2, 64 + 150, y + 10], fill=YEL)
    cols = [
        ("smile", "CUSTOMERS", "Everyday products for home, kitchen and bathroom."),
        ("bag", "BUSINESSES", "Wholesale and bulk supply for your shop or business. Call for MOQ and rate."),
    ]
    for i, (ic, t, tx) in enumerate(cols):
        y0 = 330 + i * 450
        card(c, (60, y0, 1020, y0 + 410))
        icon_disc(c, 170, y0 + 120, 76, ic)
        d = ImageDraw.Draw(c)
        d.text((290, y0 + 82), t, font=font("ExtraBold", 54), fill=YEL)
        para(d, (110, y0 + 235), tx, font("SemiBold", 36), WHITE, 860, 50)
    footer(c)
    save(c, f"{date}-about-3.jpg", outdir)

    # 4 products
    c = page(4, N, "ABOUT US")
    d = ImageDraw.Draw(c)
    y = title(d, (60, 190), [("Our Products", WHITE)], 960, size=88)
    d.rectangle([64, y + 2, 64 + 150, y + 10], fill=YEL)
    items = [
        ("penguin-holder.png", "Penguin Holder"),
        ("steel-lunch-box.png", "Steel Lunch Box"),
        ("jaysuing-super-glue.png", "Super Glue"),
        ("portable-bidet.png", "Portable Bidet"),
        ("whale-soap-holder.png", "Whale Soap Holder"),
        ("lotus-soap-dish.png", "Lotus Soap Dish"),
    ]
    cw_, chh = 300, 360
    for i, (fn, label) in enumerate(items):
        x0 = 60 + (i % 3) * (cw_ + 30)
        y0 = 320 + (i // 3) * (chh + 30)
        d.rounded_rectangle([x0, y0, x0 + cw_, y0 + chh], radius=30, fill=WHITE)
        im = Image.open(os.path.join(BASE, "products", "cutouts", fn)).convert("RGBA")
        bb = im.getchannel("A").getbbox()
        im = im.crop(bb)
        r = min(250 / im.width, 250 / im.height)
        im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
        c.alpha_composite(im, (x0 + (cw_ - im.width) // 2, y0 + 22 + (260 - im.height) // 2))
        d = ImageDraw.Draw(c)
        d.text((x0 + cw_ // 2, y0 + chh - 62), label, font=font("Bold", 27), fill=NAVY, anchor="ma")
    d.text((W // 2, 1132), "+ new products every day", font=font("ExtraBold", 32), fill=YEL, anchor="ma")
    footer(c)
    save(c, f"{date}-about-4.jpg", outdir)

    # 5 contact
    c = page(5, N, "ABOUT US")
    d = ImageDraw.Draw(c)
    y = title(d, (W // 2, 200), [("Let's Work", WHITE), ("Together", YEL)], 940, size=100, anchor="m")
    para(d, (W // 2, y + 10), "Bulk order ya enquiry ke liye call karein ya DM karein.", font("SemiBold", 34), SOFT, 900, 46, anchor="m")
    frame(c, side, (60, 600, 1020, 1100))
    d = ImageDraw.Draw(c)
    d.text((W // 2, 1134), "Hellow Export  •  Import  •  Manufacture  •  Wholesale", font=font("SemiBold", 25), fill=SOFT, anchor="ma")
    footer(c)
    save(c, f"{date}-about-5.jpg", outdir)


def mould(date, outdir):
    m = load("2026-12-06-factory-1-machines.jpg")  # 1672x941
    N = 6

    c = page(1, N, "HOW IT'S MADE")
    d = ImageDraw.Draw(c)
    y = title(d, (60, 200), [("Plastic Injection", WHITE), ("Moulding", YEL)], 960, size=100)
    pill(c, (60, y + 14), "Kaise banta hai plastic product?", font("SemiBold", 30), (255, 255, 255, 34), WHITE, h=62, outline=(140, 207, 238))
    frame(c, m, (60, 560, 1020, 1100))
    d = ImageDraw.Draw(c)
    d.text((W // 2, 1138), "4 simple steps   →", font=font("SemiBold", 28), fill=SOFT, anchor="ma")
    footer(c)
    save(c, f"{date}-mould-1.jpg", outdir)

    steps = [
        ("Plastic Granules", "Plastic ke chhote dane (granules) raw material hote hain. Ye alag alag colours mein aate hain.", (0, 581, 640, 941)),
        ("Melt & Inject", "Granules hopper se machine mein jaate hain, garam hokar pighalte hain aur mould mein inject hote hain.", (560, 200, 1200, 560)),
        ("Cool & Eject", "Mould ke andar plastic thanda hokar shape le leta hai, phir product bahar nikalta hai.", (0, 330, 640, 690)),
        ("Finishing & Packing", "Finishing ke baad products crates aur cartons mein pack hote hain.", (1032, 480, 1672, 840)),
    ]
    for i, (t, tx, crop) in enumerate(steps, start=1):
        c = page(i + 1, N, f"STEP {i} OF 4")
        d = ImageDraw.Draw(c)
        d.ellipse([60, 196, 60 + 118, 196 + 118], fill=YEL)
        d.text((60 + 59, 196 + 60), str(i), font=font("ExtraBold", 74), fill=NAVY, anchor="mm")
        s = 66
        f = font("ExtraBold", s)
        while f.getlength(t) > 780 and s > 36:
            s -= 2
            f = font("ExtraBold", s)
        d.text((212, 255), t, font=f, fill=WHITE, anchor="lm")
        img = m.crop(crop).resize((1280, 720), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        frame(c, img, (60, 350, 1020, 950))
        d = ImageDraw.Draw(c)
        para(d, (60, 995), tx, font("SemiBold", 40), WHITE, 960, 56)
        footer(c)
        save(c, f"{date}-mould-{i + 1}.jpg", outdir)

    c = page(6, N, "HOW IT'S MADE")
    d = ImageDraw.Draw(c)
    y = title(d, (W // 2, 200), [("Plastic Products", WHITE), ("Chahiye?", YEL)], 940, size=100, anchor="m")
    para(d, (W // 2, y + 10), "Bulk order ya enquiry ke liye call karein ya DM karein.", font("SemiBold", 34), SOFT, 900, 46, anchor="m")
    frame(c, m.crop((300, 120, 1500, 800)), (60, 600, 1020, 1100))
    d = ImageDraw.Draw(c)
    d.text((W // 2, 1134), "Hellow Export  •  Import  •  Manufacture  •  Wholesale", font=font("SemiBold", 25), fill=SOFT, anchor="ma")
    footer(c)
    save(c, f"{date}-mould-6.jpg", outdir)


def order(date, outdir):
    c = page(1, 1, "HOW TO ORDER")
    d = ImageDraw.Draw(c)
    y = title(d, (60, 190), [("Hamse Order", WHITE), ("Kaise Karein?", YEL)], 960, size=104)
    pill(c, (60, y + 12), "4 simple steps", font("SemiBold", 30), (255, 255, 255, 34), WHITE, h=60, outline=(140, 207, 238))
    steps = [
        ("Call ya DM karein", "Phone par call karein ya Instagram par DM bhejein."),
        ("Product aur quantity batayein", "Aapko kaunsa product aur kitni quantity chahiye."),
        ("Rate aur MOQ confirm karein", "Product ke hisaab se MOQ aur rate batayenge."),
        ("Order confirm karein", "Bulk order confirm karein aur supply paayein."),
    ]
    top, rh = 520, 172
    for i, (t, tx) in enumerate(steps):
        y0 = top + i * rh
        if i < len(steps) - 1:
            for yy in range(y0 + 84, y0 + rh - 4, 14):
                d.line([(116, yy), (116, yy + 7)], fill=(140, 207, 238), width=4)
        d.ellipse([60, y0 + 10, 172, y0 + 122], fill=YEL)
        d.text((116, y0 + 67), str(i + 1), font=font("ExtraBold", 66), fill=NAVY, anchor="mm")
        s = 44
        f = font("ExtraBold", s)
        while f.getlength(t) > 800 and s > 30:
            s -= 2
            f = font("ExtraBold", s)
        d.text((210, y0 + 20), t, font=f, fill=WHITE)
        para(d, (210, y0 + 20 + int(s * 1.35)), tx, font("SemiBold", 32), SOFT, 800, 42)
    footer(c)
    save(c, f"{date}-order-1.jpg", outdir)


def chips(c, items, x0, y0, cols, cw, ch=70, gap=12, size=28):
    """Rounded glass chips with a yellow number disc: items = [(num_or_icon_text, label)]."""
    d = ImageDraw.Draw(c)
    for i, (num, label) in enumerate(items):
        r, col = divmod(i, cols)
        x = x0 + col * (cw + gap)
        y = y0 + r * (ch + gap)
        card(c, [x, y, x + cw, y + ch], radius=ch // 2, alpha=30)
        d = ImageDraw.Draw(c)
        rr = ch // 2 - 8
        d.ellipse([x + 8, y + 8, x + 8 + 2 * rr, y + 8 + 2 * rr], fill=YEL)
        d.text((x + 8 + rr, y + 8 + rr + 1), num, font=font("ExtraBold", 30), fill=NAVY, anchor="mm")
        f = font("SemiBold", size)
        s = size
        while f.getlength(label) > cw - 2 * rr - 40 and s > 20:
            s -= 1
            f = font("SemiBold", s)
        d.text((x + 8 + 2 * rr + 16, y + ch // 2 + 1), label, font=f, fill=WHITE, anchor="lm")


def work(date, outdir):
    """Owner-supplied 'our work' infographics, framed in the brand style (content unchanged)."""
    floor = load("2026-12-06-owner-factory-floor.jpg")
    proc = load("2026-12-06-owner-moulding-process.jpg")
    lunch = load("2026-12-06-owner-lunchbox-parts.jpg")
    N = 4

    # 1 cover
    c = page(1, N, "OUR WORK")
    d = ImageDraw.Draw(c)
    y = title(d, (60, 200), [("Factory Ke Andar", WHITE), ("Hamara Kaam", YEL)], 960, size=100)
    pill(c, (60, y + 14), "Moulding  \u2022  Assembly  \u2022  Packing", font("SemiBold", 28), (255, 255, 255, 34), WHITE, h=60, outline=(140, 207, 238))
    frame(c, floor, (60, 560, 1020, 1100))
    d = ImageDraw.Draw(c)
    d.text((W // 2, 1138), "Swipe karke dekhiye   \u2192", font=font("SemiBold", 28), fill=SOFT, anchor="ma")
    footer(c)
    save(c, f"{date}-work-1.jpg", outdir)

    # 2 process
    c = page(2, N, "OUR WORK")
    d = ImageDraw.Draw(c)
    title(d, (60, 190), [("Injection Moulding", WHITE), ("Process: 6 Steps", YEL)], 960, size=88)
    frame(c, proc, (36, 410, 1044, 977), radius=28)
    chips(c, [("1", "Raw Material"), ("2", "Melting"), ("3", "Injection"),
              ("4", "Cooling"), ("5", "Ejection"), ("6", "Inspection & Packing")],
          36, 1008, 3, 328, ch=70, gap=12, size=27)
    footer(c)
    save(c, f"{date}-work-2.jpg", outdir)

    # 3 lunch box parts
    c = page(3, N, "OUR WORK")
    d = ImageDraw.Draw(c)
    title(d, (60, 190), [("Lunch Box Kaise", WHITE), ("Banta Hai?", YEL)], 960, size=88)
    frame(c, lunch, (36, 410, 1044, 977), radius=28)
    chips(c, [("1", "Lid  \u2022  Transparent"), ("2", "Base  \u2022  Black"),
              ("3", "Clips  \u2022  6 pcs, Yellow"), ("4", "Final  \u2022  Assembled Lunch Box")],
          36, 1008, 2, 498, ch=70, gap=12, size=28)
    footer(c)
    save(c, f"{date}-work-3.jpg", outdir)

    # 4 call to action
    c = page(4, N, "OUR WORK")
    d = ImageDraw.Draw(c)
    y = title(d, (W // 2, 200), [("Plastic Products", WHITE), ("Chahiye?", YEL)], 940, size=100, anchor="m")
    para(d, (W // 2, y + 10), "Bulk order ya enquiry ke liye call karein ya DM karein.", font("SemiBold", 34), SOFT, 900, 46, anchor="m")
    frame(c, floor.crop((600, 200, 1672, 761)), (60, 600, 1020, 1100))
    d = ImageDraw.Draw(c)
    d.text((W // 2, 1134), "Hellow Export  \u2022  Import  \u2022  Manufacture  \u2022  Wholesale", font=font("SemiBold", 25), fill=SOFT, anchor="ma")
    footer(c)
    save(c, f"{date}-work-4.jpg", outdir)


if __name__ == "__main__":
    outdir = sys.argv[1]
    date = sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    if len(sys.argv) > 3 and sys.argv[3] == "work":
        work(date, outdir)
        sys.exit(0)
    about(date, outdir)
    mould(date, outdir)
    order(date, outdir)
