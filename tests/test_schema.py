"""Unit tests for database schema creation.

Run with: .venv/bin/python -m unittest discover tests
"""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent.parent))

import nowplaying_multi
import spotify_nowplaying

# Every column either logger reads or writes
EXPECTED_COLUMNS = {
    "ts", "device_name", "address", "device_model", "state", "app", "title",
    "artist", "album", "series_name", "season", "episode", "media_type",
    "position", "duration", "user_name",
}


def columns(con):
    return {row[1] for row in con.execute("PRAGMA table_info('now_playing')").fetchall()}


class InitDuckdbTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "test.duckdb"
        self.addCleanup(self.tmp.cleanup)

    def init(self, module):
        with mock.patch.object(module, "DB_PATH", self.db_path):
            return module.init_duckdb()

    def test_fresh_database_has_all_columns(self):
        for module in (nowplaying_multi, spotify_nowplaying):
            with self.subTest(module=module.__name__):
                self.db_path.unlink(missing_ok=True)
                con = self.init(module)
                self.addCleanup(con.close)
                self.assertEqual(columns(con), EXPECTED_COLUMNS)
                con.close()

    def test_init_is_idempotent_and_keeps_rows(self):
        con = self.init(nowplaying_multi)
        con.execute("INSERT INTO now_playing (device_name, user_name) VALUES ('x', 'Ted')")
        con.close()
        con = self.init(spotify_nowplaying)
        self.addCleanup(con.close)
        self.assertEqual(
            con.execute("SELECT device_name, user_name FROM now_playing").fetchall(),
            [("x", "Ted")],
        )
        self.assertEqual(columns(con), EXPECTED_COLUMNS)


if __name__ == "__main__":
    unittest.main()
