"""Hellow Export feature-poster generator (marketing posts with headline, feature icons and a hero product).

Used by make_post.py when a catalog product has a "poster" block. 1080x1350 JPEG.
All wording comes from catalog.json; nothing is invented here.

poster block (all optional unless noted):
  accent      [r,g,b]       theme colour for icons, kicker, pill, stage
  kicker      str           small line above the title
  title       [str,...]     title lines (required)
  title_col   [0|1,...]     0 = navy, 1 = accent, per title line
  title_w     int           max width of the title column (default 560)
  sub         str           pill under the title
  features    [{icon,title,text}]  up to 5 rows (text may contain \\n)
  feat_w      int           width reserved for the feature text (default 420)
  hero        str           RGBA PNG of the product (required)
  hero_box    [x0,y0,x1,y1] where the product is fitted (default right column)
  hero_anchor "center"|"bottom"
  badge       [str,...]     round badge text lines (top right)
  badge_xy    [x,y]
  sticker     str|false     yellow sticker text, "\\n" for 2 lines (default "BULK ORDER\\nONLY")
  sticker_xy  [x,y]
  swatches    [{label,rgb}] colour pills under the product
"""
import math
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from poster_icons import icon

W, H = 1080, 1350
NAVY = (14, 42, 71)
NAVY2 = (10, 72, 112)
BLUE = (26, 94, 165)
TEAL = (3, 134, 186)
SKY = (140, 207, 238)
GREY = (74, 88, 106)
FDIR = "/usr/share/fonts/opentype/inter/"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def font(weight, size):
    return ImageFont.truetype(FDIR + f"Inter-{weight}.otf", size)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def spaced(d, xy, text, fnt, fill, sp=0, anchor="l"):
    x, y = xy
    total = sum(fnt.getlength(c) for c in text) + sp * (len(text) - 1)
    if anchor == "r":
        x -= total
    elif anchor == "m":
        x -= total / 2
    for c in text:
        d.text((x, y), c, font=fnt, fill=fill)
        x += fnt.getlength(c) + sp
    return total


def background(accent):
    img = Image.new("RGB", (W, H))
    px = img.load()
    c0, c1 = (255, 255, 255), mix((255, 255, 255), accent, 0.16)
    row = []
    for y in range(H):
        row.append(mix(c0, c1, (y / H) ** 1.4))
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=row[y])
    # soft decorative circles
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.ellipse([620, 120, 1180, 680], fill=accent + (34,))
    ld.ellipse([-200, 760, 340, 1300], fill=accent + (22,))
    lay = lay.filter(ImageFilter.GaussianBlur(40))
    img.paste(lay, (0, 0), lay)
    return img


def logo_img(h=130):
    logo = Image.open(os.path.join(BASE, "brand", "hellow-export-logo.jpg")).convert("RGB")
    l, t, r, b = ImageChops.difference(logo, Image.new("RGB", logo.size, (255, 255, 255))).getbbox()
    logo = logo.crop((max(l - 6, 0), max(t - 6, 0), min(r + 6, logo.width), min(b + 6, logo.height)))
    return logo.resize((int(logo.width * h / logo.height), h), Image.LANCZOS)


