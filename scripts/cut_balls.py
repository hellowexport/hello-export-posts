import sys

import cv2
import numpy as np

sys.path.insert(0, "/home/claude/scripts")
from cutout_common import *  # noqa

src = sys.argv[1]
out_white, out_check = sys.argv[2], sys.argv[3]
bgr = cv2.imread(src)
hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
mask = ((hsv[..., 1] > 70) & (hsv[..., 2] > 45)).astype(np.uint8) * 255
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
mask = largest_components(mask, keep=3, min_area=20000)
# fill the inside of each ball (metal ring on top, seams) but do NOT take the full convex hull:
# the hull also swallowed a tan wedge of shadow under the yellow ball.
inv = cv2.bitwise_not(mask)
n_, lab_, st_, _ = cv2.connectedComponentsWithStats(inv)
filled = mask.copy()
for i in range(1, n_):
    x, y, w, h, a = st_[i]
    touches = x == 0 or y == 0 or x + w == mask.shape[1] or y + h == mask.shape[0]
    if not touches and a < 60000:
        filled[lab_ == i] = 255
hull = hull_fill(mask)
near = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (29, 29)))
mask = cv2.bitwise_or(filled, cv2.bitwise_and(hull, near))
mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))

# the three balls: contact shadows under each
n, lab, stats, cent = cv2.connectedComponentsWithStats(mask)
ell = []
for i in range(1, n):
    x, y, w, h, a = stats[i]
    ell.append((x + w / 2, y + h - 6, w * 0.42, h * 0.07))
    print("ball", i, "bbox", x, y, w, h)
alpha = feather(mask, erode=1, blur=1.4)
white = compose_on_white(bgr, alpha, shadow_layer(bgr.shape, ell, strength=0.34, blur=14))
cv2.imwrite(out_white, white, [cv2.IMWRITE_JPEG_QUALITY, 95])
cv2.imwrite(out_check, on_colour(bgr, alpha), [cv2.IMWRITE_JPEG_QUALITY, 92])
