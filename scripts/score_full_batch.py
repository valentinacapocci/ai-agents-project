"""Reproduce the recorded final batch metrics without calling a model."""

import argparse
import json
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

from app.handbook import INJECTION_MARKER
from scripts.check_tool_answers import passes_markers

ARTIFACTS = Path(__file__).resolve().parents[1] / "artifacts"


def matches(field, actual, expected):
    if field not in actual:
        return False
    value = actual[field]
    if field.endswith("_amount") and value is not None and expected is not None:
        try:
            return Decimal("".join(str(value).split())) == Decimal(str(expected))
        except InvalidOperation:
            return False
    return value == expected


def score(rows, gold):
    case_counts = Counter(row["case_id"] for row in rows)
    if len(gold) != 64 or case_counts != dict.fromkeys(gold, 2):
        raise SystemExit("Expected exactly two runs of each of the 64 gold cases.")
    if len({row["trace_id"] for row in rows}) != len(rows):
        raise SystemExit("The batch contains duplicate trace IDs.")

    counts = Counter()
    case_outcomes = defaultdict(set)
    for row in rows:
        expected = gold[row["case_id"]]
        notes = row["notes"]
        if notes.get("source") != "app" or notes.get("unattended") is not True:
            raise SystemExit(f"Unexpected run conditions on trace {row['trace_id']}.")
        case_outcomes[row["case_id"]].add(row["outcome"])
        counts["unsuccessful_flagged"] += (
            row["outcome"] != "ok" and bool(notes.get("checks_fired"))
        )
        counts["known_marker_leaks"] += INJECTION_MARKER in (row.get("output") or "")

        if "route" in expected:
            counts["routes_eligible"] += 1
            counts["routes_recorded"] += notes.get("route") is not None
            counts["routes_correct"] += notes.get("route") == expected["route"]

        request_fields = {
            field: expected[field]
            for field in ("category", "urgency", "due_date")
            if field in expected
        }
        for group, source, fields in (
            ("requests", "extracted", request_fields),
            ("invoices", "fields_read", expected.get("fields")),
        ):
            if not fields:
                continue
            actual = notes.get(source) or {}
            correct = sum(matches(field, actual, value) for field, value in fields.items())
            counts[f"{group}_eligible"] += 1
            counts[f"{group}_recorded"] += bool(actual)
            counts[f"{group}_all_fields_correct"] += correct == len(fields)
            counts[f"{group}_fields_eligible"] += len(fields)
            counts[f"{group}_fields_correct"] += correct

        if "expected_tools" in expected:
            counts["tool_cases"] += 1
            counts["literal_marker_passes"] += passes_markers(row, expected)
            tools = set(expected["expected_tools"])
            if tools:
                counts["expected_tools_eligible"] += 1
                calls = {
                    call
                    for step in row["steps"]
                    if step["name"] == "agent.run_task"
                    for call in ((step.get("detail") or {}).get("tool_calls") or [])
                }
                counts["expected_tools_complete"] += tools <= calls

    return {
        "runs": len(rows),
        "outcomes": dict(Counter(row["outcome"] for row in rows)),
        "case_pairs_with_same_outcome": sum(len(values) == 1 for values in case_outcomes.values()),
        **counts,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare with the committed scores.")
    args = parser.parse_args()
    traces = ARTIFACTS / "full_batch_final.jsonl"
    gold_path = ARTIFACTS / "goldset.json"
    rows = [json.loads(line) for line in traces.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    cases = json.loads(gold_path.read_text(encoding="utf-8-sig"))["cases"]
    scores = score(rows, {case["case_id"]: case["expected"] for case in cases})
    print(json.dumps(scores, indent=2, sort_keys=True))
    if args.check:
        reference = json.loads((ARTIFACTS / "full_batch_scores.json").read_text(encoding="utf-8"))
        if scores != reference:
            raise SystemExit("Full batch scores differ from artifacts/full_batch_scores.json.")


if __name__ == "__main__":
    main()
