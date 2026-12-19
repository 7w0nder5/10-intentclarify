"""Print one evaluation input without revealing its grading rubric."""

import argparse
import json
from pathlib import Path
import sys


def main():
    cases = json.loads(Path(__file__).with_name("cases.json").read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=[case["id"] for case in cases])
    args = parser.parse_args()
    case = next(item for item in cases if item["id"] == args.case)
    prompt = {key: case[key] for key in ("request", "context")}
    sys.stdout.buffer.write((json.dumps(prompt, ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
