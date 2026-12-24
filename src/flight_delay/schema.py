"""Column mapping for BTS ASQP 234 on-time records.

Bronze keeps the 71 fields as strings named c00..c70 (see docs/data_source.md).
This module maps the positions kept in silver to names and Spark types.
Layout: BTS Technical Directive No. 40. Positions checked against 2020-2025 rows.
"""

# (position, name, type). Positions not listed are dropped in silver:
# OAG schedule times (we use the CRS schedule, which delays are measured against)
# and the per-diversion detail blocks (c39-c68).
SILVER_COLUMNS = [
    (0, "mkt_carrier", "string"),
    (1, "mkt_flight_number", "string"),
    (4, "op_carrier", "string"),
    (5, "op_flight_number", "string"),
    (6, "origin", "string"),
    (7, "dest", "string"),
    (9, "day_of_week", "int"),
    (11, "sched_dep_hhmm", "int"),
    (12, "actual_dep_hhmm", "int"),
    (14, "sched_arr_hhmm", "int"),
    (15, "actual_arr_hhmm", "int"),
    (18, "sched_elapsed_min", "int"),
    (19, "actual_elapsed_min", "int"),
    (20, "dep_delay_min", "int"),
    (21, "arr_delay_min", "int"),
    (23, "wheels_off_hhmm", "int"),
    (24, "wheels_on_hhmm", "int"),
    (25, "tail_number", "string"),
    (26, "taxi_out_min", "int"),
    (27, "taxi_in_min", "int"),
    (28, "airborne_min", "int"),
    (29, "cancellation_code", "string"),
    (30, "carrier_delay_min", "int"),
    (31, "weather_delay_min", "int"),
    (32, "nas_delay_min", "int"),
    (33, "security_delay_min", "int"),
    (34, "late_aircraft_delay_min", "int"),
    (38, "diverted_landings", "int"),
    (69, "form_type", "string"),
    (70, "c70_flag", "string"),
]

# c08 (flight date, yyyyMMdd) is parsed to a date separately in cleaning.py
FLIGHT_DATE_POSITION = 8

# One row per operated flight. 
#   dest is needed: in Apr 2020 Spirit reused flight number 
#   and time from the same origin to different destinations
KEY_COLUMNS = ["op_carrier", "op_flight_number", "origin", "dest", "flight_date", "sched_dep_hhmm"]

# Known only after the flight. Never use as model features (leakage).
POST_FLIGHT_COLUMNS = [
    "actual_dep_hhmm", "actual_arr_hhmm", "actual_elapsed_min",
    "dep_delay_min", "arr_delay_min", "wheels_off_hhmm", "wheels_on_hhmm",
    "taxi_out_min", "taxi_in_min", "airborne_min",
    "carrier_delay_min", "weather_delay_min", "nas_delay_min",
    "security_delay_min", "late_aircraft_delay_min",
]