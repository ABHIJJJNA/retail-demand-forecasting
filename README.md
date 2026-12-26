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
- Total demand rose from ~26k to ~42k units/day (2011-2016), but units per product fell
  (1.73 to 1.25 by 2015): growth comes from range expansion (15k to 30k item-stores), not higher per-item sales.
- Weekends are busiest: Saturday/Sunday ~41k units/day vs ~30k on Tue-Thu. Day of week is a key feature.
- Store size varies ~2.7x: CA_3 sells 5,854 units/day, CA_4 2,155.
- FOODS sells 17% more on SNAP days (HOBBIES +2.5%, HOUSEHOLD +3.5%). SNAP days also fall early in the month,
  so the effect is tested properly with difference-in-differences in Phase 4.
- Stores are closed on 25 December (11-20 units chain-wide); these days are excluded from training and evaluation.
- Top 20% of products make 67% of units sold.

## Statistical findings
- **SNAP effect:** difference-in-differences across three states shows SNAP days raise FOODS sales by 13%
  (95% CI 12.4% to 13.8%), below the 17% from a simple comparison, which also picks up time-of-month effects.
  HOBBIES and HOUSEHOLD, used as placebo tests, show no significant effect.
- **Demand profiles:** factor analysis reduces 8 product measurements to 3 factors: popularity,
  price-change activity and cheapness. HOBBIES scores lowest on popularity (mostly slow movers),
  so forecast errors are reported per category.
- **Limitation:** price is used as a model input only. No causal price effect is claimed, because
  exploratory tests gave contradictory results for price cuts and price rises.

## Forecasting setup
- **Features:** 25.7M rows of calendar, SNAP, event, price and sales-history features. Sales history uses only
  days at least 28 days old, matching the 28-day forecast horizon, so no future data leaks into training.
- **Backtest:** 3 back-to-back 28-day test periods, each trained only on earlier days.
- **Metrics:** WAPE (size of errors) and bias (over- or under-forecasting). Both are needed: always predicting 0
  scores 100% WAPE, better than the baseline on HOBBIES, but has -100% bias and would leave shelves empty.

| Baseline (WAPE, all folds) | FOODS | HOBBIES | HOUSEHOLD | All |
|---|---|---|---|---|
| Same day 4 weeks ago | 83.4% | 122.8% | 98.6% | 90.6% |
| 28-day average | 71.0% | 104.3% | 83.3% | **77.0%** |