from __future__ import annotations

import argparse
import logging
from pathlib import Path

from tqdm import tqdm

from stamp_gen.logging_utils import setup_logging
from stamp_gen.ocr import is_tesseract_available, run_ocr
from stamp_gen.settings import load_config
from stamp_gen.store import read_records, write_records


LOGGER = logging.getLogger(__name__)


def run(config_path: str) -> None:
    cfg = load_config(config_path)
    ocr_cfg = cfg.get("ocr", {})

    input_manifest = ocr_cfg.get("input_manifest", cfg["paths"]["curated_manifest"])
    output_manifest = ocr_cfg.get("output_manifest", cfg["paths"].get("ocr_manifest", "data/curated/manifest_ocr.jsonl"))
    lang = str(ocr_cfg.get("lang", "eng"))
    psm = int(ocr_cfg.get("psm", 6))
    overwrite_existing = bool(ocr_cfg.get("overwrite_existing", False))
    enabled = bool(ocr_cfg.get("enabled", True))

    records = read_records(input_manifest)
    LOGGER.info("loaded manifest for ocr: %s (%d rows)", input_manifest, len(records))

    if not enabled:
        LOGGER.info("ocr disabled in config; writing passthrough manifest")
        write_records(output_manifest, records)
        return

    if not is_tesseract_available():
        LOGGER.warning(
            "tesseract unavailable. install pytesseract + tesseract binary. "
            "writing passthrough manifest without OCR enrichment."
        )
        write_records(output_manifest, records)
        return

    enriched_count = 0
    for record in tqdm(records, desc="ocr"):
        if not record.local_path:
            continue
        image_path = Path(record.local_path)
        if not image_path.exists():
            continue

        has_existing = bool((record.extra or {}).get("ocr_text"))
        if has_existing and not overwrite_existing:
            continue

        try:
            ocr_result = run_ocr(image_path, lang=lang, psm=psm)
        except Exception as exc:  # noqa: BLE001
            LOGGER.debug("ocr failed uid=%s: %s", record.uid, exc)
            continue

        record.extra["ocr_text"] = ocr_result.text
        if ocr_result.year and not record.year:
            record.year = ocr_result.year
        if ocr_result.denomination and not record.denomination:
            record.denomination = ocr_result.denomination
        enriched_count += 1

    write_records(output_manifest, records)
    LOGGER.info("ocr manifest written: %s (enriched=%d)", output_manifest, enriched_count)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run OCR over curated images and enrich metadata.")
    parser.add_argument("--config", default="config/example.yaml")
    args = parser.parse_args()
    setup_logging()
    run(args.config)


if __name__ == "__main__":
    main()

