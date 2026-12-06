"""Small line icons for the feature posters, drawn with PIL (no network, no image files).

icon(name, size, color) -> RGBA image `size` x `size`, drawn at 4x and shrunk so the edges are smooth.
"""
import math

from PIL import Image, ImageDraw

SS = 4  # supersampling


def _canvas():
    s = 100 * SS
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def _p(pts):
    return [(x * SS, y * SS) for x, y in pts]


def _line(d, pts, c, w=7):
    pts = _p(pts)
    d.line(pts, fill=c, width=int(w * SS), joint="curve")
    r = w * SS / 2
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=c)


def _poly(d, pts, c, w=7, closed=True):
    pts = list(pts)
    if closed:
        pts = pts + [pts[0], pts[1]]
    _line(d, pts, c, w)


def _drop_pts(cx, cy, r, tip):
    pts = [(cx, tip)]
    for a in range(-40, 221, 8):
        t = math.radians(a)
        pts.append((cx + r * math.cos(t) * -1 if False else cx + r * math.cos(math.radians(180 - a)), cy + r * math.sin(math.radians(a))))
    return pts


def _star4(cx, cy, r, inner=0.28):
    pts = []
    for i in range(8):
        a = math.radians(-90 + i * 45)
        rr = r if i % 2 == 0 else r * inner
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def _draw(name, d, c):
    if name == "check":
        _line(d, [(20, 52), (42, 72), (80, 28)], c, 9)
    elif name == "shield":
        _poly(d, [(50, 10), (84, 23), (84, 50), (50, 90), (16, 50), (16, 23)], c, 7)
        _line(d, [(34, 48), (46, 60), (68, 36)], c, 7)
    elif name in ("drop", "drain"):
        cy = 60 if name == "drop" else 46
        r = 26 if name == "drop" else 20
        tip = 10 if name == "drop" else 8
        pts = [(50, tip)]
        for a in range(-35, 216, 6):
            t = math.radians(a)
            pts.append((50 + r * math.cos(math.pi - t), cy + r * math.sin(t)))
        _poly(d, pts, c, 7)
        if name == "drain":
            for i, y in enumerate((78, 88)):
                _line(d, [(24 + i * 6, y), (76 - i * 6, y)], c, 6)
    elif name == "sparkle":
        d.polygon(_p(_star4(46, 54, 36)), fill=c)
        d.polygon(_p(_star4(80, 20, 13)), fill=c)
        d.polygon(_p(_star4(20, 20, 9)), fill=c)
    elif name == "leaf":
        a, b = (22, 78), (80, 22)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        nx, ny = (b[1] - a[1]), -(b[0] - a[0])
        n = math.hypot(nx, ny)
        nx, ny = nx / n, ny / n
        top, bot = [], []
        for i in range(0, 21):
            t = i / 20
            bx, by = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            k = 24 * math.sin(math.pi * t)
            top.append((bx + nx * k, by + ny * k))
            bot.append((bx - nx * k, by - ny * k))
        _poly(d, top + bot[::-1], c, 7)
        _line(d, [(14, 88), (62, 40)], c, 6)
    elif name == "bag":
        d.rounded_rectangle([20 * SS, 38 * SS, 80 * SS, 84 * SS], radius=9 * SS, outline=c, width=7 * SS)
        _line(d, [(38, 38), (38, 24), (62, 24), (62, 38)], c, 7)
        _line(d, [(20, 58), (80, 58)], c, 6)
    elif name == "link":
        layer = Image.new("RGBA", (100 * SS, 100 * SS), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.rounded_rectangle([4 * SS, 34 * SS, 58 * SS, 60 * SS], radius=13 * SS, outline=c, width=7 * SS)
        ld.rounded_rectangle([42 * SS, 42 * SS, 96 * SS, 68 * SS], radius=13 * SS, outline=c, width=7 * SS)
        layer = layer.rotate(40, resample=Image.BICUBIC)
        d._image.alpha_composite(layer)
    elif name == "bolt":
        d.polygon(_p([(58, 6), (22, 56), (46, 56), (38, 94), (78, 40), (54, 40)]), fill=c)
    elif name == "heart":
        pts = []
        for i in range(0, 361, 6):
            t = math.radians(i)
            x = 16 * math.sin(t) ** 3
            y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            pts.append((50 + x * 2.6, 46 - y * 2.6))
        d.polygon(_p(pts), fill=c)
    elif name == "cutlery":
        _line(d, [(30, 12), (30, 36)], c, 6)
        _line(d, [(42, 12), (42, 36)], c, 6)
        _line(d, [(18, 12), (18, 36)], c, 6)
        _poly(d, [(18, 34), (18, 42), (24, 48), (36, 48), (42, 42), (42, 34)], c, 6, closed=False)
        _line(d, [(30, 48), (30, 90)], c, 7)
        d.ellipse([58 * SS, 10 * SS, 84 * SS, 52 * SS], outline=c, width=7 * SS)
        _line(d, [(71, 52), (71, 90)], c, 7)
    elif name == "layers":
        _poly(d, [(50, 12), (88, 32), (50, 52), (12, 32)], c, 7)
        _line(d, [(12, 50), (50, 70), (88, 50)], c, 7)
        _line(d, [(12, 68), (50, 88), (88, 68)], c, 7)
    elif name == "tools":
        _line(d, [(26, 76), (64, 38)], c, 10)
        d.ellipse([56 * SS, 12 * SS, 86 * SS, 42 * SS], outline=c, width=8 * SS)
        _line(d, [(24, 24), (70, 70)], c, 7)
        _poly(d, [(70, 70), (82, 90), (90, 82), (70, 70)], c, 5, closed=False)
    elif name == "grid":
        for x0, y0 in ((16, 16), (56, 16), (16, 56), (56, 56)):
            d.rounded_rectangle([x0 * SS, y0 * SS, (x0 + 28) * SS, (y0 + 28) * SS], radius=7 * SS, fill=c)
    elif name == "star":
        pts = []
        for i in range(10):
            a = math.radians(-90 + i * 36)
            rr = 40 if i % 2 == 0 else 17
            pts.append((50 + rr * math.cos(a), 54 + rr * math.sin(a)))
        d.polygon(_p(pts), fill=c)
    elif name == "smile":
        d.ellipse([12 * SS, 12 * SS, 88 * SS, 88 * SS], outline=c, width=7 * SS)
        d.ellipse([33 * SS, 36 * SS, 43 * SS, 48 * SS], fill=c)
        d.ellipse([57 * SS, 36 * SS, 67 * SS, 48 * SS], fill=c)
        d.arc([30 * SS, 40 * SS, 70 * SS, 74 * SS], 20, 160, fill=c, width=7 * SS)
    elif name == "box":
        _poly(d, [(50, 12), (86, 30), (86, 70), (50, 88), (14, 70), (14, 30)], c, 7)
        _line(d, [(14, 30), (50, 48), (86, 30)], c, 6)
        _line(d, [(50, 48), (50, 88)], c, 6)
    elif name == "pin":
        d.polygon(_p([(50, 94), (24, 52), (76, 52)]), fill=c)
        d.ellipse([22 * SS, 8 * SS, 78 * SS, 64 * SS], fill=c)
        d.ellipse([40 * SS, 26 * SS, 60 * SS, 46 * SS], fill=(0, 0, 0, 0))
    elif name == "phone":
        _line(d, [(24, 22), (24, 34), (36, 46), (50, 62), (66, 76), (78, 76), (78, 64), (66, 58), (60, 64), (46, 54), (38, 40), (44, 34), (38, 22), (24, 22)], c, 9)
    else:
        raise ValueError("unknown icon " + name)


def icon(name, size, color=(255, 255, 255)):
    im, d = _canvas()
    d._image = im
    if name == "pin":
        pass
    c = tuple(color) + (255,)
    if name == "pin":
        # hole must punch through: draw on its own layer
        _draw(name, d, c)
    else:
        _draw(name, d, c)
    return im.resize((size, size), Image.LANCZOS)
