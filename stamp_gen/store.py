from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from stamp_gen.types import ImageRecord
from stamp_gen.utils import ensure_parent


def write_jsonl(path: str | Path, rows: Iterable[dict]) -> None:
    ensure_parent(path)
    with Path(path).open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def read_jsonl(path: str | Path) -> list[dict]:
    rows: list[dict] = []
    with Path(path).open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def write_records(path: str | Path, records: Iterable[ImageRecord]) -> None:
    write_jsonl(path, (record.to_dict() for record in records))


def read_records(path: str | Path) -> list[ImageRecord]:
    return [ImageRecord.from_dict(row) for row in read_jsonl(path)]

