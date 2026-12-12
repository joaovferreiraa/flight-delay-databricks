# Design decisions

| # | Date | Decision | Why |
|---|---|---|---|
| 1 | 2026-12-09 | Use BTS ASQP 234 monthly files from bts.gov instead of TranStats PREZIP | TranStats is unreachable from Brazil; ASQP is the same official raw data and is updated monthly |
| 2 | 2026-12-09 | Store raw files as `year=YYYY/month=MM/*.asc.gz` in the Volume | Spark reads gzip directly; ~1.5 GB instead of ~9 GB uncompressed |
| 3 | 2026-12-10 | Load 2020–2025 as history; upload 2026 months one at a time | Simulates new monthly batches for incremental ingestion |
| 4 | 2026-12-12 | Bronze keeps all 71 columns as strings with positional names (c00..c70) | Bronze is a faithful copy; naming and typing are interpretation and live in silver |
| 5 | 2026-12-12 | Ingest with Auto Loader and trigger(availableNow) | Processes only new monthly files, runs as a batch on serverless |