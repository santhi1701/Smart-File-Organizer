
import unittest
import tempfile
import json
from pathlib import Path
from unittest.mock import patch

from database import database_manager


class TestDatabase(unittest.TestCase):

    def setUp(self):
        self.temp_directory = tempfile.TemporaryDirectory()

        self.database_path = (
            Path(self.temp_directory.name) / "test_history.db"
        )

        self.db_patcher = patch.object(
            database_manager,
            "DATABASE_PATH",
            self.database_path
        )

        self.db_patcher.start()
        database_manager.initialize_database()

    def tearDown(self):
        self.db_patcher.stop()
        self.temp_directory.cleanup()

    def test_database_initialization(self):
        self.assertTrue(self.database_path.exists())

    def test_save_scan_history(self):
        database_manager.save_scan_history(
            "C:/TestFolder",
            10,
            3,
            2,
            {"Documents": 5, "Images": 5}
        )

        records = database_manager.get_scan_history()

        self.assertEqual(len(records), 1)
        self.assertEqual(records[0][1], "C:/TestFolder")
        self.assertEqual(records[0][3], 10)
        self.assertEqual(records[0][4], 3)
        self.assertEqual(records[0][5], 2)

        categories = json.loads(records[0][6])
        self.assertEqual(categories["Documents"], 5)


if __name__ == "__main__":
    unittest.main()
