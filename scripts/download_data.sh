#!/usr/bin/env bash 
# Download the M5 Forecasting dataset from Kaggle into data/raw/m5.
# Usage: ./scripts/download_data.sh

set -euo pipefail

RAW_DIR="data/raw/m5"

mkdir -p "$RAW_DIR"

echo "Downloading M5 dataset from Kaggle..."
uv run kaggle competitions download -c m5-forecasting-accuracy -p "$RAW_DIR"

echo "Unzipping..."
unzip -o "$RAW_DIR/m5-forecasting-accuracy.zip" -d "$RAW_DIR"
rm "$RAW_DIR/m5-forecasting-accuracy.zip"

echo "Done. Files in $RAW_DIR:"
ls -lh "$RAW_DIR"