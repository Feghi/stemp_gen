# Stamp Model Commercial Pipeline

Commercial-oriented scaffolding for collecting stamp data, filtering by rights,
auto-generating captions (with OCR), and launching LoRA training via diffusers
example scripts.

## What This Includes

- API-first collectors (Smithsonian, Wikimedia, Europeana, LOC)
- Retry/backoff + per-source pagination
- Commercial license allow/deny filtering
- Download + fingerprint metadata (SHA256, pHash, image size)
- Curation hooks (min resolution + dedup)
- OCR enrichment (optional) for year/denomination/text hints
- Training export for:
  - generic jsonl (`image`, `text`)
  - diffusers `imagefolder` (`metadata.jsonl` with `file_name`, `text`)
- Diffusers training launcher (`accelerate launch ...`) for official example scripts

## Project Layout

```text
stamp_gen/
  cli/
    collect.py
    download.py
    curate.py
    ocr_enrich.py
    export_training.py
    print_train_cmd.py
    train_diffusers.py
  collectors/
    base.py
    smithsonian.py
    wikimedia.py
    europeana.py
    loc.py
  curation/
    dedup.py
    quality.py
    caption.py
  training/
    diffusers_runner.py
  ocr.py
  settings.py
config/
  example.yaml
requirements.txt
requirements-train.txt
```

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

1. Edit API keys and limits in `config/example.yaml`.
2. Collect metadata:

```bash
python -m stamp_gen.cli.collect --config config/example.yaml
```

3. Download images:

```bash
python -m stamp_gen.cli.download --config config/example.yaml
```

4. Curate:

```bash
python -m stamp_gen.cli.curate --config config/example.yaml
```

5. OCR enrich (optional but recommended):

```bash
python -m stamp_gen.cli.ocr_enrich --config config/example.yaml
```

`pytesseract` 외에 시스템 `tesseract` 바이너리가 필요합니다.

6. Export training metadata/images:

```bash
python -m stamp_gen.cli.export_training --config config/example.yaml
```

7. Print training command:

```bash
python -m stamp_gen.cli.print_train_cmd --config config/example.yaml
```

8. Run training command directly:

```bash
python -m stamp_gen.cli.train_diffusers --config config/example.yaml --run
```

## Training Notes (Diffusers)

`train_diffusers.py` expects an official diffusers example script to exist locally.

- `training.mode: flux_dreambooth_lora`
  - looks for `examples/dreambooth/train_dreambooth_lora_flux.py`
- `training.mode: flux_text_to_image_lora`
  - looks for `examples/text_to_image/train_text_to_image_lora_flux.py`
- `training.mode: sdxl_text_to_image_lora`
  - looks for `examples/text_to_image/train_text_to_image_lora_sdxl.py`

Default search locations:

- `third_party/diffusers/examples/...`
- `diffusers/examples/...`

Or set `training.diffusers_script` to an explicit path.

Install training dependencies:

```bash
pip install -r requirements-train.txt
```

Optional helper to fetch official example scripts:

```bash
bash scripts/fetch_diffusers_examples.sh
```

If OCR is enabled, captions in exported metadata include OCR text snippets.

## Commercial License Notes

- This pipeline is policy-driven; legal review is still required.
- Keep source URL, rights statement, license URL, and attribution text per image.
- Block `NC`, unknown, or conflicting rights metadata.
- Check postal authority rights for recent stamps before commercial use.
