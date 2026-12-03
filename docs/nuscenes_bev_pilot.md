# nuScenes mini camera / actor-BEV pilot

## Question

On the same sampled nuScenes-mini keyframes, how do Qwen2.5-VL-3B-Instruct's restricted six-action scores differ when given a six-camera mosaic versus an annotation-derived top-down actor-box raster, and how do camera-only scores change under blur, low light, or loss of the front camera?

This is an emergency, exploratory pilot. It does **not** establish that BEV verification improves driving safety, and the weak labels are not human intent annotations.

## Inputs and labels

- Dataset: official `v1.0-mini` release (10 scenes). The script selects at most eight frames per scene by default, retaining two preceding and two future keyframes for matched one-second motion windows.
- Camera input: six synchronized camera views resized into a labeled 3×2 mosaic. Camera conditions are clean, Gaussian blur, brightness reduction, and front-camera blackout.
- BEV input: rasterized boxes from the current sample's 3D object annotations. The graphic has a forward-up ego-centered grid and coarse actor colors. Mini does not provide the separately distributed HD map expansion, so this is **actor-box BEV**, not a road/map BEV.
- The BEV receives current ground-truth annotation boxes and categories. This makes the BEV input oracle-like and asymmetric with camera perception; it is not an independently sensed or predicted BEV. The measured BEV score should not be interpreted as a deployable verifier result.
- Weak target: map the change in ego speed/course over consecutive one-second windows (nuScenes keyframes are sampled at 2 Hz) to one of STOP, SLOW_OR_YIELD, MAINTAIN, ACCELERATE, LEFT, RIGHT. Future poses are used only for target generation. Neither the current camera mosaic nor BEV renderer sees future poses or the target. This proxy can be noisy and must not be interpreted as a human-command label.
- Splits: deterministic 6/2/2 scene split into calibration/validation/test. All corruptions from a source sample remain in its scene split. Ten scenes give very weak uncertainty estimates; the held-out split has only two scenes.
- Scores: Qwen candidate-digit logits over six single-token choices are softmax-normalized. These are restricted-choice scores, not naturally calibrated probabilities. `evaluate_scores.py --risk-source fit` fits its logistic camera-error gate on calibration rows only and selects thresholds on validation rows; report test metrics as exploratory due to the tiny number of scenes and proxy labels.

## Run

Obtain the dataset under the applicable nuScenes terms and arrange the root so it contains `v1.0-mini/` and `samples/`. The official mini archive includes sample data but does not imply access to map-expansion layers. Do not upload raw images, annotation JSON, or model weights to this repository.

```bash
python -m pip install -r requirements-nuscenes-pilot.txt
python scripts/run_nuscenes_bev_pilot.py \
  --dataset-root /data/sets/nuscenes \
  --frames-per-scene 8 \
  --output-dir results/nuscenes_bev_pilot
python scripts/evaluate_scores.py \
  results/nuscenes_bev_pilot/nuscenes_bev_pilot_scores.csv \
  --risk-source fit \
  --output results/nuscenes_bev_pilot/evaluation.json
```

Model initialization, image decoding, and model forwarding are part of end-to-end cost but only forward latency is stored per row. The CSV has one row per camera condition and keyframe; the paired BEV prediction is reused for each condition. These are repeated measures, not independent samples. The score-evaluator's ordinary row-level metrics do not provide cluster-aware confidence intervals for this real pilot.

## Measured pilot results (2026-12-02)

The fixed run used 80 keyframes across 10 scenes (48 calibration, 16 validation, 16 test keyframes), 4 camera conditions per keyframe, and 1 actor-BEV pass per keyframe: 400 forward calls total. The scene split is deterministic with seed 17. Frozen Qwen inference ran on one RTX 4090; peak allocated memory including the model was 7,392 MB. Median forward latency was 91.4 ms for camera mosaics and 97.6 ms for actor BEV. These are forward-pass timings, not full end-to-end response latency.

| Test input | Correct / 16 | Accuracy | Majority baseline |
|---|---:|---:|---:|
| Camera clean | 5 / 16 | 31.3% | 50.0% |
| Camera blur | 1 / 16 | 6.3% | 50.0% |
| Camera low light | 5 / 16 | 31.3% | 50.0% |
| Camera front view lost | 3 / 16 | 18.8% | 50.0% |
| Actor-box BEV | 1 / 16 | 6.3% | 50.0% |

