from __future__ import annotations

import io

import numpy as np
import pytest
from PIL import Image

from app.services import preprocessing
from app.services.leaf_detector import detect_leaf


def _gray_png(value: int = 200, size: tuple[int, int] = (480, 640)) -> bytes:
    h, w = size
    arr = np.full((h, w, 3), value, dtype=np.uint8)
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="PNG")
    return buf.getvalue()


def test_green_leaf_detected(good_png):
    report = detect_leaf(preprocessing.load_rgb(good_png))
    assert report.is_leaf is True
    assert report.leaf_mask is not None
    assert report.green_ratio > 0.5


def test_uniform_gray_is_not_leaf():
    report = detect_leaf(preprocessing.load_rgb(_gray_png()))
    assert report.is_leaf is False
    assert report.green_ratio < 0.12


def test_tiny_green_speck_rejected():
    arr = np.full((480, 640, 3), 240, dtype=np.uint8)
    arr[100:104, 100:104] = (34, 139, 34)
    report = detect_leaf(arr)
    assert report.is_leaf is False


@pytest.mark.parametrize(
    "color",
    [
        (225, 185, 155),  # skin
        (140, 95, 55),    # wood/brown
        (210, 190, 160),  # beige
        (40, 80, 200),    # blue
        (200, 200, 200),  # gray
    ],
)
def test_non_leaf_tones_rejected(color):
    arr = np.full((480, 640, 3), color, dtype=np.uint8)
    assert detect_leaf(arr).is_leaf is False


def test_fragmented_leaf_on_plain_background_accepted():
    h, w = 480, 640
    arr = np.full((h, w, 3), 240, dtype=np.uint8)
    ys, xs = np.mgrid[0:h, 0:w]
    patches = ((xs % 70) < 20) & ((ys % 55) < 18)
    arr[patches] = (34, 139, 34)
    report = detect_leaf(arr)
    assert report.green_ratio >= 0.05
    assert report.is_leaf is True
