"""Hellow Export Instagram story cards (1080x1920) for the Products / Factory / Contact highlights.
Brand facts only: catalog.json brand block, catalog product names/taglines, and the facts the owner gave
(ISO 9001:2015, private label and custom branding)."""
import json, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..") + "/"
OUT = REPO + "stories/"
os.makedirs(OUT, exist_ok=True)
brand = json.load(open(REPO + "catalog.json"))["brand"]
PHONE, CTA, LOC, HANDLE = brand["phone"], brand["cta_label"], brand["location"], brand["handle"]

W, H = 1080, 1920
NAVY = (14, 42, 71); NAVY2 = (10, 72, 112); SKY = (140, 207, 238); YEL = (255, 200, 40); WHITE = (255, 255, 255)
FD = "/usr/share/fonts/opentype/inter/Inter-"
def F(w, s): return ImageFont.truetype(FD + w + ".otf", s)
def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
LOGO = Image.open(REPO + "brand/hellow-export-logo.jpg").convert("RGB")


def base():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=mix(NAVY2, NAVY, y / H))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.ellipse([560, -200, 1300, 540], fill=SKY + (34,))
    ld.ellipse([-300, 1200, 520, 2020], fill=SKY + (24,))
    lay = lay.filter(ImageFilter.GaussianBlur(40))
    img.paste(lay, (0, 0), lay)
    return img


def spaced(d, xy, text, fnt, fill, sp=0, anchor_center=False):
    x, y = xy
    tw = sum(fnt.getlength(c) + sp for c in text) - sp
    if anchor_center:
        x -= tw / 2
    for c in text:
        d.text((x, y), c, font=fnt, fill=fill)
        x += fnt.getlength(c) + sp


