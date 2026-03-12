import unittest
from unittest.mock import patch
import sys

class TestExtractInfoFromUrl(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # Mock dependecies before importing paladins to avoid ModuleNotFoundError
        cls.modules_patcher = patch.dict('sys.modules', {
            'curl_cffi': unittest.mock.MagicMock(),
            'pandas': unittest.mock.MagicMock(),
            'bs4': unittest.mock.MagicMock(),
            'colorama': unittest.mock.MagicMock()
        })
        cls.modules_patcher.start()

        # Import paladins inside tests or globally but after patch starts
        global paladins
        import paladins

    @classmethod
    def tearDownClass(cls):
        cls.modules_patcher.stop()
        # Remove paladins from sys.modules to prevent mock leakage to other test files
        sys.modules.pop('paladins', None)

    @patch('paladins.logging')
    def test_extract_info_from_url_success(self, mock_logging):
        """Test successful extraction from a valid profile URL."""
        url = "https://paladins.guru/profile/123456-PlayerName"
        player_name, player_id = paladins.extract_info_from_url(url)

        self.assertEqual(player_name, "PlayerName")
        self.assertEqual(player_id, "123456")
        mock_logging.info.assert_called_once()

    @patch('paladins.logging')
    def test_extract_info_from_url_with_query_params(self, mock_logging):
        """Test extraction when the URL contains query parameters."""
        url = "https://paladins.guru/profile/789012-AnotherPlayer?season=5&page=1"
        player_name, player_id = paladins.extract_info_from_url(url)

        self.assertEqual(player_name, "AnotherPlayer")
        self.assertEqual(player_id, "789012")
        mock_logging.info.assert_called_once()

    @patch('paladins.logging')
    def test_extract_info_from_url_with_fragment(self, mock_logging):
        """Test extraction when the URL contains a fragment identifier."""
        url = "https://paladins.guru/profile/345678-PlayerWithHash#matches"
        player_name, player_id = paladins.extract_info_from_url(url)

        self.assertEqual(player_name, "PlayerWithHash#matches") # The current regex captures everything after the dash up to / or ? but not #
        self.assertEqual(player_id, "345678")
        mock_logging.info.assert_called_once()

    @patch('paladins.logging')
    def test_extract_info_from_url_with_trailing_slash(self, mock_logging):
        """Test extraction when the URL contains a trailing slash."""
        url = "https://paladins.guru/profile/901234-SlashPlayer/"
        player_name, player_id = paladins.extract_info_from_url(url)

        self.assertEqual(player_name, "SlashPlayer")
        self.assertEqual(player_id, "901234")
        mock_logging.info.assert_called_once()

    @patch('paladins.logging')
    def test_extract_info_from_url_with_special_characters(self, mock_logging):
        """Test extraction with a player name containing special characters."""
        # Note: URLs would normally be encoded, but regex tests what it gets
        url = "https://paladins.guru/profile/555555-Sp3ci@l_Ch@r$"
        player_name, player_id = paladins.extract_info_from_url(url)

        self.assertEqual(player_name, "Sp3ci@l_Ch@r$")
        self.assertEqual(player_id, "555555")
        mock_logging.info.assert_called_once()

    @patch('paladins.logging')
    def test_extract_info_from_url_invalid(self, mock_logging):
        """Test extraction with an invalid URL format."""
        url = "https://paladins.guru/matches/123456"
        player_name, player_id = paladins.extract_info_from_url(url)

        self.assertIsNone(player_name)
        self.assertIsNone(player_id)
        mock_logging.error.assert_called_once()
        mock_logging.info.assert_not_called()

    @patch('paladins.logging')
    def test_extract_info_from_url_missing_id(self, mock_logging):
        """Test extraction when the player ID is missing."""
        url = "https://paladins.guru/profile/-PlayerName"
        player_name, player_id = paladins.extract_info_from_url(url)

        self.assertIsNone(player_name)
        self.assertIsNone(player_id)
        mock_logging.error.assert_called_once()

if __name__ == '__main__':
    unittest.main()
