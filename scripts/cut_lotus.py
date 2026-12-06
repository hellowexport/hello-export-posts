"""Lotus Soap Dish (dual layer): cut the two purple dishes, soap and hook out of the owner's reference picture.

Usage: python3 -I scripts/cut_lotus.py <picture> <out_rgba.png> <out_check.jpg>
"""
import sys

import cv2
import numpy as np

src, out_png, out_check = sys.argv[1], sys.argv[2], sys.argv[3]
bgr = cv2.imread(src)
H, W = bgr.shape[:2]
k = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]

roi = np.zeros((H, W), np.uint8)
cv2.rectangle(roi, (515, 182), (985, 1000), 255, -1)
cv2.rectangle(roi, (985, 262), (1110, 1000), 255, -1)
purple = (((h >= 122) & (h <= 165) & (s > 38) & (v > 110)) & (roi > 0)).astype(np.uint8) * 255
purple = cv2.morphologyEx(purple, cv2.MORPH_CLOSE, k(9))

extra = np.zeros((H, W), np.uint8)
cv2.ellipse(extra, (790, 318), (148, 50), -3, 0, 360, 255, -1)                       # soap
cv2.polylines(extra, [np.array([(789, 455), (796, 480), (820, 500), (850, 515), (868, 545), (872, 580)], np.int32)], False, 255, 22)  # hook
cv2.ellipse(extra, (886, 625), (64, 96), 0, 0, 360, 255, -1)                        # adhesive oval
m = cv2.bitwise_or(purple, extra)
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
keep = np.zeros_like(m)
for i in range(1, n):
    if st[i, cv2.CC_STAT_AREA] > 4000:
        keep[lab == i] = 255
inv = cv2.bitwise_not(keep)
n, lab, st, _ = cv2.connectedComponentsWithStats(inv)
for i in range(1, n):
    x, y, w, hh, a = st[i]
    if not (x == 0 or y == 0 or x + w == W or y + hh == H):
        keep[lab == i] = 255
# refine the edge with GrabCut in a narrow band
gc = np.full((H, W), cv2.GC_PR_BGD, np.uint8)
gc[keep > 0] = cv2.GC_PR_FGD
gc[cv2.erode(keep, k(9)) > 0] = cv2.GC_FGD
gc[cv2.bitwise_not(cv2.dilate(keep, k(9))) > 0] = cv2.GC_BGD
bgd, fgd = np.zeros((1, 65)), np.zeros((1, 65))
cv2.grabCut(bgr, gc, None, bgd, fgd, 4, cv2.GC_INIT_WITH_MASK)
mm = np.where((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
mm = cv2.morphologyEx(mm, cv2.MORPH_OPEN, k(5))
mm = cv2.erode(mm, k(3))
alpha = np.clip(cv2.GaussianBlur(mm, (0, 0), 1.2).astype(np.float32) / 255.0, 0, 1)
rgba = np.dstack([bgr, (alpha * 255).astype(np.uint8)])
x, y, w, hh = cv2.boundingRect((alpha > 0.02).astype(np.uint8))
rgba = rgba[y:y + hh, x:x + w]
cv2.imwrite(out_png, rgba)
mag = np.zeros_like(bgr, dtype=np.float32)
mag[:] = (255, 0, 255)
chk = np.clip(bgr * alpha[..., None] + mag * (1 - alpha[..., None]), 0, 255).astype(np.uint8)
cv2.imwrite(out_check, chk[max(y - 10, 0):y + hh + 10, max(x - 10, 0):x + w + 10], [cv2.IMWRITE_JPEG_QUALITY, 92])
print("bbox", x, y, w, hh)
