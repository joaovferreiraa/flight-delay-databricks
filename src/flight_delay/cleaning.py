"""Silver transformations for BTS on-time flights: rename, type, clean, validate."""

from pyspark.sql import DataFrame, Column
from pyspark.sql import functions as F

from flight_delay.schema import SILVER_COLUMNS, FLIGHT_DATE_POSITION, POST_FLIGHT_COLUMNS

LINEAGE_COLUMNS = ["source_yyyymm", "source_file", "ingested_at"]


def rename_and_cast(df: DataFrame) -> DataFrame:
    """Map positional bronze columns (c00..c70) to named, typed silver columns."""
    cols = [F.col(f"c{pos:02d}").cast(dtype).alias(name) for pos, name, dtype in SILVER_COLUMNS]
    flight_date = F.to_date(F.col(f"c{FLIGHT_DATE_POSITION:02d}"), "yyyyMMdd").alias("flight_date")
    return df.select(*cols, flight_date, *LINEAGE_COLUMNS)


def hhmm_to_minutes(col_name: str) -> Column:
    """Clock time HHMM as minutes after midnight: 652 -> 412, 2400 -> 1440."""
    c = F.col(col_name)
    return F.floor(c / 100) * 60 + c % 100


def add_flags(df: DataFrame) -> DataFrame:
    return (
        df.withColumn("is_cancelled", F.col("cancellation_code").isNotNull())
        .withColumn("is_diverted", F.coalesce(F.col("diverted_landings"), F.lit(0)) > 0)
    )


def null_placeholders_for_cancelled(df: DataFrame) -> DataFrame:
    """BTS fills actual times and delays of cancelled flights with 0.
    Left as 0 they would pull average delays down, so they become null."""
    for name in POST_FLIGHT_COLUMNS:
        df = df.withColumn(name, F.when(F.col("is_cancelled"), F.lit(None)).otherwise(F.col(name)))
    return df


def add_local_timestamps(df: DataFrame) -> DataFrame:
    """Scheduled departure and arrival as local wall-clock time (TIMESTAMP_NTZ)."""
    # Arrival clock earlier than departure clock: the flight lands the next day
    next_day = F.when(F.col("sched_arr_hhmm") < F.col("sched_dep_hhmm"), 1440).otherwise(0)
    return (
        df.withColumn("_dep_min", hhmm_to_minutes("sched_dep_hhmm"))
        .withColumn("_arr_min", hhmm_to_minutes("sched_arr_hhmm") + next_day)
        .withColumn("sched_dep_local", F.expr("timestampadd(MINUTE, _dep_min, CAST(flight_date AS TIMESTAMP_NTZ))"))
        .withColumn("sched_arr_local", F.expr("timestampadd(MINUTE, _arr_min, CAST(flight_date AS TIMESTAMP_NTZ))"))
        .drop("_dep_min", "_arr_min")
    )


def add_quarantine_reason(df: DataFrame) -> DataFrame:
    """Comma-separated list of the rules a row breaks; null when the row is clean."""
    completed = ~F.col("is_cancelled") & ~F.col("is_diverted")
    # Reported delay must equal actual minus scheduled arrival, modulo whole days
    arr_gap = hhmm_to_minutes("actual_arr_hhmm") - hhmm_to_minutes("sched_arr_hhmm") - F.col("arr_delay_min")
    valid_code = lambda c: F.coalesce(F.col(c).rlike("^[A-Z0-9]{3}$"), F.lit(False))

    rules = [
        ("bad_flight_date", F.col("flight_date").isNull()),
        ("date_outside_file_month", F.date_format("flight_date", "yyyyMM") != F.col("source_yyyymm")),
        ("bad_airport_code", ~valid_code("origin") | ~valid_code("dest")),
        ("missing_carrier", F.col("op_carrier").isNull()),
        ("missing_scheduled_time", F.col("sched_dep_hhmm").isNull() | F.col("sched_arr_hhmm").isNull()),
        ("bad_scheduled_time", (F.col("sched_dep_hhmm") > 2400) | (F.col("sched_dep_hhmm") % 100 >= 60)
                               | (F.col("sched_arr_hhmm") > 2400) | (F.col("sched_arr_hhmm") % 100 >= 60)),
        ("bad_cancellation_code", F.col("is_cancelled") & ~F.col("cancellation_code").isin("A", "B", "C", "D")),
        ("missing_arr_delay", completed & F.col("arr_delay_min").isNull()),
        ("arr_delay_mismatch", completed & (F.pmod(arr_gap, F.lit(1440)) != 0)),
    ]
    # when() without otherwise() gives null, and concat_ws skips nulls:
    # only the rules that fired end up in the text
    reasons = F.concat_ws(",", *[F.when(cond, F.lit(name)) for name, cond in rules])
    return df.withColumn("quarantine_reason", F.when(reasons != "", reasons))


def to_silver(df: DataFrame) -> DataFrame:
    """Full bronze -> silver transformation, in order."""
    return (
        df.transform(rename_and_cast)
        .transform(add_flags)
        .transform(null_placeholders_for_cancelled)
        .transform(add_local_timestamps)
        .transform(add_quarantine_reason)
    )
