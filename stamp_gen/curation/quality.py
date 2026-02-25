from __future__ import annotations

from stamp_gen.types import ImageRecord


def passes_min_size(record: ImageRecord, min_width: int, min_height: int) -> bool:
    if record.width is None or record.height is None:
        return False
    return record.width >= min_width and record.height >= min_height

