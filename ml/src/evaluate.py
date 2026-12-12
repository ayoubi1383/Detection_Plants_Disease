"""Evaluate the trained model.

Primary metric set is computed on the held-out ``test.csv`` (data/validation).
A secondary per-variant report measures robustness on the real
``validation/grayscale`` and ``validation/segmented`` folders.

Outputs: ml/reports/metrics.json, ml/reports/confusion_matrix.png.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402

from augment import build_dataset  # noqa: E402
from config import ensure_dir, load_config, resolve  # noqa: E402
from dataset_utils import scan_class_images  # noqa: E402
from labels import folder_to_canonical  # noqa: E402


def read_split(path: Path) -> tuple[list[str], list[str]]:
    paths, classes = [], []
    with open(path, "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            paths.append(row["path"])
            classes.append(row["class_name"])
    return paths, classes


def load_model(cfg):
    import tensorflow as tf

    model_path = resolve(cfg["paths"]["models_dir"]) / "plant_model.keras"
    if not model_path.exists():
        raise FileNotFoundError(
            f"Model not found at {model_path}. Train first: python ml/src/train.py")
    return tf.keras.models.load_model(model_path)


def predict_all(model, paths, y, img_size, batch_size):
    ds = build_dataset(paths, y, img_size, batch_size, training=False)
    y_true, y_pred, latencies = [], [], []
    for images, labels in ds:
        t0 = time.perf_counter()
        probs = model.predict(images, verbose=0)
        latencies.append((time.perf_counter() - t0) / max(1, len(labels)))
        y_pred.extend(np.argmax(probs, axis=1).tolist())
        y_true.extend(labels.numpy().tolist())
    return np.array(y_true), np.array(y_pred), float(np.mean(latencies)) if latencies else 0.0


def metrics_block(y_true, y_pred, class_names) -> dict:
    from sklearn.metrics import (accuracy_score, classification_report,
                                 confusion_matrix, precision_recall_fscore_support)

    p_macro, r_macro, f_macro, _ = precision_recall_fscore_support(y_true, y_pred, average="macro", zero_division=0)
    p_w, r_w, f_w, _ = precision_recall_fscore_support(y_true, y_pred, average="weighted", zero_division=0)
    report = classification_report(y_true, y_pred, target_names=class_names, zero_division=0, output_dict=True)
    per_class_recall = {c: round(report[c]["recall"], 4) for c in class_names if c in report}
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision_macro": round(float(p_macro), 4),
        "recall_macro": round(float(r_macro), 4),
        "f1_macro": round(float(f_macro), 4),
        "precision_weighted": round(float(p_w), 4),
        "recall_weighted": round(float(r_w), 4),
        "f1_weighted": round(float(f_w), 4),
        "per_class_recall": per_class_recall,
        "per_class_support": {c: int(report[c]["support"]) for c in class_names if c in report},
        "confusion_matrix": confusion_matrix(y_true, y_pred).tolist(),
    }


def plot_confusion(cm, class_names, out_path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import seaborn as sns

    plt.figure(figsize=(14, 12))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Greens", xticklabels=class_names,
                yticklabels=class_names, cbar=False)
    plt.xlabel("Predicted")
    plt.ylabel("True")
    plt.title("Confusion Matrix — test set")
    plt.xticks(rotation=90, fontsize=7)
    plt.yticks(rotation=0, fontsize=7)
    plt.tight_layout()
    plt.savefig(out_path, dpi=130)
    plt.close()


def variant_eval(model, cfg, class_index, img_size, batch_size) -> dict:
    """Accuracy on the real grayscale / segmented validation folders."""
    out = {}
    val_dir = resolve(cfg["data"]["val_dir"])
    f2c = folder_to_canonical()
    for variant in ("grayscale", "segmented"):
        vdir = val_dir / variant
        if not vdir.exists():
            continue
        paths, y = [], []
        for folder, imgs in scan_class_images(vdir).items():
            canonical = f2c.get(folder)
            if canonical is None or canonical not in class_index:
                continue
            for p in imgs:
                paths.append(str(p))
                y.append(class_index[canonical])
        if not paths:
            continue
        yt, yp, lat = predict_all(model, paths, y, img_size, batch_size)
        out[variant] = {"accuracy": round(float((yt == yp).mean()), 4),
                        "n": len(paths), "latency_s": round(lat, 4)}
        print(f"  {variant:<10} accuracy={out[variant]['accuracy']:.4f} (n={len(paths)})")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Evaluate the trained model.")
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--img-size", type=int, default=None)
    ap.add_argument("--skip-variants", action="store_true")
    args = ap.parse_args()

    cfg = load_config()
    img_size = args.img_size or cfg["data"]["img_size"]
    processed = resolve(cfg["data"]["processed_dir"])
    reports = ensure_dir(cfg["paths"]["reports_dir"])
    class_names = json.loads((resolve(cfg["paths"]["models_dir"]) / "class_names.json").read_text(encoding="utf-8"))
    class_index = {c: i for i, c in enumerate(class_names)}

    model = load_model(cfg)
    results = {"threshold": cfg["inference"]["confidence_threshold"], "num_classes": len(class_names)}

    for split_name, csv_name in (("val", "val.csv"), ("test", "test.csv")):
        csv_path = processed / csv_name
        if not csv_path.exists():
            print(f"skip {split_name}: {csv_path} missing")
            continue
        print(f"\nEvaluating {split_name} ({csv_name}) ...")
        paths, classes = read_split(csv_path)
        y = [class_index[c] for c in classes]
        yt, yp, lat = predict_all(model, paths, y, img_size, args.batch_size)
        block = metrics_block(yt, yp, class_names)
        block["n"] = len(paths)
        block["latency_s_per_image"] = round(lat, 4)
        results[split_name] = block
        print(f"  accuracy={block['accuracy']:.4f}  f1_macro={block['f1_macro']:.4f}"
              f"  latency={lat*1000:.1f} ms/img")
        if split_name == "test":
            plot_confusion(np.array(block["confusion_matrix"]), class_names, reports / "confusion_matrix.png")

    if not args.skip_variants:
        print("\nPer-variant robustness (real grayscale / segmented):")
        results["variants"] = variant_eval(model, cfg, class_index, img_size, args.batch_size)

    (reports / "metrics.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nWrote {reports / 'metrics.json'}")
    if "test" in results:
        print(f"Wrote {reports / 'confusion_matrix.png'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
