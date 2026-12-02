#!/usr/bin/env python3
"""Evaluate precomputed camera/BEV action scores with scene-disjoint splits.

This does not run a VLM. It evaluates routing from one row per sample with
predictions, labels, split assignments, and runtime measurements. The camera
error-risk gate can be supplied or fit on calibration rows.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from crossviewguard.metrics import macro_f1, risk_at_coverage, selective_metrics


ACTIONS = {"STOP", "SLOW_OR_YIELD", "MAINTAIN", "ACCELERATE", "LEFT", "RIGHT"}
REQUIRED = {
    "sample_id", "scene_id", "split", "corruption", "label", "camera_action",
    "camera_confidence", "estimated_camera_error_risk", "bev_action", "bev_confidence",
    "camera_latency_ms", "bev_latency_ms", "camera_peak_gpu_memory_mb", "bev_peak_gpu_memory_mb",
}
SPLITS = {"calibration", "validation", "test"}
OPTIONAL_RISK_FEATURES = (
    "camera_margin", "quality_score", "missing_view_fraction",
)


def number(row: dict[str, str], key: str) -> float:
    try:
        value = float(row[key])
    except (KeyError, ValueError) as exc:
        raise ValueError(f"{key} must be numeric in every row") from exc
    if not math.isfinite(value):
        raise ValueError(f"{key} must be finite")
    return value


def load_rows(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        missing = REQUIRED - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"score CSV is missing columns: {', '.join(sorted(missing))}")
        rows = []
        seen_samples = set()
        scene_split: dict[str, str] = {}
        for line_no, raw in enumerate(reader, start=2):
            row = {k: (v or "").strip() for k, v in raw.items()}
            if not row["sample_id"] or not row["scene_id"]:
                raise ValueError(f"line {line_no}: sample_id and scene_id are required")
            if row["sample_id"] in seen_samples:
                raise ValueError(f"line {line_no}: duplicate sample_id {row['sample_id']}")
            seen_samples.add(row["sample_id"])
            if row["split"] not in SPLITS:
                raise ValueError(f"line {line_no}: split must be one of {sorted(SPLITS)}")
            previous = scene_split.setdefault(row["scene_id"], row["split"])
            if previous != row["split"]:
                raise ValueError(f"scene leakage: {row['scene_id']} appears in {previous} and {row['split']}")
            for key in ("label", "camera_action", "bev_action"):
                row[key] = row[key].upper()
                if row[key] not in ACTIONS:
                    raise ValueError(f"line {line_no}: invalid {key}={row[key]!r}")
            for key in ("camera_confidence", "estimated_camera_error_risk", "bev_confidence"):
                row[key] = number(row, key)
                if not 0 <= row[key] <= 1:
                    raise ValueError(f"line {line_no}: {key} must be in [0, 1]")
            for key in ("camera_latency_ms", "bev_latency_ms", "camera_peak_gpu_memory_mb", "bev_peak_gpu_memory_mb"):
                row[key] = number(row, key)
                if row[key] < 0:
                    raise ValueError(f"line {line_no}: {key} must be nonnegative")
            for key in OPTIONAL_RISK_FEATURES:
                if key in row and row[key] != "":
                    row[key] = number(row, key)
                    if key in {"quality_score", "missing_view_fraction"} and not 0 <= row[key] <= 1:
                        raise ValueError(f"line {line_no}: {key} must be in [0, 1]")
            rows.append(row)
    for split in SPLITS:
        if not any(r["split"] == split for r in rows):
            raise ValueError(f"score CSV has no rows for required split {split!r}")
    return rows


def quantile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    if not ordered:
        raise ValueError("cannot select a threshold from an empty split")
    return ordered[min(len(ordered) - 1, max(0, math.ceil(q * len(ordered)) - 1))]


def percentile(values: list[float], q: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, max(0, math.ceil(q * len(ordered)) - 1))]


def sigmoid(value: float) -> float:
    if value >= 0:
        return 1.0 / (1.0 + math.exp(-min(value, 35)))
    exp_value = math.exp(max(value, -35))
    return exp_value / (1.0 + exp_value)


def fit_logistic_risk_gate(rows: list[dict], feature_names: list[str]) -> dict:
    """Fit a standardized L2 logistic camera-error gate on calibration rows only."""
    if not rows:
        raise ValueError("risk gate needs calibration rows")
    if not feature_names:
        raise ValueError("risk gate needs at least one feature")
    x_raw = [[float(row[name]) for name in feature_names] for row in rows]
    y = [float(row["camera_action"] != row["label"]) for row in rows]
    if len(set(y)) < 2:
        raise ValueError("calibration split must contain both correct and incorrect camera predictions")
    means = [sum(row[j] for row in x_raw) / len(x_raw) for j in range(len(feature_names))]
    scales = []
    for j, mean in enumerate(means):
        variance = sum((row[j] - mean) ** 2 for row in x_raw) / len(x_raw)
        scales.append(math.sqrt(variance) or 1.0)
    x = [[1.0] + [(row[j] - means[j]) / scales[j] for j in range(len(feature_names))]
         for row in x_raw]
    weights = [0.0] * (len(feature_names) + 1)
    learning_rate, l2 = 0.12, 0.02
    for _ in range(2500):
        gradients = [0.0] * len(weights)
        for features, target in zip(x, y):
            residual = sigmoid(sum(w * v for w, v in zip(weights, features))) - target
            for j, value in enumerate(features):
                gradients[j] += residual * value / len(x)
        for j in range(1, len(weights)):
            gradients[j] += l2 * weights[j]
        weights = [w - learning_rate * g for w, g in zip(weights, gradients)]
    return {"features": feature_names, "means": means, "scales": scales, "weights": weights,
            "fit_rows": len(rows), "fit_split": "calibration", "l2": l2}


def predict_risk(row: dict, model: dict) -> float:
    features = [1.0] + [
        (float(row[name]) - mean) / scale
        for name, mean, scale in zip(model["features"], model["means"], model["scales"])
    ]
    return sigmoid(sum(w * x for w, x in zip(model["weights"], features)))


def binary_auroc(labels: list[int], scores: list[float]) -> float | None:
    positives = sum(labels)
    negatives = len(labels) - positives
    if positives == 0 or negatives == 0:
        return None
    ordered = sorted(zip(scores, labels))
    rank_sum = 0.0
    index = 0
    while index < len(ordered):
        end = index + 1
        while end < len(ordered) and ordered[end][0] == ordered[index][0]:
            end += 1
        average_rank = ((index + 1) + end) / 2.0
        rank_sum += average_rank * sum(label for _, label in ordered[index:end])
        index = end
    return (rank_sum - positives * (positives + 1) / 2) / (positives * negatives)


def calibration_metrics(labels: list[int], scores: list[float], bins: int = 10) -> dict:
    if not labels:
        return {"brier_score": None, "expected_calibration_error": None, "failure_detection_auroc": None}
    brier = sum((score - label) ** 2 for label, score in zip(labels, scores)) / len(labels)
    ece = 0.0
    for bucket in range(bins):
        members = [i for i, score in enumerate(scores)
                   if bucket / bins <= score < (bucket + 1) / bins
                   or (bucket == bins - 1 and score == 1.0)]
        if members:
            avg_score = sum(scores[i] for i in members) / len(members)
            avg_label = sum(labels[i] for i in members) / len(members)
            ece += len(members) / len(labels) * abs(avg_score - avg_label)
    return {"brier_score": brier, "expected_calibration_error": ece,
            "failure_detection_auroc": binary_auroc(labels, scores)}


def run(rows: list[dict], target_coverage: float, target_trigger_rate: float,
        bev_min_confidence: float, risk_source: str = "provided") -> dict:
    calib = [r for r in rows if r["split"] == "calibration"]
    validation = [r for r in rows if r["split"] == "validation"]
    test = [r for r in rows if r["split"] == "test"]
    risk_model = None
    if risk_source == "fit":
        features = ["camera_confidence"] + [
            name for name in OPTIONAL_RISK_FEATURES
            if all(name in row and row[name] != "" for row in rows)
        ]
        risk_model = fit_logistic_risk_gate(calib, features)
        for row in rows:
            row["estimated_camera_error_risk"] = predict_risk(row, risk_model)
    elif risk_source != "provided":
        raise ValueError("risk_source must be 'provided' or 'fit'")
    # Fit risk only on calibration labels; choose trigger thresholds on validation
    # scores. Test labels are used only to score the frozen policy.
    conf_threshold = quantile([r["camera_confidence"] for r in validation], 1 - target_coverage)
    risk_threshold = quantile([r["estimated_camera_error_risk"] for r in validation], 1 - target_trigger_rate)

    def predictions(method: str) -> tuple[list[str | None], list[dict]]:
        out, execution = [], []
        for r in test:
            c, b = r["camera_action"], r["bev_action"]
            trigger = method in {"B3 always-on agreement", "B4 conditional verification"}
            if method == "B0 camera forced":
                p, trigger = c, False
            elif method == "B1 confidence-only abstention":
                p, trigger = (c if r["camera_confidence"] >= conf_threshold else None), False
            elif method == "B2 BEV-only":
                p, trigger = b, True
            elif method == "B3 always-on agreement":
                p = c if c == b and r["bev_confidence"] >= bev_min_confidence else None
            else:
                trigger = r["estimated_camera_error_risk"] >= risk_threshold
                p = c if not trigger else (c if c == b and r["bev_confidence"] >= bev_min_confidence else None)
            out.append(p)
            if method == "B2 BEV-only":
                latency = r["bev_latency_ms"]
                memory = r["bev_peak_gpu_memory_mb"]
            else:
                latency = r["camera_latency_ms"] + (r["bev_latency_ms"] if trigger else 0.0)
                memory = max(r["camera_peak_gpu_memory_mb"], r["bev_peak_gpu_memory_mb"] if trigger else 0.0)
            execution.append({"trigger": bool(trigger), "latency": latency, "memory": memory})
        return out, execution

    result = []
    labels = [r["label"] for r in test]
    camera_pred = [r["camera_action"] for r in test]
    camera_conf = [r["camera_confidence"] for r in test]
    for method in ("B0 camera forced", "B1 confidence-only abstention", "B2 BEV-only", "B3 always-on agreement", "B4 conditional verification"):
        pred, execution = predictions(method)
        metrics = selective_metrics(labels, pred)
        result.append({
            "method": method,
            **metrics,
            "risk_at_target_coverage": risk_at_coverage(labels, camera_pred, camera_conf, target_coverage)
            if method in {"B0 camera forced", "B1 confidence-only abstention"} else None,
            "bev_trigger_rate": sum(x["trigger"] for x in execution) / len(execution),
            "mean_latency_ms": statistics.fmean(x["latency"] for x in execution) if execution else None,
            "p95_latency_ms": percentile([x["latency"] for x in execution], .95),
            "peak_gpu_memory_mb": max((x["memory"] for x in execution), default=0),
            "macro_f1_accepted": macro_f1([y for y, p in zip(labels, pred) if p is not None],
                                          [p for p in pred if p is not None]) if any(p is not None for p in pred) else 0.0,
        })
    test_failures = [int(r["camera_action"] != r["label"]) for r in test]
    test_risk = [float(r["estimated_camera_error_risk"]) for r in test]
    return {
        "evidence_type": "precomputed score evaluation; verify and record input provenance before reporting as real-data evidence",
        "n_calibration": len(calib), "n_validation": len(validation), "n_test": len(test),
        "target_coverage": target_coverage, "target_trigger_rate": target_trigger_rate,
        "validation_camera_confidence_threshold": conf_threshold,
        "validation_camera_risk_threshold": risk_threshold,
        "bev_min_confidence": bev_min_confidence,
        "risk_source": risk_source,
        "risk_gate": risk_model,
        "camera_error_calibration_metrics_test": calibration_metrics(test_failures, test_risk),
        "methods": result,
        "caveats": [
            "This evaluator does not run a VLM, render BEV, or fit temperature scaling.",
            "With --risk-source fit, a small L2 logistic error gate is fit on calibration rows only; optional quality features are included only when present for every row.",
            "estimated_camera_error_risk must be generated without test labels and its method must be documented.",
            "Thresholds are selected on validation rows; calibration rows are reserved for upstream model fitting.",
            "Do not combine corruptions of the same scene across splits.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scores_csv", type=Path, help="precomputed per-sample action score CSV")
    parser.add_argument("--output", type=Path, default=Path("results/real_evaluation.json"))
    parser.add_argument("--target-coverage", type=float, default=.80)
    parser.add_argument("--target-trigger-rate", type=float, default=.30)
    parser.add_argument("--bev-min-confidence", type=float, default=.60)
    parser.add_argument("--risk-source", choices=("provided", "fit"), default="provided",
                        help="use the supplied risk column, or fit a logistic gate on calibration labels")
    args = parser.parse_args()
    if not 0 < args.target_coverage <= 1 or not 0 <= args.target_trigger_rate <= 1 or not 0 <= args.bev_min_confidence <= 1:
        parser.error("coverage and confidence must be in (0,1] and trigger rate in [0,1]")
    report = run(load_rows(args.scores_csv), args.target_coverage, args.target_trigger_rate,
                 args.bev_min_confidence, args.risk_source)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
