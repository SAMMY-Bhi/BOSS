#!/usr/bin/env bash
set -Eeuo pipefail

: "${KAGGLE_USERNAME:?Missing GitHub Actions secret: KAGGLE_USERNAME}"
: "${KAGGLE_KEY:?Missing GitHub Actions secret: KAGGLE_KEY}"
: "${KAGGLE_KERNEL_ID:?Missing GitHub Actions secret: KAGGLE_KERNEL_ID}"

KAGGLE_DIR="${HOME}/.kaggle"
WORK_DIR="${RUNNER_TEMP:-/tmp}/boss-kaggle-kernel"
mkdir -p "$KAGGLE_DIR" "$WORK_DIR"
chmod 700 "$KAGGLE_DIR"

# Write credentials without printing them to the workflow log.
export KAGGLE_CONFIG_DIR="$KAGGLE_DIR"
python - <<'PY'
import json
import os
from pathlib import Path

config_dir = Path(os.environ["KAGGLE_CONFIG_DIR"])
config_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
config_path = config_dir / "kaggle.json"
config_path.write_text(json.dumps({
    "username": os.environ["KAGGLE_USERNAME"],
    "key": os.environ["KAGGLE_KEY"],
}), encoding="utf-8")
config_path.chmod(0o600)
PY

echo "Kaggle CLI:"
kaggle --version

echo "Pulling the configured notebook source and metadata..."
kaggle kernels pull "$KAGGLE_KERNEL_ID" --path "$WORK_DIR" --metadata

if ! find "$WORK_DIR" -maxdepth 1 -type f \( -name "*.ipynb" -o -name "*.py" \) | grep -q .; then
  echo "ERROR: No notebook or script was downloaded. Check KAGGLE_KERNEL_ID and notebook access."
  exit 1
fi

if [[ ! -f "$WORK_DIR/kernel-metadata.json" ]]; then
  echo "ERROR: kernel-metadata.json was not downloaded."
  exit 1
fi

echo "Submitting Kaggle batch run (maximum requested runtime: ${KAGGLE_TIMEOUT_SECONDS}s)..."
kaggle kernels push \
  --path "$WORK_DIR" \
  --timeout "$KAGGLE_TIMEOUT_SECONDS" \
  --accelerator NvidiaTeslaT4

echo "Kaggle accepted the submission command. Check the notebook status on Kaggle."
echo "Reminder: this is a batch run, not a managed interactive Gradio session."
