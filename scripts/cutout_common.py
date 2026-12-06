"""Shared helpers for putting a real product on a clean white background.

The product pixels are never repainted: only the area around the product is replaced by white,
and a soft contact shadow is added so the product does not look like it is floating.
"""
import cv2
import numpy as np


def feather(mask, erode=1, blur=1.6):
    """Binary mask (0/255 uint8) -> soft alpha (0..1 float)."""
    m = mask.copy()
    if erode > 0:
        m = cv2.erode(m, np.ones((3, 3), np.uint8), iterations=erode)
    m = cv2.GaussianBlur(m, (0, 0), blur)
    return np.clip(m.astype(np.float32) / 255.0, 0, 1)


def shadow_layer(shape, ellipses, strength=0.30, blur=18):
    """ellipses: list of (cx, cy, rx, ry). Returns a 0..1 darkness map."""
    sh = np.zeros(shape[:2], np.float32)
    for cx, cy, rx, ry in ellipses:
        cv2.ellipse(sh, (int(cx), int(cy)), (int(rx), int(ry)), 0, 0, 360, 1.0, -1)
    sh = cv2.GaussianBlur(sh, (0, 0), blur)
    return np.clip(sh * strength, 0, 1)


def compose_on_white(bgr, alpha, shadow=None):
    out = np.full_like(bgr, 255, dtype=np.float32)
    if shadow is not None:
        out *= (1 - shadow)[..., None]
    a = alpha[..., None]
    out = bgr.astype(np.float32) * a + out * (1 - a)
    return np.clip(out, 0, 255).astype(np.uint8)


def on_colour(bgr, alpha, colour=(255, 0, 255)):
    """Check view: product on magenta, so halos and holes are easy to see."""
    bg = np.zeros_like(bgr, dtype=np.float32)
    bg[:] = colour
    a = alpha[..., None]
    return np.clip(bgr.astype(np.float32) * a + bg * (1 - a), 0, 255).astype(np.uint8)


def largest_components(mask, keep=1, min_area=2000):
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    idx = [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] >= min_area]
    idx.sort(key=lambda i: -stats[i, cv2.CC_STAT_AREA])
    out = np.zeros_like(mask)
    for i in idx[:keep]:
        out[lab == i] = 255
    return out


def hull_fill(mask):
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    out = np.zeros_like(mask)
    for c in cnts:
        cv2.fillPoly(out, [cv2.convexHull(c)], 255)
    return out
