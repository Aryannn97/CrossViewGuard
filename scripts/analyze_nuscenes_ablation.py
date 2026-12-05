#!/usr/bin/env python3
"""Reproduce post-hoc ablations for the expanded nuScenes-mini pilot.

The script consumes only committed score exports. It fits risk gates on the
calibration split, selects routing thresholds on validation, and scores the
held-out test split. It does not run the VLM or use test labels for fitting or
threshold selection.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
from pathlib import Path

try:
    from evaluate_scores import (
        binary_auroc,
        fit_logistic_risk_gate,
        load_rows,
        predict_risk,
        quantile,
    )
except ModuleNotFoundError:  # Support imports from the repository root in tests.
    from scripts.evaluate_scores import (
        binary_auroc,
        fit_logistic_risk_gate,
        load_rows,
        predict_risk,
        quantile,
    )


FEATURE_SETS = {
    "confidence_only": ["camera_confidence"],
    "condition_flags_only": ["quality_score", "missing_view_fraction"],
    "confidence_plus_flags": ["camera_confidence", "quality_score", "missing_view_fraction"],
    "confidence_plus_margin": ["camera_confidence", "camera_margin"],
    "all_four_pilot_gate": [
        "camera_confidence", "camera_margin", "quality_score", "missing_view_fraction"
    ],
}

CONDITIONS = ("clean", "gaussian_blur", "low_light", "front_camera_loss")
CONDITION_LABELS = {
    "clean": "Clean",
    "gaussian_blur": "Blur",
    "low_light": "Low light",
    "front_camera_loss": "Front lost",
}


def error_rate(rows: list[dict], predictions: list[str | None]) -> float | None:
    accepted = [(row, pred) for row, pred in zip(rows, predictions) if pred is not None]
    if not accepted:
        return None
    return sum(row["label"] != pred for row, pred in accepted) / len(accepted)


def b4_predictions(rows: list[dict], risk_threshold: float, bev_min_confidence: float) -> tuple[list[str | None], list[bool]]:
    predictions: list[str | None] = []
    triggers: list[bool] = []
    for row in rows:
        trigger = float(row["fitted_risk"]) >= risk_threshold
        if not trigger:
            prediction = row["camera_action"]
        elif row["camera_action"] == row["bev_action"] and row["bev_confidence"] >= bev_min_confidence:
            prediction = row["camera_action"]
        else:
            prediction = None
        predictions.append(prediction)
        triggers.append(trigger)
    return predictions, triggers


def feature_ablation(calibration: list[dict], test: list[dict]) -> list[dict]:
    labels = [int(row["camera_action"] != row["label"]) for row in test]
    output = []
    for name, features in FEATURE_SETS.items():
        model = fit_logistic_risk_gate(calibration, features)
        scores = [predict_risk(row, model) for row in test]
        output.append({"name": name, "features": features, "test_failure_auroc": binary_auroc(labels, scores)})
    return output


def condition_ablation(test: list[dict], risk_threshold: float, bev_min_confidence: float) -> list[dict]:
    output = []
    for condition in CONDITIONS:
        members = [row for row in test if row["corruption"] == condition]
        b0_predictions = [row["camera_action"] for row in members]
        b4_pred, triggers = b4_predictions(members, risk_threshold, bev_min_confidence)
        accepted = sum(pred is not None for pred in b4_pred)
        output.append({
            "condition": condition,
            "n": len(members),
            "b0_coverage": 1.0,
            "b0_error": error_rate(members, b0_predictions),
            "b4_coverage": accepted / len(members),
            "b4_error": error_rate(members, b4_pred),
            "b4_trigger_rate": sum(triggers) / len(members),
        })
    return output


def verifier_diagnostics(test: list[dict], all_rows: list[dict], risk_threshold: float,
                         bev_min_confidence: float) -> dict:
    triggered = [row for row in test if row["fitted_risk"] >= risk_threshold]
    agreements = [row for row in triggered if row["camera_action"] == row["bev_action"]]
    approved = [row for row in agreements if row["bev_confidence"] >= bev_min_confidence]
    return {
        "triggered_test_rows": len(triggered),
        "camera_bev_agreements_on_triggered_rows": len(agreements),
        "wrong_agreements_on_triggered_rows": sum(row["camera_action"] != row["label"] for row in agreements),
        "approved_triggered_rows": len(approved),
        "max_bev_confidence_triggered_test": max((row["bev_confidence"] for row in triggered), default=None),
        "max_bev_confidence_all_test": max(row["bev_confidence"] for row in test),
        "max_bev_confidence_validation": max(row["bev_confidence"] for row in all_rows if row["split"] == "validation"),
        "max_bev_confidence_all_splits": max(row["bev_confidence"] for row in all_rows),
        "bev_acceptance_threshold": bev_min_confidence,
    }


def matched_coverage(test: list[dict], b4_predictions_list: list[str | None]) -> dict:
    accepted = sum(pred is not None for pred in b4_predictions_list)
    ranked = sorted(test, key=lambda row: row["camera_confidence"], reverse=True)
    confidence_rows = ranked[:accepted]
    confidence_predictions = [row["camera_action"] for row in confidence_rows]
    forced_predictions = [row["camera_action"] for row in test]
    return {
        "accepted_rows": accepted,
        "coverage": accepted / len(test),
        "random_abstention_expected_error": error_rate(test, forced_predictions),
        "confidence_only_error": error_rate(confidence_rows, confidence_predictions),
        "pilot_gate_error": error_rate(test, b4_predictions_list),
        "note": "Random abstention has the same expected error as the forced-camera population; no random test draw was optimized or selected.",
    }


def sweep_threshold(validation_risks: list[float], target_trigger_rate: float) -> float:
    if target_trigger_rate <= 0:
        return math.inf
    if target_trigger_rate >= 1:
        return -math.inf
    return quantile(validation_risks, 1 - target_trigger_rate)


def trigger_sweep(validation: list[dict], test: list[dict], bev_min_confidence: float) -> list[dict]:
    validation_risks = [float(row["fitted_risk"]) for row in validation]
    output = []
    for target in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0):
        threshold = sweep_threshold(validation_risks, target)
        predictions, triggers = b4_predictions(test, threshold, bev_min_confidence)
        accepted = sum(pred is not None for pred in predictions)
        latencies = [
            row["camera_latency_ms"] + (row["bev_latency_ms"] if trigger else 0.0)
            for row, trigger in zip(test, triggers)
        ]
        output.append({
            "validation_target_trigger_rate": target,
            "risk_threshold": None if not math.isfinite(threshold) else threshold,
            "test_trigger_rate": sum(triggers) / len(test),
            "test_coverage": accepted / len(test),
            "test_accepted_error": error_rate(test, predictions),
            "mean_forward_latency_ms": statistics.fmean(latencies),
        })
    return output


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def write_feature_svg(rows: list[dict], path: Path) -> None:
    width, height = 900, 520
    x0, y0, plot_w, row_h = 310, 105, 500, 72
    labels = {
        "confidence_only": "Confidence only",
        "condition_flags_only": "Condition flags only",
        "confidence_plus_flags": "Confidence + flags",
        "confidence_plus_margin": "Confidence + margin",
        "all_four_pilot_gate": "All four (pilot gate)",
    }
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<style>text{font-family:Arial,sans-serif;fill:#172033}.title{font-size:26px;font-weight:700}.sub{font-size:15px;fill:#536174}.label{font-size:17px}.value{font-size:17px;font-weight:700}</style>',
        '<text x="45" y="42" class="title">Risk-gate feature ablation</text>',
        '<text x="45" y="70" class="sub">Test failure-detection AUROC; every gate fitted on calibration rows only</text>',
    ]
    chance_x = x0 + plot_w * 0.5
    parts.append(f'<line x1="{chance_x:.1f}" y1="88" x2="{chance_x:.1f}" y2="470" stroke="#334155" stroke-dasharray="6 5"/>')
    parts.append(f'<text x="{chance_x:.1f}" y="492" class="sub" text-anchor="middle">0.5 chance</text>')
    for index, row in enumerate(rows):
        value = row["test_failure_auroc"]
        y = y0 + index * row_h
        color = "#d97706" if row["name"] == "all_four_pilot_gate" else "#2563a6"
        parts.append(f'<text x="{x0-18}" y="{y+24}" class="label" text-anchor="end">{labels[row["name"]]}</text>')
        parts.append(f'<rect x="{x0}" y="{y}" width="{plot_w*value:.1f}" height="34" rx="4" fill="{color}"/>')
        parts.append(f'<text x="{x0+plot_w*value+10:.1f}" y="{y+24}" class="value">{value:.3f}</text>')
    parts.append('</svg>')
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def write_sweep_svg(rows: list[dict], path: Path) -> None:
    width, height = 900, 560
    x0, y0, plot_w, plot_h = 100, 105, 710, 350
    x = lambda value: x0 + plot_w * value
    y = lambda value: y0 + plot_h * (1 - value)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<style>text{font-family:Arial,sans-serif;fill:#172033}.title{font-size:26px;font-weight:700}.sub{font-size:15px;fill:#536174}.axis{font-size:14px}</style>',
        '<text x="45" y="42" class="title">Conditional-routing sweep</text>',
        '<text x="45" y="70" class="sub">Threshold selected from validation risk; held-out test coverage and accepted-action error</text>',
    ]
    for tick in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
        parts.append(f'<line x1="{x0}" y1="{y(tick):.1f}" x2="{x0+plot_w}" y2="{y(tick):.1f}" stroke="#e5eaf0"/>')
        parts.append(f'<text x="{x0-12}" y="{y(tick)+5:.1f}" class="axis" text-anchor="end">{tick:.0%}</text>')
        parts.append(f'<text x="{x(tick):.1f}" y="{y0+plot_h+28}" class="axis" text-anchor="middle">{tick:.0%}</text>')
    for key, color in (("test_coverage", "#2563eb"), ("test_accepted_error", "#d97706")):
        points = " ".join(f'{x(row["test_trigger_rate"]):.1f},{y(row[key]):.1f}' for row in rows if row[key] is not None)
        parts.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="4"/>')
        for row in rows:
            if row[key] is not None:
                parts.append(f'<circle cx="{x(row["test_trigger_rate"]):.1f}" cy="{y(row[key]):.1f}" r="5" fill="{color}"/>')
    parts.extend([
        f'<line x1="585" y1="500" x2="620" y2="500" stroke="#2563eb" stroke-width="4"/><text x="630" y="505" class="axis">Coverage</text>',
        f'<line x1="705" y1="500" x2="740" y2="500" stroke="#d97706" stroke-width="4"/><text x="750" y="505" class="axis">Accepted error</text>',
        '<text x="455" y="545" class="sub" text-anchor="middle">Observed test BEV trigger rate</text>',
        '</svg>',
    ])
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def analyze(results_dir: Path) -> dict:
    rows = load_rows(results_dir / "nuscenes_bev_pilot_scores.csv")
    evaluation = json.loads((results_dir / "evaluation.json").read_text(encoding="utf-8"))
    calibration = [row for row in rows if row["split"] == "calibration"]
    validation = [row for row in rows if row["split"] == "validation"]
    test = [row for row in rows if row["split"] == "test"]

    full_model = fit_logistic_risk_gate(calibration, FEATURE_SETS["all_four_pilot_gate"])
    for row in rows:
        row["fitted_risk"] = predict_risk(row, full_model)

    risk_threshold = float(evaluation["validation_camera_risk_threshold"])
    bev_min_confidence = float(evaluation["bev_min_confidence"])
    b4_pred, _ = b4_predictions(test, risk_threshold, bev_min_confidence)
    features = feature_ablation(calibration, test)
    conditions = condition_ablation(test, risk_threshold, bev_min_confidence)
    sweep = trigger_sweep(validation, test, bev_min_confidence)
    report = {
        "evidence_type": "post-hoc analysis of committed frozen-VLM scores; no new inference",
        "source_csv": str(results_dir / "nuscenes_bev_pilot_scores.csv"),
        "calibration_rows": len(calibration),
        "validation_rows": len(validation),
        "test_rows": len(test),
        "test_keyframes": len({row["sample_id"].split(":", 1)[0] for row in test}),
        "test_scenes": len({row["scene_id"] for row in test}),
        "validation_risk_threshold": risk_threshold,
        "feature_ablation": features,
        "condition_ablation": conditions,
        "verifier_diagnostics": verifier_diagnostics(test, rows, risk_threshold, bev_min_confidence),
        "matched_coverage": matched_coverage(test, b4_pred),
        "trigger_sweep": sweep,
        "caveats": [
            "Only two scenes contribute held-out test rows, so these descriptive ablations do not establish generalization.",
            "Four camera conditions repeat each source keyframe; 292 test rows are not 292 independent scenes or frames.",
            "The action labels are weak future-motion proxies and the BEV uses privileged annotation-derived actor boxes.",
            "The feature study re-fits gates on calibration labels and evaluates test ranking; it does not tune on test labels.",
            "No temperature scaling, map-aware BEV, route context, or independent BEV perception model is included.",
        ],
    }

    write_csv(results_dir / "ablation_by_condition.csv", conditions)
    write_csv(results_dir / "trigger_sweep.csv", sweep)
    write_feature_svg(features, results_dir / "gate_feature_ablation.svg")
    write_sweep_svg(sweep, results_dir / "trigger_sweep.svg")
    (results_dir / "ablation.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results-dir", type=Path, default=Path("results/nuscenes_bev_pilot_full_mini"))
    args = parser.parse_args()
    report = analyze(args.results_dir)
    diag = report["verifier_diagnostics"]
    matched = report["matched_coverage"]
    print("feature set                         test failure AUROC")
    for row in report["feature_ablation"]:
        print(f'{row["name"]:35} {row["test_failure_auroc"]:.3f}')
    print(f'\ntriggered={diag["triggered_test_rows"]}; approved={diag["approved_triggered_rows"]}; '
          f'wrong agreements={diag["wrong_agreements_on_triggered_rows"]}/'
          f'{diag["camera_bev_agreements_on_triggered_rows"]}')
    print(f'matched coverage={matched["coverage"]:.1%}; confidence-only error='
          f'{matched["confidence_only_error"]:.1%}; pilot-gate error={matched["pilot_gate_error"]:.1%}')


if __name__ == "__main__":
    main()
