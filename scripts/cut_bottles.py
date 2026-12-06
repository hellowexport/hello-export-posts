import sys

import cv2
import numpy as np

sys.path.insert(0, "/home/claude/scripts")
from cutout_common import *  # noqa

src, out_white, out_check = sys.argv[1], sys.argv[2], sys.argv[3]
bgr = cv2.imread(src)
H, W = bgr.shape[:2]

# outlines read off a grid view (display px of a 0.9x crop that starts at (200, 330))
def conv(poly):
    return np.array([[200 + u / 0.9, 330 + v / 0.9] for u, v in poly], np.int32)


black = [(150, 58), (245, 62), (250, 110), (290, 140), (300, 175), (302, 225), (330, 265), (332, 300), (332, 820),
         (310, 860), (275, 872), (70, 868), (48, 850), (46, 290), (46, 240), (92, 225), (92, 160), (130, 130), (138, 110), (140, 70)]
white = [(440, 95), (527, 95), (530, 130), (562, 170), (565, 215), (558, 240), (585, 275), (587, 300), (587, 760), (548, 830),
         (500, 833), (350, 812), (333, 790), (332, 270), (345, 260), (360, 240), (352, 195), (338, 215), (362, 170), (440, 130)]
pink = [(660, 122), (735, 122), (745, 160), (780, 200), (785, 235), (780, 262), (805, 275), (805, 300), (803, 760), (785, 795),
        (595, 800), (580, 780), (578, 310), (588, 290), (605, 262), (603, 230), (612, 205), (650, 170)]
poly_mask = np.zeros((H, W), np.uint8)
for p in (black, white, pink):
    cv2.fillPoly(poly_mask, [conv(p)], 255)

k = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
sure_fg = cv2.erode(poly_mask, k(25))
sure_bg = cv2.bitwise_not(cv2.dilate(poly_mask, k(31)))
gc = np.full((H, W), cv2.GC_PR_BGD, np.uint8)
gc[poly_mask > 0] = cv2.GC_PR_FGD
gc[sure_fg > 0] = cv2.GC_FGD
gc[sure_bg > 0] = cv2.GC_BGD
bgd, fgd = np.zeros((1, 65)), np.zeros((1, 65))
cv2.grabCut(bgr, gc, None, bgd, fgd, 6, cv2.GC_INIT_WITH_MASK)
mask = np.where((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
mask = largest_components(mask, keep=3, min_area=20000)
# remove thin specks, then fill clear windows (holes inside the bottles keep their original pixels)
mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, k(5))
inv = cv2.bitwise_not(mask)
n, lab, st, _ = cv2.connectedComponentsWithStats(inv)
holes = np.zeros_like(mask)
for i in range(1, n):
    x, y, w, h, a = st[i]
    touches = x == 0 or y == 0 or x + w == W or y + h == H
    if not touches:
        holes[lab == i] = 255
mask = cv2.bitwise_or(mask, holes)

alpha = feather(mask, erode=1, blur=1.5)
# clear windows: show them lightly (as clear plastic over white) instead of the old grey wall
img = bgr.astype(np.float32)
lift = cv2.GaussianBlur(holes, (0, 0), 2).astype(np.float32)[..., None] / 255.0 * 0.45
img = img * (1 - lift) + 255 * lift
img = np.clip(img, 0, 255).astype(np.uint8)

ell = [(400, 1298, 150, 15), (697, 1254, 125, 13), (962, 1221, 118, 12)]
white_img = compose_on_white(img, alpha, shadow_layer(bgr.shape, ell, strength=0.40, blur=16))
cv2.imwrite(out_white, white_img, [cv2.IMWRITE_JPEG_QUALITY, 95])
cv2.imwrite(out_check, on_colour(bgr, alpha), [cv2.IMWRITE_JPEG_QUALITY, 92])
ys, xs = np.where(mask > 0)
print("mask bbox", xs.min(), ys.min(), xs.max(), ys.max(), "holes px", int((holes > 0).sum()))
