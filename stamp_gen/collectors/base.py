from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Iterable

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from stamp_gen.types import ImageRecord


class BaseCollector(ABC):
    source_name: str = "base"

    def __init__(
        self,
        source_config: dict[str, Any],
        timeout_sec: int,
        user_agent: str,
        max_retries: int = 4,
        backoff_factor: float = 1.0,
        max_pages: int = 20,
    ):
        self.source_config = source_config
        self.timeout_sec = timeout_sec
        self.max_pages = max_pages
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": user_agent})
        retry = Retry(
            total=max_retries,
            connect=max_retries,
            read=max_retries,
            status=max_retries,
            allowed_methods=frozenset({"GET", "HEAD"}),
            status_forcelist=(429, 500, 502, 503, 504),
            backoff_factor=backoff_factor,
            raise_on_status=False,
            respect_retry_after_header=True,
        )
        adapter = HTTPAdapter(max_retries=retry, pool_connections=20, pool_maxsize=20)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

    @abstractmethod
    def collect(self, query: str, limit: int) -> Iterable[ImageRecord]:
        raise NotImplementedError

    def _get_json(self, url: str, params: dict[str, Any]) -> dict[str, Any]:
        response = self.session.get(url, params=params, timeout=self.timeout_sec)
        response.raise_for_status()
        return response.json()
