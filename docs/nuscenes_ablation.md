# Expanded nuScenes-mini post-hoc ablations

## Scope

`scripts/analyze_nuscenes_ablation.py` reproduces the ablations used to
diagnose the 364-keyframe pilot. It reads the committed score CSV and fitted
evaluation settings; it does not run Qwen or generate new labels. Every risk
gate is fitted on calibration rows, routing thresholds come from validation,
and test labels are used only for final scoring.

Run:

```bash
python scripts/analyze_nuscenes_ablation.py
```

The command writes the following files under
`results/nuscenes_bev_pilot_full_mini/`:

- `ablation.json`: complete machine-readable analysis and caveats.
- `ablation_by_condition.csv`: B0/B4 coverage, error and triggers by corruption.
- `trigger_sweep.csv`: validation-selected routing sweep and test cost/coverage.
- `gate_feature_ablation.svg`: vector figure for risk-gate feature subsets.
- `trigger_sweep.svg`: vector coverage/error trade-off figure.

## Feature ablation

The calibration-fit gates produced the following held-out failure-detection
AUROC values:

| Gate features | Test AUROC |
|---|---:|
| Camera confidence | 0.563 |
| Known condition flags | 0.603 |
| Confidence and condition flags | 0.619 |
| Confidence and top-two margin | 0.718 |
| Confidence, margin and both condition features | 0.722 |

The top-two action margin carries nearly all of the useful ranking signal.
Adding the two known condition features to confidence and margin changes AUROC
from 0.718 to 0.722. The known flags are pilot metadata, not a deployable
camera-failure detector.

## Routing and verifier diagnosis

At the validation-selected risk threshold of 0.660, the gate triggered 64 of
292 paired test rows. The BEV branch approved none of those rows because its
confidence never reached the 0.6 acceptance threshold. Camera and BEV agreed
on 45 triggered rows, but 41 agreements were wrong against the proxy label.

The exact confidence maxima matter:

- Triggered test rows: 0.309.
- All test rows: 0.326.
- Validation and all splits: 0.485.

Thus, saying that triggered test confidence reached 0.49 would be incorrect;
0.485 occurred on validation. In this pilot, B4 reduces to gate-based
abstention, and the BEV branch adds latency without approving a decision.

At B4's 78.1% test coverage, accepted-action error is 71.5%. Selecting the
same number of rows by camera confidence alone gives 73.2% error. Random
abstention has expected error equal to the forced-camera population, 75.0%.
These small descriptive differences do not establish generalizable risk
reduction.

## Condition breakdown

The gate never triggers on clean test rows. It triggers on 58.9% of blur rows,
19.2% of low-light rows and 9.6% of front-camera-loss rows. The lower overall
accepted error mainly comes from removing many blur rows and some low-light
rows; it does not come from BEV correction. Condition-specific accepted error
can increase because coverage changes which rows remain.

## Interpretation limits

- Only two scenes contribute test rows.
- The 292 test rows repeat 73 source keyframes across four camera conditions.
- Future ego motion provides weak action labels.
- Actor boxes come from privileged nuScenes annotations and omit map layers,
  signals, route context and history.
- Candidate-token softmax scores are not temperature calibrated.
- The sweep is a sensitivity analysis over validation-selected thresholds, not
  a search for a favorable test operating point.

These ablations support failure analysis and method diagnosis, not a safety or
deployment claim.
