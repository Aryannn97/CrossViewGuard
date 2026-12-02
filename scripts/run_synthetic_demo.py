#!/usr/bin/env python3
"""Generate a deterministic, explicitly synthetic CrossViewGuard demonstration.

This script validates policy plumbing and produces presentation-ready plots.
It is not a DriveBench/nuScenes experiment and its metrics are not evidence
about a real driving VLM.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from crossviewguard.metrics import macro_f1, risk_at_coverage, selective_metrics


ACTIONS = ("STOP", "SLOW_OR_YIELD", "MAINTAIN", "ACCELERATE", "LEFT", "RIGHT")
CORRUPTIONS = ("clean", "blur", "low_light", "occlusion", "camera_loss")


def generate(seed: int = 249, n_scenes: int = 60, frames_per_scene: int = 10) -> list[dict]:
    rng = random.Random(seed)
    rows: list[dict] = []
    camera_accuracy = {"clean": .88, "blur": .69, "low_light": .62, "occlusion": .59, "camera_loss": .48}
    bev_accuracy = {"clean": .82, "blur": .82, "low_light": .80, "occlusion": .77, "camera_loss": .72}
    severity = {"clean": .10, "blur": .42, "low_light": .50, "occlusion": .56, "camera_loss": .74}
    for scene in range(n_scenes):
        split = "calibration" if scene < 12 else "validation" if scene < 24 else "test"
        for frame in range(frames_per_scene):
            corruption = "clean" if rng.random() < .35 else rng.choice(CORRUPTIONS[1:])
            label = rng.choice(ACTIONS)
            camera_ok = rng.random() < camera_accuracy[corruption]
            camera = label if camera_ok else rng.choice([a for a in ACTIONS if a != label])
            bev_ok = rng.random() < bev_accuracy[corruption]
            bev = label if bev_ok else rng.choice([a for a in ACTIONS if a != label])
            # Corruption makes camera scores overconfident more often, mimicking
            # the failure mode under study. This is an assumption of the toy data.
            camera_conf = (
                rng.uniform(.76, .98) if camera_ok else
                rng.uniform(.56, .90) if corruption != "clean" else
                rng.uniform(.40, .78)
            )
            bev_conf = rng.uniform(.72, .97) if bev_ok else rng.uniform(.38, .75)
            quality_risk = min(1.0, max(0.0, severity[corruption] + rng.gauss(0, .12)))
            # Predeclared heuristic risk score combines model uncertainty with
            # observable image-quality risk; learned gating is future work.
            estimated_risk = min(1.0, .35 * (1 - camera_conf) + .65 * quality_risk)
            rows.append({
                "scene_id": f"scene-{scene:03d}", "frame_id": f"{scene:03d}-{frame:02d}",
                "split": split, "corruption": corruption, "label": label,
                "camera_action": camera, "camera_confidence": round(camera_conf, 6),
                "quality_risk": round(quality_risk, 6), "estimated_risk": round(estimated_risk, 6),
                "bev_action": bev, "bev_confidence": round(bev_conf, 6),
            })
    return rows


def quantile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    if not ordered:
        return 1.0
    return ordered[min(len(ordered) - 1, max(0, math.ceil(q * len(ordered)) - 1))]


def evaluate(rows: list[dict]) -> tuple[dict, list[dict]]:
    calibration = [r for r in rows if r["split"] == "calibration"]
    validation = [r for r in rows if r["split"] == "validation"]
    test = [r for r in rows if r["split"] == "test"]
    # Thresholds are selected without looking at test labels. 30% trigger budget
    # and verifier confidence are fixed before evaluation.
    risk_threshold = quantile([r["estimated_risk"] for r in validation], .70)
    bev_threshold = .60
    labels = [r["label"] for r in test]
    camera = [r["camera_action"] for r in test]
    bev = [r["bev_action"] for r in test]
    confidence = [r["camera_confidence"] for r in test]

    # B1: confidence-only abstention, threshold selected on validation for 80% coverage.
    conf_threshold = quantile([r["camera_confidence"] for r in validation], .20)
    b1 = [p if c >= conf_threshold else None for p, c in zip(camera, confidence)]
    # B2: standalone BEV predictions.
    # B3: always-on agreement; disagreement or low verifier score abstains.
    b3 = [p if p == q and r["bev_confidence"] >= bev_threshold else None
          for p, q, r in zip(camera, bev, test)]
    # B4: run BEV only for high estimated camera risk; low-risk camera actions pass through.
    b4 = []
    trigger_count = 0
    for p, risk, q, r in zip(camera, [x["estimated_risk"] for x in test], bev, test):
        if risk < risk_threshold:
            b4.append(p)
        else:
            trigger_count += 1
            b4.append(p if p == q and r["bev_confidence"] >= bev_threshold else None)

    methods = [
        ("B0 camera forced", camera, 0),
        ("B1 confidence abstention", b1, 0),
        ("B2 BEV only", bev, 1),
        ("B3 always-on agreement", b3, 1),
        ("B4 conditional verification", b4, trigger_count / len(test)),
    ]
    results = []
    for name, pred, trigger_rate in methods:
        metrics = selective_metrics(labels, pred)
        results.append({
            "method": name, **metrics,
            "trigger_rate": trigger_rate,
            "risk_at_80pct_coverage": risk_at_coverage(labels, camera, confidence, .8)
            if name in ("B0 camera forced", "B1 confidence abstention") else None,
        })

    by_corruption = {}
    for corruption in CORRUPTIONS:
        subset = [r for r in test if r["corruption"] == corruption]
        if subset:
            by_corruption[corruption] = {
                "n": len(subset),
                "camera_accuracy": sum(r["label"] == r["camera_action"] for r in subset) / len(subset),
                "bev_accuracy": sum(r["label"] == r["bev_action"] for r in subset) / len(subset),
                "conditional_coverage": sum(p is not None for p, row in zip(b4, test) if row in subset) / len(subset),
                "conditional_risk": _risk([r["label"] for r in subset], [p for p, row in zip(b4, test) if row in subset]),
            }
    summary = {
        "evidence_type": "synthetic policy demonstration; not real VLM or driving-data evidence",
        "seed": 249, "n_scenes": 60, "frames_per_scene": 10,
        "split_scenes": {"calibration": 12, "validation": 12, "test": 36},
        "n_test": len(test), "risk_threshold_from_validation": risk_threshold,
        "bev_confidence_threshold": bev_threshold,
        "confidence_threshold_from_validation": conf_threshold,
        "conditional_trigger_rate": trigger_count / len(test),
        "methods": results, "by_corruption": by_corruption,
        "limitations": [
            "All labels, camera predictions, BEV predictions, confidence scores, and corruption effects are simulated.",
            "The risk gate is a predeclared heuristic, not a learned or calibrated probability model.",
            "No DriveBench/nuScenes data, Qwen inference, GPU latency, memory, or bootstrap intervals are measured.",
        ],
    }
    return summary, test


def _risk(labels: list[str], pred: list[str | None]) -> float | None:
    accepted = [(y, p) for y, p in zip(labels, pred) if p is not None]
    return sum(y != p for y, p in accepted) / len(accepted) if accepted else None


def write_svg(summary: dict, path: Path) -> None:
    methods = summary["methods"]
    width, height, left, top, plot_w, plot_h = 960, 520, 90, 70, 800, 350
    colors = ["#60758a", "#4a90a4", "#7e6aa2", "#d4913d", "#198c7b"]
    bars = []
    for i, row in enumerate(methods):
        x = left + i * 150
        h = row["coverage"] * plot_h
        y = top + plot_h - h
        bars.append(f'<rect x="{x}" y="{y:.1f}" width="84" height="{h:.1f}" rx="6" fill="{colors[i]}"/>')
        bars.append(f'<text x="{x+42}" y="{y-10:.1f}" text-anchor="middle" class="value">{row["coverage"]:.0%}</text>')
        name = row["method"].replace("&", "&amp;").replace(" ", "\n")
        for j, line in enumerate(row["method"].split()):
            bars.append(f'<text x="{x+42}" y="{top+plot_h+24+j*17}" text-anchor="middle" class="label">{line}</text>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<style>text{{font-family:Arial,sans-serif;fill:#243746}}.title{{font-size:23px;font-weight:700}}.subtitle{{font-size:14px;fill:#5d6c78}}.label{{font-size:12px}}.value{{font-size:15px;font-weight:700}}.axis{{stroke:#72808c;stroke-width:1}}.grid{{stroke:#d9e0e5;stroke-width:1}}</style>
<rect width="100%" height="100%" fill="white"/>
<text x="{left}" y="32" class="title">Coverage by method on a synthetic held-out split</text>
<text x="{left}" y="54" class="subtitle">Illustrative policy plumbing only — not DriveBench/nuScenes or VLM evidence</text>
<line x1="{left}" y1="{top+plot_h}" x2="{left+plot_w}" y2="{top+plot_h}" class="axis"/>
<line x1="{left}" y1="{top}" x2="{left}" y2="{top+plot_h}" class="axis"/>
<line x1="{left}" y1="{top+plot_h/2}" x2="{left+plot_w}" y2="{top+plot_h/2}" class="grid"/>
<text x="35" y="{top+8}" class="label">100%</text><text x="45" y="{top+plot_h/2+5}" class="label">50%</text><text x="54" y="{top+plot_h+5}" class="label">0%</text>
{''.join(bars)}</svg>'''
    path.write_text(svg, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "results" / "synthetic_demo")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    rows = generate()
    summary, test = evaluate(rows)
    (args.output / "metrics.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    with (args.output / "test_predictions.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(test[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(test)
    write_svg(summary, args.output / "coverage.svg")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
