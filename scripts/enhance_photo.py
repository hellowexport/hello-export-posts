"""Gentle, honest photo clean-up for product photos (the product's colour and shape are never changed).

Usage: python3 -I enhance_photo.py <input.jpg> <output.jpg>

Steps: fix a clear colour cast (capped), lift a dark exposure (capped), local contrast (CLAHE on lightness),
+8% colour richness, light sharpening. Dimensions stay the same, so the crops in catalog.json still fit.
"""
import sys

import cv2
import numpy as np


def enhance(bgr):
    img = bgr.astype(np.float32)

    # 1. colour cast: look only at near-neutral mid-tone pixels and correct at most 6%
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    mask = (hsv[..., 1] < 40) & (hsv[..., 2] > 70) & (hsv[..., 2] < 235)
    if mask.sum() > 2000:
        mean = img[mask].mean(axis=0)
        gain = mean.mean() / np.maximum(mean, 1)
        gain = np.clip(gain, 0.94, 1.06)
        img *= gain

    # 2. exposure: bring the average lightness towards ~135, but only within a safe range
    img = np.clip(img, 0, 255)
    lab = cv2.cvtColor(img.astype(np.uint8), cv2.COLOR_BGR2LAB)
    L = lab[..., 0].astype(np.float32)
    mean_l = L.mean()
    # p < 1 brightens. Only dark photos are lifted (p between 0.82 and 1.0); bright photos are left alone.
    gamma = float(np.clip(np.log(135 / 255) / np.log(max(mean_l, 1) / 255), 0.82, 1.0))
    L = 255 * (L / 255) ** gamma
    # 3. local contrast on lightness only
    clahe = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(8, 8))
    L_g = np.clip(L, 0, 255).astype(np.uint8)
    L_c = clahe.apply(L_g).astype(np.float32)
    lab[..., 0] = np.clip(0.6 * L_c + 0.4 * L_g.astype(np.float32), 0, 255).astype(np.uint8)
    out = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)

    # 4. colour richness +8%
    hsv = cv2.cvtColor(out, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.08, 0, 255)
    out = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)

    # 5. light sharpening
    blur = cv2.GaussianBlur(out, (0, 0), 1.4)
    out = cv2.addWeighted(out, 1.55, blur, -0.55, 0)
    return out, float(mean_l), float(gamma)


if __name__ == "__main__":
    src = cv2.imread(sys.argv[1])
    out, mean_l, gamma = enhance(src)
    cv2.imwrite(sys.argv[2], out, [cv2.IMWRITE_JPEG_QUALITY, 95])
    diff = np.abs(out.astype(np.float32) - src.astype(np.float32)).mean()
    print(f"{sys.argv[1]} -> {sys.argv[2]}  mean lightness {mean_l:.0f}, gamma {gamma:.2f}, avg change {diff:.1f}/255")
