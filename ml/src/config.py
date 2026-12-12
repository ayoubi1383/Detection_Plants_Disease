"""Configuration and path helpers for the ML pipeline.

Every script in ``ml/src`` inserts this directory on ``sys.path`` and imports
``config`` / ``labels`` as plain modules, so scripts run both as
``python ml/src/train.py`` and via the system-test runner.
"""
from __future__ import annotations

import os
from pathlib import Path

import yaml

# ml/src/config.py -> ml/src -> ml -> <repo root>
ROOT = Path(__file__).resolve().parents[2]


def repo_root() -> Path:
    return ROOT


def load_config(path: str | os.PathLike | None = None) -> dict:
    """Load the YAML config (repo-relative by default)."""
    cfg_path = Path(path) if path else ROOT / "ml" / "configs" / "config.yaml"
    with open(cfg_path, "r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def resolve(path_like: str | os.PathLike) -> Path:
    """Resolve a possibly repo-relative path to an absolute path."""
    p = Path(path_like)
    return p if p.is_absolute() else (ROOT / p)


def ensure_dir(path_like: str | os.PathLike) -> Path:
    p = Path(resolve(path_like))
    p.mkdir(parents=True, exist_ok=True)
    return p


def set_seed(seed: int, with_tf: bool = False) -> None:
    """Seed python/numpy always; only import TensorFlow when requested."""
    import random

    import numpy as np

    random.seed(seed)
    np.random.seed(seed)
    if with_tf:
        try:
            import tensorflow as tf

            tf.random.set_seed(seed)
        except Exception:  # tensorflow unavailable
            pass
