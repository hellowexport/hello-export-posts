"""Stainless steel lunch box: cut the whole box out of the owner's reference poster.

Usage: python3 -I scripts/cut_lunchbox.py <picture> <out_rgba.png> <out_check.jpg>
"""
import sys

import cv2
import numpy as np

src, out_png, out_check = sys.argv[1], sys.argv[2], sys.argv[3]
bgr = cv2.imread(src)
H, W = bgr.shape[:2]
k = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))

# hand-traced outline (a few pixels outside the real edge), clockwise from the top-left clip
poly = np.array([
    (650, 395), (658, 374), (722, 316), (755, 303), (792, 284), (836, 268), (900, 260), (950, 263),
    (983, 266), (1000, 263), (1099, 283), (1106, 305), (1150, 306), (1202, 316), (1234, 338),
    (1252, 375), (1253, 412), (1247, 440), (1232, 449), (1233, 500), (1226, 522), (1216, 530),
    (1214, 545), (1210, 565), (1193, 596), (1168, 626), (1139, 659), (1114, 692), (1089, 722),
    (1064, 747), (1039, 777), (1006, 813), (981, 843), (964, 869), (933, 893), (895, 938),
    (845, 997), (817, 1004), (780, 998), (763, 994), (723, 972), (663, 938), (590, 903),
    (519, 882), (479, 849), (450, 833), (435, 812), (415, 786), (383, 750), (371, 729),
    (364, 695), (367, 666), (383, 641), (410, 618), (424, 598), (427, 577), (443, 552),
    (488, 518), (511, 500), (546, 493), (578, 464), (601, 440), (648, 400),
], np.int32)
P = np.zeros((H, W), np.uint8)
cv2.fillPoly(P, [poly], 255)

gc = np.full((H, W), cv2.GC_BGD, np.uint8)
gc[cv2.dilate(P, k(5)) > 0] = cv2.GC_PR_BGD
gc[P > 0] = cv2.GC_PR_FGD
gc[cv2.erode(P, k(25)) > 0] = cv2.GC_FGD
bgd, fgd = np.zeros((1, 65)), np.zeros((1, 65))
cv2.grabCut(bgr, gc, None, bgd, fgd, 5, cv2.GC_INIT_WITH_MASK)
m = np.where((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
m = cv2.bitwise_and(m, P)
m = cv2.bitwise_or(m, cv2.erode(P, k(15)))      # keep the whole inner body
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, k(5))
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, k(9))
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
m = np.where(lab == big, 255, 0).astype(np.uint8)
alpha = np.clip(cv2.GaussianBlur(m, (0, 0), 1.3).astype(np.float32) / 255.0, 0, 1)

rgba = np.dstack([bgr, (alpha * 255).astype(np.uint8)])
x, y, w, h = cv2.boundingRect((alpha > 0.02).astype(np.uint8))
rgba = rgba[y:y + h, x:x + w]
cv2.imwrite(out_png, rgba)
a = rgba[..., 3:4].astype(np.float32) / 255.0
bg = np.zeros((h, w, 3), np.float32)
bg[:] = (180, 60, 220)
chk = np.clip(rgba[..., :3] * a + bg * (1 - a), 0, 255).astype(np.uint8)
cv2.imwrite(out_check, chk, [cv2.IMWRITE_JPEG_QUALITY, 92])
print("bbox", x, y, w, h)
