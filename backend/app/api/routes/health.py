"""Health / readiness endpoint."""
from __future__ import annotations

from fastapi import APIRouter

from app.core.config import settings
from app.services.predictor import predictor

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "app": settings.app_name,
        "version": settings.version,
        "model_loaded": predictor.ready,
        "classes": len(predictor.class_names),
        "threshold": settings.confidence_threshold,
        "load_error": predictor.load_error,
    }
