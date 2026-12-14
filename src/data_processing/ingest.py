"""Read complete ORR railway-period snapshots."""

import json
from urllib.request import Request, urlopen

SOURCE_URL = "https://api.dataportal.orr.gov.uk/api/tables/performance/3124"
PUNCTUALITY_URL = "https://api.dataportal.orr.gov.uk/api/tables/performance/3138"
PPM_URL = "https://api.dataportal.orr.gov.uk/api/tables/performance/3114a"
REQUIRED = {
    "time_period", "national_or_operator", "number_of_trains_planned",
    "number_of_trains_part_cancelled", "number_of_trains_full_cancelled",
    "periodic_cancellations_percentage",
}


def parse_snapshot(payload, required=REQUIRED, entity_field="national_or_operator"):
    rows = json.loads(payload)
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a nonempty list of records")
    seen = set()
    for number, row in enumerate(rows, start=1):
        if not isinstance(row, dict) or not required.issubset(row):
            raise ValueError(f"Missing required fields in row {number}")
        key = (row["time_period"], row[entity_field])
        if not all(isinstance(value, str) and value.strip() for value in key):
            raise ValueError(f"Missing period or operator in row {number}")
        if key in seen:
            raise ValueError(f"Duplicate period and operator: {key}")
        seen.add(key)
    return rows


def fetch_snapshot(url=SOURCE_URL):
    request = Request(url, headers={"Accept": "application/json"})
    with urlopen(request, timeout=30) as response:
        return response.read()
