# Precomputed score export for real evaluation

The evaluator expects one row per sample in a CSV, with camera and BEV actions already scored. It does **not** generate predictions, fit temperature scaling, or render BEV. It can either consume a precomputed risk score or fit a small error-risk gate using calibration-split labels.

## Required columns

| Column | Meaning |
|---|---|
| `sample_id` | Unique frame/question identifier |
| `scene_id` | nuScenes scene token or another stable scene grouping key |
| `split` | `calibration`, `validation`, or `test`; assign whole scenes to one split |
| `corruption` | `clean`, `blur`, `low_light`, `occlusion`, `camera_loss`, or documented variant |
| `label` | Audited ground-truth action in the six-class taxonomy |
| `camera_action`, `camera_confidence` | Camera branch action and its score in `[0,1]` |
| `estimated_camera_error_risk` | Risk score generated without test labels; document its model/features |
| `bev_action`, `bev_confidence` | Independent BEV branch action and score |
| `camera_latency_ms`, `bev_latency_ms` | Measured end-to-end branch latency for the declared hardware/batch setup |
| `camera_peak_gpu_memory_mb`, `bev_peak_gpu_memory_mb` | Peak memory observed for each branch |

Optional risk-gate features are `camera_margin`, `quality_score`, and
`missing_view_fraction`. When present and populated in every row, the fitted
gate uses them in addition to camera confidence. `quality_score` and
`missing_view_fraction` must be in `[0, 1]`. Features must be measured per
example and must not be derived from ground-truth labels.

Do not include raw images, dataset media, credentials, or licensed annotations in the GitHub repository. Keep data under the official dataset terms and publish only permitted identifiers, scores, metrics, and code.

## Run

```bash
python scripts/evaluate_scores.py /path/to/scores.csv --output results/real_evaluation.json
```

To fit the error-risk gate using only rows marked `calibration`, then select
its trigger threshold using only `validation`, use `--risk-source fit`:

```bash
python scripts/evaluate_scores.py /path/to/scores.csv --risk-source fit --output results/real_evaluation.json
```

The gate is an L2 logistic regression predicting whether the camera action is
wrong. It uses camera confidence and any optional risk features populated for
all rows. The held-out test split reports Brier score, expected calibration
error, and failure-detection AUROC. These metrics are only as valid as the
provided predictions and labels; the evaluator does not itself run a VLM.

Thresholds are chosen from validation records only. The evaluator rejects duplicate samples, unknown action labels, malformed scores, and scene leakage. The calibration partition fits the gate only when `--risk-source fit` is selected. The output compares B0–B4 and includes accepted coverage/risk, verifier trigger rate, test calibration/failure-detection metrics, and latency/memory fields.

When a policy accepts zero rows, `selective_risk` and `accepted_accuracy` are
undefined and newly generated JSON encodes them as `null`. Display them as a
dash or `undefined`, alongside zero coverage. The historical committed pilot
JSON used `0.0` for these fields; check `accepted` before interpreting that
archive. The local replay writes corrected outputs separately.

Before treating the output as evidence, document how labels were derived, how risk scores were fit, exact model/quantization versions, dataset release and terms, scene split, hardware, batch size, and whether latencies include preprocessing and BEV rendering.
