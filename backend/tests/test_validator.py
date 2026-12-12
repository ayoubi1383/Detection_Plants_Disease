from __future__ import annotations

import pytest

from app.core.config import settings
from app.services.image_validator import ValidationError, validate_image


def test_valid_png_passes(good_png):
    info = validate_image(good_png, "leaf.png", "image/png", settings)
    assert info.width == 800
    assert info.height == 600
    assert info.format == "PNG"


def test_tiny_image_rejected(tiny_png):
    with pytest.raises(ValidationError) as exc:
        validate_image(tiny_png, "small.png", "image/png", settings)
    assert exc.value.code == "too_small"


def test_empty_file_rejected():
    with pytest.raises(ValidationError) as exc:
        validate_image(b"", "empty.png", "image/png", settings)
    assert exc.value.code == "empty_file"


def test_corrupt_bytes_rejected():
    with pytest.raises(ValidationError) as exc:
        validate_image(b"not an image at all", "x.png", "image/png", settings)
    assert exc.value.code == "corrupt_image"


def test_bad_content_type_rejected(good_png):
    with pytest.raises(ValidationError) as exc:
        validate_image(good_png, "leaf.pdf", "application/pdf", settings)
    assert exc.value.code == "bad_format"


def test_oversize_rejected(monkeypatch, good_png):
    monkeypatch.setattr(settings, "max_upload_mb", 0.000001, raising=False)
    with pytest.raises(ValidationError) as exc:
        validate_image(good_png, "leaf.png", "image/png", settings)
    assert exc.value.code == "too_large"