The test label mix is STOP 8, MAINTAIN 6, LEFT 1, ACCELERATE 1; SLOW_OR_YIELD and RIGHT are absent from this test slice. Across all pilot keyframes the labels are STOP 22, SLOW_OR_YIELD 2, MAINTAIN 46, ACCELERATE 5, LEFT 3, RIGHT 2, so the six-way target is severely imbalanced.

The calibration-split logistic error gate (camera confidence, margin, quality flag, missing-view fraction) had test Brier 0.204, ECE 0.249, and failure-detection AUROC 0.680. These poor test calibration metrics do not support calling the gate calibrated. On 64 repeated test rows (16 keyframes × 4 camera conditions), B0 forced camera prediction had 78.1% selective risk at 100% coverage. B4 conditional verification had 73.4% coverage, 74.5% risk among accepted actions, a 26.6% BEV trigger rate, and 132.5 ms mean / 241.9 ms p95 forward latency. B4 therefore gives only a small exploratory risk difference while abstaining more often; this is not evidence of successful risk reduction. The test contains two scenes, and conditions are repeated on each source frame.

The main negative result is that the model's action predictions are weak against these motion-proxy labels, blur degrades accuracy sharply, and the actor-only BEV does not provide a useful action verifier. Likely contributing factors include the weak label heuristic, severe class imbalance, lack of road topology/map context, and distribution mismatch between a six-view mosaic/abstract BEV and the VLM's pretraining. These are hypotheses, not causal findings.

Aggregate the run outputs and regenerate both vector plots with:

```bash
python scripts/summarize_nuscenes_bev_pilot.py
```

Committed derived artifacts include the score CSV, run summary, fitted-gate evaluation, split/condition metrics, a concise JSON interpretation, and vector SVGs. Dataset images, annotation files, and model weights remain outside the repository.

## Interpretation checklist

Before citing results, inspect the summary, label/split counts, error examples, and evaluator JSON. The current run does contain both correct and incorrect predictions in calibration, but its held-out reliability metrics are poor. Do not describe the fitted logistic error gate as successfully calibrated. Do not present selective risk or calibration metrics as reliable estimates with two test scenes. State exact model, data, prompt, proxy-label rule, split seed, corruption severity, hardware, and limitations. Keep failed or uninformative comparisons as negative results.

## Expanded full-mini run (2026-12-02)

A second, separate run scored all 364 eligible keyframes across the same 10 nuScenes-mini scenes (`--frames-per-scene 100 --seed 17`). It produced 1,820 model forwards: four camera variants and one actor-box BEV pass per frame. Scene-disjoint calibration/validation/test counts are 218/73/73 keyframes from 6/2/2 scenes. Derived artifacts are saved separately at `results/nuscenes_bev_pilot_full_mini/`; the original 80-keyframe run above is preserved as a separate pilot.

| Held-out test input | Correct / 73 | Accuracy |
|---|---:|---:|
| Camera clean | 28/73 | 38.4% |
| Camera blur | 6/73 | 8.2% |
| Camera low light | 22/73 | 30.1% |
| Camera front view lost | 17/73 | 23.3% |
| Actor-box BEV | 7/73 | 9.6% |

The test majority baseline is 49.3%. The fitted camera-error gate has Brier 0.207, ECE 0.213, and failure AUROC 0.722 on test. Across 292 paired test condition rows, B0 forced camera has 75.0% error at full coverage; B4 conditional verification has 71.5% accepted-action error at 78.1% coverage and a 21.9% BEV trigger rate. This is a modest descriptive difference with reduced coverage, from only two test scenes; it is not evidence of reliable risk reduction. The label, BEV, calibration and generalization caveats above apply without change. Median forward latency was 89.6 ms camera and 94.8 ms BEV, with 7.39 GB peak allocated memory on an RTX 4090. These exclude end-to-end overhead.

The summarizer regenerates these run-specific figures dynamically. The expanded pilot remains exploratory and does not validate a safety system.
