from __future__ import annotations

import argparse
from pathlib import Path

from stamp_gen.settings import load_config
from stamp_gen.training.diffusers_runner import (
    MODE_SCRIPT_RELATIVE_PATH,
    build_training_command,
    find_diffusers_script,
    format_command,
)


def run(config_path: str) -> str:
    cfg = load_config(config_path)
    mode = str(cfg["training"].get("mode", "flux_text_to_image_lora"))
    try:
        script_path = find_diffusers_script(
            mode=mode,
            explicit_path=cfg["training"].get("diffusers_script") or None,
        )
    except FileNotFoundError:
        hint = MODE_SCRIPT_RELATIVE_PATH.get(mode, "path/to/diffusers_script.py")
        script_path = Path(hint)
    command = build_training_command(
        mode=mode,
        script_path=script_path,
        cfg=cfg,
        train_image_dir=cfg["paths"]["train_image_dir"],
    )
    return format_command(command)


def main() -> None:
    parser = argparse.ArgumentParser(description="Print diffusers LoRA command built from config.")
    parser.add_argument("--config", default="config/example.yaml")
    args = parser.parse_args()
    print(run(args.config))


if __name__ == "__main__":
    main()
