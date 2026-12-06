"""Jaysuing Universal Super Glue: cut the bottle and the carton out of the hand-held reference photo
and stand them on clean white (no hand, no floor, no shoes).

Usage: python3 -I scripts/cut_glue.py <photo> <out_white.jpg> <out_check.jpg>
"""
import sys

import cv2
import numpy as np

sys.path.insert(0, "/home/claude/hello-export-posts/scripts")
from cutout_common import *  # noqa

src, out_white, out_check = sys.argv[1], sys.argv[2], sys.argv[3]
bgr = cv2.imread(src)
H, W = bgr.shape[:2]
k = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))

box_poly = [(342, 158), (676, 152), (702, 1148), (376, 1158)]
bottle_poly = [(184, 230), (250, 230), (258, 267), (283, 404), (304, 477), (318, 525), (318, 625), (344, 656), (367, 709),
               (374, 1014), (367, 1056), (302, 1083), (165, 1083), (118, 1067), (102, 993), (102, 698), (123, 662),
               (153, 630), (150, 521), (165, 446), (184, 298)]


def cut(poly, er, di, iters=5):
    pm = np.zeros((H, W), np.uint8)
    cv2.fillPoly(pm, [np.array(poly, np.int32)], 255)
    gc = np.full((H, W), cv2.GC_PR_BGD, np.uint8)
    gc[pm > 0] = cv2.GC_PR_FGD
    gc[cv2.erode(pm, k(er)) > 0] = cv2.GC_FGD
    gc[cv2.bitwise_not(cv2.dilate(pm, k(di))) > 0] = cv2.GC_BGD
    bgd, fgd = np.zeros((1, 65)), np.zeros((1, 65))
    cv2.grabCut(bgr, gc, None, bgd, fgd, iters, cv2.GC_INIT_WITH_MASK)
    m = np.where((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    m = largest_components(m, keep=1, min_area=20000)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, k(9))
    inv = cv2.bitwise_not(m)
    n, lab, st, _ = cv2.connectedComponentsWithStats(inv)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if not (x == 0 or y == 0 or x + w == W or y + h == H):
            m[lab == i] = 255
    return m, pm


box_m, box_p = cut(box_poly, 25, 21)
# the carton is a plain rectangle: keep it inside its traced outline
box_m = cv2.bitwise_and(box_m, cv2.dilate(box_p, k(5)))
bot_m, bot_p = cut(bottle_poly, 21, 25)
bot_m = cv2.bitwise_and(bot_m, cv2.dilate(bot_p, k(9)))
mask = cv2.bitwise_or(box_m, bot_m)

# straighten the slight lean, then compose
ang = float(sys.argv[4]) if len(sys.argv) > 4 else -1.6
M = cv2.getRotationMatrix2D((540, 650), ang, 1.0)
rb = cv2.warpAffine(bgr, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
rm = cv2.warpAffine(mask, M, (W, H), flags=cv2.INTER_LINEAR)
rm = (rm > 127).astype(np.uint8) * 255
alpha = feather(rm, erode=1, blur=1.3)


def pt(x, y):
    v = M @ np.array([x, y, 1.0])
    return v[0], v[1]


bx, by = pt(235, 1083)
cx, cy = pt(540, 1152)
ell = [(cx, cy + 2, 190, 13), (bx + 12, by + 3, 150, 12)]
white_img = compose_on_white(rb, alpha, shadow_layer(bgr.shape, ell, strength=0.42, blur=14))
cv2.imwrite(out_white, white_img, [cv2.IMWRITE_JPEG_QUALITY, 95])
cv2.imwrite(out_check, on_colour(rb, alpha), [cv2.IMWRITE_JPEG_QUALITY, 92])
ys, xs = np.where(rm > 0)
print("mask bbox", xs.min(), ys.min(), xs.max(), ys.max())
if len(sys.argv) > 5:  # transparent cutout for the feature posters
    rgba = np.dstack([rb, (alpha * 255).astype(np.uint8)])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    cv2.imwrite(sys.argv[5], rgba)
