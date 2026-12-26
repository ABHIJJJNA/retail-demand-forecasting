-- Register the silver and gold tables
CREATE OR REPLACE VIEW sales_daily AS
SELECT * FROM read_parquet('data/silver/m5/sales_daily/*/*.parquet', hive_partitioning = true);

CREATE OR REPLACE VIEW features AS
SELECT * FROM read_parquet('data/gold/features/*/*.parquet', hive_partitioning = true);

-- G1. Row count in gold against silver for the same dates
WITH silver AS (
    SELECT COUNT(*) AS n_expected FROM sales_daily WHERE calendar_date >= DATE '2014-01-01'
),
gold AS (
    SELECT COUNT(*) AS n_actual FROM features
)
SELECT n_expected, n_actual, n_expected = n_actual AS is_match
FROM silver, gold;

-- G2. Recalculate two features from silver and count the disagreements (one store)
WITH gold AS (
    SELECT item_id, day_num, lag_28, mean_7d FROM features WHERE store_id = 'CA_1'
),
silver AS (
    SELECT
        item_id,
        day_num,
        CASE WHEN MONTH(calendar_date) = 12 AND DAY(calendar_date) = 25
            THEN NULL ELSE units_sold END AS demand
    FROM sales_daily
    WHERE store_id = 'CA_1'
),
recalculated AS (
    SELECT
        gold.item_id,
        gold.day_num,
        ANY_VALUE(gold.lag_28) AS lag_28,
        ANY_VALUE(gold.mean_7d) AS mean_7d,
        MAX(CASE WHEN silver.day_num = gold.day_num - 28 THEN silver.demand END) AS lag_check,
        AVG(silver.demand) AS mean_check
    FROM gold
    LEFT JOIN silver
        ON silver.item_id = gold.item_id
        AND silver.day_num BETWEEN gold.day_num - 34 AND gold.day_num - 28
    WHERE gold.day_num > 1700
    GROUP BY gold.item_id, gold.day_num
)
SELECT
    COUNT(*) AS n_checked,
    SUM(CASE WHEN lag_28 IS DISTINCT FROM lag_check THEN 1 ELSE 0 END) AS wrong_lag_28,
    SUM(CASE WHEN ABS(COALESCE(mean_7d, -1) - COALESCE(mean_check, -1)) > 0.001 THEN 1 ELSE 0 END)
        AS wrong_mean_7d
FROM recalculated;

-- G3. How closely is each feature linked to units sold? (correlation)
SELECT
    ROUND(CORR(units_sold, lag_28), 2) AS lag_28,
    ROUND(CORR(units_sold, mean_7d), 2) AS mean_7d,
    ROUND(CORR(units_sold, mean_28d), 2) AS mean_28d,
    ROUND(CORR(units_sold, mean_56d), 2) AS mean_56d,
    ROUND(CORR(units_sold, zero_share_28d), 2) AS zero_share_28d,
    ROUND(CORR(units_sold, sell_price), 2) AS sell_price
FROM features
WHERE NOT is_closed;

-- G4. One product over two weeks
SELECT calendar_date, day_of_week, units_sold, lag_28, ROUND(mean_7d, 2) AS mean_7d,
    ROUND(mean_28d, 2) AS mean_28d, sell_price
FROM features
WHERE store_id = 'CA_3' AND item_id = 'FOODS_3_090' AND day_num > 1927
ORDER BY calendar_date;