import json
import unittest

from src.data_processing.ingest import parse_snapshot


def sample_row():
    return {
        "time_period": "Apr 2026 to Mar 2027 (Period 08)",
        "national_or_operator": "Great Britain",
        "number_of_trains_planned": "100",
        "number_of_trains_part_cancelled": "2",
        "number_of_trains_full_cancelled": "3",
        "periodic_cancellations_percentage": "4.00",
    }


def punctuality_row():
    return {
        "time_period": "Apr 2026 to Mar 2027 (Period 08)",
        "operator": "Great Britain",
        "recorded_station_stops": "1000",
        "on_time_within_59_seconds": "[z]",
        "time_to_3": "78.25",
        "time_to_15": "96.40",
    }


class SnapshotTests(unittest.TestCase):
    def test_source_values_survive_parsing(self):
        row = dict(sample_row(), periodic_cancellations_percentage="[z]")
        self.assertEqual(parse_snapshot(json.dumps([row])), [row])

    def test_rejects_empty_and_malformed_responses(self):
        for payload in ("[]", "{}", "temporarily unavailable", "[{}]"):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                parse_snapshot(payload)

    def test_rejects_duplicate_keys_even_if_measures_differ(self):
        row = sample_row()
        revised = dict(row, number_of_trains_planned="99")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            parse_snapshot(json.dumps([row, revised]))

    def test_rejects_blank_entity(self):
        row = dict(sample_row(), national_or_operator=" ")
        with self.assertRaisesRegex(ValueError, "Missing period or operator"):
            parse_snapshot(json.dumps([row]))
