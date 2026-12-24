"""Builds the model inputs: one row per completed flight, plus the keys to look up weather."""
from pyspark.sql import DataFrame
from pyspark.sql import functions as F

LATE_THRESHOLD_MIN = 15
CATEGORICAL_FEATURES = ["op_carrier", "origin", "dest", "month", "day_of_week", "dep_hour", "arr_hour"]
NUMERIC_FEATURES = ["sched_elapsed_min"]


def to_hour_key(col) -> "Column":
    # Feature tables reject TIMESTAMP_NTZ keys, and a plain TIMESTAMP would shift with the
    # session time zone. A 'yyyy-MM-dd HH:00' string keeps the local hour exactly as it is.
    return F.date_format(col, "yyyy-MM-dd HH:00")


def flight_examples(flights: DataFrame, airport_codes: list, start_date: str, end_date: str) -> DataFrame:
    """Completed flights between two dates with both airports covered by weather data."""
    completed = flights.filter(
        ~F.col("is_cancelled") & ~F.col("is_diverted")
        & F.col("flight_date").between(start_date, end_date)
        & F.col("origin").isin(airport_codes)
        & F.col("dest").isin(airport_codes)
    )
    return completed.select(
        # Keys: identify the flight, never used as features
        "op_carrier", "op_flight_number", "flight_date", "sched_dep_hhmm",
        # Known when the ticket is sold
        "origin", "dest",
        F.month("flight_date").alias("month"),
        "day_of_week",
        F.hour("sched_dep_local").alias("dep_hour"),
        F.hour("sched_arr_local").alias("arr_hour"),
        "sched_elapsed_min",
        # Lookup keys into the weather feature table
        to_hour_key("sched_dep_local").alias("origin_hour"),
        to_hour_key("sched_arr_local").alias("dest_hour"),
        (F.col("arr_delay_min") >= LATE_THRESHOLD_MIN).cast("int").alias("label"),
    )