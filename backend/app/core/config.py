"""Application settings (env-driven, extensible to remote model/data sources)."""
from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]   # .../backend
REPO_ROOT = BACKEND_DIR.parent                       # project root
DATA_DIR = BACKEND_DIR / "app" / "data"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR / ".env"),
        env_prefix="PDD_",
        extra="ignore",
        protected_namespaces=(),
    )

    app_name: str = "Plant Disease Detection API"
    version: str = "0.1.0"
    api_prefix: str = "/api/v1"

    # Inference
    confidence_threshold: float = 0.70
    img_size: int = 224
    max_upload_mb: float = 10.0
    hard_min_side: int = 64           # reject images smaller than this
    recommended_width: int = 1280     # proposal §9 (used by quality scoring)
    recommended_height: int = 720

    # Stage-1 leaf gate (heuristic green-mask + shape)
    leaf_min_green_ratio: float = 0.05
    leaf_min_blob_ratio: float = 0.05
    leaf_min_solidity: float = 0.35

    # Trained leaf / non-leaf classifier (preferred gate when available)
    leaf_use_classifier: bool = True
    leaf_model_path: str = str(REPO_ROOT / "ml" / "models" / "leaf_detector.keras")
    leaf_model_meta_path: str = str(REPO_ROOT / "ml" / "models" / "leaf_detector_meta.json")

    # Stage-2 model uncertainty gate (unsupported species / unreadable leaf)
    entropy_max: float = 1.6          # natural-log entropy over the class probs
    top_margin_min: float = 0.15      # top-1 minus top-2 probability

    # CORS
    allowed_origins: str = "*"

    # Model / label sources: "local" (default) or "remote" (future API/storage)
    model_source: str = "local"
    keras_model_path: str = str(REPO_ROOT / "ml" / "models" / "plant_model.keras")
    keras_model_url: str = ""
    class_names_source: str = "local"
    class_names_path: str = str(DATA_DIR / "class_names.json")
    class_names_url: str = ""
    labels_path: str = str(DATA_DIR / "labels.json")

    @property
    def origins(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()] or ["*"]


settings = Settings()
