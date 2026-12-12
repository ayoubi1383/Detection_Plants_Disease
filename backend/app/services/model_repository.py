"""Model / label repository abstraction.

Keeping the model and label loading behind an interface lets the project move
from local files (now) to a remote API / object store (later) without touching
the routes or services — set ``PDD_MODEL_SOURCE=remote`` and provide URLs.
"""
from __future__ import annotations

import json
import tempfile
import urllib.request
from pathlib import Path
from typing import Protocol


class ModelRepository(Protocol):
    def load_model(self):  # -> keras.Model | None
        ...

    def load_class_names(self) -> list[str]:
        ...

    def load_labels(self) -> dict:
        ...


def _read_json(path: Path) -> dict | list:
    with open(path, "r", encoding="utf-8-sig") as fh:
        return json.load(fh)


def _download(url: str) -> Path:
    tmp = Path(tempfile.gettempdir()) / Path(url).name
    urllib.request.urlretrieve(url, tmp)  # noqa: S310
    return tmp


class LocalModelRepository:
    """Default: read everything from local files."""

    def __init__(self, model_path: str, class_names_path: str, labels_path: str):
        self.model_path = Path(model_path)
        self.class_names_path = Path(class_names_path)
        self.labels_path = Path(labels_path)

    def load_model(self):
        if not self.model_path.exists():
            return None
        try:
            import tensorflow as tf
        except Exception:
            return None
        return tf.keras.models.load_model(self.model_path)

    def load_class_names(self) -> list[str]:
        if not self.class_names_path.exists():
            return []
        return _read_json(self.class_names_path)

    def load_labels(self) -> dict:
        if not self.labels_path.exists():
            return {}
        data = _read_json(self.labels_path)
        return data.get("canonical", data) if isinstance(data, dict) else {}


class RemoteModelRepository:
    """Future: fetch the model and label files over HTTP."""

    def __init__(self, model_url: str, class_names_url: str, labels_url: str = ""):
        self.model_url = model_url
        self.class_names_url = class_names_url
        self.labels_url = labels_url
        self._model = None

    def load_model(self):
        if not self.model_url:
            return None
        try:
            import tensorflow as tf
        except Exception:
            return None
        if self._model is None:
            self._model = tf.keras.models.load_model(_download(self.model_url))
        return self._model

    def load_class_names(self) -> list[str]:
        if not self.class_names_url:
            return []
        return _read_json(_download(self.class_names_url))

    def load_labels(self) -> dict:
        if not self.labels_url:
            return {}
        data = _read_json(_download(self.labels_url))
        return data.get("canonical", data) if isinstance(data, dict) else {}


def get_model_repository(settings) -> ModelRepository:
    if settings.model_source == "remote":
        return RemoteModelRepository(settings.keras_model_url, settings.class_names_url)
    return LocalModelRepository(
        settings.keras_model_path, settings.class_names_path, settings.labels_path
    )
