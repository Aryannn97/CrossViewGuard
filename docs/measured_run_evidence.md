# Measured run evidence and artifact map

This page maps the report's claims to the recorded experiment artifacts. It is
intended for reproducibility review, video recording, and final fact checking.
It does not replace fresh image inference and it does not make a vehicle-safety
claim.

## What was actually run

- **Data:** official nuScenes v1.0-mini, ten scenes and 364 eligible keyframes.
- **Model:** frozen `Qwen/Qwen2.5-VL-3B-Instruct` in bfloat16 with SDPA.
- **Hardware:** NVIDIA GeForce RTX 4090; peak allocated memory 7,392 MiB.
- **Inputs per keyframe:** clean six-camera mosaic, Gaussian blur, low light,
  front-camera blackout, and one annotation-derived actor-box BEV.
- **Model work:** 1,820 recorded forward passes: four camera conditions and one
  BEV pass for every keyframe.
- **Split:** six calibration scenes (218 keyframes), two validation scenes (73),
  and two test scenes (73), shuffled with seed 17 and kept scene-disjoint.
- **Targets:** reproducible future-motion proxy actions, not human intent or a
  closed-loop safety label.
- **Post-hoc work:** gate fitting, threshold selection, policy evaluation,
  ablations, failure extraction, and vector-figure generation from frozen scores.

The fixed score archive is
`results/nuscenes_bev_pilot_full_mini/nuscenes_bev_pilot_scores.csv`.
`configs/measured_pilot_manifest.json` records its provenance and pins SHA-256
`78b9cb59edfddd4ab21ef3806a6840bca6ca9e65024aa2bbc10bea99ac990833`.

## Reproduce the reported evaluation

From the repository root:

```bash
python scripts/verify_recorded_provenance.py
python scripts/run_local_demo.py
PYTHONPATH=src python -m unittest discover -s tests -v
```

The first command must print the pinned SHA-256. The second performs CPU-only
replay; it does not call Qwen. The December 13, 2026 verification completed with
29/29 tests passing.

Seven additional report tables are generated deterministically from the same
frozen CSV under
[`results/nuscenes_bev_pilot_full_mini/report_extras/`](../results/nuscenes_bev_pilot_full_mini/report_extras/).
Their sidecar pins the source and output SHA-256 values. The equal-coverage
accepted-error comparison is 167/228 for confidence ranking versus 163/228 for
the pilot gate; its exact paired accepted-wrong test is not significant
(`p=0.7620`). This is a selection comparison, not a BEV correction result.

## Exact replay summary

```text
CrossViewGuard | OFFLINE SCORE REPLAY
Recorded Qwen scores; no new VLM inference; no vehicle safety claim.
Source: 364 keyframes / 10 scenes; test: 73 keyframes / 2 scenes.

Policy                              Coverage  Accepted error   BEV use
B0 camera forced                      100.0%           75.0%      0.0%
B1 confidence-only abstention          88.0%           75.5%      0.0%
B2 BEV-only                           100.0%           90.4%    100.0%
B3 always-on agreement                  0.0%       undefined    100.0%
B4 conditional verification            78.1%           71.5%     21.9%

BEV approvals: 0/64 triggered cases.
Wrong camera-BEV agreements: 41/45 triggered agreements.
Matched 78.1% coverage: confidence-only error 73.2%; gate error 71.5%.
```

## Genuine vector outputs

All diagrams and quantitative plots below are SVG/PDF vector graphics. The
quantitative plots are generated from the committed recorded-score results.

### Implemented architecture

![Recorded inference and CPU replay](../paper/figures/architecture.svg)

### Held-out input accuracy

![Held-out input accuracy](../paper/figures/accuracy.svg)

### Gate feature ablation

![Failure-ranking feature ablation](../paper/figures/feature_ablation.svg)

### Routing sweep

![Coverage, error, and trigger-rate sweep](../paper/figures/trigger_sweep.svg)

### Deterministic held-out failure records

![Three traceable held-out score records](../paper/figures/failure_cases.svg)

## Genuine qualitative inputs

These panels are not AI-generated illustrations. The six camera JPEGs and 3D
box annotations were recovered from the official nuScenes v1.0-mini archive.
The repository's original preprocessing code reconstructed the camera mosaic,
the radius-3.5 Gaussian-blur condition, and the actor-box BEV. Text below each
panel is joined from the immutable recorded-score CSV; inference was **not**
rerun. Exact source filenames and SHA-256 hashes are recorded in
[`assets/evidence/provenance.json`](assets/evidence/provenance.json).

