#!/usr/bin/env bash
set -Eeuo pipefail

: "${KAGGLE_USERNAME:?Missing GitHub Actions secret: KAGGLE_USERNAME}"
: "${KAGGLE_KEY:?Missing GitHub Actions secret: KAGGLE_KEY}"
: "${KAGGLE_KERNEL_ID:?Missing GitHub Actions secret: KAGGLE_KERNEL_ID}"

KAGGLE_DIR="${HOME}/.kaggle"
mkdir -p "$KAGGLE_DIR"
chmod 700 "$KAGGLE_DIR"
export KAGGLE_CONFIG_DIR="$KAGGLE_DIR"

python - <<'PY'
import json
import os
from pathlib import Path

p = Path(os.environ["KAGGLE_CONFIG_DIR"]) / "kaggle.json"
p.write_text(json.dumps({
    "username": os.environ["KAGGLE_USERNAME"],
    "key": os.environ["KAGGLE_KEY"],
}), encoding="utf-8")
p.chmod(0o600)
PY

echo "Checking Kaggle notebook status..."
kaggle kernels status "$KAGGLE_KERNEL_ID"
