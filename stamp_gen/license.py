from __future__ import annotations

import re
from typing import Any

from stamp_gen.types import ImageRecord


def _normalize(value: str | None) -> str:
    if not value:
        return ""
    return re.sub(r"\s+", " ", value).strip().lower()


def evaluate_license(record: ImageRecord, policy: dict[str, Any]) -> tuple[bool, str]:
    text = " ".join(
        part
        for part in [
            record.license_short or "",
            record.license_url or "",
            record.rights_statement or "",
        ]
        if part
    )
    normalized = _normalize(text)
    if not normalized:
        return False, "missing_license_metadata"

    for blocked in policy.get("deny_patterns", []):
        if _normalize(blocked) in normalized:
            return False, f"matched_deny:{blocked}"

    for allowed in policy.get("allow_patterns", []):
        if _normalize(allowed) in normalized:
            return True, f"matched_allow:{allowed}"

    return False, "not_in_allowlist"

