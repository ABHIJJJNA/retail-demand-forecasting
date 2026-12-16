-- Register the silver table. It lives here so the bronze views still work before silver exists.
CREATE OR REPLACE VIEW sales_daily AS
SELECT * FROM read_parquet('data/silver/m5/sales_daily/*/*.parquet', hive_partitioning = true);

-- C1. Row count in silver against an independent calculation from bronze

WITH launch AS (
    SELECT store_id, item_id, MIN(wm_yr_wk) AS launch_week
    FROM sell_prices
    GROUP BY store_id, item_id
),
expected AS (
    SELECT COUNT(*) AS n_expected
    FROM launch
    JOIN calendar ON calendar.wm_yr_wk >= launch.launch_week
    WHERE CAST(substr(calendar.d, 3) AS INTEGER) <= 1941
),
actual AS (
    SELECT COUNT(*) AS n_actual FROM sales_daily
)
SELECT n_expected, n_actual, n_expected = n_actual AS is_match
FROM expected, actual;

-- C2. Total units sold before and after the launch filter

WITH bronze AS (
    SELECT SUM(units) AS bronze_units
    FROM (UNPIVOT sales_wide ON COLUMNS('^d_[0-9]+$') INTO NAME d VALUE units)
),
silver AS (
    SELECT SUM(units_sold) AS silver_units FROM sales_daily
)
SELECT bronze_units, silver_units, bronze_units - silver_units AS units_lost
FROM bronze, silver;

-- C3. Missing values and duplicate rows (one store, to save memory)

SELECT
    COUNT(*) - COUNT(sell_price)  AS n_missing_price,
    COUNT(*) - COUNT(is_snap_day) AS n_missing_snap,
    COUNT(*) - COUNT(DISTINCT (store_id, item_id, day_num)) AS n_duplicates
FROM sales_daily
WHERE store_id = 'CA_1';

-- C4. Rows and share of zero-sales days per store

SELECT
    store_id,
    COUNT(*) AS n_rows,
    ROUND(100.0 * AVG(CASE WHEN units_sold = 0 THEN 1 ELSE 0 END), 1) AS pct_zero
FROM sales_daily
GROUP BY store_id
ORDER BY store_id;