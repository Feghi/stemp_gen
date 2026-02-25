from __future__ import annotations

import shlex
from pathlib import Path


MODE_SCRIPT_RELATIVE_PATH: dict[str, str] = {
    "flux_dreambooth_lora": "dreambooth/train_dreambooth_lora_flux.py",
    "flux_text_to_image_lora": "text_to_image/train_text_to_image_lora_flux.py",
    "sdxl_text_to_image_lora": "text_to_image/train_text_to_image_lora_sdxl.py",
}


def find_diffusers_script(mode: str, explicit_path: str | None = None) -> Path:
    if explicit_path:
        path = Path(explicit_path).expanduser()
        if path.exists():
            return path.resolve()
        raise FileNotFoundError(f"diffusers script not found: {path}")

    relative = MODE_SCRIPT_RELATIVE_PATH.get(mode)
    if relative is None:
        raise ValueError(f"unsupported training mode: {mode}")

    candidates = [
        Path("third_party/diffusers/examples") / relative,
        Path("diffusers/examples") / relative,
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate.resolve()
    raise FileNotFoundError(
        f"could not locate diffusers example script for mode='{mode}'. "
        f"checked: {', '.join(str(c) for c in candidates)}"
    )


def build_training_command(
    mode: str,
    script_path: Path,
    cfg: dict,
    train_image_dir: str,
) -> list[str]:
    tcfg = cfg["training"]
    base = [
        "accelerate",
        "launch",
        str(script_path),
        "--pretrained_model_name_or_path",
        str(tcfg["base_model"]),
        "--output_dir",
        str(tcfg["output_dir"]),
        "--resolution",
        str(tcfg["resolution"]),
        "--train_batch_size",
        str(tcfg["train_batch_size"]),
        "--gradient_accumulation_steps",
        str(tcfg["gradient_accumulation_steps"]),
        "--learning_rate",
        str(tcfg["learning_rate"]),
        "--max_train_steps",
        str(tcfg["max_train_steps"]),
        "--rank",
        str(tcfg["rank"]),
        "--mixed_precision",
        str(tcfg.get("mixed_precision", "bf16")),
        "--seed",
        str(tcfg.get("seed", 42)),
    ]

    if mode == "flux_dreambooth_lora":
        return base + [
            "--instance_data_dir",
            str(train_image_dir),
            "--instance_prompt",
            str(tcfg.get("instance_prompt", "a detailed postage stamp")),
        ]

    if mode in {"flux_text_to_image_lora", "sdxl_text_to_image_lora"}:
        command = base + [
            "--train_data_dir",
            str(train_image_dir),
            "--caption_column",
            "text",
            "--dataloader_num_workers",
            str(tcfg.get("dataloader_num_workers", 4)),
        ]
        validation_prompt = str(tcfg.get("validation_prompt", "")).strip()
        if validation_prompt:
            command.extend(["--validation_prompt", validation_prompt])
        return command

    raise ValueError(f"unsupported training mode: {mode}")


def format_command(cmd: list[str]) -> str:
    return " ".join(shlex.quote(part) for part in cmd)
