from __future__ import annotations

from typing import Iterable

from stamp_gen.collectors.base import BaseCollector
from stamp_gen.types import ImageRecord
from stamp_gen.utils import clean_text, make_uid


class LOCCollector(BaseCollector):
    source_name = "loc"
    endpoint = "https://www.loc.gov/search/"

    def collect(self, query: str, limit: int) -> Iterable[ImageRecord]:
        records: list[ImageRecord] = []
        seen: set[str] = set()
        page_size = min(int(self.source_config.get("page_size", 100)), 100)
        page = 1
        page_count = 0

        while len(records) < limit and page_count < self.max_pages:
            params = {"fo": "json", "q": query, "c": min(page_size, limit - len(records)), "sp": page}
            payload = self._get_json(self.endpoint, params=params)
            results = payload.get("results", [])
            if not results:
                break
            for item in results:
                urls = item.get("image_url") or []
                image_url = urls[0] if urls else None
                source_item_id = str(item.get("id") or item.get("url") or "")
                if not image_url or not source_item_id:
                    continue
                dedup_key = f"{source_item_id}|{image_url}"
                if dedup_key in seen:
                    continue
                seen.add(dedup_key)

                uid = make_uid(self.source_name, source_item_id, image_url)
                records.append(
                    ImageRecord(
                        uid=uid,
                        source=self.source_name,
                        source_item_id=source_item_id,
                        image_url=image_url,
                        page_url=item.get("url"),
                        title=clean_text(item.get("title")),
                        description=clean_text(item.get("description")),
                        rights_statement=clean_text(item.get("rights")),
                    )
                )
                if len(records) >= limit:
                    break

            if len(results) < page_size:
                break
            page += 1
            page_count += 1
        return records
