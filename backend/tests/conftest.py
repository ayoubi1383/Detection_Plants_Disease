"""Shared test fixtures: a FastAPI TestClient and synthetic leaf images."""
from __future__ import annotations

import io
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image
from fastapi.testclient import TestClient

# make ``app`` importable regardless of the working directory
BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def client() -> TestClient:
    return TestClient(app)


def _leaf_png(width: int = 800, height: int = 600, dark: bool = False) -> bytes:
    arr = np.zeros((height, width, 3), dtype=np.uint8)
    arr[..., 0] = 40 if dark else 60
    arr[..., 1] = 60 if dark else 150
    arr[..., 2] = 40 if dark else 70
    yy, xx = np.mgrid[0:height, 0:width]
    mask = ((xx - width // 2) ** 2 / (0.35 * width) ** 2
            + (yy - height // 2) ** 2 / (0.45 * height) ** 2) <= 1
    arr[mask] = (34, 139, 34) if not dark else (20, 45, 20)
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="PNG")
    return buf.getvalue()


@pytest.fixture
def good_png() -> bytes:
    return _leaf_png(800, 600)


@pytest.fixture
def dark_png() -> bytes:
    return _leaf_png(800, 600, dark=True)


@pytest.fixture
def tiny_png() -> bytes:
    buf = io.BytesIO()
    Image.fromarray(np.zeros((20, 20, 3), dtype=np.uint8)).save(buf, format="PNG")
    return buf.getvalue()


@pytest.fixture
def dataset_image() -> bytes | None:
    """A real validation image if the dataset is present, else None."""
    root = BACKEND_DIR.parent / "data" / "validation" / "color"
    if not root.exists():
        return None
    for p in root.rglob("*.JPG"):
        return p.read_bytes()
    for p in root.rglob("*.jpg"):
        return p.read_bytes()
    return None
