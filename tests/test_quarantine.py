
import unittest
import tempfile
from pathlib import Path

from duplicates.quarantine import (
    quarantine_duplicates,
    restore_duplicates
)


class TestQuarantine(unittest.TestCase):

    def setUp(self):
        self.temp_directory = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_directory.name)

        self.file1 = self.folder / "original.txt"
        self.file2 = self.folder / "duplicate.txt"

        self.file1.write_text("Same content", encoding="utf-8")
        self.file2.write_text("Same content", encoding="utf-8")

        self.duplicate_groups = [
            {
                "hash": "sample_hash",
                "files": [
                    {"path": str(self.file1)},
                    {"path": str(self.file2)}
                ]
            }
        ]

    def tearDown(self):
        self.temp_directory.cleanup()

    def test_quarantine_duplicates(self):
        count, errors, history = quarantine_duplicates(
            self.duplicate_groups,
            str(self.folder)
        )

        quarantine_folder = self.folder / "Deleted_Duplicates"

        self.assertEqual(count, 1)
        self.assertEqual(errors, [])
        self.assertTrue(self.file1.exists())
        self.assertFalse(self.file2.exists())
        self.assertTrue(quarantine_folder.exists())

    def test_restore_duplicates(self):
        count, errors, history = quarantine_duplicates(
            self.duplicate_groups,
            str(self.folder)
        )

        restored_count, restore_errors, remaining_history = restore_duplicates(
            history
        )

        self.assertEqual(restored_count, 1)
        self.assertEqual(restore_errors, [])
        self.assertEqual(remaining_history, [])
        self.assertTrue(self.file1.exists())
        self.assertTrue(self.file2.exists())


if __name__ == "__main__":
    unittest.main()
