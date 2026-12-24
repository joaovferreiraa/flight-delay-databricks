# EDA findings (flights 2020-2025, weather 2023-2025)

Notebook: exploration/01_eda_flights. Target: arrival delay >= 15 min on completed flights.

## Target
- Late rate 2023-2025: 21.1% (20.4% in 2023, 20.6% in 2024, 22.2% in 2025). Class imbalance: about 1 late flight in 5.

## Time
- 2020-2021: volume fell from ~650k flights/month (Jan 2020) to ~180k (May 2020), about 28%, and only returned to ~600k in mid-2021. The late rate fell to ~5% in spring 2020 and stayed below 15% until mid-2021. Not representative of today.
- Seasonality: worst months July (27-29%) and June; best September to November (13-16%). Tuesday and Wednesday are the best days; Friday and Sunday the worst.
- Hour of day: late rate goes from ~10% (6 am) to ~30% (8 pm). Strongest single pattern.

## Carrier and airports
- Late rate by carrier ranges from ~16% (QX) to ~29% (F9).
- Flights with both airports in the top 30: 35.3% (2023), 34.5% (2024), 33.6% (2025); about 7.6M completed flights in total.

## Weather (origin, scheduled departure hour)
- Dry and calm: 20.4%. Strong gusts: 29.1%. Light rain: 29.8%. Heavy rain: 40.2%. Snow: 53.8% (2.6x dry).
- Snow and heavy rain are rare (0.9% and 1.7% of top-30 departures) but have the biggest effect.
- Weather matched for 100% of top-30 departures (no_weather_match = 0).

## Data quality
- Missing values in pre-flight columns: none (0% in carrier, airports, weekday, scheduled times and duration).

## Decisions taken from this EDA
- Train on 2023-2025 only (see decision 13).
- Features: carrier, route, month, day of week, departure and arrival hour, scheduled duration, weather at origin and destination.
- Never use post-flight columns (schema.POST_FLIGHT_COLUMNS).