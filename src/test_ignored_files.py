import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

if __package__:
    from . import fileReader
else:
    import fileReader

MAIN = Path(__file__).resolve().with_name("main.py")


class IgnoredFilesTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        for name, lines in [
            ("build.sh", 1),
            ("skip me.py", 2),
            ("src/same.py", 3),
            ("other/same.py", 4),
        ]:
            path = self.root / name
            path.parent.mkdir(exist_ok=True)
            path.write_text("line\n" * lines, encoding="utf-8")

    def run_cli(self, *args):
        return subprocess.check_output(
            [sys.executable, "-B", str(MAIN), *args], cwd=self.root, text=True
        )

    def test_default_scan(self):
        self.assertEqual(self.run_cli("-t"), "total: 10\n")

    def test_multiple_paths_before_another_option(self):
        output = self.run_cli(
            "-if", "skip me.py", "./src/same.py", "-ex", "py", "-l", "-t"
        )
        self.assertNotIn("skip me.py", output)
        self.assertNotIn("src/same.py", output)
        self.assertIn("other/same.py", output)
        self.assertIn("total: 4\n", output)

    def test_absolute_path_across_search_roots(self):
        ignored = str(self.root / "other" / "same.py")
        output = self.run_cli("-p", "src", "other", "-if", ignored, "-t")
        self.assertEqual(output, "total: 3\n")

    def test_repeated_flags_and_parent_segments(self):
        output = self.run_cli("-if", "src/../skip me.py", "-if", "build.sh", "-t")
        self.assertEqual(output, "total: 7\n")

    def test_direct_file_arguments(self):
        output = self.run_cli(
            "-p", "src/same.py", "other/same.py", "-if", "src/same.py", "-t"
        )
        self.assertEqual(output, "total: 4\n")

    def test_ignored_files_are_never_opened(self):
        reader = fileReader.Reader()
        path = str(self.root / "src" / "same.py")
        reader.paths = [path, str(self.root / "src")]
        reader.setIgnoreFiles([path])
        with patch.object(fileReader, "File") as file:
            self.assertEqual(reader.readFolders(), [])
            file.assert_not_called()


if __name__ == "__main__":
    unittest.main()
