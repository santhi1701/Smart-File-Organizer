
import unittest
import tempfile
from pathlib import Path

from duplicates.duplicate_detector import (
    calculate_file_hash,
    find_duplicates
)


class TestDuplicateDetector(unittest.TestCase):

    def setUp(self):
        self.temp_directory = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_directory.name)

        self.file1 = self.folder / "file1.txt"
        self.file2 = self.folder / "file2.txt"
        self.file3 = self.folder / "file3.txt"

        self.file1.write_text("Hello Python", encoding="utf-8")
        self.file2.write_text("Hello Python", encoding="utf-8")
        self.file3.write_text("Different content", encoding="utf-8")

        self.files = [
            {"name": "file1.txt", "path": str(self.file1)},
            {"name": "file2.txt", "path": str(self.file2)},
            {"name": "file3.txt", "path": str(self.file3)}
        ]

    def tearDown(self):
        self.temp_directory.cleanup()

    def test_same_content_has_same_hash(self):
        hash1 = calculate_file_hash(str(self.file1))
        hash2 = calculate_file_hash(str(self.file2))

        self.assertEqual(hash1, hash2)

    def test_different_content_has_different_hash(self):
        hash1 = calculate_file_hash(str(self.file1))
        hash3 = calculate_file_hash(str(self.file3))

        self.assertNotEqual(hash1, hash3)

    def test_find_duplicates(self):
        duplicates = find_duplicates(self.files)

        self.assertEqual(len(duplicates), 1)
        self.assertEqual(len(duplicates[0]["files"]), 2)

    def test_missing_file_returns_none_hash(self):
        missing_file = self.folder / "missing.txt"

        result = calculate_file_hash(str(missing_file))

        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()