def wrap(d, text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    return lines


def header(img, kicker):
    d = ImageDraw.Draw(img)
    r = 72
    cx, cy = 140, 345
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE)
    lh = 112
    lg = LOGO.resize((int(LOGO.width * lh / LOGO.height), lh), Image.LANCZOS)
    img.paste(lg, (cx - lg.width // 2, cy - lh // 2))
    spaced(d, (240, 305), kicker, F("SemiBold", 30), SKY, 5)
    d.text((240, 350), HANDLE, font=F("Bold", 36), fill=WHITE)


def footer(img, y=1405):
    d = ImageDraw.Draw(img)
    spaced(d, (W / 2, y), CTA, F("SemiBold", 27), SKY, 3, anchor_center=True)
    f = F("ExtraBold", 54)
    tw = f.getlength(PHONE)
    pw, ph, py = int(tw + 90), 104, y + 52
    x0 = (W - pw) // 2
    d.rounded_rectangle([x0, py, x0 + pw, py + ph], radius=ph // 2, fill=YEL)
    d.text((W / 2, py + ph / 2), PHONE, font=f, fill=NAVY, anchor="mm")
    d.text((W / 2, py + ph + 52), LOC, font=F("SemiBold", 32), fill=WHITE, anchor="mm")


def title_block(img, kicker, title, sub, y=1075, tsize=76):
    d = ImageDraw.Draw(img)
    spaced(d, (W / 2, y), kicker, F("SemiBold", 28), SKY, 5, anchor_center=True)
    ft = F("ExtraBold", tsize)
    lines = wrap(d, title, ft, 940)
    yy = y + 50
    for ln in lines:
        d.text((W / 2, yy), ln, font=ft, fill=WHITE, anchor="mt")
        yy += int(tsize * 1.12)
    if sub:
        d.text((W / 2, yy + 8), sub, font=F("Bold", 38), fill=YEL, anchor="mt")


def product_story(name, cutout, kicker, title, sub):
    img = base()
    header(img, "IMPORT  •  MANUFACTURE")
    im = Image.open(REPO + cutout).convert("RGBA")
    bbox = im.getbbox(); im = im.crop(bbox)
    box_w, box_h = 900, 600
    s = min(box_w / im.width, box_h / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    # soft shadow + white glow disc behind product
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    cy = 460 + box_h // 2
    gd.ellipse([140, cy - 330, W - 140, cy + 330], fill=(255, 255, 255, 38))
    glow = glow.filter(ImageFilter.GaussianBlur(24))
    img.paste(glow, (0, 0), glow)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh.putalpha(im.getchannel("A").point(lambda v: int(v * 0.45)))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    px, py = (W - im.width) // 2, 460 + (box_h - im.height) // 2
    img.paste(sh, (px + 10, py + 18), sh)
    img.paste(im, (px, py), im)
    title_block(img, kicker, title, sub, y=1100, tsize=72)
    footer(img, y=1445)
    img.save(OUT + name, quality=90)


def poster_story(name, poster):
    img = base()
    p = Image.open(REPO + poster).convert("RGB")
    y0 = (H - p.height) // 2
    img.paste(p, (0, y0))
    d = ImageDraw.Draw(img)
    spaced(d, (W / 2, y0 - 64), "NEW IN OUR RANGE", F("SemiBold", 30), SKY, 6, anchor_center=True)
    img.save(OUT + name, quality=90)


def factory_story(name, photo, kicker, title, sub):
    img = base()
    header(img, "IMPORT  •  MANUFACTURE")
    p = Image.open(REPO + photo).convert("RGB")
    tw, th = 960, 700
    p = ImageOps.fit(p, (tw, th), Image.LANCZOS, centering=(0.5, 0.5))
    m = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, tw, th], radius=36, fill=255)
    img.paste(p, ((W - tw) // 2, 450), m)
    title_block(img, kicker, title, sub, y=1215, tsize=66)
    d = ImageDraw.Draw(img)
    d.text((W / 2, 1620), PHONE + "   •   " + LOC, font=F("Bold", 34), fill=WHITE, anchor="mm")
    img.save(OUT + name, quality=90)


def check(d, x, y, r=26):
    d.ellipse([x - r, y - r, x + r, y + r], fill=YEL)
    d.line([(x - 11, y + 1), (x - 3, y + 10), (x + 13, y - 9)], fill=NAVY, width=7, joint="curve")


def about_story(name):
    img = base()
    header(img, "ABOUT US")
    d = ImageDraw.Draw(img)
    d.text((W / 2, 520), "Hellow Export", font=F("ExtraBold", 96), fill=WHITE, anchor="mt")
    d.text((W / 2, 640), "Plastic Products • Surat, Gujarat", font=F("Bold", 40), fill=YEL, anchor="mt")
    items = ["Household, kitchen & bathroom\nplastic products",
             "Kids water bottles & lunch boxes",
             "ISO 9001:2015 certified",
             "Private label & custom branding",
             "Wholesale & bulk supply"]
    y = 770
    for it in items:
        lines = it.split("\n")
        check(d, 130, y + 20 + (len(lines) - 1) * 24)
        for i, ln in enumerate(lines):
            d.text((190, y + i * 48), ln, font=F("SemiBold", 38), fill=WHITE)
        y += 48 * len(lines) + 62
    footer(img, y=1445)
    img.save(OUT + name, quality=90)


def order_story(name):
    img = base()
    header(img, "HOW TO ORDER")
    d = ImageDraw.Draw(img)
    d.text((W / 2, 520), "Wholesale Enquiry", font=F("ExtraBold", 88), fill=WHITE, anchor="mt")
    d.text((W / 2, 630), "in 3 simple steps", font=F("Bold", 42), fill=YEL, anchor="mt")
    steps = [("1", "Call or WhatsApp us", PHONE),
             ("2", "Tell us the product & quantity", "Bulk orders welcome"),
             ("3", "Get catalogue, rate & bulk quote", "Private label available")]
    y = 760
    for n, a, b in steps:
        d.rounded_rectangle([90, y, W - 90, y + 170], radius=34, fill=(22, 72, 112), outline=SKY, width=3)
        d.ellipse([125, y + 40, 215, y + 130], fill=YEL)
        d.text((170, y + 85), n, font=F("ExtraBold", 52), fill=NAVY, anchor="mm")
        d.text((250, y + 38), a, font=F("Bold", 37), fill=WHITE)
        d.text((250, y + 98), b, font=F("Medium", 33), fill=SKY)
        y += 205
    footer(img, y=1445)
    img.save(OUT + name, quality=90)


if __name__ == "__main__":
    poster_story("story-01-kawai-water-bottle.jpg", "posts/2026-12-06-kawai-water-bottle.jpg")
    product_story("story-02-steel-lunch-box.jpg", "products/cutouts/steel-lunch-box.png",
                  "KITCHEN", "Steel Tray Lunch Box", "3 Compartments • Clip Lock")
    product_story("story-03-penguin-toothbrush-holder.jpg", "products/cutouts/penguin-holder.png",
                  "BATHROOM ORGANIZER", "Cute Penguin Toothbrush Holder", "Keep Your Bathroom Neat & Organized")
    product_story("story-04-lotus-soap-dish.jpg", "products/cutouts/lotus-soap-dish.png",
                  "SMART STORAGE", "Lotus Dual Layer Soap Dish", "Keep Your Soap Dry, Your Space Stylish")
    product_story("story-05-whale-soap-holder.jpg", "products/cutouts/whale-soap-holder.png",
                  "BATHROOM STORAGE", "Whale Soap Holder", "Keep Your Soap Tidy")
    product_story("story-06-wall-shelf-soap-dish.jpg", "products/cutouts/bathroom-shelf-soap-dish.png",
                  "BATHROOM STORAGE", "Bathroom Wall Shelf & Soap Dish", "Neat, Clean & Organised")
    factory_story("story-07-factory-machines.jpg", "posts/2026-12-06-factory-1-machines.jpg",
                  "INSIDE OUR FACTORY", "Injection Moulding Machines", "Plastic Manufacturing • Surat")
    factory_story("story-08-factory-side.jpg", "posts/2026-12-06-factory-2-building-side.jpg",
                  "OUR MANUFACTURING UNIT", "Hellow Export Factory", "Side View")
    factory_story("story-09-factory-front.jpg", "posts/2026-12-06-factory-3-building-front.jpg",
                  "OUR MANUFACTURING UNIT", "Hellow Export Factory", "Front View")
    about_story("story-10-about-us.jpg")
    order_story("story-11-how-to-order.jpg")
    print("done")
