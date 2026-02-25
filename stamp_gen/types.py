from __future__ import annotations

from dataclasses import asdict, dataclass, field, fields
from typing import Any


@dataclass
class ImageRecord:
    uid: str
    source: str
    source_item_id: str
    image_url: str
    page_url: str | None = None
    local_path: str | None = None
    title: str | None = None
    description: str | None = None
    country: str | None = None
    year: str | None = None
    denomination: str | None = None
    license_short: str | None = None
    license_url: str | None = None
    rights_statement: str | None = None
    attribution_text: str | None = None
    is_license_allowed: bool | None = None
    license_decision_reason: str | None = None
    sha256: str | None = None
    phash: str | None = None
    width: int | None = None
    height: int | None = None
    extra: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "ImageRecord":
        allowed = {f.name for f in fields(cls)}
        base_payload = {k: v for k, v in payload.items() if k in allowed}
        extra_payload = {k: v for k, v in payload.items() if k not in allowed}
        merged_extra = dict(base_payload.get("extra") or {})
        merged_extra.update(extra_payload)
        base_payload["extra"] = merged_extra
        return cls(**base_payload)
