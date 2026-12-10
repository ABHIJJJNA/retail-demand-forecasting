# Retail Demand Forecasting & Inventory Replenishment Engine

Store-SKU demand forecasting and replenishment optimization on the M5 (Walmart) dataset.
**Stack:** PySpark · AWS S3 / Athena / Glue · LightGBM · SciPy · MLflow · Streamlit

## Setup
1. Install [uv](https://docs.astral.sh/uv/) and Java 17.
2. `uv sync`
3. Put your Kaggle API token in `~/.kaggle/kaggle.json` and accept the M5 competition rules.
4. Configure an AWS CLI profile and `export AWS_PROFILE=<your-profile>`.

## Data
Download the raw dataset:
    ./scripts/download_data.sh