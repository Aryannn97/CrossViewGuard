# Synthetic policy demonstration

## Purpose

`python scripts/run_synthetic_demo.py` produces a deterministic run of the five method slots in the proposal: forced camera prediction, camera confidence abstention, BEV-only prediction, always-on agreement, and conditional verification. It shows how an accept/verify/abstain evaluation can be wired and creates a vector SVG for a presentation.

## What the numbers mean

The script generates 60 synthetic scenes with 10 frames per scene. Scenes are split before generation into 12 calibration, 12 validation, and 36 test scenes. Camera and BEV correctness are sampled from hand-chosen rates for clean, blur, low-light, occlusion, and camera-loss cases. Camera confidence is intentionally allowed to remain high on some corrupted, incorrect predictions. A predeclared risk heuristic combines camera uncertainty and a simulated image-quality score; the trigger threshold is chosen on validation data to target a 30% verifier budget. Test labels are not used to select that threshold.

This is an **illustrative simulation**, not an experiment on a driving VLM. The generated labels, predictions, corruption types, confidence scores, and accuracy rates are assumptions encoded in the script. The gate is not a trained model and its risk output is not a calibrated probability. The simulation has no real camera frames, nuScenes map/annotation rendering, DriveBench questions, Qwen calls, GPU/latency/memory measurements, or statistical confidence intervals. Agreement with a shared simulated label can make the always-on verifier appear unrealistically strong.

Use the results to explain the planned decision flow and show a reproducible artifact, not to claim the proposal's success targets were met. A real evaluation must replace the synthetic generator with scene-disjoint model scores and labels, calibrate only on held-out scenes, report test results once, and include failures and resource costs.

## Outputs

- `results/synthetic_demo/metrics.json`: baseline metrics and per-corruption breakdown.
- `results/synthetic_demo/test_predictions.csv`: generated held-out synthetic records.
- `results/synthetic_demo/coverage.svg`: vector chart of accepted coverage by method. The chart title labels its synthetic status.

## Reproduction

Run from the repository root with Python 3.10 or later:

```bash
python scripts/run_synthetic_demo.py
```

The default seed is 249. To choose another output directory, use `--output PATH`. A changed seed requires regenerating and relabeling outputs; do not compare different seeds as if they were matched experimental runs.
