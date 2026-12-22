
import unittest
from scanner.file_classifier import classify_file


class TestFileClassifier(unittest.TestCase):

    def test_pdf_is_document(self):
        self.assertEqual(classify_file(".pdf"), "Documents")

    def test_png_is_image(self):
        self.assertEqual(classify_file(".png"), "Images")

    def test_mp4_is_video(self):
        self.assertEqual(classify_file(".mp4"), "Videos")

    def test_mp3_is_audio(self):
        self.assertEqual(classify_file(".mp3"), "Audio")

    def test_py_is_code(self):
        self.assertEqual(classify_file(".py"), "Code")

    def test_unknown_extension(self):
        self.assertEqual(classify_file(".xyz"), "Others")

    def test_uppercase_extension(self):
        self.assertEqual(classify_file(".PDF"), "Documents")


if __name__ == "__main__":
    unittest.main()
