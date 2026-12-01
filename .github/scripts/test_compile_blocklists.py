import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from compile_blocklists import compile_one, next_version


class CompilerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.output = Path(self.temp.name) / "list.txt"
        self.config = self.output.parent / "compile-config.json"
        self.config.write_text(json.dumps({"version": "1.42", "sources": []}))
        self.output.write_text("! Version: 1.42\n! Last modified: old\n||old.example^\n")

    def fake_compile(self, rule):
        def run(args, **kwargs):
            config = json.loads(Path(args[2]).read_text())
            Path(args[4]).write_text(f"! Version: {config['version']}\n! Last modified: new\n{rule}\n")
        return run

    def test_changed(self):
        with patch("compile_blocklists.subprocess.run", side_effect=self.fake_compile("||new.example^")) as call:
            self.assertEqual(compile_one(self.output), "Updated to 1.43")
        self.assertEqual(call.call_count, 1)
        self.assertEqual(json.loads(self.config.read_text())["version"], "1.43")
        self.assertIn("||new.example^", self.output.read_text())

    def test_unchanged(self):
        original = (self.config.read_bytes(), self.output.read_bytes())
        with patch("compile_blocklists.subprocess.run", side_effect=self.fake_compile("||old.example^")):
            self.assertEqual(compile_one(self.output), "Unchanged (1.42)")
        self.assertEqual(original, (self.config.read_bytes(), self.output.read_bytes()))

    def test_failure_retains_previous(self):
        original = (self.config.read_bytes(), self.output.read_bytes())
        with patch("compile_blocklists.subprocess.run", side_effect=subprocess.CalledProcessError(1, "compiler")) as call, patch("compile_blocklists.time.sleep"):
            with self.assertRaises(subprocess.CalledProcessError):
                compile_one(self.output)
        self.assertEqual(call.call_count, 2)
        self.assertEqual(original, (self.config.read_bytes(), self.output.read_bytes()))

    def test_empty_output_rejected(self):
        original = (self.config.read_bytes(), self.output.read_bytes())
        with patch("compile_blocklists.subprocess.run", side_effect=self.fake_compile("! no rules")), patch("compile_blocklists.time.sleep"):
            with self.assertRaises(ValueError):
                compile_one(self.output)
        self.assertEqual(original, (self.config.read_bytes(), self.output.read_bytes()))

    def test_missing_output_rebuilt(self):
        self.output.unlink()
        with patch("compile_blocklists.subprocess.run", side_effect=self.fake_compile("||new.example^")):
            self.assertEqual(compile_one(self.output), "Updated to 1.43")
        self.assertTrue(self.output.exists())

    def test_version(self):
        self.assertEqual(next_version("2.15"), "2.16")
        self.assertEqual(next_version("1.2.3"), "1.2.4")
        self.assertEqual(next_version("auto"), "1.1")


if __name__ == "__main__":
    unittest.main()
