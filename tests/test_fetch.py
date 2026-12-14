import unittest
from io import BytesIO
from unittest.mock import patch
from urllib.error import HTTPError

from src.data_processing.ingest import SOURCE_URL, fetch_snapshot


class FetchTests(unittest.TestCase):
    @patch("src.data_processing.ingest.time.sleep")
    @patch("src.data_processing.ingest.urlopen")
    def test_throttled_response_can_recover(self, request, sleep):
        request.side_effect = [
            HTTPError(SOURCE_URL, 429, "busy", {"Retry-After": "4"}, None),
            BytesIO(b"[]"),
        ]
        self.assertEqual(fetch_snapshot(), b"[]")
        sleep.assert_called_once_with(4)

    @patch("src.data_processing.ingest.time.sleep")
    @patch("src.data_processing.ingest.urlopen")
    def test_bounded_retries_and_permanent_failure(self, request, sleep):
        request.side_effect = TimeoutError("read timeout")
        with self.assertRaises(TimeoutError):
            fetch_snapshot()
        self.assertEqual(request.call_count, 3)
        request.reset_mock()
        request.side_effect = HTTPError(SOURCE_URL, 404, "missing", {}, None)
        with self.assertRaises(HTTPError):
            fetch_snapshot()
        self.assertEqual(request.call_count, 1)
