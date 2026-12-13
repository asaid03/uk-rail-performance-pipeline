"""Read ORR table 3124 as a complete snapshot."""

import json
from urllib.request import Request, urlopen

SOURCE_URL = "https://api.dataportal.orr.gov.uk/api/tables/performance/3124"
REQUIRED = {
    "time_period", "national_or_operator", "number_of_trains_planned",
    "number_of_trains_part_cancelled", "number_of_trains_full_cancelled",
    "periodic_cancellations_percentage",
}


def parse_snapshot(payload):
    rows = json.loads(payload)
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a nonempty list of cancellation records")
    seen = set()
    for number, row in enumerate(rows, start=1):
        if not isinstance(row, dict) or not REQUIRED.issubset(row):
            raise ValueError(f"Missing cancellation fields in row {number}")
        key = (row["time_period"], row["national_or_operator"])
        if not all(isinstance(value, str) and value.strip() for value in key):
            raise ValueError(f"Missing period or operator in row {number}")
        if key in seen:
            raise ValueError(f"Duplicate period and operator: {key}")
        seen.add(key)
    return rows


def fetch_snapshot():
    request = Request(SOURCE_URL, headers={"Accept": "application/json"})
    with urlopen(request, timeout=30) as response:
        return response.read()
