import sys
import unittest
from unittest.mock import MagicMock
from bs4 import BeautifulSoup

sys.modules['curl_cffi'] = MagicMock()
sys.modules['pandas'] = MagicMock()
sys.modules['colorama'] = MagicMock()
# NO simulamos bs4 porque usaremos la implementación real.

import paladins

class TestParsePlayerStatsFromRow(unittest.TestCase):
    def test_missing_info_el(self):
        html = '<div class="row match-table__row"><div>No info el</div></div>'
        soup = BeautifulSoup(html, 'html.parser')
        row_el = soup.find('div', class_='match-table__row')
        key, stats = paladins.parse_player_stats_from_row(row_el, "scoreboard")
        self.assertIsNone(key)
        self.assertIsNone(stats)

    def test_missing_name_or_champ_img(self):
        # Falta la imagen del campeón
        html = """
        <div class="row match-table__row">
            <div class="row__player">
                <a class="row__player__name" href="/profile/12345-Jules">Jules</a>
            </div>
        </div>
        """
        soup = BeautifulSoup(html, 'html.parser')
        row_el = soup.find('div', class_='match-table__row')
        key, stats = paladins.parse_player_stats_from_row(row_el, "scoreboard")
        self.assertIsNone(key)
        self.assertIsNone(stats)

    def test_scoreboard_success(self):
        html = """
        <div class="row match-table__row">
            <div class="row__player">
                <a class="row__player__name" href="/profile/12345-Jules">Jules</a>
                <img class="row__player__img" alt="Androxus" src="test.jpg">
            </div>
            <div class="row__item">50</div>
            <div class="row__item">10 / 2 / 15</div>
            <div class="row__item">1,500</div>
            <div class="row__item">100</div>
            <div class="row__item">50,000</div>
            <div class="row__item">20,000</div>
            <div class="row__item">5,000</div>
        </div>
        """
        soup = BeautifulSoup(html, 'html.parser')
        row_el = soup.find('div', class_='match-table__row')

        key, stats = paladins.parse_player_stats_from_row(row_el, "scoreboard")

        self.assertEqual(key, "12345")
        self.assertEqual(stats["Level"], 50)
        self.assertEqual(stats["Kills"], 10)
        self.assertEqual(stats["Deaths"], 2)
        self.assertEqual(stats["Assists"], 15)
        self.assertEqual(stats["KDA"], 12.5) # (10+15)/2
        self.assertEqual(stats["Credits"], 1500)
        self.assertEqual(stats["CPM"], 100)
        self.assertEqual(stats["DamageDealt"], 50000)
        self.assertEqual(stats["DamageTaken"], 20000)
        self.assertEqual(stats["Shielding"], 5000)
        self.assertEqual(stats["Champion"], "Androxus")
        self.assertEqual(stats["PlayerName"], "Jules")
        self.assertEqual(stats["PlayerID"], "12345")

    def test_scoreboard_insufficient_items(self):
        html = """
        <div class="row match-table__row">
            <div class="row__player">
                <a class="row__player__name" href="/profile/12345-Jules">Jules</a>
                <img class="row__player__img" alt="Androxus" src="test.jpg">
            </div>
            <div class="row__item">50</div>
            <div class="row__item">10 / 2 / 15</div>
        </div>
        """
        soup = BeautifulSoup(html, 'html.parser')
        row_el = soup.find('div', class_='match-table__row')

        key, stats = paladins.parse_player_stats_from_row(row_el, "scoreboard")
        self.assertIsNone(key)
        self.assertIsNone(stats)

    def test_performance_success(self):
        html = """
        <div class="row match-table__row">
            <div class="row__player">
                <a class="row__player__name" href="/profile/12345-Jules">Jules</a>
                <img class="row__player__img" alt="Androxus" src="test.jpg">
            </div>
            <div class="row__item">0</div>
            <div class="row__item">0</div>
            <div class="row__item">120,000</div>
        </div>
        """
        soup = BeautifulSoup(html, 'html.parser')
        row_el = soup.find('div', class_='match-table__row')

        key, stats = paladins.parse_player_stats_from_row(row_el, "performance")

        self.assertEqual(key, "12345")
        self.assertEqual(stats["Healing"], 120000)

    def test_kda_malformed(self):
        html = """
        <div class="row match-table__row">
            <div class="row__player">
                <a class="row__player__name" href="/profile/12345-Jules">Jules</a>
                <img class="row__player__img" alt="Androxus" src="test.jpg">
            </div>
            <div class="row__item">50</div>
            <div class="row__item">10 / N/A / 15</div>
            <div class="row__item">1,500</div>
            <div class="row__item">100</div>
            <div class="row__item">50,000</div>
            <div class="row__item">20,000</div>
            <div class="row__item">5,000</div>
        </div>
        """
        soup = BeautifulSoup(html, 'html.parser')
        row_el = soup.find('div', class_='match-table__row')

        key, stats = paladins.parse_player_stats_from_row(row_el, "scoreboard")

        self.assertEqual(key, "12345")
        self.assertNotIn("Kills", stats)
        self.assertNotIn("Deaths", stats)
        self.assertNotIn("Assists", stats)
        self.assertNotIn("KDA", stats)

    def test_kda_zero_deaths(self):
        html = """
        <div class="row match-table__row">
            <div class="row__player">
                <a class="row__player__name" href="/profile/12345-Jules">Jules</a>
                <img class="row__player__img" alt="Androxus" src="test.jpg">
            </div>
            <div class="row__item">50</div>
            <div class="row__item">10 / 0 / 15</div>
            <div class="row__item">1,500</div>
            <div class="row__item">100</div>
            <div class="row__item">50,000</div>
            <div class="row__item">20,000</div>
            <div class="row__item">5,000</div>
        </div>
        """
        soup = BeautifulSoup(html, 'html.parser')
        row_el = soup.find('div', class_='match-table__row')

        key, stats = paladins.parse_player_stats_from_row(row_el, "scoreboard")

        self.assertEqual(stats["Deaths"], 0)
        self.assertEqual(stats["KDA"], 25.0) # (10+15)/max(0, 1) = 25 / 1 = 25.0

    def test_no_player_id(self):
        html = """
        <div class="row match-table__row">
            <div class="row__player">
                <a class="row__player__name">HiddenPlayer</a>
                <img class="row__player__img" alt="Androxus" src="test.jpg">
            </div>
            <div class="row__item">50</div>
            <div class="row__item">0 / 0 / 0</div>
            <div class="row__item">0</div>
            <div class="row__item">0</div>
            <div class="row__item">0</div>
            <div class="row__item">0</div>
            <div class="row__item">0</div>
        </div>
        """
        soup = BeautifulSoup(html, 'html.parser')
        row_el = soup.find('div', class_='match-table__row')

        key, stats = paladins.parse_player_stats_from_row(row_el, "scoreboard")

        self.assertEqual(key, "hiddenplayer")
        self.assertEqual(stats["PlayerID"], "NO_ID")
        self.assertEqual(stats["PlayerName"], "HiddenPlayer")

if __name__ == '__main__':
    unittest.main()
