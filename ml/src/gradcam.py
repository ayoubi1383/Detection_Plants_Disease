"""Grad-CAM: highlight the leaf regions the model attended to.

Also provides ``overlay_base64`` used to embed the heatmap in the API response.
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402

from config import load_config, resolve  # noqa: E402


def _is_grad_layer(layer, tf) -> bool:
    if isinstance(layer, tf.keras.Model):  # MobileNetV2 base submodel
        return True
    return layer.name in ("out_relu", "Conv_1", "block_16_project_BN")


def build_grad_model(model):
    """Rebuild a connected graph from the trained layers (robust to Keras 3
    nested-model loading). The captured layer is the base model's output
    (``out_relu``), the last conv activation."""
    import tensorflow as tf

    inputs = tf.keras.Input(shape=tuple(model.input.shape[1:]), name="grad_input")
    x = inputs
    conv_output = None
    for layer in model.layers[1:]:
        if isinstance(layer, tf.keras.layers.InputLayer):
            continue
        x = layer(x)
        if conv_output is None and _is_grad_layer(layer, tf):
            conv_output = x
    if conv_output is None:
        conv_output = x
    return tf.keras.models.Model(inputs, [conv_output, x])


def compute_gradcam(model, img_batch, class_index: int | None = None):
    """Return (heatmap HxW in [0,1], probabilities)."""
    import tensorflow as tf

    grad_model = build_grad_model(model)
    batch = tf.convert_to_tensor(img_batch, dtype=tf.float32)
    with tf.GradientTape() as tape:
        conv_out, preds = grad_model(batch, training=False)
        if class_index is None:
            class_index = int(tf.argmax(preds[0]))
        loss = preds[:, class_index]

    grads = tape.gradient(loss, conv_out)
    pooled = tf.reduce_mean(grads, axis=(0, 1, 2))
    heat = tf.reduce_sum(conv_out[0] * pooled, axis=-1)
    heat = tf.maximum(heat, 0.0)
    heat = heat / (tf.reduce_max(heat) + 1e-8)
    return heat.numpy(), preds.numpy()[0]


def overlay_heatmap(orig_rgb: np.ndarray, heatmap: np.ndarray, alpha: float = 0.45) -> np.ndarray:
    import cv2

    h, w = orig_rgb.shape[:2]
    heat = cv2.resize(heatmap.astype(np.float32), (w, h))
    heat_u8 = np.uint8(255 * np.clip(heat, 0, 1))
    colored = cv2.applyColorMap(heat_u8, cv2.COLORMAP_JET)
    colored = cv2.cvtColor(colored, cv2.COLOR_BGR2RGB)
    blended = np.uint8(orig_rgb * (1 - alpha) + colored * alpha)
    return blended


def overlay_base64(model, orig_rgb: np.ndarray, img_size: int, class_index: int | None = None) -> str:
    from augment import preprocess_single
    from PIL import Image

    batch = preprocess_single(orig_rgb, img_size)
    heatmap, _ = compute_gradcam(model, batch, class_index)
    blended = overlay_heatmap(orig_rgb, heatmap)
    buf = io.BytesIO()
    Image.fromarray(blended).save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate a Grad-CAM overlay for one image.")
    ap.add_argument("--image", required=True)
    ap.add_argument("--out", default="ml/reports/gradcam_overlay.png")
    ap.add_argument("--img-size", type=int, default=None)
    args = ap.parse_args()

    import tensorflow as tf
    from PIL import Image

    cfg = load_config()
    img_size = args.img_size or cfg["data"]["img_size"]
    model_path = resolve(cfg["paths"]["models_dir"]) / "plant_model.keras"
    if not model_path.exists():
        print(f"ERROR: model not found at {model_path}")
        return 2
    model = tf.keras.models.load_model(model_path)

    orig = np.array(Image.open(args.image).convert("RGB"))
    from augment import preprocess_single

    batch = preprocess_single(orig, img_size)
    heatmap, probs = compute_gradcam(model, batch)
    blended = overlay_heatmap(orig, heatmap)

    out_path = resolve(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(blended).save(out_path)

    classes = json.loads((resolve(cfg["paths"]["models_dir"]) / "class_names.json").read_text(encoding="utf-8"))
    top = int(np.argmax(probs))
    print(json.dumps({"image": args.image, "predicted": classes[top],
                      "confidence": round(float(probs[top]), 4), "out": str(out_path)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
