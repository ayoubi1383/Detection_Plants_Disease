"""Proposal §11 — test which real-world conditions reduce accuracy.

Applies perturbations (blur, low light, bright light, noise, downscale, busy
background) to a sample of the held-out test set and reports per-condition
accuracy into ml/reports/robustness_tests/.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402

from config import ensure_dir, load_config, resolve  # noqa: E402


def read_split(path: Path):
    paths, classes = [], []
    with open(path, "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            paths.append(row["path"])
            classes.append(row["class_name"])
    return paths, classes


def _pil_load(path):
    from PIL import Image

    return np.array(Image.open(path).convert("RGB"))


def perturb(img: np.ndarray, kind: str, rng: np.random.Generator) -> np.ndarray:
    import cv2

    if kind == "none":
        return img
    if kind == "blur":
        return cv2.GaussianBlur(img, (15, 15), 0)
    if kind == "dark":
        return np.clip(img.astype(np.float32) * 0.35, 0, 255).astype(np.uint8)
    if kind == "bright":
        return np.clip(img.astype(np.float32) * 1.8, 0, 255).astype(np.uint8)
    if kind == "noise":
        noise = rng.normal(0, 28, img.shape).astype(np.float32)
        return np.clip(img.astype(np.float32) + noise, 0, 255).astype(np.uint8)
    if kind == "downscale":
        h, w = img.shape[:2]
        small = cv2.resize(img, (w // 8, h // 8), interpolation=cv2.INTER_AREA)
        return cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)
    if kind == "background":
        texture = rng.integers(60, 200, img.shape, dtype=np.uint8)
        mask = (img.mean(axis=2, keepdims=True) > 90).astype(np.uint8)
        return np.where(mask == 1, img, texture).astype(np.uint8)
    return img


CONDITIONS = ["none", "blur", "dark", "bright", "noise", "downscale", "background"]


def main() -> int:
    ap = argparse.ArgumentParser(description="Robustness tests on real-world conditions.")
    ap.add_argument("--per-class", type=int, default=25, help="images sampled per class")
    ap.add_argument("--img-size", type=int, default=None)
    args = ap.parse_args()

    import tensorflow as tf

    from augment import preprocess_single

    cfg = load_config()
    img_size = args.img_size or cfg["data"]["img_size"]
    models_dir = resolve(cfg["paths"]["models_dir"])
    reports = ensure_dir(Path(cfg["paths"]["reports_dir"]) / "robustness_tests")

    model = tf.keras.models.load_model(models_dir / "plant_model.keras")
    classes = json.loads((models_dir / "class_names.json").read_text(encoding="utf-8"))
    index = {c: i for i, c in enumerate(classes)}

    test_csv = resolve(cfg["data"]["processed_dir"]) / "test.csv"
    paths, cls = read_split(test_csv)

    per_class: dict[str, list[str]] = {}
    for p, c in zip(paths, cls):
        per_class.setdefault(c, []).append(p)
    sample = []
    for c, ps in per_class.items():
        sample.extend((p, c) for p in ps[: args.per_class])

    # cache the decoded/resized base images once
    base_images = {p: preprocess_single(_pil_load(p), img_size) for p, _ in sample}
    rng = np.random.default_rng(cfg.get("seed", 42))

    results = {"condition_accuracy": {}, "n_per_condition": len(sample)}
    for cond in CONDITIONS:
        correct = 0
        t0 = time.perf_counter()
        batch, labels = [], []
        for p, c in sample:
            raw = _pil_load(p)
            aug = perturb(raw, cond, rng)
            batch.append(preprocess_single(aug, img_size)[0])
            labels.append(index[c])
        probs = model.predict(np.array(batch), batch_size=32, verbose=0)
        preds = np.argmax(probs, axis=1)
        correct = int((preds == np.array(labels)).sum())
        acc = correct / len(sample)
        results["condition_accuracy"][cond] = round(acc, 4)
        print(f"  {cond:<11} accuracy={acc:.4f}  ({time.perf_counter()-t0:.1f}s)")

    results["baseline"] = results["condition_accuracy"]["none"]
    results["drops"] = {c: round(results["baseline"] - a, 4)
                        for c, a in results["condition_accuracy"].items() if c != "none"}
    results["generated_at"] = datetime.now().isoformat(timespec="seconds")

    out = reports / f"robustness_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    out.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    (reports / "latest.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nWrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
