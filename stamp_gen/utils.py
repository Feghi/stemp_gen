from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


def make_uid(source: str, source_item_id: str, image_url: str) -> str:
    raw = f"{source}|{source_item_id}|{image_url}".encode("utf-8")
    digest = hashlib.sha1(raw).hexdigest()[:16]
    return f"{source}-{digest}"


def clean_text(value: object | None) -> str | None:
    if value is None:
        return None
    if isinstance(value, list):
        value = " ".join(str(item) for item in value if item is not None)
    elif isinstance(value, dict):
        value = json.dumps(value, ensure_ascii=False)
    else:
        value = str(value)
    text = re.sub(r"<[^>]+>", " ", value)
    text = re.sub(r"\s+", " ", text).strip()
    return text or None


def ensure_parent(path: str | Path) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
