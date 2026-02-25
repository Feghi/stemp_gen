#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET_DIR="${ROOT_DIR}/third_party/diffusers"

if [[ -d "${TARGET_DIR}/.git" ]]; then
  echo "diffusers repo already exists: ${TARGET_DIR}"
else
  git clone --depth 1 --filter=blob:none --sparse https://github.com/huggingface/diffusers.git "${TARGET_DIR}"
fi

cd "${TARGET_DIR}"
git sparse-checkout set examples/dreambooth examples/text_to_image
echo "done: ${TARGET_DIR}/examples"

