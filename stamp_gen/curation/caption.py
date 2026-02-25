from __future__ import annotations

import re

from stamp_gen.types import ImageRecord


def _compact_ocr_text(text: str, max_chars: int) -> str:
    cleaned = re.sub(r"\s+", " ", text).strip()
    if len(cleaned) <= max_chars:
        return cleaned
    return cleaned[: max_chars - 3].rstrip() + "..."


def build_caption(record: ImageRecord, include_ocr: bool = True, ocr_max_chars: int = 96) -> str:
    fields = [
        "postage stamp",
        record.country,
        record.year,
        record.denomination,
        record.title,
        record.description,
    ]
    if include_ocr:
        ocr_text = str((record.extra or {}).get("ocr_text") or "").strip()
        if ocr_text:
            fields.append(f"visible text: {_compact_ocr_text(ocr_text, ocr_max_chars)}")
    caption = ", ".join(part.strip() for part in fields if part and part.strip())
    return caption
