"""Image decoding and model preprocessing (no dependency on the ml/ package)."""
from __future__ import annotations

import io

import numpy as np
from PIL import Image


def load_rgb(raw: bytes) -> np.ndarray:
    """Decode raw upload bytes to an RGB uint8 HWC array."""
    with Image.open(io.BytesIO(raw)) as im:
        return np.array(im.convert("RGB"))


def preprocess(img_rgb: np.ndarray, img_size: int = 224) -> np.ndarray:
    """Resize + MobileNetV2 preprocessing -> (1, img_size, img_size, 3) float32."""
    import cv2

    resized = cv2.resize(img_rgb, (img_size, img_size), interpolation=cv2.INTER_AREA)
    arr = resized.astype(np.float32)
    try:
        from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

        arr = preprocess_input(arr)
    except Exception:
        arr = arr / 127.5 - 1.0
    return np.expand_dims(arr, 0)
