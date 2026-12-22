
import unittest
import tempfile
import csv
from pathlib import Path

from reports.csv_report import export_scan_report


class TestCSVReport(unittest.TestCase):

    def setUp(self):
        self.temp_directory = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_directory.name)

        self.files = [
            {
                "name": "resume.pdf",
                "path": "C:/Test/resume.pdf",
                "extension": ".pdf",
                "category": "Documents",
                "size": 2048
            },
            {
                "name": "photo.png",
                "path": "C:/Test/photo.png",
                "extension": ".png",
                "category": "Images",
                "size": 1024
            }
        ]

    def tearDown(self):
        self.temp_directory.cleanup()

    def test_export_csv_report(self):
        report_path, error = export_scan_report(
            self.files,
            str(self.folder)
        )

        self.assertIsNone(error)
        self.assertTrue(Path(report_path).exists())

        with open(report_path, "r", encoding="utf-8-sig") as file:
            rows = list(csv.DictReader(file))

        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["File Name"], "resume.pdf")
        self.assertEqual(rows[0]["Category"], "Documents")

    def test_empty_file_list(self):
        report_path, error = export_scan_report(
            [],
            str(self.folder)
        )

        self.assertIsNone(report_path)
        self.assertEqual(error, "No scanned files available.")


if __name__ == "__main__":
    unittest.main()
