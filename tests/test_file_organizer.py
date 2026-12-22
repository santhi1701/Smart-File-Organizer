
import unittest
import tempfile
from pathlib import Path

from organizer.file_organizer import (
    organize_files,
    undo_organization
)


class TestFileOrganizer(unittest.TestCase):

    def setUp(self):
        self.temp_directory = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_directory.name)

        self.file1 = self.folder / "resume.pdf"
        self.file2 = self.folder / "notes.txt"

        self.file1.write_text("Resume content", encoding="utf-8")
        self.file2.write_text("Notes content", encoding="utf-8")

        self.files = [
            {
                "name": "resume.pdf",
                "path": str(self.file1),
                "category": "Documents"
            },
            {
                "name": "notes.txt",
                "path": str(self.file2),
                "category": "Documents"
            }
        ]

    def tearDown(self):
        self.temp_directory.cleanup()

    def test_organize_files(self):
        count, errors, history = organize_files(
            self.files,
            str(self.folder)
        )

        documents_folder = self.folder / "Documents"

        self.assertEqual(count, 2)
        self.assertEqual(errors, [])
        self.assertTrue(documents_folder.exists())
        self.assertTrue((documents_folder / "resume.pdf").exists())
        self.assertTrue((documents_folder / "notes.txt").exists())

    def test_undo_organization(self):
        count, errors, history = organize_files(
            self.files,
            str(self.folder)
        )

        restored_count, undo_errors, remaining_history = undo_organization(
            history
        )

        self.assertEqual(restored_count, 2)
        self.assertEqual(undo_errors, [])
        self.assertEqual(remaining_history, [])
        self.assertTrue(self.file1.exists())
        self.assertTrue(self.file2.exists())


if __name__ == "__main__":
    unittest.main()