### Recorded wrong agreement under blur

![Genuine nuScenes clean/blur/BEV inputs and recorded routing trace for the wrong-agreement case](assets/evidence/050b2d9c4bb647b7ab4ee94bdb538e1d_result_case_study.png)

The future-motion proxy is `STOP`, while both recorded branches predict
`ACCELERATE`. CrossViewGuard abstains because this row exceeds the fitted risk
threshold and the BEV confidence is below the fixed verifier threshold. The
image demonstrates the actual input representation; it does not establish
that the proxy is the uniquely safe action.

### Recorded correct clean-camera classification

![Genuine nuScenes clean input and actor-box BEV for a recorded correct camera classification](assets/evidence/ed2e7d24f2ad41abb3d37cd9a0ca8e89_clean_evidence.png)

For this held-out row, the weak proxy and recorded camera prediction are both
`MAINTAIN`; the actor-box BEV predicts `ACCELERATE`. It is included to avoid
showing only a failure and to make the cross-view disagreement concrete.

The evidence can be regenerated after downloading the official mini release:

```bash
python scripts/export_nuscenes_evidence.py \
  --dataset-root /path/to/extracted/nuscenes-mini \
  --archive /path/to/v1.0-mini.tgz
```

## Traceable failure examples

The examples below are selected deterministically by declared predicates in
`scripts/extract_failure_cases.py`; they were not hand-picked for appearance.
The original run did not retain raw inputs. The panels above were later
reconstructed from official files by exact sample token. We therefore describe
only the known preprocessing and recorded scores, not an inferred causal scene
story.

| Case | Input | Proxy label | Camera | BEV | Risk | B4 |
|---|---|---|---|---|---:|---|
| Triggered wrong agreement | `050b2d...` blur | STOP | ACCELERATE (0.214) | ACCELERATE (0.236) | 0.663 | ABSTAIN |
| Untriggered wrong camera | `050b2d...` clean | STOP | MAINTAIN (0.209) | ACCELERATE (0.236) | 0.611 | ACCEPT |
| Triggered correct camera | `1ddf7a...` blur | ACCELERATE | ACCELERATE (0.268) | ACCELERATE (0.309) | 0.681 | ABSTAIN |

The fixed routing threshold is 0.660 and the fixed BEV confidence threshold is
0.600. The first row shows that agreement can be wrong; the second shows a
low-risk camera error; the third shows a correct camera prediction rejected by
an unconfident verifier.

## Paper claim to artifact map

| Reported item | Authoritative artifact |
|---|---|
| Split, model, GPU, memory, score hash | `configs/measured_pilot_manifest.json` |
| B0-B4 coverage, error, F1, latency | `results/nuscenes_bev_pilot_full_mini/evaluation.json` |
| Condition accuracy and majority baseline | `results/nuscenes_bev_pilot_full_mini/pilot_results.json` |
| Feature/condition/matched-coverage/sweep diagnostics | `results/nuscenes_bev_pilot_full_mini/ablation.json` |
| Deterministic qualitative examples | `results/nuscenes_bev_pilot_full_mini/failure_cases.json` |
| Reconstructed genuine inputs and file hashes | `docs/assets/evidence/provenance.json` |
| Full paired scores | `results/nuscenes_bev_pilot_full_mini/nuscenes_bev_pilot_scores.csv` |
| Vector report plots | `paper/figures/*.pdf` and `paper/figures/*.svg` |
| CPU replay logs and regenerated outputs | ignored `outputs/local_demo/` after running the demo |

## Interpretation boundary

The camera mosaics and actor-box BEV were scored by a real frozen VLM on real
nuScenes-mini samples. The blur, brightness reduction, and camera blackout are
synthetic input corruptions used for controlled robustness testing. The older
`results/synthetic_demo/` and `results/synthetic_stress_test/` folders exercise
policy behavior under generated assumptions and are not evidence for the final
measured pilot.

The held-out set has only two scenes, the four conditions repeat each keyframe,
and the labels are weak motion proxies. B4's lower aggregate accepted error is
not proof of improved driving safety or successful BEV verification. The most
defensible conclusion is the measured negative result: this actor-box verifier
approved none of the triggered cases and shared many camera errors.
