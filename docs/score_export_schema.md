# Precomputed score export for real evaluation

The evaluator expects one row per sample in a CSV, with camera and BEV actions already scored. It is a bridge for the future model/data adapter; it does **not** generate predictions, train the risk estimator, fit temperature scaling, or render BEV.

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

Do not include raw images, dataset media, credentials, or licensed annotations in the GitHub repository. Keep data under the official dataset terms and publish only permitted identifiers, scores, metrics, and code.

## Run

```bash
python scripts/evaluate_scores.py /path/to/scores.csv --output results/real_evaluation.json
```

Thresholds are chosen from validation records only. The evaluator rejects duplicate samples, unknown action labels, malformed scores, and scene leakage. The calibration partition is reserved for the future fitted/calibrated risk estimator. The output compares B0–B4 and includes accepted coverage/risk, verifier trigger rate, and latency/memory fields.

Before treating the output as evidence, document how labels were derived, how risk scores were fit, exact model/quantization versions, dataset release and terms, scene split, hardware, batch size, and whether latencies include preprocessing and BEV rendering.
