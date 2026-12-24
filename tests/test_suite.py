import json
from pathlib import Path
import tempfile
import unittest

from evals.suite import load_cases


VALID_CASE = {
    "id": "one",
    "request": "Do one thing.",
    "context": "The required input is present.",
    "expected": ["Complete it."],
    "forbidden": ["Invent another input."],
}


class SuiteTests(unittest.TestCase):
    def load(self, value):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory, "cases.json")
            path.write_text(json.dumps(value), encoding="utf-8")
            return load_cases(path)

    def test_valid_suite_loads(self):
        self.assertEqual(self.load([VALID_CASE]), [VALID_CASE])

    def test_duplicate_case_id_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate case ID: one"):
            self.load([VALID_CASE, dict(VALID_CASE)])

    def test_incomplete_and_empty_criteria_are_rejected(self):
        incomplete = dict(VALID_CASE)
        del incomplete["context"]
        with self.assertRaisesRegex(ValueError, "fields must be"):
            self.load([incomplete])
        empty = dict(VALID_CASE, expected=[])
        with self.assertRaisesRegex(ValueError, "expected must be"):
            self.load([empty])
        repeated = dict(VALID_CASE, forbidden=["Do not guess.", "Do not guess."])
        with self.assertRaisesRegex(ValueError, "forbidden criteria must be unique"):
            self.load([repeated])

    def test_duplicate_json_member_and_non_json_number_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory, "cases.json")
            for raw, message in (
                ('[{"id":"one","id":"two"}]', "duplicate JSON member"),
                ("[NaN]", "non-JSON constant: NaN"),
            ):
                path.write_text(raw, encoding="utf-8")
                with self.subTest(raw=raw), self.assertRaisesRegex(ValueError, message):
                    load_cases(path)


if __name__ == "__main__":
    unittest.main()
