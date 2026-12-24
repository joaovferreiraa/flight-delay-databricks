"""Turns raw Open-Meteo archive responses into one row per airport and local hour."""
from pyspark.sql import DataFrame
from pyspark.sql import functions as F

# Open-Meteo variable -> silver column (unit in the name, so nobody has to guess)
HOURLY_RENAMES = {
    "temperature_2m": "temperature_c",
    "precipitation": "precipitation_mm",
    "snowfall": "snowfall_cm",
    "wind_speed_10m": "wind_speed_kmh",
    "wind_gusts_10m": "wind_gusts_kmh",
    "cloud_cover": "cloud_cover_pct",
    "weather_code": "weather_code",
}
WEATHER_COLUMNS = list(HOURLY_RENAMES.values())


def flatten_open_meteo(raw: DataFrame) -> DataFrame:
    """raw: one row per JSON file, with a source_file column holding its path."""
    # The response keeps each variable as a parallel array; zipping them gives one struct per hour
    hourly = F.arrays_zip(*[F.col(f"hourly.{name}").alias(name) for name in ["time", *HOURLY_RENAMES]])
    rows = raw.select(
        F.regexp_extract("source_file", r"iata=([A-Z0-9]{3})", 1).alias("iata"),
        "timezone",
        F.inline(hourly),
    )
    renamed = rows.select(
        "iata",
        "timezone",
        # Local wall-clock time (timezone=auto), no offset: same convention as the BTS schedule
        F.to_timestamp_ntz(F.col("time"), F.lit("yyyy-MM-dd'T'HH:mm")).alias("hour_local"),
        *[F.col(src).cast("double").alias(dst) for src, dst in HOURLY_RENAMES.items() if dst != "weather_code"],
        F.col("weather_code").cast("int").alias("weather_code"),
    )
    # When clocks go back in November the same local hour can appear twice; keep one row per hour
    numeric = [c for c in WEATHER_COLUMNS if c != "weather_code"]
    return renamed.groupBy("iata", "hour_local").agg(
        F.first("timezone").alias("timezone"),
        *[F.round(F.avg(c), 2).alias(c) for c in numeric],
        F.max("weather_code").alias("weather_code"),  # higher WMO code = more severe weather
    )