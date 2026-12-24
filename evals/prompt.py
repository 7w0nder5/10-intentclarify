"""Print one evaluation input without revealing its grading rubric."""

import argparse
import json
import sys

if __package__:
    from .suite import load_cases
else:
    from suite import load_cases


def main():
    try:
        cases = load_cases()
    except (OSError, ValueError, RecursionError) as exc:
        print(f"prompt: {exc}", file=sys.stderr)
        return 2
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=[case["id"] for case in cases])
    args = parser.parse_args()
    case = next(item for item in cases if item["id"] == args.case)
    prompt = {key: case[key] for key in ("request", "context")}
    sys.stdout.buffer.write((json.dumps(prompt, ensure_ascii=False) + "\n").encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
