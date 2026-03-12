import unittest
import sys
from unittest.mock import MagicMock

# Mock external dependencies that are not available in the test environment
sys.modules['curl_cffi'] = MagicMock()
sys.modules['pandas'] = MagicMock()
sys.modules['bs4'] = MagicMock()
sys.modules['colorama'] = MagicMock()

import paladins

class TestExtractPlayerId(unittest.TestCase):
    def test_extract_player_id_from_href_valid(self):
        """Test with valid profile URLs containing a player ID."""
        self.assertEqual(paladins.extract_player_id_from_href("/profile/123456-PlayerName"), "123456")
        self.assertEqual(paladins.extract_player_id_from_href("https://paladins.guru/profile/98765-xyz/matches"), "98765")

    def test_extract_player_id_from_href_empty(self):
        """Test with empty string or None."""
        self.assertEqual(paladins.extract_player_id_from_href(None), "")
        self.assertEqual(paladins.extract_player_id_from_href(""), "")

    def test_extract_player_id_from_href_invalid(self):
        """Test with invalid or malformed URLs that don't match the expected pattern."""
        self.assertEqual(paladins.extract_player_id_from_href("/match/123456"), "")
        self.assertEqual(paladins.extract_player_id_from_href("/profile/notanumber-PlayerName"), "")
        self.assertEqual(paladins.extract_player_id_from_href("random_string"), "")
        self.assertEqual(paladins.extract_player_id_from_href("/profile/123456/matches"), "") # Missing hyphen after ID

if __name__ == '__main__':
    unittest.main()
