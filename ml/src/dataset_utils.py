"""Dataset scanning / integrity helpers."""
from __future__ import annotations

import hashlib
from pathlib import Path

from PIL import Image

IMG_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}


def is_image(path: Path) -> bool:
    return path.suffix.lower() in IMG_EXTS


def list_class_dirs(variant_dir: str | Path) -> list[Path]:
    variant_dir = Path(variant_dir)
    if not variant_dir.exists():
        return []
    return sorted([d for d in variant_dir.iterdir() if d.is_dir()])


def scan_class_images(variant_dir: str | Path) -> dict[str, list[Path]]:
    """Return {class_folder_name: [image paths]} for one variant directory."""
    out: dict[str, list[Path]] = {}
    for d in list_class_dirs(variant_dir):
        imgs = sorted([p for p in d.iterdir() if p.is_file() and is_image(p)])
        if imgs:
            out[d.name] = imgs
    return out


def count_dataset(variant_dir: str | Path) -> dict[str, int]:
    return {k: len(v) for k, v in scan_class_images(variant_dir).items()}


def file_hash(path: str | Path, chunk: int = 1 << 16) -> str:
    h = hashlib.sha1()
    with open(path, "rb") as fh:
        while True:
            block = fh.read(chunk)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def image_size(path: str | Path) -> tuple[int, int]:
    with Image.open(path) as im:
        return im.size


def average_hash(path: str | Path, size: int = 8) -> str:
    """Average-hash (aHash) used to catch near-duplicate images across splits."""
    with Image.open(path) as im:
        im = im.convert("L").resize((size, size))
        pixels = list(im.getdata())
    avg = sum(pixels) / len(pixels)
    bits = "".join("1" if p > avg else "0" for p in pixels)
    return f"{int(bits, 2):0{size * size // 4}x}"
