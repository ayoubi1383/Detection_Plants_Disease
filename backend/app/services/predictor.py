"""Model loading + inference wrapper with a graceful demo fallback."""
from __future__ import annotations

import numpy as np

from app.core.config import settings
from app.services.model_repository import get_model_repository


class Predictor:
    """Loads the trained model once and serves predictions."""

    def __init__(self, app_settings=settings):
        self.settings = app_settings
        self.repository = get_model_repository(app_settings)
        self.model = None
        self.class_names: list[str] = []
        self.labels: dict = {}
        self.load_error: str | None = None

    def load(self) -> "Predictor":
        try:
            self.class_names = self.repository.load_class_names()
            self.labels = self.repository.load_labels()
            self.model = self.repository.load_model()
        except Exception as exc:  # pragma: no cover - defensive
            self.load_error = str(exc)
            self.model = None
        return self

    @property
    def ready(self) -> bool:
        return self.model is not None and len(self.class_names) > 0

    def predict_probs(self, batch: np.ndarray) -> np.ndarray:
        if not self.ready:
            raise RuntimeError("Model is not loaded.")
        return self.model.predict(batch, verbose=0)[0]

    def describe(self, probs: np.ndarray) -> dict:
        probs = np.asarray(probs, dtype=np.float64)
        probs = probs / (probs.sum() + 1e-12)
        idx = int(np.argmax(probs))
        class_name = self.class_names[idx]
        confidence = float(probs[idx])
        meta = self.labels.get(class_name, {})
        plant = meta.get("plant", self._plant_from_name(class_name))
        health = meta.get("health", "diseased")
        plants = self._plants_fa()
        order = np.argsort(probs)[::-1]
        second = float(probs[order[1]]) if len(order) > 1 else 0.0
        entropy = float(-(probs * np.log(np.clip(probs, 1e-12, 1.0))).sum())
        candidates = []
        for i in order[:3]:
            candidate = self.class_names[i]
            meta_i = self.labels.get(candidate, {})
            candidates.append({
                "class_name": candidate,
                "plant": meta_i.get("plant", self._plant_from_name(candidate)),
                "health": meta_i.get("health", "diseased"),
                "disease_fa": meta_i.get("disease_fa"),
                "probability": round(float(probs[i]), 4),
            })
        return {
            "class_name": class_name,
            "class_index": idx,
            "plant": plant,
            "plant_fa": plants.get(plant, plant),
            "health": health,
            "disease": None if health == "healthy" else class_name,
            "disease_fa": meta.get("disease_fa"),
            "confidence": round(confidence, 4),
            "entropy": round(entropy, 4),
            "margin": round(confidence - second, 4),
            "candidates": candidates,
            "probs": probs,
        }

    @staticmethod
    def _plant_from_name(class_name: str) -> str:
        return class_name.split("_")[0] if "_" in class_name else class_name

    def _plants_fa(self) -> dict:
        # labels.json only carries canonical entries; plants map lives in ml config,
        # but we embed a copy in backend data for local resolution.
        import json
        from pathlib import Path

        p = Path(self.settings.labels_path).parent / "plants.json"
        if p.exists():
            with open(p, "r", encoding="utf-8-sig") as fh:
                data = json.load(fh)
            return {k: (v.get("fa") if isinstance(v, dict) else v) for k, v in data.items()}
        return {}


predictor = Predictor().load()
