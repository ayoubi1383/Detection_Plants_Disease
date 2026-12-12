"""tf.data input pipeline and augmentation.

Variant handling (proposal "all three variants"):
  The ``grayscale`` / ``segmented`` folders are the *same* images as ``color``.
  Merging them as independent samples would triplicate near-duplicates and leak
  across splits, so instead we apply synthetic *variant augmentation* on the
  fly: random grayscale conversion and segmented-style background removal. This
  hardens the single 21-class model against those appearances.
"""
from __future__ import annotations

import tensorflow as tf

AUTOTUNE = tf.data.AUTOTUNE


def _decode(path, label, img_size: int):
    raw = tf.io.read_file(path)
    img = tf.io.decode_image(raw, channels=3, expand_animations=False)
    img = tf.image.resize(img, (img_size, img_size), method="bilinear")
    img = tf.reshape(img, (img_size, img_size, 3))
    return tf.cast(img, tf.float32), label


def _to_grayscale(img):
    return tf.image.grayscale_to_rgb(tf.image.rgb_to_grayscale(img))


def _to_segmented(img):
    """Approximate PlantVillage segmentation: keep green leaf, black background."""
    r, g, b = tf.split(img, 3, axis=-1)
    greenish = tf.logical_and(tf.greater(g, r), tf.greater(g, b))
    return img * tf.cast(greenish, img.dtype)


def _variant_map(img, label, mode: str):
    if mode != "augment_all":
        return img, label
    r1 = tf.random.uniform(())
    r2 = tf.random.uniform(())
    img = tf.cond(r1 < 0.12, lambda: _to_grayscale(img), lambda: img)
    img = tf.cond(r2 < 0.12, lambda: _to_segmented(img), lambda: img)
    return img, label


def make_augmentation() -> tf.keras.Sequential:
    return tf.keras.Sequential(
        [
            tf.keras.layers.RandomFlip("horizontal"),
            tf.keras.layers.RandomRotation(0.08),
            tf.keras.layers.RandomZoom(0.10),
            tf.keras.layers.RandomContrast(0.12, value_range=(0, 255)),
            tf.keras.layers.RandomBrightness(0.12, value_range=(0, 255)),
        ],
        name="augmentation",
    )


def build_dataset(
    paths,
    labels,
    img_size: int,
    batch_size: int,
    training: bool,
    variant_mode: str = "augment_all",
    seed: int = 42,
    shuffle_buffer: int = 5000,
):
    ds = tf.data.Dataset.from_tensor_slices((list(paths), list(labels)))
    if training:
        ds = ds.shuffle(min(len(paths), shuffle_buffer), seed=seed, reshuffle_each_iteration=True)
    ds = ds.map(lambda p, l: _decode(p, l, img_size), num_parallel_calls=AUTOTUNE)
    if training:
        aug = make_augmentation()
        ds = ds.map(lambda x, y: _variant_map(x, y, variant_mode), num_parallel_calls=AUTOTUNE)
        ds = ds.batch(batch_size)
        ds = ds.map(lambda x, y: (aug(x, training=True), y), num_parallel_calls=AUTOTUNE)
    else:
        ds = ds.batch(batch_size)
    ds = ds.map(
        lambda x, y: (tf.keras.applications.mobilenet_v2.preprocess_input(x), y),
        num_parallel_calls=AUTOTUNE,
    )
    return ds.prefetch(AUTOTUNE)


def preprocess_single(img_array, img_size: int):
    """Preprocess one HWC uint8/float image for inference (no augmentation)."""
    import numpy as np

    img = tf.convert_to_tensor(img_array)
    img = tf.image.resize(img, (img_size, img_size), method="bilinear")
    img = tf.cast(img, tf.float32)
    img = tf.keras.applications.mobilenet_v2.preprocess_input(img)
    return tf.expand_dims(img, 0).numpy().astype(np.float32)
