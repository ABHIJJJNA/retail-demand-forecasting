-- Register the bronze Parquet files as queryable views.
-- Paths are relative to the project root, so run queries from there.
-- Athena equivalent: CREATE EXTERNAL TABLE ... STORED AS PARQUET LOCATION 's3://.../bronze/m5/...'

CREATE OR REPLACE VIEW calendar AS
SELECT * FROM read_parquet('data/bronze/m5/calendar/*.parquet');

CREATE OR REPLACE VIEW sell_prices AS
SELECT * FROM read_parquet('data/bronze/m5/sell_prices/*/*.parquet', hive_partitioning = true);

CREATE OR REPLACE VIEW sales_wide AS
SELECT * FROM read_parquet('data/bronze/m5/sales_wide/*/*.parquet', hive_partitioning = true);