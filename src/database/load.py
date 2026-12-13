"""Load a complete ORR cancellation response in one PostgreSQL transaction."""

import hashlib
import os
import re
from contextlib import closing
from decimal import Decimal, InvalidOperation
from pathlib import Path

import psycopg2
from psycopg2.extras import execute_values

from src.data_processing.ingest import SOURCE_URL, fetch_snapshot, parse_snapshot

SCHEMA = Path(__file__).with_name("schema.sql")
PERIOD = re.compile(r"Apr (\d{4}) to Mar (\d{4}) \(Period (\d{2})\)")
MEASURES = (
    "number_of_trains_planned", "number_of_trains_part_cancelled",
    "number_of_trains_full_cancelled", "periodic_cancellations_percentage",
)


def connect():
    return psycopg2.connect(os.environ.get("DATABASE_URL", ""), connect_timeout=10)


def measure(value):
    if value == "[z]":
        return None
    try:
        number = Decimal(value)
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(f"Unexpected numeric value {value!r}") from exc
    if not number.is_finite():
        raise ValueError(f"Expected a finite number, got {value!r}")
    return number


def load_snapshot(conn, payload):
    digest = hashlib.sha256(payload).hexdigest()
    values = []
    for row in parse_snapshot(payload):
        match = PERIOD.fullmatch(row["time_period"])
        if not match:
            raise ValueError(f"Unknown railway period {row['time_period']!r}")
        year, end_year, period = map(int, match.groups())
        if end_year != year + 1 or not 1 <= period <= 13:
            raise ValueError(f"Invalid railway period {row['time_period']!r}")
        values.append((year, period, row["national_or_operator"],
                       *(measure(row[field]) for field in MEASURES), digest))

    with conn, conn.cursor() as cur:
        # Serialize full replacements, including first-run schema creation.
        cur.execute("SELECT pg_advisory_xact_lock(3124)")
        cur.execute(SCHEMA.read_text(encoding="utf-8"))
        cur.execute(
            "INSERT INTO cancellation_snapshots (digest, source_url, response_body) "
            "VALUES (%s, %s, %s) ON CONFLICT (digest) DO NOTHING",
            (digest, SOURCE_URL, payload),
        )
        cur.execute("DELETE FROM cancellations")
        execute_values(cur, """
            INSERT INTO cancellations
                (period_start_year, period_number, entity, trains_planned,
                 part_cancelled, full_cancelled, cancellation_pct, snapshot_digest)
            VALUES %s
        """, values)
    return len(values)


def main():
    payload = fetch_snapshot()
    with closing(connect()) as conn:
        count = load_snapshot(conn, payload)
    print(f"Loaded {count} cancellation records from ORR table 3124")


if __name__ == "__main__":
    main()
