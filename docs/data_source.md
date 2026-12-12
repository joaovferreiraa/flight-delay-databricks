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