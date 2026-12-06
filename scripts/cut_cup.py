"""Clear Cup with Bulb: put the clear plastic cup on clean white.

The cup is see-through, so a normal cutout would keep the old dark wall visible inside it. Instead the old
background is estimated and removed (signal = pixel - background, added on white), so the plastic keeps its
edges, reflections and shading but the wall/table behind it is gone. The teal rim and bulb are opaque and are
kept as they are.

Usage: python3 -I scripts/cut_cup.py <photo> <out_white.jpg> <out_check.jpg>
"""
import sys

import cv2
import numpy as np

sys.path.insert(0, "/home/claude/hello-export-posts/scripts")
from cutout_common import *  # noqa

src, out_white, out_check = sys.argv[1], sys.argv[2], sys.argv[3]
GAIN = float(sys.argv[4]) if len(sys.argv) > 4 else 1.35
bgr = cv2.imread(src)
H, W = bgr.shape[:2]
k = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
f = bgr.astype(np.float32)
gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)

# ---- horizon (wall / table edge) from two clean strips left and right of the cup
XL, XR = (270, 340), (1050, 1120)


def horizon(xs):
    prof = gray[640:880, xs[0]:xs[1]].mean(axis=1)
    g = np.gradient(cv2.GaussianBlur(prof.reshape(-1, 1), (0, 0), 3).ravel())
    return 640 + int(np.argmax(g))


yl, yr = horizon(XL), horizon(XR)
xl, xr = (XL[0] + XL[1]) / 2, (XR[0] + XR[1]) / 2
slope = (yr - yl) / (xr - xl)
hz = lambda x: yl + slope * (x - xl)
print("horizon left/right", yl, yr)

# ---- background model: per row (relative to the horizon) blend between the left and right strip colours
rel = np.arange(-420, 260)
Ls = np.zeros((len(rel), 3), np.float32)
Rs = np.zeros((len(rel), 3), np.float32)
for i, r in enumerate(rel):
    for strip, arr in ((XL, Ls), (XR, Rs)):
        xs = np.arange(strip[0], strip[1])
        ys = np.clip((r + hz(xs)).astype(int), 0, H - 1)
        arr[i] = f[ys, xs].mean(axis=0)
Ls = cv2.GaussianBlur(Ls, (1, 0), 0) if False else Ls
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
ri = np.clip(yy - (yl + slope * (xx - xl)) - rel[0], 0, len(rel) - 1.001)
i0 = ri.astype(int)
fr = (ri - i0)[..., None]
Lc = Ls[i0] * (1 - fr) + Ls[np.minimum(i0 + 1, len(rel) - 1)] * fr
Rc = Rs[i0] * (1 - fr) + Rs[np.minimum(i0 + 1, len(rel) - 1)] * fr
t = np.clip((xx - xl) / (xr - xl), 0, 1)[..., None]
bg_est = Lc * (1 - t) + Rc * t

# ---- clear plastic: funnel (wall + table behind it) -> white + signal
funnel = np.array([(425, 585), (955, 585), (948, 700), (905, 890), (888, 905), (516, 905), (430, 700)], np.int32)
fmask = np.zeros((H, W), np.uint8)
cv2.fillPoly(fmask, [funnel], 255)
sig = f - bg_est
clear_funnel = np.clip(255 + GAIN * sig, 0, 255)

# ---- clear plastic: stem, base and tube (already in front of the white table) -> lift the table tone to white
stem = np.array([(516, 880), (566, 925), (566, 1036), (558, 1083), (534, 1136), (498, 1166), (498, 1184), (528, 1212),
                 (593, 1234), (705, 1243), (822, 1232), (897, 1202), (921, 1176), (910, 1146), (878, 1118), (855, 1083),
                 (845, 1036), (848, 1012), (905, 1010), (915, 930), (883, 880)], np.int32)
smask = np.zeros((H, W), np.uint8)
cv2.fillPoly(smask, [stem], 255)
tab = np.median(f[1240:1300, 560:860].reshape(-1, 3), axis=0)
tab = np.maximum(tab, 200)
clear_stem = np.clip(f * (250.0 / tab), 0, 255)

# ---- opaque teal parts: rim and bulb
b, g, r = f[..., 0], f[..., 1], f[..., 2]
teal = (((g + b) / 2 - r) > 22) & (g > 90)
roi = np.zeros((H, W), np.uint8)
cv2.rectangle(roi, (290, 360), (1345, 1110), 255, -1)
tm = (teal & (roi > 0)).astype(np.uint8) * 255
tm = cv2.morphologyEx(tm, cv2.MORPH_CLOSE, k(9))
tm = largest_components(tm, keep=2, min_area=8000)
inv = cv2.bitwise_not(tm)
n, lab, st, _ = cv2.connectedComponentsWithStats(inv)
for i in range(1, n):
    x, y, w, h, a = st[i]
    if not (x == 0 or y == 0 or x + w == W or y + h == H):
        tm[lab == i] = 255
tm = cv2.GaussianBlur(tm, (0, 0), 4)
tm = ((tm > 120).astype(np.uint8)) * 255
tm = cv2.morphologyEx(tm, cv2.MORPH_OPEN, k(7))
tm = cv2.dilate(tm, k(3))

out = np.full_like(f, 255.0)
a_f = feather(fmask, erode=2, blur=3.0)[..., None]
out = clear_funnel * a_f + out * (1 - a_f)
a_s = feather(smask, erode=2, blur=2.5)[..., None]
out = clear_stem * a_s + out * (1 - a_s)
a_t = feather(tm, erode=1, blur=1.2)[..., None]
out = f * a_t + out * (1 - a_t)

# soft contact shadows on the white
sh = shadow_layer(bgr.shape, [(705, 1236, 235, 17), (1085, 1176, 200, 13)], strength=0.34, blur=15)
sh_only = np.clip(1 - (sh * (1 - np.clip(a_s[..., 0] + a_t[..., 0], 0, 1))), 0, 1)
out = out * sh_only[..., None]
white_img = np.clip(out, 0, 255).astype(np.uint8)
cv2.imwrite(out_white, white_img, [cv2.IMWRITE_JPEG_QUALITY, 95])
chk = np.clip(white_img.astype(np.float32) * 0.0 + 0, 0, 255)
alpha_any = np.clip(a_f[..., 0] + a_s[..., 0] + a_t[..., 0], 0, 1)
cv2.imwrite(out_check, on_colour(white_img, alpha_any), [cv2.IMWRITE_JPEG_QUALITY, 92])
print("teal px", int((tm > 0).sum()))
