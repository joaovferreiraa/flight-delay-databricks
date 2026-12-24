# Design decisions

| # | Date | Decision | Why |
|---|---|---|---|
| 1 | 2026-12-09 | Use BTS ASQP 234 monthly files from bts.gov instead of TranStats PREZIP | TranStats is unreachable from Brazil; ASQP is the same official raw data and is updated monthly |
| 2 | 2026-12-09 | Store raw files as `year=YYYY/month=MM/*.asc.gz` in the Volume | Spark reads gzip directly; ~1.5 GB instead of ~9 GB uncompressed |
| 3 | 2026-12-10 | Load 2020–2025 as history; upload 2026 months one at a time | Simulates new monthly batches for incremental ingestion |
| 4 | 2026-12-12 | Bronze keeps all 71 columns as strings with positional names (c00..c70) | Bronze is a faithful copy; naming and typing are interpretation and live in silver |
| 5 | 2026-12-12 | Ingest with Auto Loader and trigger(availableNow) | Processes only new monthly files, runs as a batch on serverless |
| 6 | 2026-12-24 | Silver keeps the CRS schedule and drops OAG times and per-diversion detail (c39-c68) | Delays are measured against CRS; diversion details are not needed for an arrival-delay model |
| 7 | 2026-12-24 | Cancelled flights: actual times and delays set to null | BTS stores 0 as a placeholder, which would bias delay averages |
| 8 | 2026-12-24 | Scheduled times stored as local TIMESTAMP_NTZ | BTS and Open-Meteo (timezone=auto) both use airport local time; no time zone conversion needed for the join |
| 9 | 2026-12-24 | Invalid rows go to a quarantine table with the reason; run fails above 0.1% | Nothing is silently dropped, and a broken rule is caught instead of hiding data |
| 10 | 2026-12-24 | Silver processes only new months and writes with replaceWhere | Incremental and idempotent: re-runs never duplicate a month |
| 11 | 2026-12-24 | Weather for the top 30 origin airports of 2025, years 2023-2025 first | Covers ~34% of 2025 flights at both ends (63% at origin) and fits the free Open-Meteo quota (~2,350 weighted calls) |
