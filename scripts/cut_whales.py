"""Whale Soap Holders: cut the whale holders off the yellow wall and stack them as one hero image.

Usage: python3 -I scripts/cut_whales.py <photo> <out_rgba.png> <out_check.jpg>
The dark-teal whale in the photo is held by a hand (hand + soap cover it), so it is left out.
Result: peach, blue and white holders in a staggered column.
"""
import sys

import cv2
import numpy as np

sys.path.insert(0, "/home/claude/hello-export-posts/scripts")
from cutout_common import largest_components  # noqa

src, out_png, out_check = sys.argv[1], sys.argv[2], sys.argv[3]
bgr = cv2.imread(src)
H, W = bgr.shape[:2]
k = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]

wall = ((h >= 14) & (h <= 36) & (s > 125) & (v > 95)).astype(np.uint8) * 255
wall = cv2.morphologyEx(wall, cv2.MORPH_OPEN, k(3))
prod = cv2.bitwise_not(wall)
prod[:, :6] = 0
prod[:, -6:] = 0
prod[-90:, :] = 0   # white strip of the photo border at the bottom
prod = cv2.morphologyEx(prod, cv2.MORPH_OPEN, k(5))

n, lab, st, cen = cv2.connectedComponentsWithStats(prod)
comps = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 30000]
print("components", [(int(cen[i][0]), int(cen[i][1]), int(st[i, cv2.CC_STAT_AREA])) for i in comps])


def pick(cx_lo, cx_hi, cy_lo, cy_hi):
    for i in comps:
        cx, cy = cen[i]
        if cx_lo <= cx <= cx_hi and cy_lo <= cy <= cy_hi:
            return i
    raise SystemExit(f"component not found in {(cx_lo, cx_hi, cy_lo, cy_hi)}")


whales = {}
for name, box in (("peach", (520, 998, 280, 640)), ("white", (60, 520, 640, 1000)), ("blue", (480, 998, 640, 1000))):
    i = pick(*box)
    m = (lab == i).astype(np.uint8) * 255
    inv = cv2.bitwise_not(m)
    nn, lb, ss, _ = cv2.connectedComponentsWithStats(inv)
    for j in range(1, nn):
        x, y, w, hh, a = ss[j]
        if not (x == 0 or y == 0 or x + w == W or y + hh == H):
            m[lb == j] = 255          # soap and tray inside the whale stay in
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, k(7))
    m = cv2.erode(m, k(3))
    a = np.clip(cv2.GaussianBlur(m, (0, 0), 1.3).astype(np.float32) / 255.0, 0, 1)
    # kill the yellow wall tint at the edge
    img = bgr.astype(np.float32)
    edge = (a > 0.02) & (a < 0.98)
    rgba = np.dstack([bgr, (a * 255).astype(np.uint8)])
    x, y, w, hh = cv2.boundingRect((a > 0.02).astype(np.uint8))
    whales[name] = rgba[y:y + hh, x:x + w].copy()
    print(name, w, hh)

# staggered column: peach (top, right), blue (middle, left), white (bottom, right)
order = [("peach", 70), ("blue", 0), ("white", 70)]
pitch = 262
cw = max(whales[n_].shape[1] + off for n_, off in order)
ch = pitch * 2 + max(whales[n_].shape[0] for n_, _ in order)
canvas = np.zeros((ch, cw, 4), np.uint8)
for idx, (n_, off) in enumerate(order):
    img = whales[n_]
    y0 = idx * pitch
    reg = canvas[y0:y0 + img.shape[0], off:off + img.shape[1]].astype(np.float32)
    a = (img[..., 3:4].astype(np.float32) / 255.0)
    ra = reg[..., 3:4] / 255.0
    outa = a + ra * (1 - a)
    col = (img[..., :3] * a + reg[..., :3] * ra * (1 - a)) / np.maximum(outa, 1e-6)
    canvas[y0:y0 + img.shape[0], off:off + img.shape[1]] = np.dstack([col, outa * 255]).astype(np.uint8)
cv2.imwrite(out_png, canvas)
mag = np.zeros((ch, cw, 3), np.float32)
mag[:] = (255, 0, 255)
a = canvas[..., 3:4] / 255.0
cv2.imwrite(out_check, np.clip(canvas[..., :3] * a + mag * (1 - a), 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
print("canvas", cw, ch)
