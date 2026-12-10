# Flight Delay Prediction on Databricks

Binary classification of US domestic flight arrival delays (arrival delay >= 15 min), built end to end on Databricks Free Edition with a medallion architecture (bronze → silver → gold), Unity Catalog and MLflow. Weather from Open-Meteo is used as exogenous features.

## Data
- **Flights:** BTS Airline Service Quality Performance (ASQP 234) monthly files, Jan 2020 – Sep 2026, ~46.8M flights.
- **Weather:** Open-Meteo historical hourly weather, joined by airport and hour.
- Raw files live in the Unity Catalog Volume `/Volumes/flights/bronze/raw/`. No data is stored in this repository.

## Repository layout
| Folder | Purpose |
|---|---|
| `pipelines/` | Production notebooks run by jobs: bronze ingestion, silver cleaning, gold features |
| `ml/` | Model training and evaluation (MLflow) |
| `exploration/` | EDA notebooks. Not part of scheduled jobs |
| `src/flight_delay/` | Reusable Python code (schemas, cleaning, features) shared by pipelines and ml |
| `tests/` | Unit tests for `src/` |
| `docs/` | Design decisions, EDA findings, diagrams |

## Workflow
Code is written locally and pushed to GitHub, then pulled into a Databricks Git folder and run against the data. Notebooks are stored as `.py` files in Databricks source format.
