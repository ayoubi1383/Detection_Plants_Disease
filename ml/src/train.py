"""Train the 21-class plant-disease classifier (MobileNetV2 transfer learning).

Two-phase, anti-overfit recipe:
  Phase A  - base frozen, train the classification head.
  Phase B  - unfreeze top ``fine_tune_layers``, fine-tune at a low LR.

Callbacks: best-checkpoint, early stopping, LR reduction, CSV log.
Class imbalance handled with balanced class weights.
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
from config import ensure_dir, load_config, resolve, set_seed  # noqa: E402
from labels import load_label_map, plants_fa_map  # noqa: E402
from model import build_model, compile_model, unfreeze_top  # noqa: E402


def read_split(path: Path) -> tuple[list[str], list[str]]:
    paths, classes = [], []
    with open(path, "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            paths.append(row["path"])
            classes.append(row["class_name"])
    return paths, classes


def main() -> int:
    cfg = load_config()
    tr = cfg["train"]
    ap = argparse.ArgumentParser(description="Train the plant-disease model.")
    ap.add_argument("--epochs-head", type=int, default=tr["epochs_head"])
    ap.add_argument("--epochs-finetune", type=int, default=tr["epochs_finetune"])
    ap.add_argument("--batch-size", type=int, default=tr["batch_size"])
    ap.add_argument("--img-size", type=int, default=cfg["data"]["img_size"])
    ap.add_argument("--variant-mode", default=cfg["data"]["variant_mode"])
    ap.add_argument("--no-finetune", action="store_true", help="Phase A only")
    ap.add_argument("--quick", action="store_true", help="2+2 epochs, small steps (smoke run)")
    ap.add_argument("--max-steps", type=int, default=0, help="cap steps per epoch (smoke run)")
    args = ap.parse_args()

    if args.quick:
        args.epochs_head = 2
        args.epochs_finetune = 2
        args.max_steps = args.max_steps or 20

    set_seed(cfg.get("seed", 42), with_tf=True)
    processed = resolve(cfg["data"]["processed_dir"])
    train_csv, val_csv = processed / "train.csv", processed / "val.csv"
    if not train_csv.exists() or not val_csv.exists():
        print("ERROR: manifests not found. Run:  python ml/src/prepare_data.py")
        return 2

    train_paths, train_classes = read_split(train_csv)
    val_paths, val_classes = read_split(val_csv)
    class_names = sorted(set(train_classes))
    index = {c: i for i, c in enumerate(class_names)}
    y_train = [index[c] for c in train_classes]
    y_val = [index[c] for c in val_classes]

    print(f"Classes : {len(class_names)}")
    print(f"Train   : {len(train_paths)} images | Val: {len(val_paths)} images | img_size={args.img_size}")

    train_ds = build_dataset(train_paths, y_train, args.img_size, args.batch_size, True, args.variant_mode, cfg["seed"])
    val_ds = build_dataset(val_paths, y_val, args.img_size, args.batch_size, False, args.variant_mode, cfg["seed"])

    weights = compute_class_weight("balanced", classes=np.arange(len(class_names)), y=np.array(y_train))
    class_weight = {i: float(w) for i, w in enumerate(weights)}

    model, base = build_model(args.img_size, len(class_names), cfg["model"]["dropout"], base_trainable=False)
    compile_model(model, tr["lr_head"], tr["label_smoothing"])

    models_dir = ensure_dir(cfg["paths"]["models_dir"])
    reports_dir = ensure_dir(cfg["paths"]["reports_dir"])
    ckpt = models_dir / "plant_model.keras"

    callbacks = [
        tf.keras.callbacks.ModelCheckpoint(str(ckpt), monitor="val_accuracy", mode="max",
                                           save_best_only=True, verbose=1),
        tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=tr["early_stopping_patience"],
                                         restore_best_weights=True, verbose=1),
        tf.keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5,
                                             patience=tr["reduce_lr_patience"], min_lr=1e-7, verbose=1),
        tf.keras.callbacks.CSVLogger(str(reports_dir / "training_log.csv")),
    ]
    fit_kwargs = dict(validation_data=val_ds, class_weight=class_weight, callbacks=callbacks)
    if args.max_steps:
        fit_kwargs["steps_per_epoch"] = args.max_steps

    print("\n=== Phase A: training head (base frozen) ===")
    model.fit(train_ds, epochs=args.epochs_head, **fit_kwargs)

    if not args.no_finetune:
        print("\n=== Phase B: fine-tuning top layers ===")
        n = unfreeze_top(base, tr["fine_tune_layers"])
        print(f"Trainable base layers: {n}")
        compile_model(model, tr["lr_finetune"], tr["label_smoothing"])
        model.fit(train_ds, epochs=args.epochs_finetune, **fit_kwargs)

    model.save(ckpt)

    (models_dir / "class_names.json").write_text(
        json.dumps(class_names, ensure_ascii=False, indent=2), encoding="utf-8")
    label_map = load_label_map()
    subset = {c: label_map[c] for c in class_names if c in label_map}
    (models_dir / "labels.json").write_text(
        json.dumps({"canonical": subset}, ensure_ascii=False, indent=2), encoding="utf-8")
    (models_dir / "plants.json").write_text(
        json.dumps(plants_fa_map(), ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"\nSaved model   : {ckpt}")
    print(f"Saved classes : {models_dir / 'class_names.json'}")
    print("Next: python ml/src/evaluate.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
