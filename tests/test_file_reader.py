import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.fileReader import File


class FileCountTests(unittest.TestCase):
    def counts(self, text):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "example.py"
            path.write_text(text, encoding="utf-8")
            result = File(str(path))
            return result.lines, result.comments, result.empty

    def test_whitespace_only_lines(self):
        self.assertEqual(self.counts("\n   \n\t \t\n \t"), (0, 0, 4))

    def test_indented_comments_and_trailing_comments(self):
        for marker in ("#", "//", "--"):
            with self.subTest(marker=marker):
                text = f"{marker} first\n  \t{marker} second\n  x = 1  {marker} third\n"
                self.assertEqual(self.counts(text), (1, 2, 0))
