from __future__ import annotations

import argparse
import logging

from stamp_gen.curation.dedup import deduplicate_by_sha256
from stamp_gen.curation.quality import passes_min_size
from stamp_gen.logging_utils import setup_logging
from stamp_gen.settings import load_config
from stamp_gen.store import read_records, write_records
from stamp_gen.types import ImageRecord


LOGGER = logging.getLogger(__name__)


def run(config_path: str) -> None:
    cfg = load_config(config_path)
    in_manifest = cfg["paths"]["downloaded_manifest"]
    out_manifest = cfg["paths"]["curated_manifest"]

    min_width = int(cfg["curation"]["min_width"])
    min_height = int(cfg["curation"]["min_height"])
    use_dedup = bool(cfg["curation"]["dedup_by_sha256"])

    records = read_records(in_manifest)
    LOGGER.info("loaded downloaded manifest: %s (%d rows)", in_manifest, len(records))

    filtered: list[ImageRecord] = []
    for record in records:
        if not record.is_license_allowed:
            continue
        if not record.local_path:
            continue
        if not passes_min_size(record, min_width=min_width, min_height=min_height):
            continue
        filtered.append(record)

    if use_dedup:
        filtered = deduplicate_by_sha256(filtered)

    write_records(out_manifest, filtered)
    LOGGER.info("curated manifest written: %s (%d rows)", out_manifest, len(filtered))


def main() -> None:
    parser = argparse.ArgumentParser(description="Curate downloaded images for training.")
    parser.add_argument("--config", default="config/example.yaml")
    args = parser.parse_args()
    setup_logging()
    run(args.config)


if __name__ == "__main__":
    main()

