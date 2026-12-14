import json
import unittest

from src.data_processing.ppm import ENTITIES, observations


def ppm_row():
    return {**dict.fromkeys(ENTITIES, "[z]"),
            "time_period": "Apr 2026 to Mar 2027 (Period 08)",
            "national_great_britain": "83.20",
            "franchised_northern_trains": "72.90"}


class PpmTests(unittest.TestCase):
    def test_separates_operators_from_aggregate_columns(self):
        rows = list(observations(json.dumps([ppm_row()])))
        self.assertEqual(len({(level, name) for _, level, name, _ in rows}), 31)
        self.assertIn((ppm_row()["time_period"], "operator", "Northern Trains", "72.90"), rows)
        self.assertIn((ppm_row()["time_period"], "national", "Great Britain", "83.20"), rows)

    def test_duplicate_period_and_unmapped_source_column_fail(self):
        for source in ([ppm_row(), ppm_row()], [dict(ppm_row(), new_operator="90")]):
            with self.subTest(source=source), self.assertRaises(ValueError):
                list(observations(json.dumps(source)))
