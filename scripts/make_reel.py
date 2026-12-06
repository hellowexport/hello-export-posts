"""Hellow Export royal Reel (1080x1920, 30 fps, navy + gold, original music).

Usage:
  python3 -I make_reel.py preview <product_id> t1,t2,t3,t4   -> contact sheet PNG of those moments
  python3 -I make_reel.py render  <product_id> music.wav out.mp4

Everything printed on screen comes from catalog.json (name, colours, MOQ, phone, handle) plus the
product's "reel" block (photo centre / width, subtitle). Nothing is invented here.
"""
import json
import math
import os
import random
import subprocess
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INTER = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

NAVY_T, NAVY_M, NAVY_B = (7, 22, 44), (12, 50, 88), (5, 16, 32)
GOLD, GOLD_L, GOLD_D = (212, 175, 55), (246, 222, 140), (150, 112, 24)
WHITE = (255, 255, 255)

CX, AW, ATOP, ABOT, M = 540, 680, 380, 1200, 70
AR = AW // 2
BOX = (CX - AR - M, ATOP - M, CX + AR + M, ABOT + M)  # local canvas of the arch group
LW, LH = BOX[2] - BOX[0], BOX[3] - BOX[1]


def inter(w, s):
    return ImageFont.truetype(INTER % w, s)


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def ramp(t, t0, t1):
    return smooth((t - t0) / (t1 - t0))


def vgrad(size, stops):
    w, h = size
    ys = np.linspace(0, 1, h)
    out = np.zeros((h, 3))
    pos = [s[0] for s in stops]
    for c in range(3):
        out[:, c] = np.interp(ys, pos, [s[1][c] for s in stops])
    return Image.fromarray(np.repeat(out[:, None, :], w, axis=1).astype(np.uint8), "RGB")


def make_bg():
    ys = np.linspace(0, 1, H)
    col = np.zeros((H, 3))
    for c in range(3):
        col[:, c] = np.interp(ys, [0, 0.45, 1], [NAVY_T[c], NAVY_M[c], NAVY_B[c]])
    arr = np.repeat(col[:, None, :], W, axis=1)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt((xx - CX) ** 2 + ((yy - 800) * 0.8) ** 2)
    arr += (np.exp(-(d / 430) ** 2) * 0.55)[..., None] * np.array([35, 100, 160])
    v = np.sqrt(((xx - CX) / 540) ** 2 + ((yy - 960) / 960) ** 2)
    arr *= (1 - 0.32 * np.clip(v - 0.55, 0, 1) ** 1.4)[..., None]
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(img)
    d.rectangle([36, 36, W - 36, H - 36], outline=GOLD, width=3)
    d.rectangle([54, 54, W - 54, H - 54], outline=GOLD_D, width=1)
    for (x, y) in [(36, 36), (W - 36, 36), (36, H - 36), (W - 36, H - 36), (CX, 36), (CX, H - 36)]:
        d.polygon([(x, y - 14), (x + 14, y), (x, y + 14), (x - 14, y)], fill=GOLD, outline=GOLD_D)
    return img


def arch_mask(expand):
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    cy = ATOP + AR
    d.ellipse([CX - AR - expand, ATOP - expand, CX + AR + expand, ATOP + 2 * AR + expand], fill=255)
    d.rectangle([CX - AR - expand, cy, CX + AR + expand, ABOT + expand], fill=255)
    return m.crop(BOX)


def text_mask(text, font, sp=0, pad=16):
    wd = sum(font.getlength(c) for c in text) + sp * (len(text) - 1)
    asc, desc = font.getmetrics()
    m = Image.new("L", (int(wd) + 2 * pad, asc + desc + 2 * pad), 0)
    d = ImageDraw.Draw(m)
    x = pad
    for c in text:
        d.text((x, pad), c, font=font, fill=255)
        x += font.getlength(c) + sp
    return m


def gold_text_tile(text, font, sp=0):
    m = text_mask(text, font, sp)
    grad = vgrad(m.size, [(0, GOLD_L), (0.5, GOLD), (1, GOLD_D)])
    shadow = Image.new("RGBA", m.size, (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 170), mask=m.filter(ImageFilter.GaussianBlur(4)))
    tile = Image.new("RGBA", m.size, (0, 0, 0, 0))
    tile.alpha_composite(shadow, (0, 5))
    tile.paste(grad, mask=m)
    return tile


def plain_text_tile(text, font, fill, sp=0):
    m = text_mask(text, font, sp)
    tile = Image.new("RGBA", m.size, (0, 0, 0, 0))
    tile.paste(Image.new("RGB", m.size, fill), mask=m)
    return tile


def star(d, x, y, r, fill):
    pts = []
    for k in range(8):
        a = k * math.pi / 4
        rr = r if k % 2 == 0 else r * 0.26
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    d.polygon(pts, fill=fill)


