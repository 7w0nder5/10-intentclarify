from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest


EVALS = Path(__file__).resolve().parents[1] / "evals"


class PromptTests(unittest.TestCase):
    def run_case(self, name):
        with tempfile.TemporaryDirectory() as directory:
            return subprocess.run(
                [sys.executable, "-B", str(EVALS / "prompt.py"), name],
                cwd=directory,
                capture_output=True,
            )

    def test_prints_only_the_two_input_fields_from_any_directory(self):
        cases = json.loads((EVALS / "cases.json").read_text(encoding="utf-8"))
        for case in cases:
            with self.subTest(case=case["id"]):
                result = self.run_case(case["id"])
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout.decode("utf-8")), {
                    "request": case["request"],
                    "context": case["context"],
                })

    def test_partial_name_prints_no_prompt(self):
        result = self.run_case("clear")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b"")
