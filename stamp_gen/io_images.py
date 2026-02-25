from __future__ import annotations

import hashlib
from pathlib import Path

import imagehash
from PIL import Image


def compute_sha256(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def compute_image_metadata(path: str | Path) -> tuple[int, int, str]:
    with Image.open(path) as img:
        rgb = img.convert("RGB")
        width, height = rgb.size
        phash = str(imagehash.phash(rgb))
    return width, height, phash

