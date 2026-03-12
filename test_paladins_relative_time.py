import sys
from unittest.mock import MagicMock

# Mock dependencies before importing paladins
sys.modules['curl_cffi'] = MagicMock()
sys.modules['curl_cffi.requests'] = MagicMock()
sys.modules['pandas'] = MagicMock()
sys.modules['bs4'] = MagicMock()
sys.modules['colorama'] = MagicMock()

import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

# Now import the function to test
import paladins

class TestParseRelativeTime(unittest.TestCase):

    @patch('paladins.datetime')
    def test_parse_relative_time_valid(self, mock_datetime):
        fixed_now = datetime(2023, 10, 27, 12, 0, 0)
        mock_datetime.now.return_value = fixed_now

        test_cases = [
            ("1 second ago", fixed_now - timedelta(seconds=1)),
            ("5 minutes ago", fixed_now - timedelta(minutes=5)),
            ("2 hours ago", fixed_now - timedelta(hours=2)),
            ("3 days ago", fixed_now - timedelta(days=3)),
            ("1 week ago", fixed_now - timedelta(weeks=1)),
            ("2 months ago", fixed_now - timedelta(days=60)),
            ("1 year ago", fixed_now - timedelta(days=365)),
        ]

        for time_str, expected in test_cases:
            with self.subTest(time_str=time_str):
                result = paladins.parse_relative_time(time_str)
                self.assertEqual(result, expected)

    def test_parse_relative_time_invalid_format(self):
        invalid_inputs = [
            None,
            "",
            "just now",
            "1 day later",
            "random string"
        ]
        for time_str in invalid_inputs:
            with self.subTest(time_str=time_str):
                self.assertIsNone(paladins.parse_relative_time(time_str))

    @patch('paladins.datetime')
    def test_parse_relative_time_edge_cases(self, mock_datetime):
        fixed_now = datetime(2023, 10, 27, 12, 0, 0)
        mock_datetime.now.return_value = fixed_now

        # Test default value 1 if no digits found but 'ago' is present
        self.assertEqual(paladins.parse_relative_time("a day ago"), fixed_now - timedelta(days=1))

    @patch('paladins.logging.error')
    @patch('paladins.timedelta')
    def test_parse_relative_time_exception(self, mock_timedelta, mock_logging):
        # Force an exception during timedelta creation
        mock_timedelta.side_effect = OverflowError("Too big")

        result = paladins.parse_relative_time("999999999 years ago")
        self.assertIsNone(result)
        mock_logging.assert_called()

if __name__ == '__main__':
    unittest.main()