class Reel:
    def __init__(self, cat, prod):
        self.brand, self.p = cat["brand"], prod
        reel = prod["reel"]
        self.bg = make_bg()
        # logo card
        logo = Image.open(os.path.join(BASE, "brand", "hellow-export-logo.jpg")).convert("RGB")
        l, t, r, b = ImageChops.difference(logo, Image.new("RGB", logo.size, WHITE)).getbbox()
        logo = logo.crop((max(l - 6, 0), max(t - 6, 0), min(r + 6, logo.width), min(b + 6, logo.height)))
        lh = 118
        logo = logo.resize((int(logo.width * lh / logo.height), lh), Image.LANCZOS)
        card = Image.new("RGBA", (300, 140), (0, 0, 0, 0))
        cd = ImageDraw.Draw(card)
        cd.rounded_rectangle([0, 0, 299, 139], radius=30, fill=WHITE, outline=GOLD, width=4)
        card.paste(logo, ((300 - logo.width) // 2, (140 - lh) // 2))
        self.logo_card = card
        # photo + arch group
        self.src = Image.open(os.path.join(BASE, prod["photo"])).convert("RGB")
        self.cx, self.cy, self.w0 = reel["centre"][0], reel["centre"][1], reel["width"]
        self.h0 = self.w0 * (ABOT - ATOP) / AW
        self.m0, self.m12 = arch_mask(0), arch_mask(12)
        line = ImageChops.subtract(arch_mask(30), arch_mask(27))
        self.alpha_group = ImageChops.lighter(self.m12, line)
        ring = ImageChops.lighter(ImageChops.subtract(self.m12, self.m0), line)
        self.gold_ring = ring
        self.gold_img = vgrad((LW, LH), [(0, GOLD_L), (0.5, GOLD), (1, GOLD_D)])
        self.glow = self.m12.filter(ImageFilter.GaussianBlur(26))
        # text tiles
        title = prod["display_name"]
        size = 70
        while size > 40:
            f = ImageFont.truetype(SERIF, size)
            if f.getlength(title) < 900:
                break
            size -= 2
        self.title = gold_text_tile(title, f)
        self.sub = plain_text_tile(reel["subtitle"], inter("SemiBold", 27), GOLD_L, sp=4)
        pill_txt = ("MOQ: " + prod["moq"]) if prod.get("moq") else "WHOLESALE RATES"
        fp, fph = inter("ExtraBold", 31), inter("ExtraBold", 40)
        pw = int(fp.getlength(pill_txt) + 56)
        ph = self.brand["phone"]
        phw = fph.getlength(ph)
        gw = int(pw + 34 + phw + 24)
        grp = Image.new("RGBA", (gw, 80), (0, 0, 0, 0))
        gd = ImageDraw.Draw(grp)
        gd.rounded_rectangle([0, 8, pw, 72], radius=32, fill=GOLD)
        gd.text((28, 16), pill_txt, font=fp, fill=NAVY_T)
        gd.text((pw + 34, 14), ph, font=fph, fill=WHITE)
        self.group = grp
        self.whole = plain_text_tile("WHOLESALE  •  BULK ORDERS WELCOME", inter("SemiBold", 25), GOLD_L, sp=4)
        self.handle = plain_text_tile(self.brand["handle"], inter("Bold", 32), WHITE)
        orn = Image.new("RGBA", (420, 40), (0, 0, 0, 0))
        od = ImageDraw.Draw(orn)
        od.line([(10, 20), (190, 20)], fill=GOLD, width=2)
        od.line([(230, 20), (410, 20)], fill=GOLD, width=2)
        od.polygon([(210, 6), (224, 20), (210, 34), (196, 20)], fill=GOLD)
        self.orn = orn
        rnd = random.Random(11)
        self.sp = [dict(x=rnd.uniform(70, 1010), y=rnd.uniform(0, H), v=rnd.uniform(22, 58), r=rnd.uniform(4, 11),
                        ph=rnd.uniform(0, 6.28), fr=rnd.uniform(1.2, 2.8)) for _ in range(52)]
        self.yy, self.xx = np.mgrid[0:LH, 0:LW]

    def put(self, frame, tile, y, a, dy=0, t_dy=24):
        if a <= 0.003:
            return
        al = tile.getchannel("A").point(lambda v: int(v * a))
        frame.paste(tile.convert("RGB"), ((W - tile.width) // 2, int(y + (1 - a) * t_dy * (1 if dy == 0 else dy))), al)

    def frame(self, t, dur):
        f = self.bg.copy()
        # arch group
        a_arch = ramp(t, 1.1, 2.4)
        if a_arch > 0.003:
            prog = ramp(t, 1.1, dur - 0.9)
            z = 1 + 0.12 * prog
            w, h = self.w0 / z, self.h0 / z
            box = (self.cx - w / 2, self.cy - h / 2, self.cx + w / 2, self.cy + h / 2)
            photo = self.src.resize((AW, ABOT - ATOP), Image.LANCZOS, box=box)
            if 7.9 < t < 9.2:
                pos = -250 + (t - 7.9) / 1.3 * (LW + 500)
                u = (self.xx + 0.45 * self.yy) - pos
                band = np.exp(-(u / 70.0) ** 2)[ M:M + (ABOT - ATOP), M:M + AW ]
                pa = np.asarray(photo).astype(np.float32) + band[..., None] * np.array([255, 238, 190]) * 0.5
                photo = Image.fromarray(np.clip(pa, 0, 255).astype(np.uint8))
            grp = Image.new("RGB", (LW, LH), (0, 0, 0))
            grp.paste(self.gold_img, mask=self.gold_ring)
            grp.paste(photo, (M, M), self.m0.crop((M, M, M + AW, M + ABOT - ATOP)))
            # soft gold glow, then the group
            f.paste(Image.new("RGB", (LW, LH), GOLD), BOX[:2], self.glow.point(lambda v: int(v * 0.45 * a_arch)))
            f.paste(grp, BOX[:2], self.alpha_group.point(lambda v: int(v * a_arch)))
        # logo
        self.put_rgba(f, self.logo_card, (W - 300) // 2, 205, ramp(t, 0.5, 1.3))
        self.put(f, self.orn, 1226, ramp(t, 2.6, 3.2), t_dy=10)
        self.put(f, self.title, 1250, ramp(t, 3.16, 3.96))
        self.put(f, self.sub, 1352, ramp(t, 4.74, 5.5))
        self.put(f, self.group, 1408, ramp(t, 6.32, 7.1))
        self.put(f, self.whole, 1500, ramp(t, 9.47, 10.2))
        self.put(f, self.handle, 1540, ramp(t, 9.8, 10.5))
        # sparkles
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        boost = 1 + 0.5 * ramp(t, 3.0, 3.6) * (1 - ramp(t, 3.6, 5.0))
        for s in self.sp:
            y = (s["y"] - s["v"] * t) % H
            tw = 0.5 + 0.5 * math.sin(s["ph"] + t * s["fr"] * 2.2)
            al = int(235 * tw * min(1, t / 0.8) * min(1, boost))
            if al > 8:
                star(od, s["x"], y, s["r"] * (0.6 + 0.6 * tw), GOLD_L + (al,))
        f = f.convert("RGBA")
        f.alpha_composite(ov)
        f = f.convert("RGB")
        k = min(1.0, t / 0.5) * min(1.0, (dur - t) / 0.8)
        if k < 1.0:
            f = Image.eval(f, lambda v: int(v * max(k, 0)))
        return f

    def put_rgba(self, frame, tile, x, y, a, t_dy=22):
        if a <= 0.003:
            return
        al = tile.getchannel("A").point(lambda v: int(v * a))
        frame.paste(tile.convert("RGB"), (x, int(y + (1 - a) * t_dy)), al)


def load(pid):
    with open(os.path.join(BASE, "catalog.json"), encoding="utf-8") as fh:
        cat = json.load(fh)
    return cat, next(p for p in cat["products"] if p["id"] == pid)


if __name__ == "__main__":
    mode, pid = sys.argv[1], sys.argv[2]
    cat, prod = load(pid)
    reel = Reel(cat, prod)
    if mode == "preview":
        times = [float(x) for x in sys.argv[3].split(",")]
        dur = float(sys.argv[4]) if len(sys.argv) > 4 else 15.79
        cols = len(times)
        sheet = Image.new("RGB", (540 * cols, 960))
        for i, t in enumerate(times):
            sheet.paste(reel.frame(t, dur).resize((540, 960), Image.LANCZOS), (540 * i, 0))
        out = os.path.join(os.getcwd(), "reel_preview.png")
        sheet.save(out)
        print(out)
        full = reel.frame(times[-1], dur)
        full.save(os.path.join(os.getcwd(), "reel_full_last.jpg"), quality=92)
    else:
        wav, out = sys.argv[3], sys.argv[4]
        import wave
        with wave.open(wav) as wf:
            dur = wf.getnframes() / wf.getframerate()
        n = int(round(dur * FPS))
        tmp = out[:-4] + ".tmp.mp4"
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
               "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
               "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-t", f"{dur:.3f}",
               "-movflags", "+faststart", tmp]
        pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for i in range(n):
            pr.stdin.write(np.asarray(reel.frame(i / FPS, dur)).tobytes())
        pr.stdin.close()
        rc = pr.wait()
        if rc == 0:
            os.replace(tmp, out)
            print("wrote", out, f"{dur:.2f}s", os.path.getsize(out), "bytes")
        else:
            print("ffmpeg failed", rc)
            sys.exit(1)
