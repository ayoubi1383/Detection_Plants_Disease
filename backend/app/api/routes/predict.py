"""POST /api/v1/predict — the core diagnosis endpoint."""
from __future__ import annotations

from fastapi import APIRouter, File, UploadFile
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.schemas.prediction import PredictionResponse
from app.services.damage_estimator import estimate_damage
from app.services.gradcam_service import compute_heatmap, overlay_base64
from app.services.image_validator import ValidationError, validate_image
from app.services.leaf_classifier import leaf_classifier
from app.services.leaf_detector import detect_leaf
from app.services.low_confidence import reasons_for
from app.services.predictor import predictor
from app.services.preprocessing import load_rgb, preprocess
from app.services.quality_checker import check_quality
from app.services.recommendation_service import recommender

router = APIRouter(tags=["prediction"])

DISCLAIMER = "این نتیجه تخمینی است و جایگزین تشخیص قطعی کارشناس گیاه‌پزشکی نیست."

NO_LEAF_MESSAGE = (
    "تصویر ارسالی یک برگ گیاه نیست. لطفاً یک تصویر واضح از برگ گیاه بارگذاری کنید."
)

UNCERTAIN_MESSAGE = (
    "مدل نتوانست با اطمینان کافی گیاه/بیماری این تصویر را تشخیص دهد؛ نتیجهٔ قطعی ارائه نشد. "
    "لطفاً تصویری واضح از برگ یکی از گیاهان پشتیبانی‌شده ارسال کنید."
)


def _no_leaf_response(quality) -> PredictionResponse:
    """Hard reject: the image is clearly not a leaf (no leaf colour at all)."""
    return PredictionResponse(
        status="no_leaf",
        confidence=0.0,
        low_confidence=True,
        low_confidence_reasons=quality.warnings,
        quality_reasons=quality.warnings,
        image_quality=quality.level,
        damage_percent=0,
        heatmap_image=None,
        recommendations=[],
        disclaimer=DISCLAIMER,
        model_ready=predictor.ready,
        message=NO_LEAF_MESSAGE,
    )


@router.post("/predict", response_model=PredictionResponse)
async def predict(file: UploadFile = File(...)):  # noqa: B008
    raw = await file.read()

    try:
        info = validate_image(raw, file.filename or "", file.content_type or "", settings)
    except ValidationError as exc:
        return JSONResponse(
            status_code=400,
            content={"status": "error", "error": exc.code, "message": exc.message,
                     "model_ready": predictor.ready},
        )

    img = load_rgb(raw)
    quality = check_quality(img, info.width, info.height,
                            (settings.recommended_width, settings.recommended_height))

    # Stage 1: is this a leaf at all? Hard gate — a non-leaf image is rejected
    # before any diagnosis (the mask is also reused by the Grad-CAM overlay and
    # the damage estimator).
    leaf = detect_leaf(
        img,
        min_green_ratio=settings.leaf_min_green_ratio,
        min_blob_ratio=settings.leaf_min_blob_ratio,
        min_solidity=settings.leaf_min_solidity,
    )
    # Prefer the trained leaf/non-leaf classifier; fall back to the heuristic.
    if leaf_classifier.ready and settings.leaf_use_classifier:
        is_leaf, leaf_prob = leaf_classifier.is_leaf(img)
    else:
        is_leaf, leaf_prob = leaf.is_leaf, None
    if not is_leaf:
        return _no_leaf_response(quality)

    # Graceful demo mode: API is fully usable before a model is trained.
    if not predictor.ready:
        return PredictionResponse(
            status="demo",
            confidence=0.0,
            low_confidence=True,
            low_confidence_reasons=quality.warnings,
            quality_reasons=quality.warnings,
            image_quality=quality.level,
            damage_percent=0,
            heatmap_image=None,
            recommendations=recommender.for_result(None, "diseased"),
            disclaimer=DISCLAIMER,
            model_ready=False,
            message=predictor.load_error
            or "مدل آموزش‌دیده بارگذاری نشده است؛ نتیجه در حالت دمو ارائه می‌شود. ابتدا ml/src/train.py را اجرا کنید.",
        )

    batch = preprocess(img, settings.img_size)
    probs = predictor.predict_probs(batch)
    desc = predictor.describe(probs)

    # Stage 2: how peaked is the prediction? Absolute softmax is a poor gate with
    # 21 classes (a correct leaf can sit near 0.45), so we use entropy + margin.
    # Low confidence is shown as a flagged best-guess, not hidden.
    uncertain = (
        desc["entropy"] > settings.entropy_max
        or desc["margin"] < settings.top_margin_min
    )

    status = "unknown" if uncertain else "ok"
    reasons = (
        reasons_for(quality, info, desc["confidence"], settings.confidence_threshold)
        if uncertain else []
    )
    candidates = desc.get("candidates", []) if uncertain else []
    message = UNCERTAIN_MESSAGE if uncertain else None

    if desc["health"] == "healthy":
        # A healthy leaf has no disease region and no damage to report.
        return PredictionResponse(
            status=status,
            plant=desc["plant"],
            plant_fa=desc["plant_fa"],
            health="healthy",
            disease=None,
            disease_fa=None,
            confidence=desc["confidence"],
            low_confidence=uncertain,
            low_confidence_reasons=reasons,
            quality_reasons=quality.warnings,
            candidates=candidates,
            image_quality=quality.level,
            damage_percent=0,
            heatmap_image=None,
            recommendations=recommender.for_result(desc["class_name"], "healthy"),
            disclaimer=DISCLAIMER,
            model_ready=True,
            message=message,
        )

    heatmap = compute_heatmap(predictor.model, batch, desc["class_index"])
    overlay = overlay_base64(img, heatmap, leaf.leaf_mask)
    damage = estimate_damage(img, heatmap, leaf.leaf_mask)

    return PredictionResponse(
        status=status,
        plant=desc["plant"],
        plant_fa=desc["plant_fa"],
        health=desc["health"],
        disease=desc["disease"],
        disease_fa=desc["disease_fa"],
        confidence=desc["confidence"],
        low_confidence=uncertain,
        low_confidence_reasons=reasons,
        quality_reasons=quality.warnings,
        candidates=candidates,
        image_quality=quality.level,
        damage_percent=damage,
        heatmap_image=overlay,
        recommendations=recommender.for_result(desc["class_name"], desc["health"]),
        disclaimer=DISCLAIMER,
        model_ready=True,
        message=message,
    )
