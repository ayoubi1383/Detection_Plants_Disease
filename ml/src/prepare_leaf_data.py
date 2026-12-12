"""Build the leaf / non-leaf dataset manifest for the leaf-detector classifier.

Positives  : real leaf images from ``data/training/color`` and ``data/validation/color``.
Negatives  : real non-leaf photos from CIFAR-10 plus synthetic shapes/colours
             (including green blobs, which the colour heuristic cannot reject).

Outputs (repo root):
  ml/data/leaf_detector/train.csv   (columns: path,label ; label 1=leaf, 0=non-leaf)
  ml/data/leaf_detector/val.csv
  ml/data/leaf_detector/negatives/{train,val}/*.jpg
"""
from __future__ import annotations

import csv
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import ROOT, load_config, set_seed  # noqa: E402

N_POS_TRAIN = 6000
N_POS_VAL = 1000
N_CIFAR_TRAIN = 6000
N_CIFAR_VAL = 1000
N_SYNTH_TRAIN = 2000
N_SYNTH_VAL = 300
NEG_SIZE = 96
IMG_EXTS = (".jpg", ".jpeg", ".png")


def _collect(root: Path) -> list[Path]:
    if not root.exists():
        return []
    return [p for p in root.rglob("*") if p.suffix.lower() in IMG_EXTS]


def _synthetic(rng: np.random.Generator) -> np.ndarray:
    """Return a 96x96x3 uint8 image that is clearly not a leaf."""
    h = w = NEG_SIZE
    kind = rng.integers(0, 8)
    if kind == 0:  # solid colour (green-biased so green blobs are negatives)
        if rng.random() < 0.5:
            base = np.array([rng.integers(0, 120), rng.integers(120, 255), rng.integers(0, 120)])
        else:
            base = rng.integers(0, 256, size=3)
        return np.tile(base.astype(np.uint8), (h, w, 1))
    if kind in (1, 2):  # linear gradients
        ramp = np.linspace(rng.integers(0, 60), rng.integers(180, 256), h if kind == 1 else w)
        ramp = ramp[:, None] if kind == 1 else ramp[None, :]
        img = np.tile(ramp, (1, w) if kind == 1 else (h, 1))
        tint = rng.integers(0, 256, size=3)
        return np.clip(img[..., None] * (tint / 255.0), 0, 255).astype(np.uint8)
    if kind == 3:  # random shapes (circles / rectangles), often green
        img = np.full((h, w, 3), rng.integers(0, 256, size=3), dtype=np.uint8)
        for _ in range(rng.integers(1, 5)):
            color = (rng.integers(0, 110), rng.integers(120, 256), rng.integers(0, 110)) \
                if rng.random() < 0.6 else tuple(int(c) for c in rng.integers(0, 256, size=3))
            if rng.random() < 0.5:
                cy, cx = rng.integers(0, h), rng.integers(0, w)
                r = rng.integers(8, 30)
                yy, xx = np.ogrid[:h, :w]
                img[(yy - cy) ** 2 + (xx - cx) ** 2 <= r * r] = color
            else:
                y0, x0 = rng.integers(0, h - 10), rng.integers(0, w - 10)
                img[y0:y0 + rng.integers(8, 40), x0:x0 + rng.integers(8, 40)] = color
        return img
    if kind == 4:  # pure noise
        return rng.integers(0, 256, size=(h, w, 3), dtype=np.uint8)
    if kind == 5:  # checkerboard
        cell = rng.integers(6, 20)
        yy, xx = np.mgrid[0:h, 0:w]
        board = ((yy // cell + xx // cell) % 2).astype(np.uint8)
        c1 = rng.integers(0, 256, size=3)
        c2 = rng.integers(0, 256, size=3)
        return (board[..., None] * c1 + (1 - board[..., None]) * c2).astype(np.uint8)
    # 6/7: stripes / diagonal gradient
    if kind == 6:
        period = rng.integers(4, 24)
        col = (np.arange(w) // period) % 2
        tint = rng.integers(0, 256, size=3)
        return np.tile((col[..., None] * tint).astype(np.uint8), (h, 1, 1))
    yy, xx = np.mgrid[0:h, 0:w]
    diag = (yy + xx) % 256
    tint = rng.integers(60, 256, size=3)
    return np.clip(diag[..., None] * (tint / 255.0), 0, 255).astype(np.uint8)


def _save_neg(img: np.ndarray, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(img).save(path, format="JPEG", quality=88)


def _write_csv(rows: list[tuple[str, int]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["path", "label"])
        writer.writerows(rows)


def main() -> int:
    cfg = load_config()
    set_seed(cfg.get("seed", 42))
    rng = np.random.default_rng(cfg.get("seed", 42))
    random.seed(cfg.get("seed", 42))

    out_dir = ROOT / "ml" / "data" / "leaf_detector"
    neg_train_dir = out_dir / "negatives" / "train"
    neg_val_dir = out_dir / "negatives" / "val"

    # ---- positives ----
    train_pos = _collect(ROOT / "data" / "training" / "color")
    val_pos = _collect(ROOT / "data" / "validation" / "color")
    random.shuffle(train_pos)
    random.shuffle(val_pos)
    train_pos = train_pos[:N_POS_TRAIN]
    val_pos = val_pos[:N_POS_VAL]
    print(f"positives: train={len(train_pos)} val={len(val_pos)}")

    # ---- CIFAR-10 real non-leaf negatives ----
    cifar_train, cifar_val = [], []
    try:
        import tensorflow as tf

        (x_tr, _), (x_te, _) = tf.keras.datasets.cifar10.load_data()
        idx_tr = np.random.permutation(len(x_tr))[:N_CIFAR_TRAIN]
        idx_te = np.random.permutation(len(x_te))[:N_CIFAR_VAL]
        for j, i in enumerate(idx_tr):
            p = neg_train_dir / f"cifar_{j:05d}.jpg"
            _save_neg(x_tr[i], p)
            cifar_train.append((str(p), 0))
        for j, i in enumerate(idx_te):
            p = neg_val_dir / f"cifar_{j:05d}.jpg"
            _save_neg(x_te[i], p)
            cifar_val.append((str(p), 0))
        print(f"CIFAR negatives: train={len(cifar_train)} val={len(cifar_val)}")
    except Exception as exc:  # noqa: BLE001
        print(f"WARNING: CIFAR-10 unavailable ({exc}); synthetic negatives only.")

    # ---- synthetic negatives ----
    synth_train, synth_val = [], []
    for j in range(N_SYNTH_TRAIN):
        p = neg_train_dir / f"synth_{j:05d}.jpg"
        _save_neg(_synthetic(rng), p)
        synth_train.append((str(p), 0))
    for j in range(N_SYNTH_VAL):
        p = neg_val_dir / f"synth_{j:05d}.jpg"
        _save_neg(_synthetic(rng), p)
        synth_val.append((str(p), 0))
    print(f"synthetic negatives: train={len(synth_train)} val={len(synth_val)}")

    train_rows = [(str(p), 1) for p in train_pos] + cifar_train + synth_train
    val_rows = [(str(p), 1) for p in val_pos] + cifar_val + synth_val
    random.shuffle(train_rows)
    random.shuffle(val_rows)

    _write_csv(train_rows, out_dir / "train.csv")
    _write_csv(val_rows, out_dir / "val.csv")
    print(f"wrote {out_dir/'train.csv'} ({len(train_rows)}) and {out_dir/'val.csv'} ({len(val_rows)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
