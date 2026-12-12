"""Estimate leaf damage percentage from colour cues (OpenCV heuristic).

PlantVillage has no pixel-level damage masks, so — as the proposal states — this
is an *estimate*: brown/yellow lesion pixels relative to the green leaf area.
"""
from __future__ import annotations

import cv2
import numpy as np


def estimate_damage(img_rgb: np.ndarray, heatmap: np.ndarray | None = None,
                    leaf_mask: np.ndarray | None = None) -> int:
    """Return an integer damage percentage in [0, 100]."""
    try:
        hsv = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2HSV)
        h, s, v = cv2.split(hsv)

        green = ((h > 30) & (h < 95) & (s > 40) & (v > 40))
        brown = ((h >= 5) & (h <= 30) & (s > 50) & (v > 40) & (v < 200))
        yellow = ((h > 20) & (h <= 35) & (s > 90) & (v > 150))

        if leaf_mask is not None and leaf_mask.shape == green.shape:
            inside = leaf_mask > 0
            green &= inside
            brown &= inside
            yellow &= inside

        leaf = int(green.sum()) + int(brown.sum())
        lesion = int(brown.sum()) + int(yellow.sum())
        if leaf < 50:
            return 0
        pct = 100.0 * lesion / max(1, leaf)

        if heatmap is not None:
            hm = cv2.resize(np.asarray(heatmap, dtype=np.float32), (green.shape[1], green.shape[0]))
            if leaf_mask is not None and leaf_mask.shape == green.shape:
                hm = hm * (leaf_mask > 0)
            hot = float((hm > 0.5).mean())
            pct = 0.5 * pct + 0.5 * (hot * 100.0)

        return int(np.clip(round(pct), 0, 100))
    except Exception:
        return 0
