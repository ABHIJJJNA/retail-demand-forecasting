"""Check that the development environment is set up correctly.

Run with:
    uv run python scripts/check_env.py
"""

import sys

import lightgbm
import pandas
import sklearn
import statsmodels
from pyspark.sql import SparkSession


def check_python() -> None:
    """Print the Python version."""
    print("Python version:", sys.version)


def check_libraries() -> None:
    """Print the version of each key library."""
    print("pandas version:", pandas.__version__)
    print("scikit-learn version:", sklearn.__version__)
    print("statsmodels version:", statsmodels.__version__)
    print("lightgbm version:", lightgbm.__version__)


def check_spark() -> None:
    """Start a local Spark session, show a small DataFrame, then stop Spark."""
    spark = (
        SparkSession.builder
        .master("local[*]")
        .appName("env-check")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")

    data = [
        (1, "FOODS", 3.50),
        (2, "HOBBIES", 12.00),
        (3, "HOUSEHOLD", 7.25),
    ]
    columns = ["item_id", "category", "price"]

    df = spark.createDataFrame(data, columns)
    df.show()

    print("Spark version:", spark.version)
    spark.stop()


def main() -> None:
    """Run all environment checks in order."""
    print("=== Environment check ===")
    check_python()
    check_libraries()
    check_spark()
    print("=== All checks passed ===")


if __name__ == "__main__":
    main()