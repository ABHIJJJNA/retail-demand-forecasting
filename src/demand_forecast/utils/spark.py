"""Create a configured local Spark session."""

from pyspark.sql import SparkSession


def get_spark(app_name: str, driver_memory: str = "2g") -> SparkSession:
    """Return a local Spark session sized for a small laptop."""
    spark = (
        SparkSession.builder.master("local[4]")
        .appName(app_name)
        .config("spark.driver.memory", driver_memory)
        .config("spark.sql.shuffle.partitions", "32")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")
    return spark
