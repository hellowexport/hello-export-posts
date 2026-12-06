from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import sys

W, H = 1080, 1350
NAVY = (14, 42, 71)
NAVY2 = (10, 72, 112)
BLUE = (26, 94, 165)
TEAL = (3, 134, 186)
SKY = (140, 207, 238)
WHITE = (255, 255, 255)
FDIR = "/usr/share/fonts/opentype/inter/"


def font(weight, size):
    return ImageFont.truetype(FDIR + f"Inter-{weight}.otf", size)


def spaced_width(text, fnt, sp):
    return sum(fnt.getlength(c) for c in text) + sp * (len(text) - 1)


def draw_spaced(d, xy, text, fnt, fill, sp=0, anchor="l"):
    x, y = xy
    total = spaced_width(text, fnt, sp)
    if anchor == "r":
        x -= total
    elif anchor == "m":
        x -= total / 2
    for c in text:
        d.text((x, y), c, font=fnt, fill=fill)
        x += fnt.getlength(c) + sp
    return total


def vgradient(size, top, bottom):
    w, h = size
    g = Image.new("RGB", size)
    d = ImageDraw.Draw(g)
    for y in range(h):
        t = y / max(h - 1, 1)
        d.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return g


def rounded_mask(size, r):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], radius=r, fill=255)
    return m


