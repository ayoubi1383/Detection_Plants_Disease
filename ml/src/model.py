"""Model definition: MobileNetV2 backbone + classification head."""
from __future__ import annotations

import tensorflow as tf


def build_model(
    img_size: int = 224,
    num_classes: int = 21,
    dropout: float = 0.3,
    base_trainable: bool = False,
    weights: str | None = "imagenet",
):
    """Return (model, base_model)."""
    try:
        base = tf.keras.applications.MobileNetV2(
            input_shape=(img_size, img_size, 3),
            include_top=False,
            weights=weights,
        )
    except Exception as exc:  # e.g. offline: cannot download ImageNet weights
        print(f"WARNING: could not load pretrained weights ({exc}); training from scratch.")
        base = tf.keras.applications.MobileNetV2(
            input_shape=(img_size, img_size, 3),
            include_top=False,
            weights=None,
        )
    base.trainable = base_trainable

    inputs = tf.keras.Input(shape=(img_size, img_size, 3), name="image")
    x = base(inputs, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D(name="gap")(x)
    x = tf.keras.layers.Dropout(dropout, name="dropout")(x)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax", name="predictions")(x)

    model = tf.keras.Model(inputs, outputs, name="plant_disease_mobilenetv2")
    return model, base


def compile_model(model, lr: float, label_smoothing: float = 0.1):
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=lr),
        loss=tf.keras.losses.SparseCategoricalCrossentropy(label_smoothing=label_smoothing),
        metrics=[
            tf.keras.metrics.SparseCategoricalAccuracy(name="accuracy"),
            tf.keras.metrics.SparseTopKCategoricalAccuracy(k=3, name="top3"),
        ],
    )
    return model


def unfreeze_top(base, num_layers: int) -> int:
    """Unfreeze the last ``num_layers`` of the base; keep BatchNorm frozen."""
    base.trainable = True
    total = len(base.layers)
    cutoff = max(0, total - num_layers)
    for i, layer in enumerate(base.layers):
        if i < cutoff:
            layer.trainable = False
        else:
            layer.trainable = not isinstance(layer, tf.keras.layers.BatchNormalization)
    return sum(1 for layer in base.layers if layer.trainable)
