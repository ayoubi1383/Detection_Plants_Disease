"""Optional: export the trained Keras model to ONNX.

Requires: pip install onnx tf2onnx
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import load_config, resolve  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description="Export plant_model.keras to ONNX.")
    ap.add_argument("--img-size", type=int, default=None)
    args = ap.parse_args()

    import tensorflow as tf

    cfg = load_config()
    img_size = args.img_size or cfg["data"]["img_size"]
    models_dir = resolve(cfg["paths"]["models_dir"])
    keras_path = models_dir / "plant_model.keras"
    onnx_path = models_dir / "plant_model.onnx"

    if not keras_path.exists():
        print(f"ERROR: {keras_path} not found. Train first.")
        return 2

    model = tf.keras.models.load_model(keras_path)
    try:
        import tf2onnx
    except Exception:
        print("tf2onnx is not installed. Run: pip install onnx tf2onnx")
        return 3

    spec = (tf.TensorSpec((None, img_size, img_size, 3), tf.float32, name="image"),)
    tf2onnx.convert.from_keras(model, input_signature=spec, output_path=str(onnx_path))
    print(f"Wrote {onnx_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
