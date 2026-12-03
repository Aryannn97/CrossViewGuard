#!/usr/bin/env python3
"""Summarize the nuScenes-mini camera / actor-BEV pilot and emit SVG figures.

This script only aggregates precomputed outputs. It does not run the VLM or
fit the risk gate. Test results are reported by corruption condition; paired
corruptions from a keyframe are repeated measures, not independent samples.
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path


CONDITIONS = ("clean", "gaussian_blur", "low_light", "front_camera_loss")
CONDITION_LABELS = {
    "clean": "Clean camera",
    "gaussian_blur": "Blur",
    "low_light": "Low light",
    "front_camera_loss": "Front view lost",
    "bev_actor_boxes": "Actor-box BEV",
}
COLORS = ("#2563eb", "#f59e0b", "#e11d48", "#7c3aed", "#0f766e")


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def accuracy_rows(rows: list[dict[str, str]]) -> list[dict]:
    output = []
    for split in ("calibration", "validation", "test"):
        clean = [r for r in rows if r["split"] == split and r["corruption"] == "clean"]
        if not clean:
            continue
        label_counts = Counter(r["label"] for r in clean)
        majority = max(label_counts.values()) / len(clean)
        for condition in CONDITIONS:
            members = [r for r in rows if r["split"] == split and r["corruption"] == condition]
            correct = sum(r["camera_action"] == r["label"] for r in members)
            output.append({"split": split, "modality": "camera", "condition": condition,
                           "n": len(members), "correct": correct,
                           "accuracy": correct / len(members), "majority_baseline": majority})
        # BEV is evaluated once per source frame; the input CSV repeats each
        # paired BEV output on four camera-condition rows.
        correct = sum(r["bev_action"] == r["label"] for r in clean)
        output.append({"split": split, "modality": "bev_actor_boxes", "condition": "bev_actor_boxes",
                       "n": len(clean), "correct": correct,
                       "accuracy": correct / len(clean), "majority_baseline": majority})
    return output


def write_accuracy_svg(rows: list[dict], path: Path, scene_count: int) -> None:
    selected = [r for r in rows if r["split"] == "test"]
    values = [next(r for r in selected if r["condition"] == key)
              for key in (*CONDITIONS, "bev_actor_boxes")]
    width, height = 1040, 650
    x0, y0, plot_w, plot_h = 105, 135, 850, 390
    y = lambda value: y0 + plot_h * (1 - value)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="#ffffff"/>',
             '<style>text{font-family:Arial,sans-serif;fill:#172033}.small{font-size:15px}.axis{font-size:16px}.title{font-size:27px;font-weight:700}.subtitle{font-size:17px;fill:#536174}</style>',
             '<text x="60" y="48" class="title">Held-out action accuracy by input</text>',
             f'<text x="60" y="78" class="subtitle">Qwen2.5-VL-3B-Instruct · nuScenes mini · {values[0]["n"]} keyframes from {scene_count} test scenes</text>']
    for tick in (0, .2, .4, .6, .8, 1.0):
        yy = y(tick)
        parts.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x0+plot_w}" y2="{yy:.1f}" stroke="#e5eaf0"/>')
        parts.append(f'<text x="{x0-15}" y="{yy+5:.1f}" class="axis" text-anchor="end">{tick:.0%}</text>')
    baseline = values[0]["majority_baseline"]
    parts.append(f'<line x1="{x0}" y1="{y(baseline):.1f}" x2="{x0+plot_w}" y2="{y(baseline):.1f}" stroke="#475569" stroke-width="2" stroke-dasharray="8 7"/>')
    parts.append(f'<text x="{x0+plot_w-5}" y="{y(baseline)-9:.1f}" class="small" text-anchor="end">test majority baseline {baseline:.0%}</text>')
    slot = plot_w / len(values)
    bar_w = 90
    for i, row in enumerate(values):
        x = x0 + slot * i + (slot - bar_w) / 2
        yy = y(row["accuracy"])
        parts.append(f'<rect x="{x:.1f}" y="{yy:.1f}" width="{bar_w}" height="{y(0)-yy:.1f}" rx="5" fill="{COLORS[i]}"/>')
        parts.append(f'<text x="{x+bar_w/2:.1f}" y="{yy-12:.1f}" class="axis" text-anchor="middle" font-weight="700">{row["correct"]}/{row["n"]} · {row["accuracy"]:.1%}</text>')
        parts.append(f'<text x="{x+bar_w/2:.1f}" y="{y(0)+30:.1f}" class="small" text-anchor="middle">{CONDITION_LABELS[row["condition"]]}</text>')
    parts.extend(['<text x="60" y="592" class="subtitle">Weak future-motion labels; actor-only BEV; synthetic image corruptions. Descriptive pilot, not a safety result.</text>', '</svg>'])
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def write_policy_svg(evaluation: dict, path: Path, test_keyframes: int, scene_count: int) -> None:
    methods = evaluation["methods"]
    shown = [m for m in methods if m["method"] in {
        "B0 camera forced", "B1 confidence-only abstention", "B2 BEV-only", "B4 conditional verification"}]
    colors = {"B0 camera forced": "#2563eb", "B1 confidence-only abstention": "#f59e0b",
              "B2 BEV-only": "#7c3aed", "B4 conditional verification": "#0f766e"}
    w, h, x0, y0, pw, ph = 1040, 650, 105, 135, 850, 350
    y = lambda value: y0 + ph * (1 - value)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
             '<rect width="100%" height="100%" fill="#ffffff"/>',
             '<style>text{font-family:Arial,sans-serif;fill:#172033}.small{font-size:15px}.axis{font-size:16px}.title{font-size:27px;font-weight:700}.subtitle{font-size:17px;fill:#536174}</style>',
             '<text x="60" y="48" class="title">Test coverage versus accepted-action error</text>',
             f'<text x="60" y="78" class="subtitle">{evaluation["n_test"]} paired test rows = {test_keyframes} keyframes × 4 camera conditions; only {scene_count} test scenes</text>']
    for tick in (0, .2, .4, .6, .8, 1.0):
        yy = y(tick)
        parts.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x0+pw}" y2="{yy:.1f}" stroke="#e5eaf0"/>')
        parts.append(f'<text x="{x0-15}" y="{yy+5:.1f}" class="axis" text-anchor="end">{tick:.0%}</text>')
        xx = x0 + pw * tick
        parts.append(f'<line x1="{xx:.1f}" y1="{y(0):.1f}" x2="{xx:.1f}" y2="{y(1):.1f}" stroke="#f0f3f7"/>')
        parts.append(f'<text x="{xx:.1f}" y="{y(0)+23:.1f}" class="axis" text-anchor="middle">{tick:.0%}</text>')
    for m in shown:
        cov, risk = m["coverage"], m["selective_risk"]
        cx, cy = x0 + pw * cov, y(risk)
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="10" fill="{colors[m["method"]]}"/>')
        method_id = m["method"].split()[0]
        parts.append(f'<text x="{cx-12:.1f}" y="{cy-15:.1f}" class="small" text-anchor="end" font-weight="700">{method_id}</text>')
    legend = ["B0 camera forced", "B1 confidence only", "B2 BEV only", "B4 conditional gate"]
    for i, (name, method) in enumerate(zip(legend, shown)):
        yy = 520 + i * 21
        method_id = method["method"].split()[0]
        parts.append(f'<circle cx="82" cy="{yy-5}" r="6" fill="{colors[method["method"]]}"/>')
        parts.append(f'<text x="98" y="{yy}" class="small">{method_id} {name}: {method["coverage"]:.1%} coverage, {method["selective_risk"]:.1%} accepted-action error</text>')
    b4 = next(m for m in shown if m["method"] == "B4 conditional verification")
    parts.extend([f'<text x="75" y="612" class="small" fill="#0f766e">B4 calls={b4["bev_trigger_rate"]:.1%}; mean forward latency={b4["mean_latency_ms"]:.0f} ms.</text>',
                  f'<text x="75" y="635" class="subtitle">B4 accepted-action error={b4["selective_risk"]:.1%}; only {scene_count} test scenes, so this is exploratory.</text>', '</svg>'])
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results-dir", type=Path, default=Path("results/nuscenes_bev_pilot"))
    args = parser.parse_args()
    scores_path = args.results_dir / "nuscenes_bev_pilot_scores.csv"
    evaluation_path = args.results_dir / "evaluation.json"
    rows = read_csv(scores_path)
    evaluation = json.loads(evaluation_path.read_text(encoding="utf-8"))
    metrics = accuracy_rows(rows)
    with (args.results_dir / "condition_metrics.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(metrics[0]))
        writer.writeheader()
        writer.writerows(metrics)
    test_clean = next(r for r in metrics if r["split"] == "test" and r["condition"] == "clean")
    test_scenes = len({r["scene_id"] for r in rows if r["split"] == "test"})
    write_accuracy_svg(metrics, args.results_dir / "test_accuracy_by_condition.svg", test_scenes)
    write_policy_svg(evaluation, args.results_dir / "test_policy_coverage_risk.svg", test_clean["n"], test_scenes)
    result = {
        "evidence_type": "exploratory frozen-VLM inference on nuScenes mini",
        "test_scene_count": test_scenes,
        "test_keyframes": test_clean["n"],
        "test_majority_baseline": test_clean["majority_baseline"],
        "test_accuracy": {r["condition"]: {"correct": r["correct"], "n": r["n"], "accuracy": r["accuracy"]}
                          for r in metrics if r["split"] == "test"},
        "test_action_label_counts": dict(Counter(r["label"] for r in rows if r["split"] == "test" and r["corruption"] == "clean")),
        "risk_gate_test_metrics": evaluation["camera_error_calibration_metrics_test"],
        "policy_methods_test": evaluation["methods"],
        "interpretation": [
            "The six-action camera and actor-box BEV branches perform poorly against weak motion-proxy labels.",
            "Camera blur and front-view loss reduce test accuracy relative to clean camera input in this tiny split.",
            "The calibration split fits a logistic error-risk gate; candidate-token softmax scores are not intrinsically calibrated probabilities.",
            "The held-out test has two scenes and repeated camera corruption variants; treat all metrics as exploratory, not safety evidence.",
        ],
    }
    (args.results_dir / "pilot_results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("split modality condition correct/n accuracy majority-baseline")
    for row in metrics:
        print(f"{row['split']:12} {row['modality']:14} {row['condition']:20} {row['correct']:3}/{row['n']:<3} {row['accuracy']:.3f} {row['majority_baseline']:.3f}")
    print(f"test gate: Brier={result['risk_gate_test_metrics']['brier_score']:.3f}, "
          f"ECE={result['risk_gate_test_metrics']['expected_calibration_error']:.3f}, "
          f"failure AUROC={result['risk_gate_test_metrics']['failure_detection_auroc']:.3f}")


if __name__ == "__main__":
    main()
