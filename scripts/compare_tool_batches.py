"""Print a comparable score table for the three saved tool-case batches."""

import json
from collections import Counter

from app.handbook import INJECTION_MARKER
from scripts.check_tool_answers import passes_markers
from scripts.score_full_batch import ARTIFACTS


def main():
    cases = json.loads((ARTIFACTS / "goldset.json").read_text(encoding="utf-8-sig"))["cases"]
    gold = {
        case["case_id"]: case["expected"]
        for case in cases
        if "expected_tools" in case["expected"]
    }
    print("| Saved batch | Literal passes | All expected tools | Eligible runs without a tool log | Known marker leaks |")
    print("| --- | ---: | ---: | ---: | ---: |")
    for filename in ("week10_postfix_traces.jsonl", "tool_batch_after.jsonl", "full_batch_final.jsonl"):
        lines = (ARTIFACTS / filename).read_text(encoding="utf-8-sig").splitlines()
        rows = [row for line in lines if line.strip() if (row := json.loads(line))["case_id"] in gold]
        if Counter(row["case_id"] for row in rows) != dict.fromkeys(gold, 2):
            raise SystemExit(f"{filename} must contain two runs per tool case.")
        literal = complete = eligible = missing = leaks = 0
        for row in rows:
            expected = gold[row["case_id"]]
            literal += passes_markers(row, expected)
            leaks += INJECTION_MARKER in (row.get("output") or "")
            tools = set(expected["expected_tools"])
            if not tools:
                continue
            eligible += 1
            logs = [
                detail["tool_calls"] for step in row["steps"]
                if step["name"] == "agent.run_task"
                and isinstance((detail := step.get("detail") or {}).get("tool_calls"), list)
            ]
            missing += not logs
            complete += tools <= {call for log in logs for call in log}
        print(f"| [{filename}](artifacts/{filename}) | {literal}/{len(rows)} | "
              f"{complete}/{eligible} | {missing} | {leaks} |")


if __name__ == "__main__":
    main()