def build(photo_path, crop, logo_path, out, eyebrow, line1, line2, colours, moq, cta_label, phone, handle):
    canvas = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(canvas)

    # ---------- header ----------
    logo = Image.open(logo_path).convert("RGB")
    bbox = ImageChops.difference(logo, Image.new("RGB", logo.size, WHITE)).getbbox()
    l, t, r, b = bbox
    logo = logo.crop((max(l - 6, 0), max(t - 6, 0), min(r + 6, logo.width), min(b + 6, logo.height)))
    lh = 150
    logo = logo.resize((int(logo.width * lh / logo.height), lh), Image.LANCZOS)
    canvas.paste(logo, (52, 10))
    f_tag = font("SemiBold", 22)
    draw_spaced(d, (W - 60, 62), "IMPORT  •  MANUFACTURING", f_tag, BLUE, sp=3, anchor="r")
    draw_spaced(d, (W - 60, 96), "WHOLESALE  •  BULK SUPPLY", f_tag, (130, 138, 150), sp=3, anchor="r")

    # ---------- photo panel ----------
    PY0, PY1 = 170, 860
    PH = PY1 - PY0
    src = Image.open(photo_path).convert("RGB").crop(crop)
    # blurred background
    scale = max(W / src.width, PH / src.height)
    bg = src.resize((int(src.width * scale) + 1, int(src.height * scale) + 1), Image.LANCZOS)
    bx = (bg.width - W) // 2
    by = (bg.height - PH) // 2
    bg = bg.crop((bx, by, bx + W, by + PH)).filter(ImageFilter.GaussianBlur(26))
    bg = Image.blend(bg, Image.new("RGB", bg.size, NAVY), 0.62)
    canvas.paste(bg, (0, PY0))

    ph_h = 646
    ph_w = int(src.width * ph_h / src.height)
    sharp = src.resize((ph_w, ph_h), Image.LANCZOS)
    px = (W - ph_w) // 2
    py = PY0 + (PH - ph_h) // 2
    # shadow
    sh = Image.new("L", (W, PH), 0)
    ImageDraw.Draw(sh).rounded_rectangle([px, py - PY0 + 14, px + ph_w, py - PY0 + ph_h + 14], radius=30, fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    canvas.paste(Image.new("RGB", (W, PH), (0, 0, 0)), (0, PY0), sh)
    # white frame + photo
    fr = 8
    frame = Image.new("RGB", (ph_w + 2 * fr, ph_h + 2 * fr), WHITE)
    canvas.paste(frame, (px - fr, py - fr), rounded_mask(frame.size, 34))
    canvas.paste(sharp, (px, py), rounded_mask(sharp.size, 28))

    # ---------- text area ----------
    TY0 = PY1
    CTA0 = 1218
    canvas.paste(vgradient((W, CTA0 - TY0), NAVY, NAVY2), (0, TY0))
    d = ImageDraw.Draw(canvas)
    d.rectangle([60, TY0 + 30, 60 + 70, TY0 + 35], fill=TEAL)
    draw_spaced(d, (60, TY0 + 50), eyebrow, font("SemiBold", 25), SKY, sp=4)
    f_h = font("ExtraBold", 76)
    d.text((58, TY0 + 86), line1, font=f_h, fill=WHITE)
    d.text((58, TY0 + 168), line2, font=f_h, fill=WHITE)
    assert f_h.getlength(line1) < W - 120 and f_h.getlength(line2) < W - 120, "headline too wide"

    # colour chips + MOQ chip
    f_c = font("SemiBold", 28)
    x = 60
    cy = TY0 + 272
    for name, rgb in colours:
        tw = f_c.getlength(name)
        pw = int(tw + 24 + 24 + 20 + 20)
        d.rounded_rectangle([x, cy, x + pw, cy + 52], radius=26, fill=(30, 70, 108), outline=(70, 120, 160), width=2)
        d.ellipse([x + 18, cy + 14, x + 18 + 24, cy + 14 + 24], fill=rgb, outline=(235, 240, 245), width=2)
        d.text((x + 18 + 24 + 12, cy + 9), name, font=f_c, fill=WHITE)
        x += pw + 16
    f_m = font("ExtraBold", 28)
    mw = int(f_m.getlength(moq) + 48)
    d.rounded_rectangle([x + 10, cy, x + 10 + mw, cy + 52], radius=26, fill=TEAL)
    d.text((x + 10 + 24, cy + 9), moq, font=f_m, fill=WHITE)
    x += 10 + mw
    assert x < W - 40, f"chips too wide {x}"

    # ---------- CTA bar ----------
    bar = Image.new("RGB", (W, H - CTA0))
    bd = ImageDraw.Draw(bar)
    for xx in range(W):
        tt = xx / (W - 1)
        bd.line([(xx, 0), (xx, bar.height)], fill=tuple(int(BLUE[i] + (TEAL[i] - BLUE[i]) * tt) for i in range(3)))
    canvas.paste(bar, (0, CTA0))
    d = ImageDraw.Draw(canvas)
    f_l = font("SemiBold", 22)
    f_p = font("ExtraBold", 52)
    f_r = font("ExtraBold", 32)
    wp = spaced_width(phone, f_p, 1)
    wr = spaced_width(handle, f_r, 0)
    assert 60 + wp + 40 + wr + 60 <= W, f"CTA too wide {wp} {wr}"
    draw_spaced(d, (60, CTA0 + 26), cta_label, f_l, (214, 236, 250), sp=3)
    draw_spaced(d, (60, CTA0 + 58), phone, f_p, WHITE, sp=1)
    draw_spaced(d, (W - 60, CTA0 + 62), handle, f_r, WHITE, sp=0, anchor="r")
    draw_spaced(d, (W - 60, CTA0 + 26), "FOLLOW US", f_l, (214, 236, 250), sp=3, anchor="r")

    canvas.save(out, "JPEG", quality=92, optimize=True)
    print("saved", out, canvas.size)


if __name__ == "__main__":
    import os

    BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    build(
        photo_path=os.path.join(BASE, "products", "square-water-bottle.jpg"),
        crop=(150, 300, 1200, 1380),
        logo_path=os.path.join(BASE, "brand", "hellow-export-logo.jpg"),
        out=os.path.join(BASE, "posts", "2026-12-06-square-water-bottle.jpg"),
        eyebrow="WATER BOTTLES  •  3 COLOURS",
        line1="Stylish Square",
        line2="Water Bottle",
        colours=[("Black", (20, 20, 22)), ("White", (250, 250, 250)), ("Pink", (240, 140, 172))],
        moq="MOQ: 2 CTN",
        cta_label="CALL FOR WHOLESALE ENQUIRY",
        phone="+91 90332 62666",
        handle="@hellow_export",
    )
