from __future__ import annotations

from stamp_gen.types import ImageRecord


def deduplicate_by_sha256(records: list[ImageRecord]) -> list[ImageRecord]:
    seen: set[str] = set()
    unique: list[ImageRecord] = []
    for record in records:
        key = record.sha256 or record.uid
        if key in seen:
            continue
        seen.add(key)
        unique.append(record)
    return unique

