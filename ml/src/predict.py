"""Single-image CLI inference (parity reference for the backend)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402

from config import load_config, resolve  # noqa: E402


def load_artifacts(cfg):
    import tensorflow as tf

    models_dir = resolve(cfg["paths"]["models_dir"])
    model = tf.keras.models.load_model(models_dir / "plant_model.keras")
    classes = json.loads((models_dir / "class_names.json").read_text(encoding="utf-8"))
    labels_path = models_dir / "labels.json"
    labels = json.loads(labels_path.read_text(encoding="utf-8"))["canonical"] if labels_path.exists() else {}
    return model, classes, labels


def describe(class_name: str, confidence: float, classes, labels, threshold: float) -> dict:
    from config import ROOT
    import json as _json

    meta = labels.get(class_name, {})
    plant = meta.get("plant", class_name.split("_")[0] if "_" in class_name else class_name)
    health = meta.get("health", "diseased")
    plants = _json.loads((ROOT / "ml" / "configs" / "labels.json").read_text(encoding="utf-8"))["plants"]
    low = confidence < threshold
    return {
        "status": "unknown" if low else "ok",
        "plant": plant,
        "plant_fa": plants.get(plant, {}).get("fa", plant),
        "health": health,
        "disease": None if health == "healthy" else class_name,
        "disease_fa": meta.get("disease_fa"),
        "confidence": round(float(confidence), 4),
        "low_confidence": low,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Predict one image.")
    ap.add_argument("--image", required=True)
    ap.add_argument("--img-size", type=int, default=None)
    ap.add_argument("--save-heatmap", default=None)
    args = ap.parse_args()

    from PIL import Image

    from augment import preprocess_single

    cfg = load_config()
    img_size = args.img_size or cfg["data"]["img_size"]
    threshold = cfg["inference"]["confidence_threshold"]
    model, classes, labels = load_artifacts(cfg)

    orig = np.array(Image.open(args.image).convert("RGB"))
    batch = preprocess_single(orig, img_size)
    probs = model.predict(batch, verbose=0)[0]
    idx = int(np.argmax(probs))
    result = describe(classes[idx], float(probs[idx]), classes, labels, threshold)
    result["top3"] = sorted(
        ({"class": classes[i], "p": round(float(probs[i]), 4)} for i in np.argsort(probs)[-3:][::-1]),
        key=lambda d: -d["p"],
    )

    if args.save_heatmap:
        from gradcam import overlay_base64, overlay_heatmap, compute_gradcam

        heatmap, _ = compute_gradcam(model, batch, idx)
        Image.fromarray(overlay_heatmap(orig, heatmap)).save(resolve(args.save_heatmap))
        result["heatmap_saved"] = str(resolve(args.save_heatmap))

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
