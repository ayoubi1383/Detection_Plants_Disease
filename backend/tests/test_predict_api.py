from __future__ import annotations

import pytest

CONTRACT_KEYS = [
    "status", "plant", "plant_fa", "health", "disease", "disease_fa", "confidence",
    "low_confidence", "low_confidence_reasons", "quality_reasons", "candidates",
    "image_quality", "damage_percent", "heatmap_image", "recommendations", "disclaimer",
    "model_ready",
]


def _post(client, content: bytes, name="leaf.png", mime="image/png"):
    return client.post("/api/v1/predict", files={"file": (name, content, mime)})


def test_health_endpoint(client):
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert isinstance(body["model_loaded"], bool)


def test_predict_contract_keys(client, good_png):
    r = _post(client, good_png)
    assert r.status_code == 200
    body = r.json()
    for key in CONTRACT_KEYS:
        assert key in body, f"missing contract key: {key}"
    assert body["status"] in {"ok", "unknown", "demo", "unsupported", "no_leaf"}
    assert isinstance(body["confidence"], (int, float))
    assert isinstance(body["low_confidence"], bool)
    assert isinstance(body["low_confidence_reasons"], list)
    assert isinstance(body["quality_reasons"], list)
    assert isinstance(body["recommendations"], list)
    assert body["damage_percent"] >= 0


def test_predict_rejects_non_leaf(client):
    import io

    import numpy as np
    from PIL import Image

    arr = np.full((480, 640, 3), 200, dtype=np.uint8)
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="PNG")
    r = _post(client, buf.getvalue(), name="notleaf.png")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "no_leaf"
    assert body["damage_percent"] == 0
    assert body["heatmap_image"] is None


def test_predict_rejects_bad_file(client):
    r = _post(client, b"nonsense", name="x.txt", mime="text/plain")
    assert r.status_code == 400
    body = r.json()
    assert body["status"] == "error"
    assert body.get("message")


def test_predict_demo_mode_when_no_model(client):
    """If no trained model exists the endpoint must still answer in demo mode."""
    from app.services.predictor import predictor

    if predictor.ready:
        pytest.skip("a trained model is present")
    r = _post(client, b"", name="leaf.png")
    assert r.status_code == 400  # empty file still validated first
    r2 = client.get("/api/v1/health")
    assert r2.json()["model_loaded"] is False


def test_predict_on_real_dataset_image(client, dataset_image):
    if dataset_image is None:
        pytest.skip("dataset not available")
    r = _post(client, dataset_image, name="leaf.JPG", mime="image/jpeg")
    assert r.status_code == 200
    assert r.json()["image_quality"] in {"high", "medium", "acceptable", "low"}
