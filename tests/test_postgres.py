import json
import os
import unittest
import uuid
from unittest.mock import patch

from fastapi import HTTPException
import psycopg2
from psycopg2 import sql

from src.api.main import cancellations
from src.database.load import connect, load_snapshot
from test_ingest import sample_row, punctuality_row
from test_ppm import ppm_row
from test_replay import EXAMPLE
from src.data_processing.replay import read_bundle


@unittest.skipUnless(os.getenv("RAIL_TEST_POSTGRES") == "1", "requires test PostgreSQL")
class PostgresTests(unittest.TestCase):
    def setUp(self):
        self.schema = sql.Identifier("rail_test_" + uuid.uuid4().hex)
        self.conn = connect()
        self.addCleanup(self.conn.close)
        with self.conn, self.conn.cursor() as cur:
            cur.execute(sql.SQL("CREATE SCHEMA {}").format(self.schema))
            cur.execute(sql.SQL("SET search_path TO {}").format(self.schema))
        self.addCleanup(self.drop_schema)

    def drop_schema(self):
        with self.conn, self.conn.cursor() as cur:
            cur.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(self.schema))

    def load(self, *rows):
        return load_snapshot(self.conn, json.dumps(rows).encode())

    def query(self, statement):
        with self.conn, self.conn.cursor() as cur:
            cur.execute(statement)
            return cur.fetchall()

    def test_repeat_and_revised_release(self):
        original = sample_row()
        self.load(original)
        self.load(original)
        self.assertEqual(self.query("SELECT count(*) FROM cancellation_snapshots"), [(1,)])
        self.assertEqual(self.query("SELECT count(*) FROM cancellations"), [(1,)])
        revised = dict(original, periodic_cancellations_percentage="[z]")
        self.load(revised)
        self.assertEqual(self.query("SELECT cancellation_pct FROM cancellations"), [(None,)])
        archived = self.query("SELECT response_body FROM cancellation_snapshots")
        self.assertCountEqual([json.loads(bytes(row[0])) for row in archived],
                              [[original], [revised]])

    def test_bad_release_preserves_previous_publication(self):
        self.load(sample_row())
        with self.assertRaises(psycopg2.IntegrityError):
            self.load(dict(sample_row(), periodic_cancellations_percentage="101"))
        self.assertEqual(self.query("SELECT cancellation_pct FROM cancellations"), [(4,)])
        self.assertEqual(self.query("SELECT count(*) FROM cancellation_snapshots"), [(1,)])

    def test_punctuality_revisions_and_atomic_publication(self):
        payload = json.dumps([sample_row()]).encode()
        row = punctuality_row()
        stops = json.dumps([row]).encode()
        for _ in range(2):
            load_snapshot(self.conn, payload, stops)
        self.assertEqual(self.query("SELECT response_body FROM punctuality_snapshots")[0][0].tobytes(), stops)
        self.assertEqual(self.query("SELECT count(*) FROM punctuality_snapshots"), [(1,)])
        self.assertEqual(self.query("SELECT recorded_station_stops, on_time_pct FROM punctuality"), [(1000, None)])
        revised = json.dumps([dict(row, time_to_3="79")]).encode()
        load_snapshot(self.conn, payload, revised)
        with self.assertRaises(psycopg2.IntegrityError):
            load_snapshot(self.conn, json.dumps([dict(sample_row(), number_of_trains_planned="77")]).encode(),
                          json.dumps([dict(row, time_to_3="101")]).encode())
        self.assertEqual(self.query("SELECT trains_planned FROM cancellations"), [(100,)])
        self.assertEqual(self.query("SELECT within_3_min_pct FROM punctuality"), [(79,)])
        self.assertEqual(self.query("SELECT count(*) FROM punctuality_snapshots"), [(2,)])

    def test_api_reads_operator_in_chronological_order(self):
        operator = "Example Rail"
        row = dict(sample_row(), national_or_operator=operator)
        older = dict(row, time_period="Apr 2025 to Mar 2026 (Period 13)")
        self.load(row, older, sample_row())

        def api_connection():
            conn = connect()
            with conn, conn.cursor() as cur:
                cur.execute(sql.SQL("SET search_path TO {}").format(self.schema))
            return conn

        with patch("src.api.main.connect", side_effect=api_connection):
            result = cancellations(operator)
            self.assertEqual(result["count"], 2)
            self.assertEqual([r["period_number"] for r in result["data"]], [8, 13])
            with self.assertRaises(HTTPException) as error:
                cancellations("missing")
            self.assertEqual(error.exception.status_code, 404)

    def test_ppm_failure_rolls_back_all_three_tables(self):
        payload = json.dumps([sample_row()]).encode()
        stops = json.dumps([punctuality_row()]).encode()
        ppm = json.dumps([ppm_row()]).encode()
        load_snapshot(self.conn, payload, stops, ppm)
        with self.assertRaises(psycopg2.IntegrityError):
            load_snapshot(self.conn, json.dumps([dict(sample_row(), number_of_trains_planned="90")]).encode(),
                          json.dumps([dict(punctuality_row(), time_to_3="72")]).encode(),
                          json.dumps([dict(ppm_row(), national_great_britain="101")]).encode())
        self.assertEqual(self.query("SELECT trains_planned FROM cancellations"), [(100,)])
        self.assertEqual(self.query("SELECT recorded_station_stops, within_3_min_pct FROM punctuality"), [(1000, 78.25)])
        self.assertEqual(self.query("SELECT count(*) FROM ppm WHERE ppm_pct IS NULL"), [(29,)])
        self.assertEqual(self.query("SELECT count(*) FROM ppm_snapshots"), [(1,)])

    def test_published_analysis_reproduces_from_archived_inputs(self):
        from decimal import Decimal
        from pathlib import Path

        load_snapshot(self.conn, *read_bundle(EXAMPLE))
        sql_dir = Path(__file__).resolve().parents[1] / "sql"
        def report(name):
            return self.query((sql_dir / name).read_text(encoding="utf-8"))

        pairs = report("three_measure_comparison.sql")
        self.assertEqual(len(pairs), 4)
        northern = next(row for row in pairs if row[:2] == ("Northern Trains", 2026))
        self.assertEqual(northern[-3:], tuple(map(Decimal, ("1.58", "-1.94", "-4.75"))))
        self.assertEqual(report("operator_breadth.sql"), [(24, 18, 21, 18, 3)])
        annual = report("annual_performance.sql")
        self.assertEqual(len(annual), 14)
        self.assertEqual(max(row[1] for row in annual), 2025)
        last = next(row for row in annual if row[:2] == ("Northern Trains", 2025))
        self.assertEqual(last[-2:], (Decimal("3.53"), Decimal("78.50")))

    def test_truncated_live_history_preserves_previous_periods(self):
        row = sample_row()
        older = dict(row, time_period="Apr 2026 to Mar 2027 (Period 07)")
        load_snapshot(self.conn, json.dumps([row, older]).encode(), live=True)
        with self.assertRaisesRegex(ValueError, "previously published periods"):
            load_snapshot(self.conn, json.dumps([row]).encode(), live=True)
        self.assertEqual(self.query("SELECT count(*) FROM cancellations"), [(2,)])
