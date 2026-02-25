from __future__ import annotations

import argparse
import logging

from stamp_gen.collectors import COLLECTOR_MAP
from stamp_gen.license import evaluate_license
from stamp_gen.logging_utils import setup_logging
from stamp_gen.settings import load_config
from stamp_gen.store import write_records
from stamp_gen.types import ImageRecord


LOGGER = logging.getLogger(__name__)


def run(config_path: str) -> None:
    cfg = load_config(config_path)
    collect_cfg = cfg["collect"]
    policy = cfg["license"]

    query = collect_cfg["query"]
    per_source_limit = int(collect_cfg["per_source_limit"])
    timeout_sec = int(collect_cfg["timeout_sec"])
    user_agent = str(collect_cfg["user_agent"])
    retry_cfg = collect_cfg.get("retry", {})
    max_retries = int(retry_cfg.get("max_retries", 4))
    backoff_factor = float(retry_cfg.get("backoff_factor", 1.0))
    max_pages = int(collect_cfg.get("max_pages", 20))
    source_cfgs = collect_cfg["sources"]

    all_records: list[ImageRecord] = []
    for source_name, source_cfg in source_cfgs.items():
        if not source_cfg.get("enabled", False):
            continue
        collector_cls = COLLECTOR_MAP.get(source_name)
        if collector_cls is None:
            LOGGER.warning("unknown source '%s', skipping", source_name)
            continue

        collector = collector_cls(
            source_cfg,
            timeout_sec=timeout_sec,
            user_agent=user_agent,
            max_retries=max_retries,
            backoff_factor=backoff_factor,
            max_pages=max_pages,
        )
        LOGGER.info("collecting source=%s query='%s' limit=%d", source_name, query, per_source_limit)
        records = list(collector.collect(query=query, limit=per_source_limit))
        for record in records:
            allowed, reason = evaluate_license(record, policy)
            record.is_license_allowed = allowed
            record.license_decision_reason = reason
        LOGGER.info("collected source=%s count=%d", source_name, len(records))
        all_records.extend(records)

    raw_manifest = cfg["paths"]["raw_manifest"]
    write_records(raw_manifest, all_records)
    allowed = sum(1 for r in all_records if r.is_license_allowed)
    LOGGER.info("raw manifest written: %s (total=%d, allowed=%d)", raw_manifest, len(all_records), allowed)


def main() -> None:
    parser = argparse.ArgumentParser(description="Collect stamp metadata and apply license filtering.")
    parser.add_argument("--config", default="config/example.yaml")
    args = parser.parse_args()
    setup_logging()
    run(args.config)


if __name__ == "__main__":
    main()
