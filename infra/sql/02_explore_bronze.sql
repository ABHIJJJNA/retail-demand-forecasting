-- Q1. Date range covered and number of SNAP days per state
SELECT
    MIN(calendar_date) AS first_day,
    MAX(calendar_date) AS last_day,
    COUNT(*)           AS n_days,
    SUM(snap_ca)       AS snap_days_ca,
    SUM(snap_tx)       AS snap_days_tx,
    SUM(snap_wi)       AS snap_days_wi
FROM calendar;

-- Q2. Number of products per store and category
SELECT store_id, cat_id, COUNT(*) AS n_products
FROM sales_wide
GROUP BY store_id, cat_id
ORDER BY store_id, cat_id;

-- Q3. Price statistics per category
SELECT
    split_part(item_id, '_', 1) AS cat_id,
    COUNT(*) AS n_rows,
    MIN(sell_price) AS minimum_price,
    Max(sell_price) AS maximuim_price,
    ROUND(AVG(sell_price), 2) AS avg_price,
    MEDIAN(sell_price) AS median_price
FROM sell_prices
GROUP BY split_part(item_id, '_', 1)
ORDER BY cat_id;

-- Q4. The 10 item-store pairs whose price changed most often ==> useful for the price-effect hypothesis test
SELECT
    store_id, item_id,
    COUNT(DISTINCT sell_price) AS n_distinct_prices
FROM sell_prices
GROUP BY store_id, item_id
ORDER BY n_distinct_prices DESC, store_id, item_id
LIMIT 10;

--Why , store_id, item_id after DESC? Many pairs will probably tie (several with, say, 15 distinct prices). When there's a tie, SQL can return the tied rows in any order, so running the query twice could give you a different top 10. Adding tie-breakers makes the result deterministic: same data, same output, every time. Reproducibility matters in data work

-- Q5. When do products launch?
--For each store, how many products have their first price week after the first week in the data?


-- Q5. Products per store that launched after the start of the data
WITH first_week AS (
    SELECT
        store_id,
        item_id,
        MIN(wm_yr_wk) AS launch_week
    FROM sell_prices
    GROUP BY store_id, item_id
)
SELECT
    store_id,
    COUNT(*) AS n_products,
    SUM(CASE WHEN launch_week > (SELECT MIN(wm_yr_wk) FROM sell_prices) THEN 1 ELSE 0 END)
        AS n_late_launches
FROM first_week
GROUP BY store_id
ORDER BY store_id;

--Here we wnat the count of the all the products which launched late from each store ==> The point is to stop the model wrongly believing a product barely sells. before TOY launched, the sales table shows 0 every day. If we feed those zeros to the model, it learns "TOY has low demand", which is false. The product simply wasn't in the store yet.