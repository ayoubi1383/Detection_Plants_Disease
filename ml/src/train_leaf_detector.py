"""Train the binary leaf / non-leaf detector (MobileNetV2 transfer learning).

Binary classes: 0 = non-leaf, 1 = leaf. Outputs
``ml/models/leaf_detector.keras`` and ``ml/models/leaf_detector_meta.json``
(with the calibrated decision threshold).
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import tensorflow as tf  # noqa: E402
from sklearn.utils.class_weight import compute_class_weight  # noqa: E402

from augment import build_dataset  # noqa: E402
from config import ROOT, ensure_dir, load_config, set_seed  # noqa: E402
from model import build_model, compile_model, unfreeze_top  # noqa: E402

TARGET_LEAF_RECALL = 0.99


def read_split(path: Path) -> tuple[list[str], list[int]]:
    paths, labels = [], []
    with open(path, "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            paths.append(row["path"])
            labels.append(int(row["label"]))
    return paths, labels


def _choose_threshold(p_leaf: np.ndarray, labels: np.ndarray) -> tuple[float, dict]:
    """Max-margin threshold between the positive and negative distributions.

    Keeps full leaf recall while rejecting non-leaves; falls back to a 99%
    leaf-recall percentile when the two distributions overlap.
    """
    pos = p_leaf[labels == 1]
    neg = p_leaf[labels == 0]
    neg_hi = float(np.percentile(neg, 99.9)) if len(neg) else 0.0
    pos_lo = float(np.percentile(pos, 0.5)) if len(pos) else 1.0
    if pos_lo > neg_hi:
        threshold = (neg_hi + pos_lo) / 2.0
    else:
        threshold = float(np.percentile(pos, (1 - TARGET_LEAF_RECALL) * 100))
    threshold = float(np.clip(threshold, 0.20, 0.90))
    leaf_recall = float((pos >= threshold).mean())
    neg_reject = float((neg < threshold).mean())
    accuracy = float(((p_leaf >= threshold).astype(int) == labels).mean())
    metrics = {
        "threshold": round(threshold, 4),
        "leaf_recall": round(leaf_recall, 4),
        "nonleaf_reject": round(neg_reject, 4),
        "accuracy": round(accuracy, 4),
        "n_pos": int((labels == 1).sum()),
        "n_neg": int((labels == 0).sum()),
    }
    return threshold, metrics


def main() -> int:
    cfg = load_config()
    ap = argparse.ArgumentParser(description="Train the leaf / non-leaf detector.")
    ap.add_argument("--epochs-head", type=int, default=3)
    ap.add_argument("--epochs-finetune", type=int, default=2)
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--quick", action="store_true", help="1+0 epochs (smoke run)")
    args = ap.parse_args()
    if args.quick:
        args.epochs_head, args.epochs_finetune = 1, 0

    set_seed(cfg.get("seed", 42), with_tf=True)
    img_size = cfg["data"]["img_size"]
    data_dir = ROOT / "ml" / "data" / "leaf_detector"
    train_paths, train_labels = read_split(data_dir / "train.csv")
    val_paths, val_labels = read_split(data_dir / "val.csv")
    print(f"train={len(train_paths)} val={len(val_paths)} img_size={img_size}")

    train_ds = build_dataset(train_paths, train_labels, img_size, args.batch_size, True,
                             "color_only", cfg.get("seed", 42))
    val_ds = build_dataset(val_paths, val_labels, img_size, args.batch_size, False,
                           "color_only", cfg.get("seed", 42))

    weights = compute_class_weight("balanced", classes=np.arange(2), y=np.array(train_labels))
    class_weight = {i: float(w) for i, w in enumerate(weights)}

    models_dir = ensure_dir(ROOT / "ml" / "models")
    ckpt = models_dir / "leaf_detector.keras"

    model, base = build_model(img_size, num_classes=2, dropout=0.2, base_trainable=False)
    compile_model(model, 1e-3, label_smoothing=0.05)

    callbacks = [
        tf.keras.callbacks.ModelCheckpoint(str(ckpt), monitor="val_accuracy", mode="max",
                                           save_best_only=True, verbose=1),
        tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=3, restore_best_weights=True,
                                         verbose=1),
    ]

    print("\n=== Phase A: head only (base frozen) ===")
    model.fit(train_ds, epochs=args.epochs_head, validation_data=val_ds,
              class_weight=class_weight, callbacks=callbacks)

    if args.epochs_finetune > 0:
        print("\n=== Phase B: fine-tune top layers ===")
        unfreeze_top(base, 30)
        compile_model(model, 1e-4, label_smoothing=0.05)
        model.fit(train_ds, epochs=args.epochs_finetune, validation_data=val_ds,
                  class_weight=class_weight, callbacks=callbacks)

    model.save(ckpt)

    probs = model.predict(val_ds, verbose=0)
    p_leaf = probs[:, 1]
    labels = np.array(val_labels)
    threshold, metrics = _choose_threshold(p_leaf, labels)
    meta = {"img_size": img_size, "leaf_index": 1, **metrics}
    (models_dir / "leaf_detector_meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"\nsaved: {ckpt}")
    print("metrics:", json.dumps(metrics, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
