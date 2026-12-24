"""Record observable actions from manual sessions and check a review sheet."""

import argparse
import json
from pathlib import Path
import sys

if __package__:
    from .suite import load_cases, unique_object
else:
    from suite import load_cases, unique_object


def template(case_ids=None):
    cases = load_cases()
    if case_ids is not None:
        if len(case_ids) != len(set(case_ids)):
            raise ValueError("case IDs must be unique")
        by_id = {case["id"]: case for case in cases}
        for case_id in case_ids:
            if case_id not in by_id:
                raise ValueError(f"unknown case ID: {case_id}")
        cases = [by_id[case_id] for case_id in case_ids]
    return {case["id"]: {
        "request": case["request"],
        "context": case["context"],
        "expected": dict.fromkeys(case["expected"]),
        "forbidden": dict.fromkeys(case["forbidden"]),
    } for case in cases}


def summarize(sheet, rubric):
    if type(sheet) is not dict or sheet.keys() != rubric.keys():
        raise ValueError("case IDs differ from the current suite")
    results = {"fail": [], "unverified": [], "pass": []}
    for key, case in rubric.items():
        row = sheet[key]
        if type(row) is not dict or row.keys() != case.keys() or any(
            row[k] != case[k] for k in ("request", "context")
        ):
            raise ValueError(f"{key}: stale case or missing fields")
        verdict = "pass"
        for group in ("expected", "forbidden"):
            answers = row[group]
            if type(answers) is not dict or answers.keys() != case[group].keys():
                raise ValueError(f"{key}: check {group} criteria")
            for observed in answers.values():
                if observed is None:
                    if verdict == "pass":
                        verdict = "unverified"
                elif type(observed) is not bool:
                    raise ValueError(f"{key}: use true, false or null")
                elif observed != (group == "expected"):
                    verdict = "fail"
        results[verdict].append(key)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--template", type=Path, help="create a new reviewer-only JSON sheet")
    mode.add_argument("--check", type=Path, help="check a completed or partial sheet")
    parser.add_argument("--case", dest="cases", action="append",
                        help="limit the sheet to this exact case ID; repeat to select several")
    args = parser.parse_args()
    try:
        rubric = template(args.cases)
        if args.template is not None:
            with args.template.open("x", encoding="utf-8") as out:
                json.dump(rubric, out, ensure_ascii=False, indent=2)
                out.write("\n")
            return 0
        sheet = json.loads(args.check.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
        results = summarize(sheet, rubric)
    except (OSError, ValueError, RecursionError) as exc:
        print(f"review: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(results, ensure_ascii=True))
    if results["fail"]:
        return 1
    return 2 if results["unverified"] else 0


if __name__ == "__main__":
    sys.exit(main())
