"""Image-quality scoring -> one of: high | medium | acceptable | low."""
from __future__ import annotations

from dataclasses import dataclass, field

import cv2
import numpy as np

LEVELS = ("high", "medium", "acceptable", "low")
LEVEL_FA = {"high": "زیاد", "medium": "متوسط", "acceptable": "قابل قبول", "low": "کم"}


@dataclass
class QualityReport:
    level: str
    score: float                      # 0..1
    blur_score: float = 0.0
    brightness: float = 0.0
    resolution_ok: bool = True
    reasons: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    notices: list[str] = field(default_factory=list)


def _blur_variance(gray: np.ndarray) -> float:
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def check_quality(
    img_rgb: np.ndarray,
    width: int | None = None,
    height: int | None = None,
    recommended: tuple[int, int] = (1280, 720),
) -> QualityReport:
    gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)
    blur = _blur_variance(gray)
    brightness = float(gray.mean())
    h, w = gray.shape[:2]
    width = width or w
    height = height or h

    warnings: list[str] = []
    notices: list[str] = []
    score = 1.0

    # sharpness (Laplacian variance; empirical thresholds)
    if blur < 60:
        score -= 0.4
        warnings.append("تصویر تار است؛ لطفاً دوربین را ثابت نگه دارید.")
    elif blur < 140:
        score -= 0.15
        notices.append("وضوح تصویر کمتر از حد مطلوب است.")

    # brightness
    if brightness < 45:
        score -= 0.3
        warnings.append("نور تصویر کم است؛ در محیط روشن‌تری عکس بگیرید.")
    elif brightness > 235:
        score -= 0.25
        warnings.append("تصویر بیش از حد روشن است و جزئیات سوخته‌اند.")
    elif brightness < 70 or brightness > 205:
        score -= 0.1
        notices.append("نور تصویر ایده‌آل نیست.")

    # resolution (proposal §9: recommended >= 1280x720)
    resolution_ok = True
    rec_w, rec_h = recommended
    if min(width, height) < 400:
        score -= 0.25
        resolution_ok = False
        warnings.append("رزولوشن تصویر پایین است؛ تصویر با کیفیت‌تری ارسال کنید.")
    elif width < rec_w or height < rec_h:
        score -= 0.05
        resolution_ok = False
        notices.append("رزولوشن پیشنهادی ۱۲۸۰×۷۲۰ است.")

    score = max(0.0, min(1.0, score))
    if score >= 0.85:
        level = "high"
    elif score >= 0.65:
        level = "medium"
    elif score >= 0.4:
        level = "acceptable"
    else:
        level = "low"

    return QualityReport(level=level, score=round(score, 3), blur_score=round(blur, 1),
                         brightness=round(brightness, 1), resolution_ok=resolution_ok,
                         reasons=warnings + notices, warnings=warnings, notices=notices)
