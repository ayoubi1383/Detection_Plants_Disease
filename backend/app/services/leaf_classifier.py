"""Trained binary leaf / non-leaf gate (MobileNetV2).

Loads ``ml/models/leaf_detector.keras`` (+ its meta JSON, which carries the
calibrated decision threshold) and returns P(leaf). Falls back to the colour /
shape heuristic when the model is unavailable (see ``predict.py``).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from app.core.config import settings


class LeafClassifier:
    def __init__(self, app_settings=settings):
        self.settings = app_settings
        self.model = None
        self.threshold = 0.5
        self.img_size = app_settings.img_size
        self.leaf_index = 1
        self.load_error: str | None = None

    def load(self) -> "LeafClassifier":
        try:
            import tensorflow as tf

            path = Path(self.settings.leaf_model_path)
            if not path.exists():
                self.load_error = f"leaf model not found: {path}"
                return self
            self.model = tf.keras.models.load_model(str(path))
            meta_path = Path(self.settings.leaf_model_meta_path)
            if meta_path.exists():
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
                self.threshold = float(meta.get("threshold", self.threshold))
                self.img_size = int(meta.get("img_size", self.img_size))
                self.leaf_index = int(meta.get("leaf_index", self.leaf_index))
        except Exception as exc:  # pragma: no cover - defensive
            self.load_error = str(exc)
            self.model = None
        return self

    @property
    def ready(self) -> bool:
        return self.model is not None

    def leaf_probability(self, img_rgb: np.ndarray) -> float | None:
        if not self.ready:
            return None
        import tensorflow as tf

        img = tf.image.resize(tf.convert_to_tensor(img_rgb), (self.img_size, self.img_size))
        img = tf.cast(img, tf.float32)
        img = tf.keras.applications.mobilenet_v2.preprocess_input(img)
        batch = tf.expand_dims(img, 0).numpy().astype(np.float32)
        probs = self.model.predict(batch, verbose=0)[0]
        return float(probs[self.leaf_index])

    def is_leaf(self, img_rgb: np.ndarray) -> tuple[bool, float | None]:
        p = self.leaf_probability(img_rgb)
        if p is None:
            return True, None
        return p >= self.threshold, p


leaf_classifier = LeafClassifier().load()
