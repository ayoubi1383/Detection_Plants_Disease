"""Per-class Persian care recommendations (no pesticide/fertilizer dosage)."""
from __future__ import annotations

import json
from pathlib import Path

from app.core.config import DATA_DIR

_DEFAULT_HEALTHY = [
    "برگ سالم به نظر می‌رسد؛ برنامهٔ آبیاری و تغذیهٔ متعادل را ادامه دهید.",
    "تهویهٔ مناسب اطراف گیاه را حفظ کنید و برگ‌های پیر را حذف کنید.",
]
_DEFAULT_DISEASED = [
    "برگ‌های آلوده را جدا کرده و از گیاه دور کنید.",
    "از آبیاری روی سطح برگ پرهیز کنید و پای بوته را آبیاری کنید.",
    "تهویه و فاصلهٔ مناسب بین گیاهان را بهبود دهید.",
]


class RecommendationService:
    def __init__(self, path: Path | None = None):
        self.path = path or (DATA_DIR / "recommendations.json")
        self.data = {}
        if self.path.exists():
            try:
                self.data = json.loads(self.path.read_text(encoding="utf-8"))
            except Exception:
                self.data = {}

    def for_result(self, class_name: str | None, health: str) -> list[str]:
        if class_name and class_name in self.data:
            return list(self.data[class_name])
        if health == "healthy":
            return list(self.data.get("_healthy", _DEFAULT_HEALTHY))
        return list(self.data.get("_diseased", _DEFAULT_DISEASED))


recommender = RecommendationService()
