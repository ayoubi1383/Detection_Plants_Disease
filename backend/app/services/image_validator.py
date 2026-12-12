"""Image validation: format, size, and minimum dimensions."""
from __future__ import annotations

import io
from dataclasses import dataclass

from PIL import Image, UnidentifiedImageError

ALLOWED_MIME = {"image/jpeg", "image/jpg", "image/png", "image/webp", "image/bmp"}
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP", "BMP"}


class ValidationError(ValueError):
    def __init__(self, message: str, code: str = "invalid_image"):
        super().__init__(message)
        self.message = message
        self.code = code


@dataclass
class ImageInfo:
    width: int
    height: int
    format: str
    size_bytes: int
    content_type: str


def validate_image(raw: bytes, filename: str = "", content_type: str = "", settings=None) -> ImageInfo:
    """Validate raw upload bytes. Raises ValidationError (Persian message) on failure."""
    if not raw:
        raise ValidationError("فایلی ارسال نشده است.", "empty_file")

    max_bytes = int((settings.max_upload_mb if settings else 10.0) * 1024 * 1024)
    if len(raw) > max_bytes:
        raise ValidationError(
            f"حجم تصویر بیش از حد مجاز است (حداکثر {settings.max_upload_mb:g} مگابایت).", "too_large"
        )

    if content_type and content_type.lower() not in ALLOWED_MIME:
        raise ValidationError(
            "فرمت فایل پشتیبانی نمی‌شود. فرمت‌های مجاز: JPG، PNG، WEBP، BMP.", "bad_format"
        )

    try:
        with Image.open(io.BytesIO(raw)) as im:
            im.verify()
        with Image.open(io.BytesIO(raw)) as im:
            width, height = im.size
            fmt = (im.format or "").upper()
    except (UnidentifiedImageError, OSError, ValueError):
        raise ValidationError("فایل ارسالی یک تصویر معتبر نیست.", "corrupt_image")

    if fmt and fmt not in ALLOWED_FORMATS:
        raise ValidationError(
            "فرمت تصویر پشتیبانی نمی‌شود. فرمت‌های مجاز: JPG، PNG، WEBP، BMP.", "bad_format"
        )

    min_side = settings.hard_min_side if settings else 64
    if min(width, height) < min_side:
        raise ValidationError(
            f"ابعاد تصویر بسیار کوچک است (حداقل {min_side}×{min_side} پیکسل).", "too_small"
        )

    return ImageInfo(width=width, height=height, format=fmt, size_bytes=len(raw),
                     content_type=content_type or f"image/{fmt.lower()}")
