"""Response schema for POST /predict (proposal §19.5 contract)."""
from __future__ import annotations

from pydantic import BaseModel, Field


class Candidate(BaseModel):
    class_name: str
    plant: str | None = None
    health: str | None = None
    disease_fa: str | None = None
    probability: float = 0.0


class PredictionResponse(BaseModel):
    status: str = Field(description="ok | unknown | demo | error | no_leaf")
    plant: str | None = None
    plant_fa: str | None = None
    health: str | None = Field(default=None, description="healthy | diseased")
    disease: str | None = None
    disease_fa: str | None = None
    confidence: float = 0.0
    low_confidence: bool = False
    low_confidence_reasons: list[str] = []
    quality_reasons: list[str] = []
    candidates: list[Candidate] = []
    image_quality: str | None = Field(default=None, description="high | medium | acceptable | low")
    damage_percent: int = 0
    heatmap_image: str | None = Field(default=None, description="data:image/png;base64,...")
    recommendations: list[str] = []
    disclaimer: str = "این نتیجه تخمینی است و جایگزین تشخیص قطعی کارشناس گیاه‌پزشکی نیست."
    model_ready: bool = True
    message: str | None = None
    error: str | None = None