def sticker(text_lines, scale=1.0):
    """Yellow brush-style sticker, returns RGBA."""
    rnd = random.Random(7)
    w, h = int(330 * scale), int(150 * scale)
    S = 3
    lay = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    pts = []
    n = 14
    for i in range(n + 1):  # top edge, left to right
        pts.append((i / n * w * S, (8 + rnd.uniform(-6, 6)) * S * scale))
    for i in range(6):  # right edge
        pts.append(((w - 4 + rnd.uniform(-8, 6) * scale) * S, (h * (0.2 + i * 0.12)) * S))
    for i in range(n, -1, -1):  # bottom edge
        pts.append((i / n * w * S, (h - 8 + rnd.uniform(-6, 6) * scale) * S))
    for i in range(5, -1, -1):  # left edge
        pts.append(((4 + rnd.uniform(-6, 8) * scale) * S, (h * (0.2 + i * 0.12)) * S))
    d.polygon(pts, fill=(255, 201, 40, 255))
    lay = lay.resize((w, h), Image.LANCZOS)
    d = ImageDraw.Draw(lay)
    fs = int(46 * scale)
    lines = text_lines.split("\n")
    f = font("ExtraBold", fs)
    while max(f.getlength(t) for t in lines) > w - 60 * scale and fs > 20:
        fs -= 2
        f = font("ExtraBold", fs)
    lh = int(fs * 1.12)
    y = (h - lh * len(lines)) // 2 - 2
    for t in lines:
        d.text((w // 2, y), t, font=f, fill=NAVY, anchor="ma")
        y += lh
    return lay.rotate(5, resample=Image.BICUBIC, expand=True)


def build_poster(p, brand, out):
    cfg = p["poster"]
    accent = tuple(cfg.get("accent", TEAL))
    canvas = background(accent).convert("RGBA")
    d = ImageDraw.Draw(canvas)

    # ---------- header ----------
    canvas.paste(logo_img(124), (48, 14))
    f_tag = font("SemiBold", 21)
    spaced(d, (W - 56, 52), "IMPORT  •  MANUFACTURING", f_tag, BLUE, sp=3, anchor="r")
    spaced(d, (W - 56, 84), "WHOLESALE  •  BULK SUPPLY", f_tag, (130, 138, 150), sp=3, anchor="r")

    # ---------- hero (drawn first so text sits on top) ----------
    hb = cfg.get("hero_box", [540, 190, 1030, 1060])
    hero = Image.open(os.path.join(BASE, cfg["hero"])).convert("RGBA")
    bb = hero.getchannel("A").getbbox()
    hero = hero.crop(bb)
    bw, bh = hb[2] - hb[0], hb[3] - hb[1]
    sc = min(bw / hero.width, bh / hero.height)
    hw, hh = int(hero.width * sc), int(hero.height * sc)
    hero = hero.resize((hw, hh), Image.LANCZOS)
    hx = hb[0] + (bw - hw) // 2
    hy = hb[3] - hh if cfg.get("hero_anchor", "center") == "bottom" else hb[1] + (bh - hh) // 2
    # stage circle
    cx, cy = hx + hw // 2, hy + hh // 2
    R = int(max(hw, hh) * 0.62)
    stage = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stage)
    sd.ellipse([cx - R, cy - R, cx + R, cy + R], fill=accent + (46,))
    sd.ellipse([cx - R + 26, cy - R + 26, cx + R - 26, cy + R - 26], outline=accent + (70,), width=3)
    canvas.alpha_composite(stage)
    # ground shadow + drop shadow
    gs = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gs)
    gd.ellipse([hx + hw * 0.08, hy + hh - 20, hx + hw * 0.92, hy + hh + 26], fill=(14, 42, 71, 85))
    canvas.alpha_composite(gs.filter(ImageFilter.GaussianBlur(14)))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a = hero.getchannel("A").point(lambda v: int(v * 0.30))
    sh.paste(Image.new("RGBA", hero.size, (14, 42, 71, 255)), (hx + 6, hy + 14), a)
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    canvas.alpha_composite(hero, (hx, hy))
    d = ImageDraw.Draw(canvas)

    # sparkles
    for (sx, sy, r) in cfg.get("sparkles", [[hb[2] - 20, hb[1] + 40, 16], [hb[0] + 10, hb[1] + 120, 10], [hb[2] - 60, hb[3] - 140, 9]]):
        pts = []
        for i in range(8):
            ang = math.radians(-90 + i * 45)
            rr = r if i % 2 == 0 else r * 0.28
            pts.append((sx + rr * math.cos(ang), sy + rr * math.sin(ang)))
        d.polygon(pts, fill=accent + (255,))

    # swatches
    if cfg.get("swatches"):
        f_s = font("SemiBold", 22)
        items = cfg["swatches"]
        widths = [int(f_s.getlength(s["label"]) + (62 if s.get("rgb") else 44)) for s in items]
        total = sum(widths) + 14 * (len(items) - 1)
        x = hb[0] + (bw - total) // 2
        y = cfg.get("swatch_y", hb[3] + 18)
        for s, wd in zip(items, widths):
            d.rounded_rectangle([x, y, x + wd, y + 50], radius=25, fill=(255, 255, 255), outline=(210, 220, 232), width=2)
            if s.get("rgb"):
                d.ellipse([x + 12, y + 12, x + 38, y + 38], fill=tuple(s["rgb"]), outline=(190, 200, 212), width=2)
                d.text((x + 46, y + 12), s["label"], font=f_s, fill=NAVY)
            else:
                d.text((x + wd // 2, y + 11), s["label"], font=f_s, fill=NAVY, anchor="ma")
            x += wd + 14

    # ---------- title block ----------
    x0 = 60
    y = 168
    if cfg.get("kicker"):
        d.rectangle([x0, y + 10, x0 + 46, y + 14], fill=accent)
        spaced(d, (x0 + 62, y), cfg["kicker"].upper(), font("Bold", 22), accent, sp=3)
        y += 52
    lines = cfg["title"]
    tcol = cfg.get("title_col", [0] * len(lines))
    tw = cfg.get("title_w", 560)
    size = 100
    while size > 50:
        ft = font("ExtraBold", size)
        if all(ft.getlength(t) <= tw for t in lines):
            break
        size -= 2
    for t, cidx in zip(lines, tcol):
        d.text((x0 - 2, y), t, font=ft, fill=accent if cidx else NAVY)
        y += int(size * 1.08)
    d.rounded_rectangle([x0, y + 4, x0 + 150, y + 11], radius=4, fill=(255, 201, 40))
    y += 30
    if cfg.get("sub"):
        f_sub = font("SemiBold", 26)
        sw = int(f_sub.getlength(cfg["sub"]) + 44)
        d.rounded_rectangle([x0, y, x0 + sw, y + 52], radius=26, fill=accent)
        d.text((x0 + 22, y + 11), cfg["sub"], font=f_sub, fill=(255, 255, 255))
        y += 52 + 34
    else:
        y += 10

    # ---------- feature rows ----------
    feats = cfg.get("features", [])
    avail_top, avail_bot = y, cfg.get("feat_bottom", 1168)
    if feats:
        row_h = min(130 if len(feats) <= 4 else 120, (avail_bot - avail_top) // len(feats))
        f_t, f_x = font("ExtraBold", 25), font("Medium", 24)
        for i, ft_ in enumerate(feats):
            ry = avail_top + i * row_h
            dia = 78
            d.ellipse([x0, ry, x0 + dia, ry + dia], fill=accent)
            ic = icon(ft_["icon"], 44, (255, 255, 255))
            canvas.alpha_composite(ic, (x0 + (dia - 44) // 2, ry + (dia - 44) // 2))
            d = ImageDraw.Draw(canvas)
            tx = x0 + dia + 20
            d.text((tx, ry - 2), ft_["title"].upper(), font=f_t, fill=accent if sum(accent) < 520 else NAVY)
            for j, line in enumerate(ft_["text"].split("\n")):
                d.text((tx, ry + 32 + j * 30), line, font=f_x, fill=GREY)
            if i < len(feats) - 1:
                for xx in range(tx, tx + cfg.get("feat_w", 420), 12):
                    d.line([(xx, ry + row_h - 14), (xx + 6, ry + row_h - 14)], fill=(200, 210, 222), width=2)

    # ---------- "perfect for" chips ----------
    if cfg.get("perfect_for"):
        label, items = cfg["perfect_for"]["label"], cfg["perfect_for"]["items"]
        px0, py0, maxw = 60, cfg["perfect_for"].get("y", 1060), cfg["perfect_for"].get("w", 640)
        spaced(d, (px0, py0), label.upper(), font("Bold", 22), accent, sp=3)
        f_c = font("SemiBold", 25)
        cx_, cy_ = px0, py0 + 40
        for it in items:
            wd = int(f_c.getlength(it) + 40)
            if cx_ + wd > px0 + maxw:
                cx_, cy_ = px0, cy_ + 62
            d.rounded_rectangle([cx_, cy_, cx_ + wd, cy_ + 48], radius=24, fill=(255, 255, 255), outline=accent, width=2)
            d.text((cx_ + 20, cy_ + 9), it, font=f_c, fill=NAVY)
            cx_ += wd + 12

    # ---------- badge + sticker ----------
    if cfg.get("badge"):
        bx, by = cfg.get("badge_xy", [W - 130, 250])
        r = 94
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=NAVY)
        d.ellipse([bx - r + 9, by - r + 9, bx + r - 9, by + r - 9], outline=(255, 255, 255), width=2)
        lines_b = cfg["badge"]
        f_b = font("ExtraBold", 20)
        lh = 27
        yy = by - lh * len(lines_b) / 2
        for t in lines_b:
            d.text((bx, yy), t, font=f_b, fill=(255, 255, 255), anchor="ma")
            yy += lh
    st = cfg.get("sticker", "BULK ORDER\nONLY")
    if st:
        s_img = sticker(st)
        sx, sy = cfg.get("sticker_xy", [W - s_img.width - 20, 1058])
        canvas.alpha_composite(s_img, (sx, sy))
        d = ImageDraw.Draw(canvas)

    # ---------- footer ----------
    FY = 1226
    bar = Image.new("RGB", (W, H - FY))
    bd = ImageDraw.Draw(bar)
    for yy in range(bar.height):
        bd.line([(0, yy), (W, yy)], fill=mix(NAVY, NAVY2, yy / bar.height))
    canvas.paste(bar, (0, FY))
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, FY, W, FY + 5], fill=(255, 201, 40))
    spaced(d, (60, FY + 24), brand["cta_label"], font("SemiBold", 21), (190, 222, 244), sp=3)
    spaced(d, (60, FY + 54), brand["phone"], font("ExtraBold", 54), (255, 255, 255), sp=1)
    spaced(d, (W - 60, FY + 26), brand["handle"], font("ExtraBold", 32), (255, 255, 255), sp=0, anchor="r")
    pin = icon("pin", 30, (140, 207, 238))
    f_loc = font("SemiBold", 24)
    loc = brand.get("location", "Surat, Gujarat")
    lw = f_loc.getlength(loc)
    canvas.alpha_composite(pin, (int(W - 60 - lw - 40), FY + 72))
    d = ImageDraw.Draw(canvas)
    d.text((W - 60, FY + 72), loc, font=f_loc, fill=(190, 222, 244), anchor="ra")

    os.makedirs(os.path.dirname(out), exist_ok=True)
    canvas.convert("RGB").save(out, "JPEG", quality=93, optimize=True)
    return canvas.size
