from __future__ import annotations

import logging
from typing import Iterable

from stamp_gen.collectors.base import BaseCollector
from stamp_gen.types import ImageRecord
from stamp_gen.utils import clean_text, make_uid


LOGGER = logging.getLogger(__name__)


class SmithsonianCollector(BaseCollector):
    source_name = "smithsonian"
    endpoint = "https://api.si.edu/openaccess/api/v1.0/search"

    def collect(self, query: str, limit: int) -> Iterable[ImageRecord]:
        api_key = self.source_config.get("api_key", "")
        if not api_key:
            LOGGER.warning("smithsonian api_key missing, skipping")
            return []

        collected: list[ImageRecord] = []
        rows = min(int(self.source_config.get("page_size", 100)), 100, max(1, limit))
        page = 0
        while len(collected) < limit and page < self.max_pages:
            start = page * rows
            params = {"api_key": api_key, "q": query, "start": start, "rows": rows}
            payload = self._get_json(self.endpoint, params=params)
            rows_payload = payload.get("response", {}).get("rows", [])
            if not rows_payload:
                break

            for item in rows_payload:
                record = self._parse_item(item)
                if record:
                    collected.append(record)
                    if len(collected) >= limit:
                        break

            if len(rows_payload) < rows:
                break
            page += 1
        return collected

    def _parse_item(self, item: dict) -> ImageRecord | None:
        content = item.get("content", {})
        dnr = content.get("descriptiveNonRepeating", {})
        item_id = str(item.get("id") or dnr.get("record_ID") or "")
        media = dnr.get("online_media", {}).get("media", [])
        image_url = None
        if media and isinstance(media, list):
            image_url = media[0].get("content")
        if not image_url:
            image_url = dnr.get("online_media", {}).get("thumbnail")
        if not image_url or not item_id:
            return None

        page_url = dnr.get("guid")
        uid = make_uid(self.source_name, item_id, image_url)
        notes = item.get("content", {}).get("freetext", {}).get("notes", [])
        description = None
        if notes and isinstance(notes, list):
            description = notes[0].get("content")
        return ImageRecord(
            uid=uid,
            source=self.source_name,
            source_item_id=item_id,
            image_url=image_url,
            page_url=page_url,
            title=clean_text(item.get("title")),
            description=clean_text(description),
            license_short="CC0",
            license_url="https://creativecommons.org/publicdomain/zero/1.0/",
            rights_statement=clean_text(dnr.get("metadata_usage")),
        )
