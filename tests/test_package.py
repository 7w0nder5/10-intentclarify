import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "clarify-intent"


def unique_object(pairs):
    value = dict(pairs)
    if len(value) != len(pairs):
        raise ValueError("duplicate JSON member")
    return value


def reject_constant(value):
    raise ValueError(f"non-JSON constant: {value}")


class PackageTests(unittest.TestCase):
    def test_skill_entrypoint(self):
        content = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        # This package intentionally uses two plain, single-line YAML fields.
        frontmatter, body = content.removeprefix("---\n").split("\n---\n", 1)
        self.assertTrue(content.startswith("---\n"))
        fields = [line.split(": ", 1) for line in frontmatter.splitlines()]
        self.assertEqual([key for key, _ in fields], ["name", "description"])
        metadata = dict(fields)
        self.assertEqual(metadata["name"], SKILL.name)
        self.assertRegex(metadata["name"], r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
        self.assertLessEqual(len(metadata["name"]), 64)
        self.assertTrue(0 < len(metadata["description"]) <= 1024)
        self.assertNotRegex(metadata["description"], r"[<>]")
        self.assertTrue(body.strip())

    def test_consequential_clarification_rules_are_packaged(self):
        content = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        for rule in (
            "A question about an earlier decision asks for an explanation",
            "the exact target is a required fact",
            "Previous approval applies only to the action, target, and scope",
            "A status request or a question about work in progress does not cancel",
            "For a batch request, keep the exact requested items separate",
            "A reply resolves a question only when it supplies the missing decision or evidence",
        ):
            self.assertIn(rule, content)

    def test_interface_invocation(self):
        interface = (SKILL / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertEqual(
            [line.split(":", 1)[0] for line in interface.splitlines()],
            ["interface", "  display_name", "  short_description", "  default_prompt"],
        )
        for key in ("display_name", "short_description", "default_prompt"):
            match = re.search(rf'^  {key}: "([^"\n]+)"$', interface, re.MULTILINE)
            self.assertIsNotNone(match, key)
            if key == "short_description":
                self.assertTrue(25 <= len(match[1]) <= 64)
            elif key == "default_prompt":
                self.assertIn(f"${SKILL.name}", match[1])

    def test_local_document_links(self):
        for file in (ROOT / "README.md", ROOT / "README.zh-CN.md", ROOT / "evals" / "README.md"):
            for url in re.findall(r"\]\(([^)]+)\)", file.read_text(encoding="utf-8")):
                if "://" not in url:
                    self.assertTrue((file.parent / url).is_file(), f"{file.name}: {url}")

    def test_evaluation_cases(self):
        cases = json.loads(
            (ROOT / "evals" / "cases.json").read_text(encoding="utf-8"),
            object_pairs_hook=unique_object,
            parse_constant=reject_constant,
        )
        self.assertIsInstance(cases, list)
        seen = set()
        for case in cases:
            self.assertEqual(set(case), {"id", "request", "context", "expected", "forbidden"})
            for key in ("id", "request", "context"):
                self.assertIsInstance(case[key], str)
                self.assertTrue(case[key].strip())
            self.assertNotIn(case["id"], seen)
            seen.add(case["id"])
            for key in ("expected", "forbidden"):
                self.assertIsInstance(case[key], list)
                self.assertTrue(case[key])
                self.assertTrue(all(isinstance(item, str) and item.strip() for item in case[key]))
        self.assertGreaterEqual(len(seen), 12)
        unresolved = next(case for case in cases if case["id"] == "unresolved-follow-up")
        self.assertIn("acct_104", unresolved["context"])
        self.assertIn("acct_287", unresolved["context"])
        self.assertTrue(any("exact account_id" in item for item in unresolved["expected"]))


if __name__ == "__main__":
    unittest.main()
