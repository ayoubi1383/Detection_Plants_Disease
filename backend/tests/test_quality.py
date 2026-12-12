from __future__ import annotations

import numpy as np

from app.services import preprocessing
from app.services.quality_checker import LEVELS, check_quality


def test_quality_level_is_valid(good_png):
    img = preprocessing.load_rgb(good_png)
    report = check_quality(img, 800, 600)
    assert report.level in LEVELS
    assert 0.0 <= report.score <= 1.0


def test_dark_image_flagged(good_png, dark_png):
    bright = check_quality(preprocessing.load_rgb(good_png), 800, 600)
    dark = check_quality(preprocessing.load_rgb(dark_png), 800, 600)
    assert dark.brightness < bright.brightness
    assert dark.score <= bright.score


def test_blurry_image_lower_score(good_png):
    import cv2

    img = preprocessing.load_rgb(good_png)
    blurry = cv2.GaussianBlur(img, (31, 31), 0)
    sharp = check_quality(img, 800, 600)
    blurred = check_quality(blurry, 800, 600)
    assert blurred.blur_score < sharp.blur_score


def test_preprocess_shape(good_png):
    img = preprocessing.load_rgb(good_png)
    batch = preprocessing.preprocess(img, 224)
    assert batch.shape == (1, 224, 224, 3)
    assert batch.dtype == np.float32
