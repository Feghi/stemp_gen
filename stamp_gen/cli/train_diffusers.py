from __future__ import annotations

import argparse
import logging
import subprocess
from pathlib import Path

from stamp_gen.logging_utils import setup_logging
from stamp_gen.settings import load_config
from stamp_gen.training.diffusers_runner import (
    build_training_command,
    find_diffusers_script,
    format_command,
)


LOGGER = logging.getLogger(__name__)


def run(config_path: str, dry_run: bool, force_run: bool) -> None:
    cfg = load_config(config_path)
    tcfg = cfg["training"]

    mode = str(tcfg.get("mode", "flux_text_to_image_lora"))
    diffusers_script = tcfg.get("diffusers_script") or None
    train_image_dir = cfg["paths"]["train_image_dir"]

    if not Path(train_image_dir).exists():
        raise FileNotFoundError(
            f"train image dir does not exist: {train_image_dir}. run export_training first."
        )

    script_path = find_diffusers_script(mode=mode, explicit_path=diffusers_script)
    command = build_training_command(
        mode=mode,
        script_path=script_path,
        cfg=cfg,
        train_image_dir=train_image_dir,
    )
    printable = format_command(command)
    LOGGER.info("training mode: %s", mode)
    LOGGER.info("diffusers script: %s", script_path)
    LOGGER.info("command: %s", printable)

    run_now = (force_run or bool(tcfg.get("run_immediately", False))) and not dry_run
    if not run_now:
        print(printable)
        return

    subprocess.run(command, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run diffusers LoRA training via official example script.")
    parser.add_argument("--config", default="config/example.yaml")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--run", action="store_true", help="Force execution even when run_immediately=false")
    args = parser.parse_args()
    setup_logging()
    run(args.config, dry_run=args.dry_run, force_run=args.run)


if __name__ == "__main__":
    main()
