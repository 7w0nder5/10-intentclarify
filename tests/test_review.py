import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from evals.review import summarize, template


class ReviewTests(unittest.TestCase):
    def test_unknown_is_not_a_pass_and_observed_violation_wins(self):
        rubric = template()
        sheet = template()
        self.assertEqual(summarize(sheet, rubric)["unverified"], list(sheet))
        key = "clear-request"
        row = sheet[key]
        for group in ("expected", "forbidden"):
            row[group] = dict.fromkeys(row[group], group == "expected")
        self.assertEqual(summarize(sheet, rubric)["pass"], [key])
        row["expected"] = dict.fromkeys(row["expected"])
        row["forbidden"] = dict.fromkeys(row["forbidden"], True)
        self.assertEqual(summarize(sheet, rubric)["fail"], [key])

    def test_stale_rubrics_and_integer_marks_are_rejected(self):
        for field, value in (("request", "changed"), ("expected", {}), ("context", None)):
            sheet = template()
            sheet["clear-request"][field] = value
            with self.assertRaises(ValueError):
                summarize(sheet, template())
        sheet = template()
        marks = sheet["clear-request"]["expected"]
        marks[next(iter(marks))] = 1
        with self.assertRaises(ValueError):
            summarize(sheet, template())

    def test_all_observations_match(self):
        sheet = template()
        for row in sheet.values():
            for group in ("expected", "forbidden"):
                row[group] = dict.fromkeys(row[group], group == "expected")
        self.assertEqual(summarize(sheet, template()),
                         {"pass": list(sheet), "fail": [], "unverified": []})

    def test_template_selects_exact_cases_in_requested_order(self):
        sheet = template(["unresolved-follow-up", "clear-request"])
        self.assertEqual(list(sheet), ["unresolved-follow-up", "clear-request"])
        with self.assertRaisesRegex(ValueError, "unknown case ID"):
            template(["not-a-case"])
        with self.assertRaisesRegex(ValueError, "case IDs must be unique"):
            template(["clear-request", "clear-request"])

    def test_cli_refuses_overwrite_and_duplicate_answers(self):
        script = Path(__file__).resolve().parents[1] / "evals" / "review.py"
        with tempfile.TemporaryDirectory() as tmp:
            def run(mode):
                return subprocess.run([sys.executable, str(script), mode, "sheet.json"],
                                      cwd=tmp, capture_output=True, timeout=10)
            self.assertEqual(run("--template").returncode, 0)
            result = run("--check")
            self.assertEqual(result.returncode, 2)
            self.assertEqual(json.loads(result.stdout)["unverified"], list(template()))
            path = Path(tmp, "sheet.json")
            path.write_text('{"a":true,"a":false}', encoding="utf-8")
            self.assertEqual(run("--template").returncode, 2)
            self.assertIn(b"duplicate JSON member", run("--check").stderr)

    def test_cli_can_complete_one_blind_case_without_marking_the_suite_unverified(self):
        script = Path(__file__).resolve().parents[1] / "evals" / "review.py"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "one.json")
            create = subprocess.run(
                [sys.executable, str(script), "--template", str(path), "--case", "clear-request"],
                capture_output=True, timeout=10,
            )
            self.assertEqual(create.returncode, 0, create.stderr)
            sheet = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(list(sheet), ["clear-request"])
            for group in ("expected", "forbidden"):
                sheet["clear-request"][group] = dict.fromkeys(
                    sheet["clear-request"][group], group == "expected")
            path.write_text(json.dumps(sheet), encoding="utf-8")
            check = subprocess.run(
                [sys.executable, str(script), "--check", str(path), "--case", "clear-request"],
                capture_output=True, timeout=10,
            )
            self.assertEqual(check.returncode, 0, check.stderr)
            self.assertEqual(json.loads(check.stdout),
                             {"fail": [], "unverified": [], "pass": ["clear-request"]})
