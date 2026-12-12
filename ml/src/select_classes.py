"""Keep only the 5 target plants (21 classes) and emit model label artifacts.

Writes:
  ml/models/class_names.json  -> ordered canonical class list (used by backend)
  ml/models/labels.json       -> canonical -> {plant, health, disease_fa} subset
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import ensure_dir, load_config, resolve  # noqa: E402
from dataset_utils import count_dataset, list_class_dirs  # noqa: E402
from labels import load_label_map, plants_fa_map  # noqa: E402

TARGET_PLANTS = ["Apple", "Pepper", "Potato", "Strawberry", "Tomato"]


def main() -> int:
    cfg = load_config()
    primary = cfg["data"]["primary_variant"]
    train_dir = resolve(cfg["data"]["train_dir"]) / primary

    label_map = load_label_map()
    folder_to_canonical = {v["raw"]: k for k, v in label_map.items()}

    present = [d.name for d in list_class_dirs(train_dir)]
    kept = [f for f in present if f in folder_to_canonical]
    dropped = [f for f in present if f not in folder_to_canonical]

    counts = count_dataset(train_dir)
    kept_canonical = sorted(folder_to_canonical[f] for f in kept)

    print(f"Target plants: {', '.join(TARGET_PLANTS)}")
    print(f"Kept classes  : {len(kept_canonical)}")
    for c in kept_canonical:
        raw = next(k for k, v in folder_to_canonical.items() if v == c)
        print(f"  - {c:<34} ({counts.get(raw, 0)} train images)")
    if dropped:
        print(f"Dropped classes (not a target plant): {len(dropped)}")
        for f in dropped:
            print(f"  . {f}")

    models_dir = ensure_dir(cfg["paths"]["models_dir"])
    (models_dir / "class_names.json").write_text(
        json.dumps(kept_canonical, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    subset = {c: label_map[c] for c in kept_canonical}
    (models_dir / "labels.json").write_text(
        json.dumps({"canonical": subset}, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (models_dir / "plants.json").write_text(
        json.dumps(plants_fa_map(), ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"\nWrote {models_dir / 'class_names.json'} ({len(kept_canonical)} classes)")
    print(f"Wrote {models_dir / 'labels.json'}")
    print(f"Wrote {models_dir / 'plants.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
