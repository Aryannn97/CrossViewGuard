#!/usr/bin/env python3
"""Replay CrossViewGuard's recorded-score evaluation and ablations on CPU.

Uses only Python's standard library. No data download, model inference, or GPU
is needed. Generated files go to an ignored output directory by default.
"""
from __future__ import annotations

import argparse
import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path

from verify_recorded_provenance import verify

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results" / "nuscenes_bev_pilot_full_mini"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "outputs" / "local_demo")
    args = parser.parse_args()
    output = args.output_dir.resolve()
    if output.is_relative_to((ROOT / "results").resolve()):
        parser.error("choose an output directory outside the recorded results/ archive")
    try:
        verified_digest = verify()
    except ValueError as exc:
        parser.error(str(exc))
    output.mkdir(parents=True, exist_ok=True)
    source_csv = SOURCE / "nuscenes_bev_pilot_scores.csv"
    for name in (source_csv.name, "nuscenes_bev_pilot_summary.json"):
        shutil.copyfile(SOURCE / name, output / name)

    print("CrossViewGuard | OFFLINE SCORE REPLAY", flush=True)
    print("Recorded Qwen outputs; no new VLM inference. CPU only.\n", flush=True)
    commands = [
        ("Fit the calibration-split gate and evaluate B0-B4", "evaluate_scores.py",
         [str(output / source_csv.name), "--risk-source", "fit", "--output", str(output / "evaluation.json")]),
        ("Regenerate input accuracy and policy vector plots", "summarize_nuscenes_bev_pilot.py",
         ["--results-dir", str(output)]),
        ("Reproduce feature, condition, coverage and verifier ablations", "analyze_nuscenes_ablation.py",
         ["--results-dir", str(output)]),
        ("Extract traceable failure examples from recorded scores", "extract_failure_cases.py",
         ["--results-dir", str(output)]),
    ]
    for index, (label, script, arguments) in enumerate(commands, 1):
        print(f"[{index}/{len(commands)}] {label}...", flush=True)
        result = subprocess.run([sys.executable, str(ROOT / "scripts" / script), *arguments],
                                cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        (output / f"{Path(script).stem}.log").write_text(result.stdout + result.stderr, encoding="utf-8")
        if result.returncode:
            raise SystemExit(f"{script} failed; see {output / (Path(script).stem + '.log')}")

    evaluation = json.loads((output / "evaluation.json").read_text(encoding="utf-8"))
    ablation = json.loads((output / "ablation.json").read_text(encoding="utf-8"))
    summary = json.loads((output / "nuscenes_bev_pilot_summary.json").read_text(encoding="utf-8"))
    lines = [
        "CrossViewGuard | OFFLINE SCORE REPLAY",
        "Recorded Qwen scores; no new VLM inference; no vehicle safety claim.",
        f"Source: {summary['n_keyframes']} keyframes / {summary['n_scenes']} scenes; "
        f"test: {ablation['test_keyframes']} keyframes / {ablation['test_scenes']} scenes.",
        "",
        f"{'Policy':34} {'Coverage':>9} {'Accepted error':>15} {'BEV use':>9}",
    ]
    for method in evaluation["methods"]:
        risk = method["selective_risk"]
        error = "undefined" if risk is None else f"{risk:.1%}"
        lines.append(f"{method['method']:34} {method['coverage']:>9.1%} {error:>15} {method['bev_trigger_rate']:>9.1%}")
    diagnostics = ablation["verifier_diagnostics"]
    matched = ablation["matched_coverage"]
    lines.extend([
        "",
        f"BEV approvals: {diagnostics['approved_triggered_rows']}/{diagnostics['triggered_test_rows']} triggered cases.",
        f"Wrong camera-BEV agreements: {diagnostics['wrong_agreements_on_triggered_rows']}/"
        f"{diagnostics['camera_bev_agreements_on_triggered_rows']} triggered agreements.",
        f"Matched {matched['coverage']:.1%} coverage: confidence-only error "
        f"{matched['confidence_only_error']:.1%}; gate error {matched['pilot_gate_error']:.1%}.",
        "B4's observed selection benefit comes from gate-based abstention.",
        "Labels are weak future-motion proxies; BEV uses annotated actor boxes.",
        "Four conditions repeat each frame; the test contains only two scenes.",
    ])
    text = "\n".join(lines) + "\n"
    (output / "demo_summary.txt").write_text(text, encoding="utf-8")
    provenance = {
        "run_mode": "CPU replay of committed scores; no new model inference",
        "python": platform.python_version(),
        "score_source": "results/nuscenes_bev_pilot_full_mini/nuscenes_bev_pilot_scores.csv",
        "score_sha256": verified_digest,
        "manifest_verified": True,
        "steps": [script for _, script, _ in commands],
        "risk_convention": "No accepted predictions => selective_risk and accepted_accuracy are null.",
        "historical_artifacts": "Recorded results are retained; the replay writes separate outputs.",
    }
    (output / "demo_provenance.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    print("\n" + text, end="")
    print(f"\nResults and vector SVG plots: {output}")


if __name__ == "__main__":
    main()
