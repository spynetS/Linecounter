from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CLI = Path(__file__).resolve().parent / "src" / "main.py"


class TestStartingPath(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "outside.py").write_text("outside\n")
        project = self.root / "some.project"
        project.mkdir()
        (project / "inside.py").write_text("one\ntwo\n")
        (project / "more.js").write_text("three\n")

    def total(self, *args):
        return subprocess.check_output(
            [sys.executable, str(CLI), *args], cwd=self.root, text=True
        ).strip()

    def test_path_after_options_and_command(self):
        self.assertEqual(self.total("-ex", "py", "-t", "some.project"), "total: 2")

    def test_file_after_all_extensions(self):
        self.assertEqual(self.total("-t", "-a", "outside.py"), "total: 1")

    def test_extension_list_is_not_a_path(self):
        self.assertEqual(self.total("-t", "-ex", "py", "js"), "total: 4")

    def test_path_after_extension_list(self):
        self.assertEqual(self.total("-t", "-ex", "py", "--", "some.project"), "total: 2")

    def test_explicit_starting_paths(self):
        (self.root / "another").mkdir()
        (self.root / "another" / "also.py").write_text("four\n")
        self.assertEqual(self.total("-t", "-p", "some.project", "another"), "total: 4")
