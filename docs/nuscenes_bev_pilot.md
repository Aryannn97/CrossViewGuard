# nuScenes mini camera / actor-BEV pilot

## Question

On the same sampled nuScenes-mini keyframes, how do Qwen2.5-VL-3B-Instruct's restricted six-action scores differ when given a six-camera mosaic versus an annotation-derived top-down actor-box raster, and how do camera-only scores change under blur, low light, or loss of the front camera?

This is an emergency, exploratory pilot. It does **not** establish that BEV verification improves driving safety, and the weak labels are not human intent annotations.

## Inputs and labels

- Dataset: official `v1.0-mini` release (10 scenes). The script selects at most eight frames per scene by default, retaining two preceding and two future keyframes for matched one-second motion windows.
- Camera input: six synchronized camera views resized into a labeled 3×2 mosaic. Camera conditions are clean, Gaussian blur, brightness reduction, and front-camera blackout.
- BEV input: rasterized boxes from the current sample's 3D object annotations. The graphic has a forward-up ego-centered grid and coarse actor colors. Mini does not provide the separately distributed HD map expansion, so this is **actor-box BEV**, not a road/map BEV.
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

## Interpretation checklist

Before citing results, inspect the generated summary, label/split counts, error examples, and evaluator JSON. If any split lacks both correct and incorrect camera examples, do not fit/report a calibrated risk gate. Do not present selective risk or calibration metrics as reliable estimates with two test scenes. State exact model, data, prompt, proxy-label rule, split seed, corruption severity, hardware, and limitations. Keep failed or uninformative comparisons as negative results.
