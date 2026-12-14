"""Publish cancellation, station punctuality and destination performance snapshots."""

import argparse
import hashlib
import os
import re
from contextlib import closing
from decimal import Decimal, InvalidOperation
from pathlib import Path

import psycopg2
from psycopg2.extras import execute_values

from src.data_processing.ingest import PPM_URL, SOURCE_URL, PUNCTUALITY_URL, fetch_snapshot, parse_snapshot
from src.data_processing.ppm import observations
from src.data_processing.replay import read_bundle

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
    if isinstance(value, bool):
        raise ValueError("Boolean where a numeric measure was expected")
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


def period_key(label):
    match = PERIOD.fullmatch(label)
    if not match:
        raise ValueError(f"Unknown railway period {label!r}")
    year, end_year, period = map(int, match.groups())
    if end_year != year + 1 or not 1 <= period <= 13:
        raise ValueError(f"Invalid railway period {label!r}")
    return year, period


def publication_rows(payload, entity_field, measures):
    digest = hashlib.sha256(payload).hexdigest()
    values = []
    for row in parse_snapshot(payload, {"time_period", entity_field, *measures}, entity_field):
        year, period = period_key(row["time_period"])
        numbers = [measure(row[field]) for field in measures]
        if "recorded_station_stops" in measures:
            stops = numbers[measures.index("recorded_station_stops")]
            if stops is not None and stops != stops.to_integral_value():
                raise ValueError("Expected a whole number of recorded station stops")
        values.append((year, period, row[entity_field], *numbers, digest))
    return digest, values


def check_live_coverage(cur, table, values, entity_index):
    """Reject missing national benchmarks, period gaps or lost historical periods."""
    from psycopg2 import sql

    periods = {(row[0], row[1]) for row in values}
    national = {(row[0], row[1]) for row in values if row[entity_index] == "Great Britain"}
    if national != periods:
        raise ValueError(f"{table} is missing its Great Britain benchmark in some periods")
    ordinals = [year * 13 + period for year, period in periods]
    if max(ordinals) - min(ordinals) + 1 != len(periods):
        raise ValueError(f"{table} contains a gap in railway periods")
    cur.execute(sql.SQL("SELECT DISTINCT period_start_year, period_number FROM {}")
                .format(sql.Identifier(table)))
    missing = set(cur.fetchall()) - periods
    if missing:
        raise ValueError(f"{table} would lose {len(missing)} previously published periods")


def load_snapshot(conn, payload, punctuality_payload=None, ppm_payload=None, *, live=False):
    digest, values = publication_rows(payload, "national_or_operator", MEASURES)
    if punctuality_payload is not None:
        punctuality_digest, stop_rows = publication_rows(
            punctuality_payload, "operator", PUNCTUALITY_MEASURES)
    if ppm_payload is not None:
        ppm_digest = hashlib.sha256(ppm_payload).hexdigest()
        ppm_values = [
            (*period_key(period), level, entity, measure(value), ppm_digest)
            for period, level, entity, value in observations(ppm_payload)
        ]

    with conn, conn.cursor() as cur:
        # Serialize full replacements, including first-run schema creation.
        cur.execute("SELECT pg_advisory_xact_lock(3124)")
        cur.execute(SCHEMA.read_text(encoding="utf-8"))
        if live:
            check_live_coverage(cur, "cancellations", values, 2)
            if punctuality_payload is not None:
                check_live_coverage(cur, "punctuality", stop_rows, 2)
            if ppm_payload is not None:
                check_live_coverage(cur, "ppm", ppm_values, 3)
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
        if ppm_payload is not None:
            cur.execute(
                "INSERT INTO ppm_snapshots (digest, source_url, response_body) "
                "VALUES (%s, %s, %s) ON CONFLICT (digest) DO NOTHING",
                (ppm_digest, PPM_URL, ppm_payload),
            )
            cur.execute("DELETE FROM ppm")
            execute_values(cur, """
                INSERT INTO ppm (period_start_year, period_number, entity_level, entity,
                                 ppm_pct, snapshot_digest)
                VALUES %s
            """, ppm_values)
    return len(values)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot-dir", type=Path,
                        help="Load saved, checksummed ORR responses instead of calling the API")
    args = parser.parse_args()
    with closing(connect()) as conn:
        # Acquire before fetching, so a slower older request cannot supersede a newer one.
        # Session close releases this lock even when the source or publication fails.
        with conn, conn.cursor() as cur:
            cur.execute("SELECT pg_try_advisory_lock(3124)")
            if not cur.fetchone()[0]:
                raise RuntimeError("Another refresh is active; try again after it completes")
        if args.snapshot_dir:
            responses = read_bundle(args.snapshot_dir)
        else:
            responses = [fetch_snapshot(url) for url in (SOURCE_URL, PUNCTUALITY_URL, PPM_URL)]
        load_snapshot(conn, *responses, live=args.snapshot_dir is None)
        with conn.cursor() as cur:
            cur.execute("""
                SELECT (SELECT count(*) FROM cancellations), (SELECT count(*) FROM punctuality),
                       (SELECT count(*) FROM ppm)
            """)
            counts = cur.fetchone()
    print("Published {} cancellation, {} punctuality and {} PPM observations".format(*counts))


if __name__ == "__main__":
    main()
