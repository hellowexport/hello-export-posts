"""Steel Tray Lunch Box: cut the box out of the reference photo and put it on clean white.

Usage: python3 -I scripts/cut_lunch2.py <photo> <out_white.jpg> <out_check.jpg>
The box touches the left edge of the photo, so the cutout keeps that straight edge (it bleeds off the post).
"""
import sys

import cv2
import numpy as np

sys.path.insert(0, "/home/claude/hello-export-posts/scripts")
from cutout_common import *  # noqa

src, out_white, out_check = sys.argv[1], sys.argv[2], sys.argv[3]
bgr = cv2.imread(src)
H, W = bgr.shape[:2]

# rough outline of the box in photo pixels (read off the grid views), a little generous
outline = [(0, 396), (64, 394), (107, 346), (150, 292), (170, 280), (232, 218), (243, 208), (286, 186), (343, 166),
           (407, 150), (516, 150), (557, 160), (614, 178), (646, 200), (661, 236), (656, 272), (647, 328), (623, 378),
           (602, 414), (580, 424), (560, 442), (545, 470), (524, 506), (500, 545), (492, 580), (470, 635), (452, 668),
           (436, 700), (417, 725), (400, 752), (380, 778), (355, 794), (330, 797), (300, 792), (270, 783), (240, 774),
           (205, 764), (170, 752), (136, 741), (100, 731), (0, 690)]
poly = np.zeros((H, W), np.uint8)
cv2.fillPoly(poly, [np.array(outline, np.int32)], 255)

k = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
sure_fg = cv2.erode(poly, k(31))
sure_bg = cv2.bitwise_not(cv2.dilate(poly, k(25)))
gc = np.full((H, W), cv2.GC_PR_BGD, np.uint8)
gc[poly > 0] = cv2.GC_PR_FGD
gc[sure_fg > 0] = cv2.GC_FGD
gc[sure_bg > 0] = cv2.GC_BGD
bgd, fgd = np.zeros((1, 65)), np.zeros((1, 65))
cv2.grabCut(bgr, gc, None, bgd, fgd, 6, cv2.GC_INIT_WITH_MASK)
gcm = np.where((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)

# the navy body against the navy mat is where grabCut struggles: there trust the traced outline instead
ref = cv2.erode(poly, k(5))
mask = cv2.bitwise_and(gcm, cv2.dilate(poly, k(9)))
band_navy = np.zeros((H, W), np.uint8)
cv2.fillPoly(band_navy, [np.array([(660, 330), (720, 330), (720, 800), (240, 800), (240, 772), (360, 770), (470, 640), (560, 450)], np.int32)], 255)
mask = np.where(band_navy > 0, ref, mask).astype(np.uint8)
mask = largest_components(mask, keep=1, min_area=50000)
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k(9))
mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, k(5))
# fill holes (the clear lid must stay solid)
inv = cv2.bitwise_not(mask)
n, lab, st, _ = cv2.connectedComponentsWithStats(inv)
for i in range(1, n):
    x, y, w, h, a = st[i]
    if not (x == 0 or y == 0 or x + w == W or y + h == H):
        mask[lab == i] = 255
# keep the straight photo edge straight
mask[:, :2] = np.where(poly[:, :2] > 0, 255, mask[:, :2])

alpha = feather(mask, erode=1, blur=1.3)
ell = [(400, 800, 190, 14), (200, 770, 160, 12)]
white_img = compose_on_white(bgr, alpha, shadow_layer(bgr.shape, ell, strength=0.38, blur=15))
cv2.imwrite(out_white, white_img, [cv2.IMWRITE_JPEG_QUALITY, 95])
cv2.imwrite(out_check, on_colour(bgr, alpha), [cv2.IMWRITE_JPEG_QUALITY, 92])
ys, xs = np.where(mask > 0)
print("mask bbox", xs.min(), ys.min(), xs.max(), ys.max())
