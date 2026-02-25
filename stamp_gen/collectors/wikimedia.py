from __future__ import annotations

from typing import Iterable

from stamp_gen.collectors.base import BaseCollector
from stamp_gen.types import ImageRecord
from stamp_gen.utils import clean_text, make_uid


class WikimediaCollector(BaseCollector):
    source_name = "wikimedia"
    endpoint = "https://commons.wikimedia.org/w/api.php"

    def collect(self, query: str, limit: int) -> Iterable[ImageRecord]:
        records: list[ImageRecord] = []
        seen: set[str] = set()
        continue_params: dict[str, object] = {}
        page_size = min(int(self.source_config.get("page_size", 50)), 50)
        page = 0

        while len(records) < limit and page < self.max_pages:
            params = {
                "action": "query",
                "format": "json",
                "generator": "search",
                "gsrsearch": query,
                "gsrnamespace": 6,
                "gsrlimit": min(page_size, limit - len(records)),
                "prop": "imageinfo",
                "iiprop": "url|size|extmetadata",
                **continue_params,
            }
            payload = self._get_json(self.endpoint, params=params)
            pages = payload.get("query", {}).get("pages", {})
            if not pages:
                break

            for page_obj in pages.values():
                info = (page_obj.get("imageinfo") or [{}])[0]
                image_url = info.get("url")
                if not image_url:
                    continue
                source_item_id = str(page_obj.get("pageid") or page_obj.get("title"))
                dedup_key = f"{source_item_id}|{image_url}"
                if dedup_key in seen:
                    continue
                seen.add(dedup_key)

                extmetadata = info.get("extmetadata", {})
                uid = make_uid(self.source_name, source_item_id, image_url)
                records.append(
                    ImageRecord(
                        uid=uid,
                        source=self.source_name,
                        source_item_id=source_item_id,
                        image_url=image_url,
                        page_url=info.get("descriptionurl"),
                        title=clean_text(page_obj.get("title")),
                        description=clean_text(extmetadata.get("ImageDescription", {}).get("value")),
                        license_short=clean_text(extmetadata.get("LicenseShortName", {}).get("value")),
                        license_url=clean_text(extmetadata.get("LicenseUrl", {}).get("value")),
                        rights_statement=clean_text(extmetadata.get("UsageTerms", {}).get("value")),
                        attribution_text=clean_text(extmetadata.get("Attribution", {}).get("value")),
                        width=info.get("width"),
                        height=info.get("height"),
                    )
                )
                if len(records) >= limit:
                    break

            if len(records) >= limit:
                break

            next_continue = payload.get("continue")
            if not isinstance(next_continue, dict):
                break
            continue_params = next_continue
            page += 1
        return records
