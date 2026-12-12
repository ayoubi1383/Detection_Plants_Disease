from __future__ import annotations

import io
from pathlib import Path

import numpy as np
import pytest
from PIL import Image, ImageDraw

from app.services.leaf_classifier import leaf_classifier
from app.services.preprocessing import load_rgb

pytestmark = pytest.mark.skipif(not leaf_classifier.ready, reason="leaf model not available")

REPO = Path(__file__).resolve().parents[2]


def _green_blob_png(size: int = 256) -> bytes:
    img = Image.new("RGB", (size, size), (220, 252, 231))
    d = ImageDraw.Draw(img)
    d.ellipse([size / 2 - 75, size / 2 - 105, size / 2 + 75, size / 2 + 85], fill=(22, 163, 74))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_rejects_green_blob():
    is_leaf, prob = leaf_classifier.is_leaf(load_rgb(_green_blob_png()))
    assert prob is not None
    assert is_leaf is False


def test_rejects_flat_color():
    arr = np.full((256, 256, 3), 200, dtype=np.uint8)
    is_leaf, _ = leaf_classifier.is_leaf(arr)
    assert is_leaf is False


def test_accepts_real_leaf():
    root = REPO / "data" / "validation" / "color"
    imgs = [p for p in root.rglob("*") if p.suffix.lower() in (".jpg", ".jpeg")]
    if not imgs:
        pytest.skip("no leaf images available")
    is_leaf, prob = leaf_classifier.is_leaf(load_rgb(imgs[0].read_bytes()))
    assert is_leaf is True
    assert prob is not None and prob >= leaf_classifier.threshold
