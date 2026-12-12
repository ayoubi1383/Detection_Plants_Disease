"""Grad-CAM heatmap overlay for the predicted class (proposal §7)."""
from __future__ import annotations

import base64
import io

import numpy as np


def _is_grad_layer(layer, tf) -> bool:
    if isinstance(layer, tf.keras.Model):  # the MobileNetV2 base submodel
        return True
    return layer.name in ("out_relu", "Conv_1", "block_16_project_BN")


def build_grad_model(model):
    """Rebuild a connected graph from the trained layers.

    Nested functional submodels loaded from ``.keras`` are not always
    graph-connected to the outer model, so we re-wire the layers from a fresh
    input. The captured layer is the MobileNetV2 base (its output is ``out_relu``,
    the last conv activation).
    """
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


def compute_heatmap(model, batch: np.ndarray, class_index: int) -> np.ndarray | None:
    try:
        import tensorflow as tf

        grad_model = build_grad_model(model)
        x = tf.convert_to_tensor(batch, dtype=tf.float32)
        with tf.GradientTape() as tape:
            conv_out, preds = grad_model(x, training=False)
            loss = preds[:, class_index]

        grads = tape.gradient(loss, conv_out)
        if grads is None:
            return None
        pooled = tf.reduce_mean(grads, axis=(0, 1, 2))
        heat = tf.reduce_sum(conv_out[0] * pooled, axis=-1)
        heat = tf.maximum(heat, 0.0)
        heat = heat / (tf.reduce_max(heat) + 1e-8)
        return heat.numpy()
    except Exception:
        return None


def overlay_base64(img_rgb: np.ndarray, heatmap: np.ndarray | None,
                   leaf_mask: np.ndarray | None = None) -> str | None:
    if heatmap is None:
        return None
    try:
        import cv2
        from PIL import Image

        h, w = img_rgb.shape[:2]
        heat = cv2.resize(heatmap.astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
        heat = cv2.GaussianBlur(heat, (0, 0), sigmaX=max(2.0, min(h, w) / 120.0))
        heat = np.clip(heat, 0.0, 1.0)

        # Restrict attention to the leaf so background/edges are not highlighted.
        region = heat
        if leaf_mask is not None and leaf_mask.shape[:2] == (h, w):
            region = heat * (leaf_mask > 0).astype(np.float32)

        # Keep only the strongest activations (percentile of active area).
        active = region[region > 0]
        if active.size:
            cut = max(float(np.percentile(active, 60)), 0.5 * float(region.max()))
            region = np.where(region >= cut, region, 0.0)

        peak = float(region.max())
        if peak <= 0:  # nothing survived thresholding: fall back to full map
            region = heat
            peak = float(region.max())
        if peak > 0:
            region = region / peak

        colored = cv2.applyColorMap(np.uint8(255 * np.clip(region, 0, 1)), cv2.COLORMAP_JET)
        colored = cv2.cvtColor(colored, cv2.COLOR_BGR2RGB).astype(np.float32)

        base = img_rgb.astype(np.float32)
        blended = base * 0.6 + colored * 0.4
        keep = (region > 0)[..., None]
        out = np.where(keep, blended, base)

        buf = io.BytesIO()
        Image.fromarray(np.uint8(np.clip(out, 0, 255))).save(buf, format="PNG")
        return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
    except Exception:
        return None
