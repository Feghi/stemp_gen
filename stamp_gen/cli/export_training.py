from __future__ import annotations

import argparse
import json
import logging
import shutil
from pathlib import Path

from stamp_gen.curation.caption import build_caption
from stamp_gen.logging_utils import setup_logging
from stamp_gen.settings import load_config
from stamp_gen.store import read_records
from stamp_gen.utils import ensure_parent


LOGGER = logging.getLogger(__name__)


def run(config_path: str) -> None:
    cfg = load_config(config_path)
    ocr_manifest = cfg.get("paths", {}).get("ocr_manifest", "data/curated/manifest_ocr.jsonl")
    curated_manifest = cfg["paths"]["curated_manifest"]
    source_manifest = ocr_manifest if Path(ocr_manifest).exists() else curated_manifest
    train_metadata = Path(cfg["paths"]["train_metadata"])
    train_image_dir = Path(cfg["paths"]["train_image_dir"])
    imagefolder_metadata = train_image_dir / "metadata.jsonl"
    train_image_dir.mkdir(parents=True, exist_ok=True)
    ensure_parent(train_metadata)

    ocr_cfg = cfg.get("ocr", {})
    include_ocr = bool(ocr_cfg.get("enabled", True))
    ocr_max_chars = int(ocr_cfg.get("max_chars_in_caption", 96))

    records = read_records(source_manifest)
    LOGGER.info("loaded source manifest: %s (%d rows)", source_manifest, len(records))

    with train_metadata.open("w", encoding="utf-8") as handle, imagefolder_metadata.open(
        "w", encoding="utf-8"
    ) as imagefolder_handle:
        for record in records:
            if not record.local_path:
                continue
            src = Path(record.local_path)
            if not src.exists():
                continue
            dst = train_image_dir / src.name
            if src.resolve() != dst.resolve():
                shutil.copy2(src, dst)
            caption = build_caption(record, include_ocr=include_ocr, ocr_max_chars=ocr_max_chars)
            line = {"image": str(dst), "text": caption}
            handle.write(json.dumps(line, ensure_ascii=False) + "\n")
            imagefolder_line = {"file_name": dst.name, "text": caption}
            imagefolder_handle.write(json.dumps(imagefolder_line, ensure_ascii=False) + "\n")

    LOGGER.info("training metadata written: %s", train_metadata)
    LOGGER.info("imagefolder metadata written: %s", imagefolder_metadata)


def main() -> None:
    parser = argparse.ArgumentParser(description="Export curated dataset for text-to-image training.")
    parser.add_argument("--config", default="config/example.yaml")
    args = parser.parse_args()
    setup_logging()
    run(args.config)


if __name__ == "__main__":
    main()
