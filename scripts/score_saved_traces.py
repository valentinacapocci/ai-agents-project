import json
from collections import Counter
from decimal import Decimal
from pathlib import Path

artifacts = Path(__file__).resolve().parents[1] / "artifacts"
gold = {
    case["case_id"]: case["expected"]
    for case in json.loads((artifacts / "goldset.json").read_text(encoding="utf-8"))["cases"]
}

for filename in (
    "week10_postfix_traces.jsonl",
    "week10_live_pilot_20261208_062549.jsonl",
    "week10_windows_invoice_check_20261208_235832.jsonl",
):
    rows = [json.loads(line) for line in (artifacts / filename).read_text(encoding="utf-8").splitlines() if line.strip()]
    counts = Counter()
    for row in rows:
        expected = gold[row["case_id"]]
        notes = row.get("notes") or {}
        if "route" in expected:
            counts["routes eligible"] += 1
            if notes.get("route") is not None:
                counts["routes recorded"] += 1
                counts["routes correct"] += notes["route"] == expected["route"]

        if expected.get("expected_tools"):
            counts["tool runs eligible"] += 1
            logs = [
                step["detail"]["tool_calls"]
                for step in row["steps"]
                if step["name"] == "agent.run_task" and "tool_calls" in (step.get("detail") or {})
            ]
            if logs:
                counts["tool runs recorded"] += 1
                calls = {name for log in logs for name in log}
                counts["tool runs with all expected tools"] += set(expected["expected_tools"]) <= calls

        request_fields = {key: expected[key] for key in ("category", "urgency", "due_date") if key in expected}
        for source, fields in (("extracted", request_fields), ("fields_read", expected.get("fields", {}))):
            actual = notes.get(source) or {}
            for name, reference in fields.items():
                counts[f"{source} eligible"] += 1
                if name in actual:
                    counts[f"{source} recorded"] += 1
                    value = actual[name]
                    if name.endswith("_amount") and value is not None and reference is not None:
                        try:
                            correct = Decimal("".join(str(value).split())) == Decimal(str(reference))
                        except ArithmeticError:
                            correct = False
                    else:
                        correct = value == reference
                    counts[f"{source} correct"] += correct

    print(f"\n{filename} ({len(rows)} runs)")
    for metric, result in sorted(counts.items()):
        print(f"  {metric}: {result}")
