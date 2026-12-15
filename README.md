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

## Data findings (bronze EDA)
- 1,969 days (2011-01-29 to 2016-06-19); every state has exactly 650 SNAP days (10 per month).
- Every store carries the same 3,049 products (1,437 FOODS, 565 HOBBIES, 1,047 HOUSEHOLD).
- Minimum sell_price is $0.01 in every category: likely placeholder prices; flagged for cleaning.
- 64% of item-store pairs launched after the first week of data (CA_3 59.9% to WI_2 71.0%).
  Pre-launch zeros are not real demand, so silver drops days before each pair's first price week.