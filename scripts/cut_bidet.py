"""Portable Bidet: cut the box, bottle, spare nozzle caps and pouch out of the owner's reference photo (white background).

Usage: python3 -I scripts/cut_bidet.py <photo> <out_rgba.png> <out_check.jpg>
The source is only 500 px wide, so the cutout is enlarged 2x with a light sharpen.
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
gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)

obj = (((gray < 243) | (hsv[..., 1] > 28))).astype(np.uint8) * 255
obj = cv2.morphologyEx(obj, cv2.MORPH_CLOSE, k(5))
# the white carton: a plain rectangle
box = np.zeros((H, W), np.uint8)
cv2.fillPoly(box, [np.array([(3, 2), (187, 1), (189, 498), (3, 499)], np.int32)], 255)
cap = np.zeros((H, W), np.uint8)
cv2.fillPoly(cap, [np.array([(361, 101), (362, 78), (372, 62), (388, 57), (401, 63), (407, 80), (406, 101)], np.int32)], 255)  # clear spare cap (almost white)
mask = cv2.bitwise_or(cv2.bitwise_or(obj, box), cap)
n, lab, st, _ = cv2.connectedComponentsWithStats(mask)
keep = np.zeros_like(mask)
for i in range(1, n):
    if st[i, cv2.CC_STAT_AREA] >= 120:
        keep[lab == i] = 255
mask = keep
inv = cv2.bitwise_not(mask)
n, lab, st, _ = cv2.connectedComponentsWithStats(inv)
for i in range(1, n):
    x, y, w, h, a = st[i]
    if not (x == 0 or y == 0 or x + w == W or y + h == H):
        mask[lab == i] = 255

# enlarge 2x, soften the edge, light sharpen
S = 2
big = cv2.resize(bgr, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
blur = cv2.GaussianBlur(big, (0, 0), 1.4)
big = cv2.addWeighted(big, 1.6, blur, -0.6, 0)
m_big = cv2.resize(mask, None, fx=S, fy=S, interpolation=cv2.INTER_LINEAR)
m_big = cv2.erode((m_big > 127).astype(np.uint8) * 255, k(3))
alpha = np.clip(cv2.GaussianBlur(m_big, (0, 0), 1.6).astype(np.float32) / 255.0, 0, 1)
rgba = np.dstack([big, (alpha * 255).astype(np.uint8)])
x, y, w, h = cv2.boundingRect((alpha > 0.02).astype(np.uint8))
rgba = rgba[y:y + h, x:x + w]
cv2.imwrite(out_png, rgba)
mag = np.zeros_like(big, dtype=np.float32)
mag[:] = (255, 0, 255)
chk = np.clip(big * alpha[..., None] + mag * (1 - alpha[..., None]), 0, 255).astype(np.uint8)
cv2.imwrite(out_check, chk, [cv2.IMWRITE_JPEG_QUALITY, 92])
print("bbox", x, y, w, h)
