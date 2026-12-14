import json
import shutil
import tempfile
import unittest
from pathlib import Path

from src.data_processing.replay import read_bundle


EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "2026-12-14"


class ReplayTests(unittest.TestCase):
    def test_recorded_source_counts_match_manifest(self):
        manifest = json.loads((EXAMPLE / "manifest.json").read_text())
        for table, payload in zip(("3124", "3138", "3114a"), read_bundle(EXAMPLE)):
            self.assertEqual(len(json.loads(payload)), manifest[table]["rows"])

    def test_modified_checksum_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "snapshot"
            shutil.copytree(EXAMPLE, target)
            manifest = json.loads((target / "manifest.json").read_text())
            manifest["3124"]["sha256"] = "0" * 64
            (target / "manifest.json").write_text(json.dumps(manifest))
            with self.assertRaisesRegex(ValueError, "checksum mismatch for 3124"):
                read_bundle(target)
