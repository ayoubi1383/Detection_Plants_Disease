"""Build train/val/test manifests from the local dataset.

Split strategy (honest, leakage-free):
  * ``data/training/color``   -> stratified (1 - val_split) train / val_split val
  * ``data/validation/color`` -> held-out TEST set (never seen during training)

Duplicate images are removed by SHA-1 content hash: within each group, and any
test image whose hash also appears in training is dropped (prevents leakage).

Outputs (ml/data/processed/):
  train.csv, val.csv, test.csv, manifest.csv, summary.json
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from sklearn.model_selection import train_test_split  # noqa: E402

from config import ensure_dir, load_config, resolve, set_seed  # noqa: E402
from dataset_utils import file_hash, image_size, scan_class_images  # noqa: E402
from labels import folder_to_canonical  # noqa: E402

FIELDS = ["split", "raw_folder", "class_name", "path", "width", "height", "sha1"]


def collect(variant_dir: Path) -> list[dict]:
    f2c = folder_to_canonical()
    rows: list[dict] = []
    for folder, imgs in scan_class_images(variant_dir).items():
        canonical = f2c.get(folder)
        if not canonical:
            continue
        for p in imgs:
            rows.append({"raw_folder": folder, "class_name": canonical, "path": str(p)})
    return rows


def annotate(rows: list[dict]) -> list[dict]:
    out = []
    for r in rows:
        try:
            w, h = image_size(r["path"])
            sha1 = file_hash(r["path"])
        except Exception:
            continue
        out.append({**r, "width": w, "height": h, "sha1": sha1})
    return out


def dedupe_within(rows: list[dict]) -> tuple[list[dict], int]:
    seen: set[str] = set()
    kept = []
    for r in rows:
        if r["sha1"] in seen:
            continue
        seen.add(r["sha1"])
        kept.append(r)
    return kept, len(rows) - len(kept)


def remove_leakage(rows: list[dict], forbidden: set[str]) -> tuple[list[dict], int]:
    kept = [r for r in rows if r["sha1"] not in forbidden]
    return kept, len(rows) - len(kept)


def write_csv(path: Path, rows: list[dict]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r[k] for k in FIELDS})


def main() -> int:
    ap = argparse.ArgumentParser(description="Prepare train/val/test manifests.")
    ap.add_argument("--val-split", type=float, default=None, help="override internal val fraction")
    ap.add_argument("--limit-per-class", type=int, default=0, help="cap images per class (smoke runs)")
    args = ap.parse_args()

    cfg = load_config()
    seed = cfg.get("seed", 42)
    set_seed(seed)

    primary = cfg["data"]["primary_variant"]
    val_split = args.val_split if args.val_split is not None else cfg["data"]["val_split"]
    train_dir = resolve(cfg["data"]["train_dir"]) / primary
    val_dir = resolve(cfg["data"]["val_dir"]) / primary
    out_dir = ensure_dir(cfg["data"]["processed_dir"])

    print(f"Scanning training set : {train_dir}")
    pool = annotate(collect(train_dir))
    print(f"Scanning test set     : {val_dir}")
    test = annotate(collect(val_dir))
    if not pool:
        print("ERROR: no training images found. Check data/training/color.")
        return 2

    if args.limit_per_class:
        capped: dict[str, int] = collections.Counter()
        limited = []
        for r in pool:
            if capped[r["class_name"]] < args.limit_per_class:
                capped[r["class_name"]] += 1
                limited.append(r)
        pool = limited
        tcapped: dict[str, int] = collections.Counter()
        limited_t = []
        for r in test:
            if tcapped[r["class_name"]] < max(2, args.limit_per_class // 5):
                tcapped[r["class_name"]] += 1
                limited_t.append(r)
        test = limited_t
        print(f"limit-per-class={args.limit_per_class} applied (smoke mode)")

    pool, d_pool = dedupe_within(pool)
    test, d_test = dedupe_within(test)
    pool_hashes = {r["sha1"] for r in pool}
    test, leaked = remove_leakage(test, pool_hashes)

    labels = sorted({r["class_name"] for r in pool})
    y = [labels.index(r["class_name"]) for r in pool]
    strat = y if min(collections.Counter(y).values()) >= 2 else None
    n_val = int(round(len(pool) * val_split))
    if strat is not None and n_val < len(labels):
        print(f"note: val size {n_val} < classes {len(labels)}; disabling stratification")
        strat = None
    train, val = train_test_split(pool, test_size=val_split, random_state=seed, stratify=strat, shuffle=True)

    print(f"\nAfter cleaning:")
    print(f"  train={len(train)}  val={len(val)}  test={len(test)}")
    print(f"  dropped duplicates: within-train={d_pool}, within-test={d_test}, test/train leakage={leaked}")

    for name, rows in (("train", train), ("val", val), ("test", test)):
        rows = sorted(rows, key=lambda r: (r["class_name"], r["path"]))
        for r in rows:
            r["split"] = name
        write_csv(out_dir / f"{name}.csv", rows)
        globals()[name] = rows

    write_csv(out_dir / "manifest.csv", train + val + test)

    summary = {
        "primary_variant": primary,
        "val_split": val_split,
        "seed": seed,
        "num_classes": len(labels),
        "classes": labels,
        "counts": {
            "train": dict(sorted(collections.Counter(r["class_name"] for r in train).items())),
            "val": dict(sorted(collections.Counter(r["class_name"] for r in val).items())),
            "test": dict(sorted(collections.Counter(r["class_name"] for r in test).items())),
        },
        "totals": {"train": len(train), "val": len(val), "test": len(test)},
        "dropped": {"within_train": d_pool, "within_test": d_test, "leakage": leaked},
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\nClass distribution (train / val / test):")
    for c in labels:
        print(f"  {c:<34} {summary['counts']['train'].get(c,0):>5} /"
              f" {summary['counts']['val'].get(c,0):>4} / {summary['counts']['test'].get(c,0):>4}")
    print(f"\nWrote manifests to {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
