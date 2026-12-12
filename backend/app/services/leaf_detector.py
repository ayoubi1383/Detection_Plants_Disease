"""Stage-1 heuristic leaf gate: does the image contain a leaf of a plant?

Uses colour (green leaf mask in HSV) plus shape (largest contour area ratio
and solidity). No ML training required; the mask it returns is reused by the
Grad-CAM overlay and the damage estimator so all three agree on the leaf area.
"""
from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np

DEFAULT_MIN_GREEN_RATIO = 0.05
DEFAULT_MIN_BLOB_RATIO = 0.05
DEFAULT_MIN_SOLIDITY = 0.35


@dataclass
class LeafReport:
    is_leaf: bool
    green_ratio: float
    blob_ratio: float
    solidity: float
    leaf_mask: np.ndarray | None = None
    reason: str | None = None


def build_leaf_mask(img_rgb: np.ndarray) -> np.ndarray:
    """Binary (0/255) mask of *green* leaf pixels.

    Only true greens are kept (no yellow/brown): a wider hue range would also
    match skin, wood and beige tones and let non-leaf photos through the gate.
    Diseased leaves still carry plenty of green, so this does not reject them.
    """
    hsv = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2HSV)
    h, s, v = cv2.split(hsv)
    green = (h > 30) & (h < 90) & (s > 40) & (v > 40)
    mask = green.astype(np.uint8) * 255
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    return mask


def detect_leaf(
    img_rgb: np.ndarray,
    min_green_ratio: float = DEFAULT_MIN_GREEN_RATIO,
    min_blob_ratio: float = DEFAULT_MIN_BLOB_RATIO,
    min_solidity: float = DEFAULT_MIN_SOLIDITY,
) -> LeafReport:
    try:
        mask = build_leaf_mask(img_rgb)
        total = float(mask.size)
        green_ratio = float((mask > 0).sum() / total) if total else 0.0

        blob_ratio = 0.0
        solidity = 0.0
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if contours:
            largest = max(contours, key=cv2.contourArea)
            area = float(cv2.contourArea(largest))
            blob_ratio = area / total if total else 0.0
            hull_area = float(cv2.contourArea(cv2.convexHull(largest)))
            solidity = area / hull_area if hull_area > 0 else 0.0

        # A real leaf either has enough leaf-coloured area, or forms one
        # reasonably solid blob (covers leaves on busy/dark backgrounds whose
        # green mask is small but coherent). Only reject when neither holds.
        is_leaf = (
            green_ratio >= min_green_ratio
            or (blob_ratio >= min_blob_ratio and solidity >= min_solidity)
        )
        reason = None if is_leaf else _reason(green_ratio, blob_ratio, solidity)
        return LeafReport(
            is_leaf=is_leaf,
            green_ratio=round(green_ratio, 4),
            blob_ratio=round(blob_ratio, 4),
            solidity=round(solidity, 4),
            leaf_mask=mask,
            reason=reason,
        )
    except Exception:
        return LeafReport(
            is_leaf=True,
            green_ratio=0.0,
            blob_ratio=0.0,
            solidity=0.0,
            leaf_mask=None,
            reason="leaf_check_skipped",
        )


def _reason(green_ratio: float, blob_ratio: float, solidity: float) -> str:
    if green_ratio < DEFAULT_MIN_GREEN_RATIO and blob_ratio < DEFAULT_MIN_BLOB_RATIO:
        return "not_enough_leaf_color"
    if solidity < DEFAULT_MIN_SOLIDITY:
        return "leaf_shape_unclear"
    return "no_leaf"
