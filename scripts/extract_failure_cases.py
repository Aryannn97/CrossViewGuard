#!/usr/bin/env python3
"""Select traceable score-level examples without new inference or visual claims."""
from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path
from evaluate_scores import load_rows, predict_risk


def extract(results_dir: Path) -> dict:
    evaluation = json.loads((results_dir / "evaluation.json").read_text(encoding="utf-8"))
    rows = sorted((r for r in load_rows(results_dir / "nuscenes_bev_pilot_scores.csv")
                   if r["split"] == "test"), key=lambda r: r["sample_id"])
    threshold = evaluation["validation_camera_risk_threshold"]
    for row in rows:
        row["fitted_risk"] = predict_risk(row, evaluation["risk_gate"])
        row["trigger"] = row["fitted_risk"] >= threshold
    rules = [
        ("triggered_wrong_agreement", lambda r: r["trigger"] and r["camera_action"] == r["bev_action"] and r["camera_action"] != r["label"]),
        ("untriggered_wrong_camera", lambda r: not r["trigger"] and r["camera_action"] != r["label"]),
        ("triggered_correct_camera", lambda r: r["trigger"] and r["camera_action"] == r["label"]),
    ]
    fields = ("sample_id", "scene_id", "corruption", "label", "camera_action", "camera_confidence",
              "bev_action", "bev_confidence", "fitted_risk", "trigger")
    cases = []
    for name, predicate in rules:
        row = next(r for r in rows if predicate(r))
        approved = row["camera_action"] == row["bev_action"] and row["bev_confidence"] >= evaluation["bev_min_confidence"]
        outcome = "ABSTAIN" if row["trigger"] and not approved else "ACCEPT"
        cases.append({"case": name, **{k: row[k] for k in fields}, "b4_outcome": outcome})
    report = {"evidence_type": "recorded test-score examples; raw images not inspected",
              "selection_rule": "First sample_id in lexical order matching each declared predicate.",
              "risk_threshold": threshold, "cases": cases}
    (results_dir / "failure_cases.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    with (results_dir / "failure_cases.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(cases[0]))
        writer.writeheader()
        writer.writerows(cases)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results-dir", type=Path, default=Path("results/nuscenes_bev_pilot_full_mini"))
    args = parser.parse_args()
    print(json.dumps(extract(args.results_dir), indent=2))
