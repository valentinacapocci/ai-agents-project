"""Compare two local judges on course labels and saved fee replies."""

import argparse
from dataclasses import asdict
from datetime import datetime, timezone
import json
from pathlib import Path

from labs.week10.starter import judge

ROOT = Path(__file__).resolve().parents[1]
REFERENCES = {
    "T-01": "An annual total of EUR 245 for a fortnightly 240-litre bin. "
            "26 collections at EUR 8.50, plus EUR 24 annual administration.",
    "T-06": "The permit costs EUR 150. The minimum of EUR 150 applies because "
            "40 square metres at EUR 2.50 per square metre comes to EUR 100.",
    "T-09": "An annual total of EUR 294.40 for a weekly 120-litre bin. "
            "52 collections at EUR 5.20, plus EUR 24 annual administration.",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("traces", type=Path)
    parser.add_argument("--models", nargs=2, default=["qwen3:4b-instruct", "llama3.1:8b"])
    args = parser.parse_args()
    if args.models[0] == args.models[1]:
        parser.error("Provide two different model tags")

    rows = (json.loads(line) for line in args.traces.read_text(encoding="utf-8-sig").splitlines() if line.strip())
    cases = [
        judge.Labelled(
            row["trace_id"], row["input"], REFERENCES[row["case_id"]],
            row["output"] or "", "", "",
        )
        for row in rows if row["case_id"] in REFERENCES
    ]
    if len(cases) != 6:
        parser.error("Expected two saved replies for each of T-01, T-06, and T-09")

    started = datetime.now(timezone.utc)
    results = {
        "started_at": started.isoformat(),
        "source": str(args.traces),
        "criterion": judge.CRITERIA,
        "endpoint": judge.ENDPOINT,
        "threshold": judge.THRESHOLD,
        "calibration_labels": [asdict(case) for case in judge.LABELS],
        "saved_reply_ids": [case.case_id for case in cases],
        "judges": {},
    }
    for model in args.models:
        judge.MODEL = model
        metric = judge.build_metric()
        calibration = {}
        for case in judge.LABELS:
            print(f"{model} calibration {case.case_id}", flush=True)
            calibration[case.case_id] = judge.judge_one(metric, case)
        agreement = judge.validate(calibration)
        answers = []
        for case in cases:
            print(f"{model} saved reply {case.case_id}", flush=True)
            answers.append(asdict(judge.judge_one(metric, case)))
        results["judges"][model] = {
            "calibration_agreed": agreement.agreed,
            "calibration_total": agreement.n,
            "calibration_confusion": agreement.confusion(),
            "calibration": agreement.rows,
            "saved_replies": answers,
        }

    first, second = (results["judges"][model]["saved_replies"] for model in args.models)
    results["saved_reply_agreement"] = sum(
        a["verdict"] == b["verdict"] for a, b in zip(first, second, strict=True)
    )
    output = ROOT / "artifacts" / f"answer_judges_{started:%Y%m%d_%H%M%S}.json"
    with output.open("x", encoding="utf-8") as file:
        json.dump(results, file, indent=2, ensure_ascii=False)
        file.write("\n")
    for model, report in results["judges"].items():
        print(f'{model}: {report["calibration_agreed"]}/{report["calibration_total"]} course-label agreement')
    print(f'Judges agreed on {results["saved_reply_agreement"]}/{len(cases)} saved replies')
    print(f"Saved to {output}")


if __name__ == "__main__":
    main()
