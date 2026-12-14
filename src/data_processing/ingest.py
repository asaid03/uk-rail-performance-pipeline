"""Read complete ORR railway-period snapshots."""

import json
import logging
import time
from http.client import IncompleteRead
from urllib.error import HTTPError, URLError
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
    for attempt in range(1, 4):
        try:
            with urlopen(request, timeout=30) as response:
                return response.read()
        except HTTPError as error:
            if error.fp is not None:
                error.close()
            if error.code not in {429, 500, 502, 503, 504} or attempt == 3:
                raise
            delay = 2 ** (attempt - 1)
            retry_after = error.headers.get("Retry-After")
            if retry_after:
                # For a long delay or an HTTP-date, defer to the next manual refresh.
                if not retry_after.isdecimal() or int(retry_after) > 30:
                    raise
                delay = max(delay, int(retry_after))
        except (URLError, TimeoutError, IncompleteRead, ConnectionError):
            if attempt == 3:
                raise
            delay = 2 ** (attempt - 1)
        logging.getLogger(__name__).warning(
            "Retrying %s after attempt %d in %ds", url, attempt, delay)
        time.sleep(delay)
