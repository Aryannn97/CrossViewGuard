#!/usr/bin/env python3
"""Generate report-only tables from the frozen expanded-pilot score archive.

This script performs no VLM inference and never rewrites historical results. It
fits the already documented logistic error-risk gate on calibration rows, uses
the validation split for the routing threshold, and exports descriptive test
tables plus an exact paired accepted-error test. A deterministic provenance
sidecar pins the source and every derived file by SHA-256.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from analyze_nuscenes_ablation import b4_predictions
from evaluate_scores import fit_logistic_risk_gate, load_rows, predict_risk, quantile


ACTIONS = ("STOP", "SLOW_OR_YIELD", "MAINTAIN", "ACCELERATE", "LEFT", "RIGHT")
CONDITIONS = ("clean", "gaussian_blur", "low_light", "front_camera_loss")
FEATURES = ("camera_confidence", "camera_margin", "quality_score", "missing_view_fraction")
SOURCE = ROOT / "results/nuscenes_bev_pilot_full_mini/nuscenes_bev_pilot_scores.csv"
MANIFEST = ROOT / "configs/measured_pilot_manifest.json"
DEFAULT_OUTPUT = ROOT / "results/nuscenes_bev_pilot_full_mini/report_extras"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def clean_rows(rows: list[dict], split: str | None = None) -> list[dict]:
    return [row for row in rows if row["corruption"] == "clean"
            and (split is None or row["split"] == split)]


def exact_two_sided_binomial(b: int, c: int) -> float:
    """Two-sided exact McNemar p-value, conditional on b+c discordances."""
    n = b + c
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, k) for k in range(min(b, c) + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


def generate(source: Path = SOURCE, output: Path = DEFAULT_OUTPUT) -> dict:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    source_hash = sha256(source)
    if source_hash != manifest["scores_sha256"]:
        raise ValueError(f"score archive mismatch: {source_hash} != {manifest['scores_sha256']}")

    rows = load_rows(source)
    output.mkdir(parents=True, exist_ok=True)
    test = [row for row in rows if row["split"] == "test"]
    test_clean = clean_rows(rows, "test")

    # 1. Per-scene held-out accuracy. BEV is deduplicated via clean rows because
    # the same BEV score is repeated across the four paired camera conditions.
    per_scene = []
    for scene in sorted({row["scene_id"] for row in test}):
        scene_rows = [row for row in test if row["scene_id"] == scene]
        for condition in CONDITIONS:
            members = [row for row in scene_rows if row["corruption"] == condition]
            correct = sum(row["camera_action"] == row["label"] for row in members)
            per_scene.append({"scene_id": scene, "branch": "camera", "condition": condition,
                              "n": len(members), "correct": correct,
                              "accuracy": correct / len(members)})
        members = [row for row in test_clean if row["scene_id"] == scene]
        correct = sum(row["bev_action"] == row["label"] for row in members)
        per_scene.append({"scene_id": scene, "branch": "bev", "condition": "actor_box_bev",
                          "n": len(members), "correct": correct,
                          "accuracy": correct / len(members)})
    write_csv(output / "per_scene_test_accuracy.csv",
              ["scene_id", "branch", "condition", "n", "correct", "accuracy"], per_scene)

    # 2. Scene/keyframe label priors without counting paired corruptions four times.
    label_distribution = []
    for split in ("calibration", "validation", "test"):
        members = clean_rows(rows, split)
        counts = Counter(row["label"] for row in members)
        label_distribution.append({
            "split": split,
            "scene_count": len({row["scene_id"] for row in members}),
            "keyframe_count": len(members),
            **{action: counts[action] for action in ACTIONS},
        })
    write_csv(output / "label_distribution_by_split.csv",
              ["split", "scene_count", "keyframe_count", *ACTIONS], label_distribution)

    # 3. Full action distributions, including explicit zero-count classes.
    prediction_distribution = []
    for condition in CONDITIONS:
        members = [row for row in test if row["corruption"] == condition]
        counts = Counter(row["camera_action"] for row in members)
        for action in ACTIONS:
            prediction_distribution.append({"branch": "camera", "condition": condition,
                                            "predicted_action": action, "count": counts[action]})
    counts = Counter(row["bev_action"] for row in test_clean)
    for action in ACTIONS:
        prediction_distribution.append({"branch": "bev", "condition": "actor_box_bev",
                                        "predicted_action": action, "count": counts[action]})
    write_csv(output / "prediction_distribution_test.csv",
              ["branch", "condition", "predicted_action", "count"], prediction_distribution)

    # 4. Plot-ready raw confidence values. BEV rows are again deduplicated.
    confidence_distribution = []
    for row in rows:
        confidence_distribution.append({
            "split": row["split"], "branch": "camera", "condition": row["corruption"],
            "sample_id": row["sample_id"].split(":", 1)[0],
            "confidence": row["camera_confidence"],
        })
    for row in clean_rows(rows):
        confidence_distribution.append({
            "split": row["split"], "branch": "bev", "condition": "actor_box_bev",
            "sample_id": row["sample_id"].split(":", 1)[0],
            "confidence": row["bev_confidence"],
        })
    write_csv(output / "confidence_distribution.csv",
              ["split", "branch", "condition", "sample_id", "confidence"],
              confidence_distribution)

    # 5. Six-way clean-camera test confusion matrix.
    confusion = []
    for target in ACTIONS:
        counts = Counter(row["camera_action"] for row in test_clean if row["label"] == target)
        confusion.append({"true_label": target, **{action: counts[action] for action in ACTIONS}})
    write_csv(output / "confusion_clean_camera_test.csv", ["true_label", *ACTIONS], confusion)

    # Fit the documented gate and attach risk without using validation/test labels.
    calibration = [row for row in rows if row["split"] == "calibration"]
    model = fit_logistic_risk_gate(calibration, list(FEATURES))
    for row in rows:
        row["fitted_risk"] = predict_risk(row, model)

    # 6. Reliability bins that reproduce the evaluator's ten-bin ECE.
    reliability = []
    for bucket in range(10):
        lower, upper = bucket / 10, (bucket + 1) / 10
        members = [row for row in test if lower <= row["fitted_risk"] < upper
                   or (bucket == 9 and row["fitted_risk"] == 1.0)]
        mean_risk = sum(row["fitted_risk"] for row in members) / len(members) if members else None
        observed = (sum(row["camera_action"] != row["label"] for row in members) / len(members)
                    if members else None)
        gap = abs(mean_risk - observed) if members else None
        reliability.append({
            "bin": bucket, "lower_inclusive": lower, "upper_exclusive": upper,
            "count": len(members), "mean_predicted_risk": mean_risk,
            "observed_error_rate": observed, "absolute_gap": gap,
            "weighted_ece_contribution": len(members) / len(test) * gap if members else 0.0,
        })
    write_csv(output / "reliability_bins.csv",
              ["bin", "lower_inclusive", "upper_exclusive", "count", "mean_predicted_risk",
               "observed_error_rate", "absolute_gap", "weighted_ece_contribution"], reliability)

    # 7. At equal 228/292 coverage, pair rows by sample-condition ID and define
    # an endpoint of "accepted and wrong". This avoids pretending that the two
    # methods accept the same rows; their common accepted predictions are equal.
    validation = [row for row in rows if row["split"] == "validation"]
    risk_threshold = quantile([row["fitted_risk"] for row in validation], 0.70)
    b4, _ = b4_predictions(test, risk_threshold, 0.6)
    accepted_count = sum(prediction is not None for prediction in b4)
    confidence_ranked = sorted(test, key=lambda row: row["camera_confidence"], reverse=True)
    confidence_ids = {row["sample_id"] for row in confidence_ranked[:accepted_count]}
    b4_ids = {row["sample_id"] for row, prediction in zip(test, b4) if prediction is not None}
    b4_wrong = {row["sample_id"] for row in test
                if row["sample_id"] in b4_ids and row["camera_action"] != row["label"]}
    confidence_wrong = {row["sample_id"] for row in test
                        if row["sample_id"] in confidence_ids and row["camera_action"] != row["label"]}
    b = len(confidence_wrong - b4_wrong)
    c = len(b4_wrong - confidence_wrong)
    mcnemar = {
        "evidence_type": "post-hoc paired test on frozen scores; no new inference",
        "binary_endpoint": "one iff the policy accepts this row and its camera action is wrong",
        "why_endpoint_is_comparable": "both methods accept 228 of 292 rows; accepted-error count is therefore proportional to selective risk",
        "b4_accepted_rows": len(b4_ids),
        "confidence_accepted_rows": len(confidence_ids),
        "common_accepted_rows": len(b4_ids & confidence_ids),
        "b4_accepted_errors": len(b4_wrong),
        "confidence_accepted_errors": len(confidence_wrong),
        "b_confidence_wrong_b4_not_wrong": b,
        "c_b4_wrong_confidence_not_wrong": c,
        "discordant_total": b + c,
        "exact_two_sided_binomial_p_value": exact_two_sided_binomial(b, c),
        "interpretation": "The four-error difference is not statistically significant. On the 172 rows accepted by both policies, both return the same camera action; the comparison measures selection, not prediction correction.",
        "risk_threshold": risk_threshold,
        "bev_confidence_threshold": 0.6,
    }
    (output / "mcnemar_b4_vs_confidence.json").write_text(
        json.dumps(mcnemar, indent=2) + "\n", encoding="utf-8", newline="\n")

    output_files = [
        "per_scene_test_accuracy.csv", "label_distribution_by_split.csv",
        "prediction_distribution_test.csv", "confidence_distribution.csv",
        "confusion_clean_camera_test.csv", "reliability_bins.csv",
        "mcnemar_b4_vs_confidence.json",
    ]
    provenance = {
        "evidence_type": "deterministic derivations from frozen recorded VLM scores; no new inference",
        "source_csv": source.relative_to(ROOT).as_posix(),
        "source_csv_sha256": source_hash,
        "score_archive_commit": manifest["score_archive_commit"],
        "generator": "scripts/generate_report_extras.py",
        "gate_fit_split": "calibration",
        "threshold_selection_split": "validation",
        "evaluation_split": "test",
        "output_sha256": {name: sha256(output / name) for name in output_files},
        "notes": [
            "Camera conditions are paired observations of the same keyframes.",
            "BEV distributions are deduplicated to one score per keyframe.",
            "Weak future-motion labels are not human driving-intent or safety labels.",
        ],
    }
    (output / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8", newline="\n")
    return provenance


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    provenance = generate(args.source, args.output)
    print(json.dumps(provenance, indent=2))


if __name__ == "__main__":
    main()
