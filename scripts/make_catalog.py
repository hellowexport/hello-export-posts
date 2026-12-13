"""Hellow Export "catalogue" poster (design C, chosen by the owner on 2026-12-13). 1080x1350 JPEG.

Usage: python3 -I scripts/make_catalog.py <out_dir> <date YYYY-MM-DD> [product-id ...]
Writes <date>-c-<product-id>.jpg. All wording below comes from catalog.json facts;
claims the owner has not confirmed (BPA free, food grade, leak proof, waterproof) are left out.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_poster import BASE, font, logo_img  # noqa: E402
from poster_icons import icon  # noqa: E402

W, H = 1080, 1350
WHITE = (255, 255, 255)
PAPER, INK, GREY = (244, 240, 232), (24, 30, 40), (88, 96, 108)
YEL = (255, 201, 40)
PHONE = json.load(open(os.path.join(BASE, "catalog.json"), encoding="utf-8"))["brand"]["phone"]
BOLD = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
CTA = "Wholesale rate ke liye call"


def P(cut, tint, accent, title, chip, side, cells, cta=CTA):
    return dict(cut=cut, tint=tint, accent=accent, title=title, chip=chip, side=side, cells=cells, cta=cta)


ITEMS = {
    "kawai-water-bottle": P("kawai-water-bottle", (246, 214, 224), (184, 50, 98), ("Kawai Water", "Bottle"),
        "MOQ 2 CTN", "Black  •  White  •  Pink",
        [("grid", "Square design", "Alag sa square shape"), ("check", "Screw cap", "Ghuma kar band karein"),
         ("layers", "Window sleeve", "Clear windows wala sleeve"), ("sparkle", "3 colours", "Black, White, Pink")],
        cta="MOQ 2 CTN, rate ke liye call"),
    "penguin-toothbrush-holder": P("penguin-holder", (196, 224, 219), (13, 110, 110), ("Penguin Toothbrush", "Holder"),
        "3 COLOURS", "Black  •  Blue  •  Pink",
        [("drain", "Self-draining", "Paani neeche nikal jata hai"), ("tools", "No drilling", "Adhesive se chipak jata hai"),
         ("grid", "Multi-purpose", "Brush, paste, comb"), ("heart", "Cute design", "Penguin shape")]),
    "steel-lunch-box": P("steel-lunch-box", (208, 220, 242), (30, 70, 150), ("Steel Lunch", "Box"),
        "3 COMPARTMENT", "Navy blue body",
        [("cutlery", "Steel tray", "Andar steel ka food tray"), ("grid", "3 compartment", "Khana alag-alag rahe"),
         ("shield", "Clip locks", "Yellow clips wala lid"), ("sparkle", "Clear lid", "Andar saaf dikhta hai")]),
    "jaysuing-super-glue": P("jaysuing-super-glue", (208, 232, 212), (22, 120, 55), ("Jaysuing", "Super Glue"),
        "20 g", "Strong & durable",
        [("bolt", "Fast adhesion", "Jaldi chipakta hai"), ("check", "Multipurpose", "Kai cheezon par kaam"),
         ("drop", "Clear finish", "Transparent finish"), ("layers", "Many surfaces", "Ceramic, metal, glass, plastic")]),
    "portable-bidet": P("portable-bidet", (200, 232, 226), (12, 122, 104), ("Portable", "Bidet"),
        "500 ML", "Personal hygiene care",
        [("drop", "500 ML", "Travel aur daily use"), ("sparkle", "Spare nozzle", "Extra nozzle cap saath mein"),
         ("bag", "Travel pouch", "Grey drawstring pouch"), ("grid", "Ribbed body", "Teal colour body")]),
    "whale-soap-holder": P("whale-soap-holder", (203, 228, 244), (22, 108, 155), ("Whale Soap", "Holder"),
        "4 COLOURS", "Teal  •  Peach  •  White  •  Blue",
        [("layers", "Wall mounted", "Basin ki jagah bachti hai"), ("drain", "Drain holes", "Paani nikal jata hai"),
         ("heart", "Whale design", "Bathroom ko fun look"), ("sparkle", "Wavy tray", "Wavy edge wali tray")]),
    "bathroom-shelf-soap-dish": P("bathroom-shelf-soap-dish", (212, 222, 244), (50, 84, 165), ("Wall Shelf &", "Soap Dish"),
        "BATHROOM", "Bottles sirf sample",
        [("layers", "Wall racks", "Bottles rakhne ke liye"), ("drain", "Slotted base", "Paani neeche nikal jata hai"),
         ("tools", "Adhesive pad", "Soap dish ke peeche"), ("sparkle", "White finish", "Simple aur saaf look")]),
    "lotus-soap-dish": P("lotus-soap-dish", (228, 216, 243), (108, 66, 170), ("Lotus Soap", "Dish"),
        "DUAL LAYER", "Purple lotus design",
        [("layers", "Dual layer", "Soap aur sponge dono"), ("drain", "Drainage", "Hollow design, paani nikle"),
         ("tools", "No drilling", "Adhesive backing"), ("heart", "Lotus design", "Modern phool jaisa look")]),
    "puzzle-ball-toy": P("puzzle-ball-toy", (250, 219, 212), (184, 52, 38), ("Colourful Puzzle", "Ball"),
        "3 COMBOS", "Toy aur gift shops ke liye",
        [("grid", "Interlocking", "Parts jud kar ball bante hain"), ("sparkle", "Metal-look disc", "Upar shiny disc"),
         ("layers", "Yellow / Red", "Pehla colour combo"), ("layers", "Green / Blue", "Aur Blue / Green bhi")]),
    "clear-cup-with-bulb": P("clear-cup-with-bulb", (206, 232, 236), (36, 108, 120), ("Clear Cup with", "Squeeze Bulb"),
        "SIDE BULB", "",
        [("sparkle", "Clear body", "Andar saaf dikhta hai"), ("layers", "Silicone rim", "Light-blue rim upar"),
         ("drop", "Squeeze bulb", "Side mein laga hua"), ("box", "Bulk supply", "MOQ ke liye call karein")]),
    "sprouting-jar": P("sprouting-jar", (216, 238, 205), (46, 122, 40), ("Sprouting", "Jar"),
        "GLASS JAR", "Ghar par sprouts",
        [("grid", "Wide mouth", "Chaude muh wala jar"), ("drain", "Strainer lid", "Green jaali wala dhakkan"),
         ("layers", "Lid stand", "Paani achhe se drain ho"), ("check", "Simple to use", "Use karna aasaan")]),
}


def poppins(size):
    return ImageFont.truetype(BOLD, size)


def fit(text, make, size, maxw):
    while make(size).getlength(text) > maxw and size > 14:
        size -= 1
    return make(size)


def drop_shadow(canvas, im, x, y, alpha=90, blur=20, dy=18):
    a = im.getchannel("A").point(lambda v: v * alpha // 255)
    pad = blur * 3
    m = Image.new("L", (im.width + 2 * pad, im.height + 2 * pad), 0)
    m.paste(a, (pad, pad))
    m = m.filter(ImageFilter.GaussianBlur(blur))
    canvas.paste((0, 0, 0), (x - pad, y - pad + dy), m)
    canvas.alpha_composite(im, (x, y))


def build(item):
    c = Image.new("RGBA", (W, H), PAPER + (255,))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([40, 40, 1040, 700], radius=36, fill=item["tint"])

    im = Image.open(os.path.join(BASE, "products", "cutouts", item["cut"] + ".png")).convert("RGBA")
    im = im.crop(im.getbbox())
    s = min(660 / im.width, 500 / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    drop_shadow(c, im, (W - im.width) // 2, 675 - im.height)

    lg = logo_img(92)
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([68, 68, 68 + lg.width + 36, 68 + 120], radius=26, fill=WHITE)
    c.paste(lg, (86, 82))
    d = ImageDraw.Draw(c)
    chip_font = font("Bold", 26)
    cw = int(chip_font.getlength(item["chip"])) + 54
    d.rounded_rectangle([1012 - cw, 76, 1012, 130], radius=27, fill=INK)
    d.text((1012 - cw // 2, 103), item["chip"], font=chip_font, fill=WHITE, anchor="mm")

    one, two = item["title"]
    d.text((44, 728), one, font=fit(one, poppins, 78, 992), fill=INK)
    f2 = fit(two, poppins, 78, 992)
    d.text((44, 820), two, font=f2, fill=item["accent"])
    if item["side"]:
        room = 1036 - (44 + f2.getlength(two) + 30)
        d.text((1036, 870), item["side"], font=fit(item["side"], lambda n: font("SemiBold", n), 30, room),
               fill=INK, anchor="rm")

    for i, (ic, t, sub) in enumerate(item["cells"]):
        x, y = 40 + (i % 2) * 508, 945 + (i // 2) * 128
        d.rounded_rectangle([x, y, x + 492, y + 112], radius=22, fill=WHITE)
        d.ellipse([x + 18, y + 22, x + 86, y + 90], fill=item["accent"])
        c.alpha_composite(icon(ic, 40, WHITE), (x + 32, y + 36))
        d = ImageDraw.Draw(c)
        d.text((x + 104, y + 20), t, font=fit(t, poppins, 30, 372), fill=INK)
        d.text((x + 104, y + 66), sub, font=fit(sub, lambda n: font("Medium", n), 22, 372), fill=GREY)

    d.rounded_rectangle([40, 1216, 1040, 1310], radius=47, fill=INK)
    d.text((86, 1263), item["cta"], font=font("SemiBold", 30), fill=WHITE, anchor="lm")
    d.text((994, 1263), PHONE, font=font("ExtraBold", 40), fill=YEL, anchor="rm")
    return c.convert("RGB")


if __name__ == "__main__":
    outdir, date = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    for pid in sys.argv[3:] or ITEMS:
        build(ITEMS[pid]).save(os.path.join(outdir, f"{date}-c-{pid}.jpg"), "JPEG", quality=93, optimize=True)
    print("ok", len(sys.argv[3:] or ITEMS))
