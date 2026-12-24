# Data source: BTS ASQP 234 on-time files

- Source: https://www.bts.gov/browse-statistical-products-and-data/bts-publications/airline-service-quality-performance-234-time
- Record layout: BTS Technical Directive No. 40 (On-Time 2026)
- Coverage loaded: Jan 2020 to Sep 2026 (81 monthly files). 2026 is held back as new monthly batches.
- Format: pipe-delimited, no header, gzip. Times are local to each airport (HHMM).

## Verification done before loading (2026-12-09)
- Each re-compressed file matched its original BTS zip byte for byte.
- Every record in all 81 files has exactly 71 fields.
- Only form types FORM-1, FORM-2A and FORM-3A appear (one row per operated flight).
- Row counts per month are in /Volumes/flights/bronze/raw/_meta/bts_manifest_rows.csv.

## Re-checked in the pipeline
- pipelines/01_bronze_flights asserts row counts per month and the 71-field layout on every run.

# Data source: Open-Meteo historical weather

- API: https://archive-api.open-meteo.com/v1/archive (free tier, CC BY 4.0)
- Hourly variables: temperature_2m, precipitation, snowfall, wind_speed_10m, wind_gusts_10m, cloud_cover, weather_code
- timezone=auto: hours are local to each airport, matching the BTS schedule
- Stored raw as /Volumes/flights/bronze/raw/open_meteo/iata=XXX/year=YYYY.json

# Data source: OurAirports

- https://ourairports.com/data/ (airports.csv, public domain)
- Used only for airport latitude and longitude, by IATA code
- Stored at /Volumes/flights/bronze/raw/_meta/ourairports_airports.csv
