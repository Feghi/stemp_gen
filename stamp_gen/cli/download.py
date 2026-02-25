from __future__ import annotations

import argparse
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urlparse

import requests
from tqdm import tqdm

from stamp_gen.io_images import compute_image_metadata, compute_sha256
from stamp_gen.logging_utils import setup_logging
from stamp_gen.settings import load_config
from stamp_gen.store import read_records, write_records
from stamp_gen.types import ImageRecord


LOGGER = logging.getLogger(__name__)


def _guess_extension(url: str) -> str:
    suffix = Path(urlparse(url).path).suffix.lower()
    if suffix in {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff"}:
        return suffix
    return ".jpg"


def _download_one(record: ImageRecord, image_dir: Path, overwrite: bool, timeout_sec: int) -> ImageRecord:
    if not record.is_license_allowed:
        return record
    if not record.image_url:
        return record

    image_dir.mkdir(parents=True, exist_ok=True)
    output_path = image_dir / f"{record.uid}{_guess_extension(record.image_url)}"
    if output_path.exists() and not overwrite:
        record.local_path = str(output_path)
    else:
        response = requests.get(record.image_url, timeout=timeout_sec)
        response.raise_for_status()
        output_path.write_bytes(response.content)
        record.local_path = str(output_path)

    try:
        record.sha256 = compute_sha256(output_path)
        width, height, phash = compute_image_metadata(output_path)
        record.width = width
        record.height = height
        record.phash = phash
    except Exception as exc:  # noqa: BLE001
        LOGGER.warning("metadata extraction failed uid=%s: %s", record.uid, exc)
    return record


def run(config_path: str) -> None:
    cfg = load_config(config_path)
    raw_manifest = cfg["paths"]["raw_manifest"]
    out_manifest = cfg["paths"]["downloaded_manifest"]
    image_dir = Path(cfg["paths"]["image_dir"])
    max_workers = int(cfg["download"]["max_workers"])
    overwrite = bool(cfg["download"]["overwrite"])
    timeout_sec = int(cfg["collect"]["timeout_sec"])

    records = read_records(raw_manifest)
    LOGGER.info("loading manifest: %s (%d rows)", raw_manifest, len(records))

    output: list[ImageRecord] = []
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [
            executor.submit(_download_one, record, image_dir, overwrite, timeout_sec)
            for record in records
        ]
        for future in tqdm(as_completed(futures), total=len(futures), desc="downloading"):
            output.append(future.result())

    write_records(out_manifest, output)
    downloaded = sum(1 for r in output if r.local_path)
    LOGGER.info("downloaded manifest written: %s (downloaded=%d)", out_manifest, downloaded)


def main() -> None:
    parser = argparse.ArgumentParser(description="Download allowed images and enrich record metadata.")
    parser.add_argument("--config", default="config/example.yaml")
    args = parser.parse_args()
    setup_logging()
    run(args.config)


if __name__ == "__main__":
    main()

