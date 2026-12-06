"""Bathroom Shelves + Soap Dishes: cut the wall-mounted set off the grey wall.

Third-party brand names on the sample bottles (Curel, Laneige and the small bottle labels) are painted out.
Usage: python3 -I scripts/cut_shelves.py <photo> <out_rgba.png> <out_check.jpg>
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

# ---- 1. paint out third-party brand text on the sample bottles
gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
mask = np.zeros((H, W), np.uint8)


def box_text(x0, y0, x1, y1, dark=150, sat=45):
    sub = (gray[y0:y1, x0:x1] < dark) | (hsv[y0:y1, x0:x1, 1] > sat)
    mask[y0:y1, x0:x1] |= sub.astype(np.uint8) * 255


box_text(515, 335, 675, 485, dark=190, sat=40)   # Curel label (blue band + text)
mask[285:325, 1085:1200] = 255                    # LANEIGE engraving
box_text(960, 800, 1075, 900, dark=140, sat=60)  # small label on the glass bottle
box_text(1115, 812, 1210, 884, dark=140, sat=60)  # small label on the white bottle
mask = cv2.dilate(mask, k(7))
clean = cv2.inpaint(bgr, mask, 6, cv2.INPAINT_TELEA)
# the two small bottle labels: frosted (strong blur) so the text cannot be read
for (x0, y0, x1, y1) in ((960, 800, 1075, 900), (1115, 812, 1210, 884)):
    reg = clean[y0:y1, x0:x1]
    blur = cv2.GaussianBlur(clean, (0, 0), 9)[y0:y1, x0:x1]
    m = np.zeros((y1 - y0, x1 - x0), np.float32)
    cv2.rectangle(m, (6, 6), (x1 - x0 - 6, y1 - y0 - 6), 1.0, -1)
    m = cv2.GaussianBlur(m, (0, 0), 4)[..., None]
    clean[y0:y1, x0:x1] = (reg * (1 - m) + blur * m).astype(np.uint8)

# ---- 2. mask: everything that is not the dark blue-grey wall
hsv = cv2.cvtColor(clean, cv2.COLOR_BGR2HSV)
v, s = hsv[..., 2], hsv[..., 1]
# product = white / silver / saturated colours; the wall is a dull grey-blue (saturation 31-50) or dark
prod = (((s < 28) & (v > 105)) | (v > 205) | (s > 80)).astype(np.uint8) * 255
strict = (((s < 26) & (v > 200)) | (s > 90)).astype(np.uint8) * 255
prod[:300] = strict[:300]
cv2.rectangle(prod, (1070, 210), (1200, 600), 255, -1)   # silver bottle: its shaded edge looks like the wall
for pad in ([(109, 371), (385, 371), (385, 474), (109, 474)], [(131, 852), (397, 852), (397, 967), (131, 967)]):  # clear adhesive pads
    cv2.fillPoly(prod, [np.array(pad, np.int32)], 255)
prod = cv2.morphologyEx(prod, cv2.MORPH_CLOSE, k(9))
prod = cv2.morphologyEx(prod, cv2.MORPH_OPEN, k(5))
n, lab, st, _ = cv2.connectedComponentsWithStats(prod)
keep = np.zeros_like(prod)
for i in range(1, n):
    if st[i, cv2.CC_STAT_AREA] > 8000:
        keep[lab == i] = 255
inv = cv2.bitwise_not(keep)
n, lab, st, _ = cv2.connectedComponentsWithStats(inv)
for i in range(1, n):
    x, y, w, h, a = st[i]
    if not (x == 0 or y == 0 or x + w == W or y + h == H):
        keep[lab == i] = 255
# refine the edge with GrabCut in a narrow band
gc = np.full((H, W), cv2.GC_PR_BGD, np.uint8)
gc[keep > 0] = cv2.GC_PR_FGD
gc[cv2.erode(keep, k(15)) > 0] = cv2.GC_FGD
gc[cv2.bitwise_not(cv2.dilate(keep, k(15))) > 0] = cv2.GC_BGD
bgd, fgd = np.zeros((1, 65)), np.zeros((1, 65))
cv2.grabCut(clean, gc, None, bgd, fgd, 4, cv2.GC_INIT_WITH_MASK)
m = np.where((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, k(5))
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
out = np.zeros_like(m)
for i in range(1, n):
    if st[i, cv2.CC_STAT_AREA] > 8000:
        out[lab == i] = 255
m = cv2.erode(out, k(3))
alpha = np.clip(cv2.GaussianBlur(m, (0, 0), 1.3).astype(np.float32) / 255.0, 0, 1)
rgba = np.dstack([clean, (alpha * 255).astype(np.uint8)])
x, y, w, h = cv2.boundingRect((alpha > 0.02).astype(np.uint8))
rgba = rgba[y:y + h, x:x + w]
cv2.imwrite(out_png, rgba)
mag = np.zeros_like(clean, dtype=np.float32)
mag[:] = (255, 0, 255)
cv2.imwrite(out_check, np.clip(clean * alpha[..., None] + mag * (1 - alpha[..., None]), 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
print("bbox", x, y, w, h)
