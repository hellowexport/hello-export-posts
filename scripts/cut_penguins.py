"""Penguin Toothbrush Holder: cut the three penguins out of the owner's real photo (table, bottle and text removed).

Usage: python3 -I scripts/cut_penguins.py <photo> <out_rgba.png> <out_check.jpg>
Result: black penguin on top, blue and pink below, as one RGBA image.
"""
import sys

import cv2
import numpy as np

sys.path.insert(0, "/home/claude/hello-export-posts/scripts")
from cutout_common import largest_components  # noqa

src, out_png, out_check = sys.argv[1], sys.argv[2], sys.argv[3]
bgr = cv2.imread(src)
H, W = bgr.shape[:2]
hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
k = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))


def poly_mask(pts):
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.array(pts, np.int32)], 255)
    return m


def fill_holes(m):
    inv = cv2.bitwise_not(m)
    n, lab, st, _ = cv2.connectedComponentsWithStats(inv)
    out = m.copy()
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if not (x == 0 or y == 0 or x + w == W or y + h == H):
            out[lab == i] = 255
    return out


def grab(roi, sure_fg, sure_bg, iters=6):
    gc = np.full((H, W), cv2.GC_BGD, np.uint8)
    gc[roi > 0] = cv2.GC_PR_FGD
    gc[sure_fg > 0] = cv2.GC_FGD
    gc[sure_bg > 0] = cv2.GC_BGD
    bgd, fgd = np.zeros((1, 65)), np.zeros((1, 65))
    cv2.grabCut(bgr, gc, None, bgd, fgd, iters, cv2.GC_INIT_WITH_MASK)
    return np.where((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)


h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
thermos = (((h >= 12) & (h <= 32) & (s > 140) & (v > 120)) | ((v < 45))).astype(np.uint8) * 255   # yellow band + black cap
thermos = cv2.dilate(thermos, k(5))
thermos[745:, :] = 0   # the bottle only exists above the penguins' feet

# ---- black penguin: dark body (+ enclosed white face / belly), cut off above the bottle and at the feet
black_roi = poly_mask([(262, 480), (285, 430), (326, 350), (340, 300), (342, 240), (365, 196), (430, 183), (500, 190), (545, 215),
                       (560, 260), (566, 330), (592, 400), (662, 416), (672, 440), (652, 476), (604, 458), (590, 520), (566, 560),
                       (520, 568), (440, 572), (380, 568), (336, 552), (330, 512), (300, 492), (280, 492)])
dark = ((v < 105) & (black_roi > 0)).astype(np.uint8) * 255
dark = cv2.morphologyEx(dark, cv2.MORPH_CLOSE, k(15))
black = fill_holes(dark)
black = cv2.bitwise_and(black, black_roi)
black = largest_components(cv2.morphologyEx(black, cv2.MORPH_OPEN, k(7)), keep=1, min_area=20000)
# round off the cut bottom so it reads as a body, not a slice
bot = poly_mask([(362, 480), (375, 525), (397, 553), (450, 566), (520, 562), (548, 550), (570, 520), (582, 480)])
black = np.where((bot > 0) | (black > 0), 255, 0).astype(np.uint8)
black = cv2.bitwise_and(black, black_roi)


def traced(pts, band=15):
    """Hand-traced silhouette, refined by GrabCut inside a narrow band along the edge."""
    p = poly_mask(pts)
    roi = cv2.dilate(p, k(2 * band + 1))
    feet = (((h >= 16) & (h <= 34) & (s > 110) & (v > 110) & (np.arange(H)[:, None] > 905)) & (p > 0)).astype(np.uint8) * 255
    feet = cv2.erode(feet, k(5))
    sure_fg = cv2.bitwise_or(cv2.erode(p, k(2 * band + 1)), feet)
    m = grab(roi, sure_fg, cv2.bitwise_or(thermos, cv2.bitwise_not(roi)), iters=5)
    m = fill_holes(cv2.morphologyEx(m, cv2.MORPH_CLOSE, k(7)))
    m = largest_components(cv2.morphologyEx(m, cv2.MORPH_OPEN, k(5)), keep=1, min_area=30000)
    return cv2.bitwise_and(m, cv2.dilate(p, k(2 * band + 1)))


blue = traced([(226, 534), (260, 533), (289, 537), (320, 560), (340, 585), (354, 615), (360, 650), (368, 685), (382, 706), (420, 724),
               (457, 744), (493, 770), (486, 781), (451, 799), (411, 809), (398, 831), (400, 875), (399, 912), (390, 925), (391, 935),
               (389, 947), (367, 962), (345, 973), (317, 967), (300, 957), (295, 959), (276, 975), (254, 987), (232, 991), (217, 984),
               (214, 962), (205, 951), (180, 933), (150, 906), (130, 882), (123, 876), (82, 878), (50, 859), (64, 841), (89, 800), (123, 756),
               (117, 716), (114, 688), (109, 650), (120, 603), (154, 559), (190, 540)])
pink = traced([(645, 525), (689, 524), (726, 537), (748, 562), (762, 594), (767, 634), (779, 656), (792, 691), (807, 716), (851, 747),
               (886, 757), (895, 769), (857, 794), (820, 799), (814, 825), (807, 875), (786, 915), (786, 931), (784, 944), (757, 955),
               (732, 959), (707, 953), (704, 937), (695, 931), (687, 944), (676, 959), (651, 969), (626, 966), (604, 956), (601, 937),
               (592, 935), (574, 917), (556, 890), (546, 860), (538, 834), (505, 838), (470, 836), (457, 834), (451, 822), (480, 790), (536, 719),
               (548, 669), (536, 634), (542, 600), (561, 562), (601, 534)])

# ---- tighten the stragglers: pure table-grey fringe pixels at the edge
def soft(m, e=1, b=1.4):
    m = cv2.erode(m, k(2 * e + 1)) if e else m
    return np.clip(cv2.GaussianBlur(m, (0, 0), b).astype(np.float32) / 255.0, 0, 1)


a_black, a_blue, a_pink = soft(black), soft(blue), soft(pink)
# paint order (back to front): black, blue, pink are never overlapping in the photo, so a plain sum is fine
alpha = np.clip(a_black + a_blue + a_pink, 0, 1)
rgba = np.dstack([bgr, (alpha * 255).astype(np.uint8)])
x, y, w, hh = cv2.boundingRect((alpha > 0.02).astype(np.uint8))
rgba = rgba[y:y + hh, x:x + w]
cv2.imwrite(out_png, rgba)
mag = np.zeros_like(bgr, dtype=np.float32)
mag[:] = (255, 0, 255)
chk = np.clip(bgr * alpha[..., None] + mag * (1 - alpha[..., None]), 0, 255).astype(np.uint8)
cv2.imwrite(out_check, chk[max(y - 20, 0):y + hh + 20, max(x - 20, 0):x + w + 20], [cv2.IMWRITE_JPEG_QUALITY, 92])
print("bbox", x, y, w, hh)
