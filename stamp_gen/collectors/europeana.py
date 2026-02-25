from __future__ import annotations

import logging
from typing import Iterable

from stamp_gen.collectors.base import BaseCollector
from stamp_gen.types import ImageRecord
from stamp_gen.utils import clean_text, make_uid


LOGGER = logging.getLogger(__name__)


class EuropeanaCollector(BaseCollector):
    source_name = "europeana"
    endpoint = "https://api.europeana.eu/record/v2/search.json"

    def collect(self, query: str, limit: int) -> Iterable[ImageRecord]:
        api_key = self.source_config.get("api_key", "")
        if not api_key:
            LOGGER.warning("europeana api_key missing, skipping")
            return []

        records: list[ImageRecord] = []
        seen: set[str] = set()
        start = 1
        page_size = min(int(self.source_config.get("page_size", 100)), 100)
        page = 0

        while len(records) < limit and page < self.max_pages:
            params = {
                "wskey": api_key,
                "query": query,
                "rows": min(page_size, limit - len(records)),
                "start": start,
                "media": "true",
                "profile": "rich",
            }
            payload = self._get_json(self.endpoint, params=params)
            items = payload.get("items", [])
            if not items:
                break
            for item in items:
                image_url = item.get("edmIsShownBy")
                source_item_id = str(item.get("id") or item.get("guid") or "")
                if not image_url or not source_item_id:
                    continue
                dedup_key = f"{source_item_id}|{image_url}"
                if dedup_key in seen:
                    continue
                seen.add(dedup_key)

                uid = make_uid(self.source_name, source_item_id, image_url)
                title = None
                titles = item.get("title") or []
                if titles:
                    title = titles[0]
                descriptions = item.get("dcDescription") or []
                description = descriptions[0] if descriptions else None
                rights_list = item.get("edmRights") or []
                rights = rights_list[0] if rights_list else None
                records.append(
                    ImageRecord(
                        uid=uid,
                        source=self.source_name,
                        source_item_id=source_item_id,
                        image_url=image_url,
                        page_url=item.get("guid"),
                        title=clean_text(title),
                        description=clean_text(description),
                        license_short=clean_text(rights),
                        license_url=clean_text(rights),
                        rights_statement=clean_text(rights),
                    )
                )
                if len(records) >= limit:
                    break

            if len(items) < page_size:
                break
            start += len(items)
            page += 1
        return records
