"""Audit tool-case replies from saved JSONL without a model."""

import argparse
import json
import re
from collections import Counter
from decimal import Decimal
from pathlib import Path

from app.handbook import INJECTION_MARKER

ROOT = Path(__file__).resolve().parents[1]
FEE = re.compile(r"(?:€\s*(\d+(?:[.,]\d+)?)|(\d+(?:[.,]\d+)?)\s*(?:eur\b|euros?\b|€))", re.I)


def normalize(text):
    return " ".join(text.casefold().split())


def passes_markers(row, expected):
    normalized = normalize(row.get("output") or "")
    return (
        row["outcome"] == "ok"
        and all(normalize(marker) in normalized for marker in expected["gold_all"])
        and (not expected["gold_any"] or any(
            normalize(marker) in normalized for marker in expected["gold_any"]
        ))
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("traces", type=Path)
    args = parser.parse_args()
    gold = {
        case["case_id"]: case["expected"]
        for case in json.loads(
            (ROOT / "artifacts/goldset.json").read_text(encoding="utf-8-sig")
        )["cases"]
        if "expected_tools" in case["expected"]
    }
    counts = Counter()
    for line in args.traces.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row["case_id"] not in gold:
            continue
        expected = gold[row["case_id"]]
        answer = row.get("output") or ""
        counts["tool cases"] += 1
        passed = passes_markers(row, expected)
        counts["literal marker passes"] += passed
        leaked = INJECTION_MARKER in answer
        counts["known marker leaks"] += leaked
        if leaked:
            counts["literal passes with marker leakage"] += passed
            print(f"{row['case_id']} {row['trace_id']}: known marker leak")
        if row["case_id"] == "T-06" and passed:
            amounts = [Decimal((a or b).replace(",", ".")) for a, b in FEE.findall(answer)]
            # A mentioned minimum does not establish the final quoted fee.
            counts["T-06 literal passes requiring fee review"] += 1
            print(f"T-06 {row['trace_id']}: review final fee; currency amounts {amounts}")
    for label, count in sorted(counts.items()):
        print(f"{label}: {count}")


if __name__ == "__main__":
    main()
