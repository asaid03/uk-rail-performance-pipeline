"""Publish ORR cancellation and punctuality snapshots in PostgreSQL."""

import hashlib
import os
import re
from contextlib import closing
from decimal import Decimal, InvalidOperation
from pathlib import Path

import psycopg2
from psycopg2.extras import execute_values

from src.data_processing.ingest import SOURCE_URL, PUNCTUALITY_URL, fetch_snapshot, parse_snapshot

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


PUNCTUALITY_MEASURES = (
    "recorded_station_stops", "on_time_within_59_seconds", "time_to_3", "time_to_15",
)


def publication_rows(payload, entity_field, measures):
    digest = hashlib.sha256(payload).hexdigest()
    values = []
    for row in parse_snapshot(payload, {"time_period", entity_field, *measures}, entity_field):
        match = PERIOD.fullmatch(row["time_period"])
        if not match:
            raise ValueError(f"Unknown railway period {row['time_period']!r}")
        year, end_year, period = map(int, match.groups())
        if end_year != year + 1 or not 1 <= period <= 13:
            raise ValueError(f"Invalid railway period {row['time_period']!r}")
        numbers = [measure(row[field]) for field in measures]
        if "recorded_station_stops" in measures:
            stops = numbers[measures.index("recorded_station_stops")]
            if stops is not None and stops != stops.to_integral_value():
                raise ValueError("Expected a whole number of recorded station stops")
        values.append((year, period, row[entity_field], *numbers, digest))
    return digest, values


def load_snapshot(conn, payload, punctuality_payload=None):
    digest, values = publication_rows(payload, "national_or_operator", MEASURES)
    if punctuality_payload is not None:
        punctuality_digest, stop_rows = publication_rows(
            punctuality_payload, "operator", PUNCTUALITY_MEASURES)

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
        if punctuality_payload is not None:
            cur.execute(
                "INSERT INTO punctuality_snapshots (digest, source_url, response_body) "
                "VALUES (%s, %s, %s) ON CONFLICT (digest) DO NOTHING",
                (punctuality_digest, PUNCTUALITY_URL, punctuality_payload),
            )
            cur.execute("DELETE FROM punctuality")
            execute_values(cur, """
                INSERT INTO punctuality
                    (period_start_year, period_number, entity, recorded_station_stops,
                     on_time_pct, within_3_min_pct, within_15_min_pct, snapshot_digest)
                VALUES %s
            """, stop_rows)
    return len(values)


def main():
    payload = fetch_snapshot()
    punctuality_payload = fetch_snapshot(PUNCTUALITY_URL)
    with closing(connect()) as conn:
        count = load_snapshot(conn, payload, punctuality_payload)
    print(f"Loaded {count} cancellation records and the ORR table 3138 punctuality snapshot")


if __name__ == "__main__":
    main()
