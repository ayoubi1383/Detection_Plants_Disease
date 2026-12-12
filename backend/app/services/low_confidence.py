"""Explain low-confidence / unreadable predictions (proposal §14).

Only genuine image-quality *warnings* are blamed on the photo. When the image
quality is fine, the message must not tell the user to "send a clearer image".
"""
from __future__ import annotations


def reasons_for(quality, info, confidence: float, threshold: float) -> list[str]:
    reasons: list[str] = []

    quality_warnings = list(getattr(quality, "warnings", None) or []) if quality is not None else []
    reasons.extend(quality_warnings)

    if info is not None and min(info.width, info.height) < 400:
        reasons.append("ابعاد تصویر کوچک است و جزئیات کافی ندارد.")

    if confidence < threshold:
        reasons.append("مدل در تشخیص قطعی این تصویر مطمئن نیست؛ نتیجه تنها یک تخمین است.")
        if quality_warnings:
            reasons.append("لطفاً تصویر واضح‌تری از یک برگ ارسال کنید.")

    # de-duplicate while preserving order
    seen, out = set(), []
    for r in reasons:
        if r not in seen:
            seen.add(r)
            out.append(r)
    return out[:6]
