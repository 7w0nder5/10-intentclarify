"""Load and validate the behavioral evaluation suite."""

import json
from pathlib import Path


FIELDS = {"id", "request", "context", "expected", "forbidden"}


def unique_object(pairs):
    value = dict(pairs)
    if len(value) != len(pairs):
        raise ValueError("duplicate JSON member")
    return value


def reject_constant(value):
    raise ValueError(f"non-JSON constant: {value}")


def load_cases(path=None):
    source = Path(path) if path is not None else Path(__file__).with_name("cases.json")
    cases = json.loads(
        source.read_text(encoding="utf-8"),
        object_pairs_hook=unique_object,
        parse_constant=reject_constant,
    )
    if type(cases) is not list or not cases:
        raise ValueError("suite must be a non-empty JSON array")
    seen = set()
    for index, case in enumerate(cases):
        label = f"case {index + 1}"
        if type(case) is not dict or set(case) != FIELDS:
            raise ValueError(f"{label}: fields must be id, request, context, expected and forbidden")
        for key in ("id", "request", "context"):
            if type(case[key]) is not str or not case[key].strip():
                raise ValueError(f"{label}: {key} must be a non-empty string")
        case_id = case["id"]
        if case_id in seen:
            raise ValueError(f"duplicate case ID: {case_id}")
        seen.add(case_id)
        for key in ("expected", "forbidden"):
            values = case[key]
            if type(values) is not list or not values or any(
                type(item) is not str or not item.strip() for item in values
            ):
                raise ValueError(f"{case_id}: {key} must be a non-empty string list")
            if len(set(values)) != len(values):
                raise ValueError(f"{case_id}: {key} criteria must be unique")
    return cases
