"""Hellow Export post generator.

Usage:  python3 -I scripts/make_post.py <product_id> [YYYY-MM-DD]

Reads catalog.json (next to the scripts folder), builds a 1080x1350 JPEG into posts/<date>-<product_id>.jpg
and prints the path. All text comes from catalog.json, so nothing is invented here.
"""
import json
import os
import sys
from datetime import date

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1350
NAVY = (14, 42, 71)
NAVY2 = (10, 72, 112)
BLUE = (26, 94, 165)
TEAL = (3, 134, 186)
SKY = (140, 207, 238)
WHITE = (255, 255, 255)
FDIR = "/usr/share/fonts/opentype/inter/"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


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


def draw_notes(d, notes, x0, x1, y0, y1):
    """Feature call-outs on the white panel: teal tick box + navy text (use \\n for a second line)."""
    f_n = font("Bold", 34)
    lh = 42
    heights = [44 + (len(t.split("\n")) - 1) * lh if len(t.split("\n")) > 1 else 44 for t in notes]
    gap = 58
    total = sum(heights) + gap * (len(notes) - 1)
    y = y0 + ((y1 - y0) - total) // 2
    for i, (t, hh) in enumerate(zip(notes, heights)):
        d.rounded_rectangle([x0, y, x0 + 44, y + 44], radius=12, fill=TEAL)
        d.line([(x0 + 11, y + 23), (x0 + 19, y + 31), (x0 + 33, y + 14)], fill=WHITE, width=5, joint="curve")
        for j, line in enumerate(t.split("\n")):
            d.text((x0 + 64, y + 2 + j * lh), line, font=f_n, fill=NAVY)
        y += hh + gap
        if i < len(notes) - 1:
            d.line([(x0, y - gap // 2), (x1, y - gap // 2)], fill=(222, 230, 240), width=2)


def build(p, brand, out):
    canvas = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(canvas)

    # ---------- header ----------
    logo = Image.open(os.path.join(BASE, "brand", "hellow-export-logo.jpg")).convert("RGB")
    l, t, r, b = ImageChops.difference(logo, Image.new("RGB", logo.size, WHITE)).getbbox()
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
    src = Image.open(os.path.join(BASE, p["photo"])).convert("RGB").crop(tuple(p["crop"]))
    scale = max(W / src.width, PH / src.height)
    bg = src.resize((int(src.width * scale) + 1, int(src.height * scale) + 1), Image.LANCZOS)
    bx, by = (bg.width - W) // 2, (bg.height - PH) // 2
    bg = bg.crop((bx, by, bx + W, by + PH)).filter(ImageFilter.GaussianBlur(26))
    bg = Image.blend(bg, Image.new("RGB", bg.size, NAVY), 0.62)
    canvas.paste(bg, (0, PY0))

    if p.get("white_bg"):
        # product already cut out onto clean white: use a clean white panel, no frame and no blur
        canvas.paste(Image.new("RGB", (W, PH), WHITE), (0, PY0))
        notes = p.get("notes") or []
        align = p.get("align", "center")
        max_w = 1000 if not notes else (680 if align == "left" else 520)
        sc = min(max_w / src.width, 640 / src.height)
        iw, ih = int(src.width * sc), int(src.height * sc)
        px0 = (W - iw) // 2 if not notes and align == "center" else (0 if align == "left" else 70)
        canvas.paste(src.resize((iw, ih), Image.LANCZOS), (px0, PY0 + (PH - ih) // 2))
        ImageDraw.Draw(canvas).line([(0, PY0), (W, PY0)], fill=(214, 224, 236), width=2)
        if notes:
            draw_notes(ImageDraw.Draw(canvas), notes, px0 + iw + 50, W - 50, PY0, PY1)
    else:
        ph_h = 646
        ph_w = int(src.width * ph_h / src.height)
        if ph_w > 940:
            ph_w = 940
            ph_h = int(src.height * ph_w / src.width)
        sharp = src.resize((ph_w, ph_h), Image.LANCZOS)
        px = (W - ph_w) // 2
        py = PY0 + (PH - ph_h) // 2
        sh = Image.new("L", (W, PH), 0)
        ImageDraw.Draw(sh).rounded_rectangle([px, py - PY0 + 14, px + ph_w, py - PY0 + ph_h + 14], radius=30, fill=150)
        sh = sh.filter(ImageFilter.GaussianBlur(18))
        canvas.paste(Image.new("RGB", (W, PH), (0, 0, 0)), (0, PY0), sh)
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
    draw_spaced(d, (60, TY0 + 50), p["eyebrow"], font("SemiBold", 25), SKY, sp=4)

    size = 76
    while size > 50:
        f_h = font("ExtraBold", size)
        if f_h.getlength(p["line1"]) < W - 120 and f_h.getlength(p["line2"]) < W - 120:
            break
        size -= 2
    d.text((58, TY0 + 86), p["line1"], font=f_h, fill=WHITE)
    d.text((58, TY0 + 168), p["line2"], font=f_h, fill=WHITE)

    # chips (+ optional MOQ chip)
    f_c = font("SemiBold", 28)
    x = 60
    cy = TY0 + 272
    for chip in p["chips"]:
        label, dot = chip["label"], chip.get("dot")
        tw = f_c.getlength(label)
        pw = int(tw + 40 + (36 if dot else 0))
        d.rounded_rectangle([x, cy, x + pw, cy + 52], radius=26, fill=(30, 70, 108), outline=(70, 120, 160), width=2)
        tx = x + 20
        if dot:
            d.ellipse([x + 18, cy + 14, x + 42, cy + 38], fill=tuple(dot), outline=(235, 240, 245), width=2)
            tx = x + 54
        d.text((tx, cy + 9), label, font=f_c, fill=WHITE)
        x += pw + 16
    if p.get("moq"):
        moq = "MOQ: " + p["moq"]
        f_m = font("ExtraBold", 28)
        mw = int(f_m.getlength(moq) + 48)
        d.rounded_rectangle([x + 10, cy, x + 10 + mw, cy + 52], radius=26, fill=TEAL)
        d.text((x + 10 + 24, cy + 9), moq, font=f_m, fill=WHITE)
        x += 10 + mw
    assert x < W - 40, f"chips too wide: {x}"

    # ---------- CTA bar ----------
    bar = Image.new("RGB", (W, H - CTA0))
    bd = ImageDraw.Draw(bar)
    for xx in range(W):
        tt = xx / (W - 1)
        bd.line([(xx, 0), (xx, bar.height)], fill=tuple(int(BLUE[i] + (TEAL[i] - BLUE[i]) * tt) for i in range(3)))
    canvas.paste(bar, (0, CTA0))
    d = ImageDraw.Draw(canvas)
    f_l, f_p, f_r = font("SemiBold", 22), font("ExtraBold", 52), font("ExtraBold", 32)
    assert 60 + spaced_width(brand["phone"], f_p, 1) + 40 + spaced_width(brand["handle"], f_r, 0) + 60 <= W
    draw_spaced(d, (60, CTA0 + 26), brand["cta_label"], f_l, (214, 236, 250), sp=3)
    draw_spaced(d, (60, CTA0 + 58), brand["phone"], f_p, WHITE, sp=1)
    draw_spaced(d, (W - 60, CTA0 + 26), "FOLLOW US", f_l, (214, 236, 250), sp=3, anchor="r")
    draw_spaced(d, (W - 60, CTA0 + 62), brand["handle"], f_r, WHITE, sp=0, anchor="r")

    os.makedirs(os.path.dirname(out), exist_ok=True)
    canvas.save(out, "JPEG", quality=92, optimize=True)
    return canvas.size


if __name__ == "__main__":
    pid = sys.argv[1]
    day = sys.argv[2] if len(sys.argv) > 2 else date.today().isoformat()
    with open(os.path.join(BASE, "catalog.json"), encoding="utf-8") as fh:
        cat = json.load(fh)
    prod = next(x for x in cat["products"] if x["id"] == pid)
    out = os.path.join(BASE, "posts", f"{day}-{pid}.jpg")
    if prod.get("poster"):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from make_poster import build_poster

        size = build_poster(prod, cat["brand"], out)
    else:
        size = build(prod, cat["brand"], out)
    print(out, size, os.path.getsize(out), "bytes")
