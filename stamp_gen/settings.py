from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any

import yaml


DEFAULT_CONFIG: dict[str, Any] = {
    "paths": {
        "raw_manifest": "data/raw/manifest.jsonl",
        "downloaded_manifest": "data/raw/manifest_downloaded.jsonl",
        "curated_manifest": "data/curated/manifest.jsonl",
        "ocr_manifest": "data/curated/manifest_ocr.jsonl",
        "train_metadata": "data/train/metadata.jsonl",
        "image_dir": "data/raw/images",
        "train_image_dir": "data/train/images",
    },
    "collect": {
        "query": "postage stamp",
        "per_source_limit": 200,
        "timeout_sec": 20,
        "user_agent": "stamp-commercial-pipeline/0.1",
        "max_pages": 20,
        "retry": {"max_retries": 4, "backoff_factor": 1.0},
        "sources": {
            "smithsonian": {"enabled": True, "api_key": "", "page_size": 100},
            "wikimedia": {"enabled": True, "page_size": 50},
            "europeana": {"enabled": False, "api_key": "", "page_size": 100},
            "loc": {"enabled": True, "page_size": 100},
        },
    },
    "license": {
        "allow_patterns": ["cc0", "public domain", "cc by", "cc-by", "cc by-sa", "cc-by-sa"],
        "deny_patterns": ["noncommercial", "nc", "all rights reserved", "unknown", "copyrighted"],
    },
    "download": {"max_workers": 8, "overwrite": False},
    "curation": {"min_width": 512, "min_height": 512, "dedup_by_sha256": True},
    "ocr": {
        "enabled": True,
        "input_manifest": "data/curated/manifest.jsonl",
        "output_manifest": "data/curated/manifest_ocr.jsonl",
        "lang": "eng",
        "psm": 6,
        "max_chars_in_caption": 96,
        "overwrite_existing": False,
    },
    "training": {
        "mode": "flux_text_to_image_lora",
        "diffusers_script": "",
        "base_model": "black-forest-labs/FLUX.2-klein-base-4B",
        "output_dir": "outputs/flux-stamp-lora",
        "instance_prompt": "a detailed postage stamp",
        "validation_prompt": "a detailed vintage postage stamp, engraved style, realistic print texture",
        "resolution": 1024,
        "train_batch_size": 1,
        "gradient_accumulation_steps": 8,
        "learning_rate": 1e-4,
        "max_train_steps": 4000,
        "rank": 16,
        "mixed_precision": "bf16",
        "seed": 42,
        "dataloader_num_workers": 4,
        "run_immediately": False,
    },
}


def _deep_update(base: dict[str, Any], update: dict[str, Any]) -> dict[str, Any]:
    for key, value in update.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            _deep_update(base[key], value)
        else:
            base[key] = value
    return base


def load_config(path: str | Path) -> dict[str, Any]:
    config = deepcopy(DEFAULT_CONFIG)
    cfg_path = Path(path)
    if cfg_path.exists():
        with cfg_path.open("r", encoding="utf-8") as handle:
            user_cfg = yaml.safe_load(handle) or {}
        _deep_update(config, user_cfg)
    return config
