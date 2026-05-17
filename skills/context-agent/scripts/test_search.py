import unittest
import sqlite3
import os
from pathlib import Path
import sys

# Add current directory to sys.path to import search
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import search
import config

TEST_DB = Path("test_context.db")

class TestSearchIndexing(unittest.TestCase):
    def setUp(self):
        # Override DB_PATH for testing
        self.original_db_path = config.DB_PATH
        config.DB_PATH = TEST_DB
        if TEST_DB.exists():
            TEST_DB.unlink()
        search.init_search_db()

    def tearDown(self):
        config.DB_PATH = self.original_db_path
        if TEST_DB.exists():
            TEST_DB.unlink()

    def test_index_and_search(self):
        sections = {
            "topics": "Discussing performance optimization",
            "decisions": "Use executemany for database inserts",
            "empty": "   "
        }
        search.index_session(1, "2023-10-27", sections)

        results = search.search("performance")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].session_number, 1)
        self.assertEqual(results[0].section, "topics")

        results = search.search("executemany")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].section, "decisions")

        # Test that empty section was not indexed
        results = search.search("empty")
        self.assertEqual(len(results), 0)

    def test_reindex_overwrites(self):
        sections_v1 = {"content": "Version 1 content"}
        search.index_session(1, "2023-10-27", sections_v1)

        sections_v2 = {"content": "Version 2 updated"}
        search.index_session(1, "2023-10-27", sections_v2)

        results = search.search("Version")
        self.assertEqual(len(results), 1)
        # SQLite snippet might wrap the search term in delimiters
        self.assertTrue("Version 2" in results[0].snippet or ">>>Version<<< 2" in results[0].snippet)
        self.assertNotIn("Version 1", results[0].snippet)

if __name__ == "__main__":
    unittest.main()
