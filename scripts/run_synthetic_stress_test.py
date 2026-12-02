#!/usr/bin/env python3
"""Assumption-driven stress test for selective camera/BEV policies.

This is a Monte Carlo methods demonstration, not a driving dataset or VLM
benchmark. It deliberately varies cross-view error dependence so the team can
show when conditional verification might help and where shared failures defeat
agreement. All decisions are fitted/tuned on scene-disjoint calibration and
validation partitions; test labels are used only for final metrics.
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

from crossviewguard import Action, BranchPrediction, evaluate_guard

ACTIONS = ("STOP", "SLOW_OR_YIELD", "MAINTAIN", "ACCELERATE", "LEFT", "RIGHT")
CORRUPTIONS = ("clean", "blur", "low_light", "occlusion", "camera_loss")
SEVERITY = {"clean": .05, "blur": .42, "low_light": .50, "occlusion": .56, "camera_loss": .74}
ACTION_WEIGHTS = (.10, .25, .43, .08, .07, .07)


def sigmoid(x: float) -> float:
    if x >= 0:
        return 1.0 / (1.0 + math.exp(-min(x, 35)))
    ex = math.exp(max(x, -35))
    return ex / (1.0 + ex)


def normal_cdf(x: float) -> float:
    return .5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def draw_action(rng: random.Random) -> str:
    return rng.choices(ACTIONS, weights=ACTION_WEIGHTS, k=1)[0]


def wrong_action(label: str, rng: random.Random, preferred: str | None = None) -> str:
    if preferred is not None and preferred != label:
        return preferred
    return rng.choice([action for action in ACTIONS if action != label])


def generate(seed: int, rho: float, scenes_per_split: int = 36, frames_per_scene: int = 10) -> list[dict]:
    """Generate clustered synthetic records with a Gaussian-copula error pair."""
    rng = random.Random(seed)
    rows: list[dict] = []
    split_names = ("calibration", "validation", "test")
    scene_index = 0
    for split in split_names:
        for _ in range(scenes_per_split):
            scene_difficulty = rng.gauss(0, 1)
            for frame in range(frames_per_scene):
                corruption = rng.choices(CORRUPTIONS, weights=(.35, .17, .16, .16, .16), k=1)[0]
                severity = SEVERITY[corruption]
                label = draw_action(rng)

                # Common scene difficulty plus a tunable correlated residual
                # creates positive dependence between camera and BEV failures.
                cam_z = rng.gauss(0, 1)
                bev_z = rho * cam_z + math.sqrt(max(0.0, 1.0 - rho * rho)) * rng.gauss(0, 1)
                camera_error_p = sigmoid(-2.75 + 1.85 * severity + .95 * scene_difficulty)
                bev_error_p = sigmoid(-2.85 + .48 * severity + .85 * scene_difficulty)
                camera_wrong = normal_cdf(cam_z) < camera_error_p
                bev_wrong = normal_cdf(bev_z) < bev_error_p

                # Both branches can share a plausible wrong class on a jointly
                # difficult example, so agreement is not treated as proof.
                shared_wrong = wrong_action(label, rng) if camera_wrong and bev_wrong else None
                camera_action = wrong_action(label, rng, shared_wrong if camera_wrong and rng.random() < .18 + .42 * rho else None) if camera_wrong else label
                bev_action = wrong_action(label, rng, camera_action if camera_wrong and bev_wrong and rng.random() < .18 + .42 * rho else shared_wrong) if bev_wrong else label

                # Camera confidence is imperfect and may become overconfident
                # under corruption; quality is observable but noisy.
                c_mu = (.83 - .08 * severity - .025 * scene_difficulty) if not camera_wrong else (.56 + .19 * severity + .045 * scene_difficulty)
                camera_conf = min(.99, max(.20, rng.gauss(c_mu, .105)))
                b_mu = (.84 - .035 * severity) if not bev_wrong else (.57 + .06 * severity)
                bev_conf = min(.99, max(.20, rng.gauss(b_mu, .11)))
                measured_quality = min(1.0, max(0.0, severity + rng.gauss(0, .17)))

                rows.append({
                    "scene_id": f"rho{rho:.1f}-scene-{scene_index:03d}",
                    "frame_id": f"{scene_index:03d}-{frame:02d}",
                    "split": split,
                    "corruption": corruption,
                    "label": label,
                    "camera_action": camera_action,
                    "camera_confidence": camera_conf,
                    "quality_score": measured_quality,
                    "bev_action": bev_action,
                    "bev_confidence": bev_conf,
                    "camera_wrong_simulated": int(camera_wrong),
                    "bev_wrong_simulated": int(bev_wrong),
                })
            scene_index += 1
    return rows


def feature_vector(row: dict, include_quality: bool = True) -> list[float]:
    confidence = float(row["camera_confidence"])
    quality = float(row["quality_score"])
    return [1.0, confidence, quality, confidence * quality] if include_quality else [1.0, confidence]


def fit_logistic(rows: list[dict], include_quality: bool = True,
                 iterations: int = 1800, learning_rate: float = .22,
                 l2: float = .02) -> tuple[list[float], list[float], list[float], bool]:
    """Fit a small standardized logistic error-risk model with calibration rows."""
    raw_x = [feature_vector(r, include_quality) for r in rows]
    feature_count = len(raw_x[0]) - 1
    means = [sum(x[j] for x in raw_x) / len(raw_x) for j in range(1, feature_count + 1)]
    scales = []
    for j in range(1, feature_count + 1):
        variance = sum((x[j] - means[j - 1]) ** 2 for x in raw_x) / len(raw_x)
        scales.append(math.sqrt(variance) or 1.0)
    x = [[1.0] + [(v[j] - means[j - 1]) / scales[j - 1] for j in range(1, feature_count + 1)] for v in raw_x]
    y = [float(r["camera_wrong_simulated"]) for r in rows]
    weights = [0.0] * (feature_count + 1)
    for _ in range(iterations):
        gradients = [0.0] * (feature_count + 1)
        for features, target in zip(x, y):
            error = sigmoid(sum(w * v for w, v in zip(weights, features))) - target
            for j, value in enumerate(features):
                gradients[j] += error * value / len(x)
        for j in range(1, feature_count + 1):
            gradients[j] += l2 * weights[j]
        weights = [w - learning_rate * g for w, g in zip(weights, gradients)]
    return weights, means, scales, include_quality


def risk_score(row: dict, model: tuple[list[float], list[float], list[float], bool]) -> float:
    weights, means, scales, include_quality = model
    features = feature_vector(row, include_quality)
    standardized = [1.0] + [(features[j] - means[j - 1]) / scales[j - 1] for j in range(1, len(features))]
    return sigmoid(sum(w * v for w, v in zip(weights, standardized)))


def binary_auroc(labels: list[int], scores: list[float]) -> float | None:
    positives = sum(labels)
    negatives = len(labels) - positives
    if not positives or not negatives:
        return None
    ordered = sorted(zip(scores, labels))
    positive_rank_sum = 0.0
    i = 0
    while i < len(ordered):
        j = i + 1
        while j < len(ordered) and ordered[j][0] == ordered[i][0]:
            j += 1
        average_rank = ((i + 1) + j) / 2.0
        positive_rank_sum += average_rank * sum(label for _, label in ordered[i:j])
        i = j
    return (positive_rank_sum - positives * (positives + 1) / 2) / (positives * negatives)


def risk_coverage_curve(labels: list[str], predictions: list[str | None], scores: list[float]) -> list[tuple[float, float]]:
    eligible = [i for i, pred in enumerate(predictions) if pred is not None]
    ordered = sorted(eligible, key=lambda i: (-scores[i], i))
    points: list[tuple[float, float]] = [(0.0, 0.0)]
    errors = 0
    for count, i in enumerate(ordered, start=1):
        errors += labels[i] != predictions[i]
        points.append((count / len(labels), errors / count))
    return points


def quantile_threshold(values: list[float], coverage: float) -> float:
    ordered = sorted(values)
    if not ordered:
        return 1.0
    keep = max(1, min(len(ordered), round(len(ordered) * coverage)))
    return ordered[len(ordered) - keep]


def threshold_for_coverage(rows: list[dict], scores: list[float], target: float,
                           eligible: list[bool] | None = None,
                           unconditional: list[bool] | None = None) -> float:
    eligible = eligible if eligible is not None else [True] * len(rows)
    unconditional = unconditional if unconditional is not None else [False] * len(rows)
    candidates = sorted({0.0, 1.0, *(float(s) for s, ok in zip(scores, eligible) if ok)})
    def coverage(t: float) -> float:
        return sum(base or (ok and s >= t) for s, ok, base in zip(scores, eligible, unconditional)) / max(1, len(rows))
    return min(candidates, key=lambda t: (abs(coverage(t) - target), -t))


def make_predictions(rows: list[dict], risk_cut: float, confidence_cut: float, bev_cut: float, method: str) -> list[str | None]:
    predictions: list[str | None] = []
    for row in rows:
        camera = row["camera_action"]
        bev = row["bev_action"]
        agrees = camera == bev and float(row["bev_confidence"]) >= bev_cut
        if method == "camera":
            predictions.append(camera)
        elif method == "confidence":
            predictions.append(camera if float(row["camera_confidence"]) >= confidence_cut else None)
        elif method == "bev":
            predictions.append(bev)
        elif method == "always_on":
            predictions.append(camera if agrees else None)
        elif method == "conditional":
            outcome = evaluate_guard(
                camera=BranchPrediction(Action(camera), float(row["camera_confidence"])),
                estimated_camera_error_risk=float(row["risk_score"]),
                camera_risk_threshold=risk_cut,
                bev=BranchPrediction(Action(bev), float(row["bev_confidence"])),
                bev_confidence_threshold=bev_cut,
            )
            predictions.append(outcome.action.value if outcome.action is not None else None)
        else:
            raise ValueError(method)
    return predictions


def summarize(labels: list[str], predictions: list[str | None]) -> dict:
    accepted = [(y, p) for y, p in zip(labels, predictions) if p is not None]
    wrong = sum(y != p for y, p in accepted)
    return {
        "n": len(labels), "accepted": len(accepted),
        "coverage": len(accepted) / len(labels) if labels else 0.0,
        "selective_risk": wrong / len(accepted) if accepted else None,
        "accepted_accuracy": 1.0 - wrong / len(accepted) if accepted else None,
    }


def run_one(seed: int, rho: float, out_dir: Path, bootstrap_replicates: int) -> dict:
    rows = generate(seed, rho)
    calibration = [r for r in rows if r["split"] == "calibration"]
    validation = [r for r in rows if r["split"] == "validation"]
    test = [r for r in rows if r["split"] == "test"]
    model = fit_logistic(calibration, include_quality=True)
    confidence_only_model = fit_logistic(calibration, include_quality=False)
    for row in rows:
        row["risk_score"] = risk_score(row, model)
        row["confidence_gate_score"] = risk_score(row, confidence_only_model)

    risk_cut = quantile_threshold([r["risk_score"] for r in validation], .30)  # top 30% estimated risk trigger budget
    confidence_cut = quantile_threshold([r["camera_confidence"] for r in validation], .80)
    bev_val = [r["bev_confidence"] for r in validation]
    val_always_eligible = [r["camera_action"] == r["bev_action"] for r in validation]
    always_bev_cut = threshold_for_coverage(validation, bev_val, .80, val_always_eligible)
    val_cond_triggered = [r["risk_score"] >= risk_cut for r in validation]
    val_cond_eligible = [triggered and r["camera_action"] == r["bev_action"] for r, triggered in zip(validation, val_cond_triggered)]
    conditional_bev_cut = threshold_for_coverage(validation, bev_val, .80, val_cond_eligible,
                                                  [not triggered for triggered in val_cond_triggered])

    labels = [r["label"] for r in test]
    prediction_map = {
        "B0 camera forced": make_predictions(test, risk_cut, confidence_cut, conditional_bev_cut, "camera"),
        "B1 confidence-only abstention": make_predictions(test, risk_cut, confidence_cut, conditional_bev_cut, "confidence"),
        "B2 BEV forced": make_predictions(test, risk_cut, confidence_cut, conditional_bev_cut, "bev"),
        "B3 always-on agreement": make_predictions(test, risk_cut, confidence_cut, always_bev_cut, "always_on"),
        "B4 learned conditional verification": make_predictions(test, risk_cut, confidence_cut, conditional_bev_cut, "conditional"),
    }
    methods = {name: summarize(labels, pred) for name, pred in prediction_map.items()}
    # AUC/accuracy claims are omitted; this is a small synthetic policy stress test.
    for name, pred in prediction_map.items():
        if name == "B4 learned conditional verification":
            methods[name]["trigger_rate"] = sum(r["risk_score"] >= risk_cut for r in test) / len(test)
    methods["B0 camera forced"]["trigger_rate"] = 0.0
    methods["B1 confidence-only abstention"]["trigger_rate"] = 0.0
    methods["B2 BEV forced"]["trigger_rate"] = 1.0
    methods["B3 always-on agreement"]["trigger_rate"] = 1.0

    per_corruption = {}
    b1 = prediction_map["B1 confidence-only abstention"]
    b4 = prediction_map["B4 learned conditional verification"]
    b4_accept_count = sum(pred is not None for pred in b4)
    matched_b1 = [None] * len(test)
    for i in sorted(range(len(test)), key=lambda j: (-float(test[j]["camera_confidence"]), j))[:b4_accept_count]:
        matched_b1[i] = test[i]["camera_action"]
    matched_comparison = {
        "coverage": b4_accept_count / len(test),
        "B1_confidence_only_risk_at_B4_test_coverage": summarize(labels, matched_b1)["selective_risk"],
        "B4_conditional_risk": summarize(labels, b4)["selective_risk"],
        "comparison_rule": "B1 selects its top-confidence camera actions on test to match B4's realized coverage; labels are used only to score errors, not choose predictions.",
    }
    for corruption in CORRUPTIONS:
        indices = [i for i, r in enumerate(test) if r["corruption"] == corruption]
        if not indices:
            continue
        subset_labels = [labels[i] for i in indices]
        per_corruption[corruption] = {
            "n": len(indices),
            "camera_accuracy": sum(labels[i] == test[i]["camera_action"] for i in indices) / len(indices),
            "bev_accuracy": sum(labels[i] == test[i]["bev_action"] for i in indices) / len(indices),
            "confidence_only": summarize(subset_labels, [b1[i] for i in indices]),
            "conditional": summarize(subset_labels, [b4[i] for i in indices]),
        }

    # Scene-cluster bootstrap: resample whole held-out scenes, not frames.
    rng = random.Random(seed + round(rho * 1000) + 731)
    grouped: dict[str, list[int]] = {}
    for i, row in enumerate(test):
        grouped.setdefault(row["scene_id"], []).append(i)
    scene_ids = sorted(grouped)
    risk_diffs: list[float] = []
    for _ in range(bootstrap_replicates):
        indices = [i for scene in (rng.choice(scene_ids) for _ in scene_ids) for i in grouped[scene]]
        y = [labels[i] for i in indices]
        s4 = summarize(y, [b4[i] for i in indices])
        accepted_count = sum(b4[i] is not None for i in indices)
        ranked_positions = sorted(range(len(indices)), key=lambda pos: (-float(test[indices[pos]]["camera_confidence"]), pos))
        selected_positions = set(ranked_positions[:accepted_count])
        s1_matched = summarize(y, [test[i]["camera_action"] if pos in selected_positions else None
                                   for pos, i in enumerate(indices)])
        if s1_matched["selective_risk"] is not None and s4["selective_risk"] is not None:
            risk_diffs.append(float(s1_matched["selective_risk"]) - float(s4["selective_risk"]))

    def interval(values: list[float]) -> list[float] | None:
        if not values:
            return None
        ordered = sorted(values)
        return [ordered[int(.025 * (len(ordered) - 1))], ordered[int(.975 * (len(ordered) - 1))]]

    joint_errors = sum(r["camera_wrong_simulated"] and r["bev_wrong_simulated"] for r in test) / len(test)
    both_wrong = [r for r in test if r["camera_wrong_simulated"] and r["bev_wrong_simulated"]]
    agreement_when_both_wrong = sum(r["camera_action"] == r["bev_action"] for r in both_wrong) / len(both_wrong) if both_wrong else None
    result = {
        "evidence_type": "synthetic Monte Carlo policy stress test; not empirical driving/VLM evidence",
        "seed": seed, "residual_error_correlation_parameter": rho,
        "split": {"scenes_each": 36, "frames_per_scene": 10, "test_frames": len(test)},
        "calibration": "logistic camera-error risk model fit on calibration scenes only; features are camera confidence, noisy image-quality score, and their interaction",
        "validation_thresholds": {
            "risk_cut_top_30pct_trigger_budget": risk_cut,
            "camera_confidence_cut_for_80pct_coverage": confidence_cut,
            "always_on_bev_confidence_cut_for_nearest_80pct_coverage": always_bev_cut,
            "conditional_bev_confidence_cut_for_nearest_80pct_coverage": conditional_bev_cut,
            "selection_rule": "score thresholds chosen on validation scores to approach 80% coverage; test labels never select thresholds",
        },
        "methods": methods,
        "matched_coverage_comparison": matched_comparison,
        "by_corruption": per_corruption,
        "synthetic_failure_detection_ablation": {
            "confidence_only_gate_auroc": binary_auroc([int(r["camera_wrong_simulated"]) for r in test], [1.0 - float(r["camera_confidence"]) for r in test]),
            "confidence_plus_quality_gate_auroc": binary_auroc([int(r["camera_wrong_simulated"]) for r in test], [float(r["risk_score"]) for r in test]),
            "warning": "Both AUROCs are generated from synthetic errors; this is a feature ablation in the simulator, not a measured model result.",
        },
        "dependence_diagnostic": {
            "camera_error_rate": sum(r["camera_wrong_simulated"] for r in test) / len(test),
            "bev_error_rate": sum(r["bev_wrong_simulated"] for r in test) / len(test),
            "joint_error_rate": joint_errors,
            "agreement_given_both_wrong": agreement_when_both_wrong,
        },
        "scene_bootstrap_95pct_ci_for_matched_coverage_risk_difference_B1_minus_B4": interval(risk_diffs),
        "limitations": [
            "Every label, prediction, confidence, quality score, and failure probability is simulated from declared assumptions.",
            "The logistic gate is trained on simulated camera errors, not Qwen outputs or sensor data.",
            "The copula parameter is a sensitivity setting, not an estimate of real camera/BEV error correlation.",
            "Thresholds are validation-selected; test metrics and scene bootstrap intervals remain synthetic.",
            "No VLM inference, licensed dataset, actual BEV renderer, latency, GPU memory, or vehicle safety is measured.",
        ],
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"rho_{rho:.1f}_metrics.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    write_risk_coverage_svg(test, risk_cut, conditional_bev_cut, out_dir / f"risk_coverage_rho_{rho:.1f}.svg")
    with (out_dir / f"rho_{rho:.1f}_test_predictions.csv").open("w", newline="", encoding="utf-8") as f:
        fields = list(test[0]) + ["risk_score", "B1_prediction", "B4_prediction"]
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for i, row in enumerate(test):
            writer.writerow({**row, "B1_prediction": b1[i] or "ABSTAIN", "B4_prediction": b4[i] or "ABSTAIN"})
    return result


def write_summary_svg(results: list[dict], path: Path) -> None:
    width, height = 960, 540
    left, top, plot_w, plot_h = 105, 100, 790, 340
    bars = []
    groups = [r["methods"] for r in results]
    colors = ("#61768b", "#3293a4", "#cf8b36", "#168978")
    names = ("Camera forced", "Confidence only", "Always-on", "Conditional")
    keys = ("B0 camera forced", "B1 confidence-only abstention", "B3 always-on agreement", "B4 learned conditional verification")
    group_w = plot_w / max(1, len(groups))
    bw = 38
    for gi, methods in enumerate(groups):
        center = left + group_w * (gi + .5)
        for j, key in enumerate(keys):
            value = methods[key]["selective_risk"]
            x = center - 2 * bw - 3 * 8 + j * (bw + 8)
            if value is None:
                continue
            h = float(value) * plot_h
            y = top + plot_h - h
            bars.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw}" height="{h:.1f}" rx="4" fill="{colors[j]}"/>')
            bars.append(f'<text x="{x+bw/2:.1f}" y="{y-7:.1f}" text-anchor="middle" class="value">{float(value):.0%}</text>')
        bars.append(f'<text x="{center:.1f}" y="{top+plot_h+28}" text-anchor="middle" class="group">ρ = {results[gi]["residual_error_correlation_parameter"]:.1f}</text>')
    legend = []
    for j, name in enumerate(names):
        x = left + j * 190
        legend.append(f'<rect x="{x}" y="490" width="14" height="14" fill="{colors[j]}"/><text x="{x+21}" y="502" class="legend">{name}</text>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<style>text{{font-family:Arial,sans-serif;fill:#263845}}.title{{font-size:24px;font-weight:700}}.sub{{font-size:14px;fill:#5d6c78}}.axis{{stroke:#667884}}.grid{{stroke:#d8e0e5}}.value{{font-size:13px;font-weight:700}}.group{{font-size:15px;font-weight:700}}.legend{{font-size:13px}}</style>
<rect width="100%" height="100%" fill="white"/><text x="{left}" y="36" class="title">Synthetic policy stress test: selective wrong-action risk</text>
<text x="{left}" y="61" class="sub">Validation-selected operating points; scene-disjoint synthetic splits — not real VLM results</text>
<line x1="{left}" y1="{top}" x2="{left}" y2="{top+plot_h}" class="axis"/><line x1="{left}" y1="{top+plot_h}" x2="{left+plot_w}" y2="{top+plot_h}" class="axis"/>
<line x1="{left}" y1="{top+plot_h*2/3}" x2="{left+plot_w}" y2="{top+plot_h*2/3}" class="grid"/><line x1="{left}" y1="{top+plot_h/3}" x2="{left+plot_w}" y2="{top+plot_h/3}" class="grid"/>
<text x="55" y="{top+5}" class="sub">100%</text><text x="63" y="{top+plot_h/2}" class="sub">50%</text><text x="71" y="{top+plot_h+5}" class="sub">0%</text>{''.join(bars)}{''.join(legend)}</svg>'''
    path.write_text(svg, encoding="utf-8")


def write_risk_coverage_svg(rows: list[dict], risk_cut: float, bev_cut: float, path: Path) -> None:
    """Plot held-out test risk/coverage traces for confidence-only and B4."""
    labels = [r["label"] for r in rows]
    camera = [r["camera_action"] for r in rows]
    conditional = make_predictions(rows, risk_cut, 0.0, bev_cut, "conditional")
    camera_curve = risk_coverage_curve(labels, camera, [float(r["camera_confidence"]) for r in rows])
    b4_scores = [min(1.0 - float(r["risk_score"]), float(r["bev_confidence"]))
                 if float(r["risk_score"]) >= risk_cut else 1.0 - float(r["risk_score"])
                 for r in rows]
    b4_curve = risk_coverage_curve(labels, conditional, b4_scores)
    width, height, left, top, plot_w, plot_h = 900, 570, 100, 75, 730, 400
    def xy(point: tuple[float, float]) -> tuple[float, float]:
        return left + point[0] * plot_w, top + (1.0 - point[1]) * plot_h
    elements = []
    for values, color in ((camera_curve, "#328da0"), (b4_curve, "#168978")):
        step = max(1, len(values) // 160)
        sampled = values[::step]
        if values[-1] not in sampled:
            sampled.append(values[-1])
        points = " ".join(f"{x:.1f},{y:.1f}" for x, y in (xy(p) for p in sampled))
        elements.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="3" stroke-linejoin="round"/>')
    ticks = []
    for fraction in (0, .25, .5, .75, 1):
        x = left + fraction * plot_w
        y = top + (1 - fraction) * plot_h
        ticks.append(f'<line x1="{x}" y1="{top}" x2="{x}" y2="{top+plot_h}" class="grid"/><text x="{x}" y="{top+plot_h+24}" text-anchor="middle" class="tick">{fraction:.0%}</text>')
        ticks.append(f'<line x1="{left}" y1="{y}" x2="{left+plot_w}" y2="{y}" class="grid"/><text x="{left-13}" y="{y+4}" text-anchor="end" class="tick">{fraction:.0%}</text>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<style>text{{font-family:Arial,sans-serif;fill:#243746}}.title{{font-size:23px;font-weight:700}}.sub{{font-size:14px;fill:#5d6c78}}.axis{{stroke:#475c68;stroke-width:1.5}}.grid{{stroke:#e0e6e9;stroke-width:1}}.tick{{font-size:12px}}.legend{{font-size:14px}}</style>
<rect width="100%" height="100%" fill="white"/><text x="{left}" y="35" class="title">Risk–coverage curves on synthetic held-out scenes</text>
<text x="{left}" y="58" class="sub">Evaluation trace under selected simulator assumptions — not real VLM performance</text>
{''.join(ticks)}<line x1="{left}" y1="{top+plot_h}" x2="{left+plot_w}" y2="{top+plot_h}" class="axis"/><line x1="{left}" y1="{top}" x2="{left}" y2="{top+plot_h}" class="axis"/>
{''.join(elements)}<text x="{left+plot_w/2}" y="{top+plot_h+57}" text-anchor="middle" class="legend">Coverage (accepted fraction)</text>
<text x="25" y="{top+plot_h/2}" text-anchor="middle" transform="rotate(-90 25 {top+plot_h/2})" class="legend">Selective wrong-action risk</text>
<line x1="{left+220}" y1="{height-25}" x2="{left+250}" y2="{height-25}" stroke="#328da0" stroke-width="3"/><text x="{left+258}" y="{height-20}" class="legend">Camera confidence-only</text>
<line x1="{left+465}" y1="{height-25}" x2="{left+495}" y2="{height-25}" stroke="#168978" stroke-width="3"/><text x="{left+503}" y="{height-20}" class="legend">Conditional BEV policy</text></svg>'''
    path.write_text(svg, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=20261202)
    parser.add_argument("--correlations", type=float, nargs="+", default=[0.0, 0.4, 0.8])
    parser.add_argument("--bootstrap", type=int, default=500)
    parser.add_argument("--output", type=Path, default=ROOT / "results" / "synthetic_stress_test")
    args = parser.parse_args()
    results = [run_one(args.seed, rho, args.output, args.bootstrap) for rho in args.correlations]
    summary = {
        "evidence_type": "synthetic sensitivity analysis, not empirical model or dataset evidence",
        "shared_error_sensitivity": [{
            "rho": r["residual_error_correlation_parameter"],
            "methods": r["methods"],
            "matched_coverage_comparison": r["matched_coverage_comparison"],
            "synthetic_failure_detection_ablation": r["synthetic_failure_detection_ablation"],
            "bootstrap_ci_matched_B1_minus_B4": r["scene_bootstrap_95pct_ci_for_matched_coverage_risk_difference_B1_minus_B4"],
        } for r in results],
        "interpretation": "The rho setting is varied by construction to expose sensitivity to cross-view error dependence; it is not learned from data.",
    }
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    write_summary_svg(results, args.output / "risk_by_error_dependence.svg")
    lines = [
        "CrossViewGuard synthetic stress test (simulated labels/predictions; not real VLM results)",
        "rho | coverage | B1 risk @ B4 coverage | B4 risk | BEV calls | matched-risk-difference 95% CI | AUROC(conf / conf+quality)",
    ]
    for result in results:
        comparison = result["matched_coverage_comparison"]
        ablation = result["synthetic_failure_detection_ablation"]
        interval = result["scene_bootstrap_95pct_ci_for_matched_coverage_risk_difference_B1_minus_B4"]
        ci = "n/a" if interval is None else f"[{interval[0]*100:.1f}, {interval[1]*100:.1f}] pp"
        lines.append(
            f"{result['residual_error_correlation_parameter']:.1f} | "
            f"{comparison['coverage']*100:.1f}% | "
            f"{comparison['B1_confidence_only_risk_at_B4_test_coverage']*100:.1f}% | "
            f"{comparison['B4_conditional_risk']*100:.1f}% | "
            f"{result['methods']['B4 learned conditional verification']['trigger_rate']*100:.1f}% | "
            f"{ci} | {ablation['confidence_only_gate_auroc']:.3f}/{ablation['confidence_plus_quality_gate_auroc']:.3f}"
        )
    lines.append("Interpret only as behavior under the stated simulator assumptions; no image/model inference or vehicle data were used.")
    console_summary = "\n".join(lines) + "\n"
    (args.output / "demo_summary.txt").write_text(console_summary, encoding="utf-8")
    print(console_summary, end="")


if __name__ == "__main__":
    main()
