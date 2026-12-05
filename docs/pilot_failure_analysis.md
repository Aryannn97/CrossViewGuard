# Independent failure-analysis memo

This memo analyzes the existing 364-keyframe nuScenes-mini pilot. It introduces
no new VLM inference. Observations below come from the expanded score CSV,
`evaluation.json`, `ablation.json`, and the recorded inference source.

## Evidence and unit of analysis

There are 364 keyframes in ten scenes. The scene-disjoint split has 218/73/73
frames in 6/2/2 calibration/validation/test scenes, seed 17. Four camera
conditions repeat each source frame: 292 test rows represent 73 frames from
only two scenes, not 292 independent scenes. Test proxy labels are STOP 36,
MAINTAIN 29, ACCELERATE 7 and LEFT 1; RIGHT and SLOW_OR_YIELD are absent.
All targets are weak future-motion labels, not human commands or safe actions.

## What fails and how we know

Clean camera accuracy is 28/73 (38.4%), below the test majority baseline of
36/73 (49.3%). Blur accuracy is 6/73 (8.2%); actor-box BEV is 7/73 (9.6%).
Both blur and BEV predict ACCELERATE on 72/73 frames. This exposes a narrow
prediction distribution against an imbalanced target. It does not isolate
whether the problem lies primarily in the target, the prompt, the image
representation or the frozen model.

B4 triggers 64/292 test rows and approves zero. Triggered-test BEV confidence
maxes out at .308589, below the fixed .6 threshold; across all splits the
maximum is .485483. Camera/BEV agree on 45 triggered rows and are wrong on 41.
Thus agreement alone would admit many proxy-label errors. The existing .6
threshold is a fixed policy setting, not an achieved validation-calibrated BEV
operating point. Neither lowering it using test failures nor declaring zero
coverage to be zero risk is a defensible repair.

B4 consequently equals gate-only abstention on this export: 228 accepted rows,
163 wrong, 71.49% accepted error. At that same acceptance count, confidence-only
ranking makes 167 errors (73.25%). The four-error difference is descriptive;
two test scenes do not support a strong population claim. The BEV adds a
reconstructed 24.3 ms mean branch cost while approving no actions. That is an
additive replay calculation, not a measured online gate-only deployment.

The gate's AUROC is .7216, but ECE .2134 and Brier .2068 do not support reliable
error probabilities. Confidence plus margin already gives AUROC .7180;
condition flags add only .0036. These flags encode known clean/corrupt status
and front-loss fraction, rather than a learned pixel-level failure detector.

## Selection effects by condition

| Condition | B0 error | B4 coverage | B4 accepted error |
|---|---:|---:|---:|
| Clean | 61.6% | 100.0% | 61.6% |
| Blur | 91.8% | 41.1% | 93.3% |
| Low light | 69.9% | 80.8% | 64.4% |
| Front loss | 76.7% | 90.4% | 78.8% |

The aggregate improvement partly changes the mix of accepted conditions. Blur
and front-loss conditional error increase after selection. Report this
alongside overall risk instead of describing uniform corruption robustness.

## Reproducible examples

Run `python scripts/extract_failure_cases.py`. This sorts test sample IDs and
selects the first row matching each declared predicate; it does not optimize
examples by how persuasive their scores look. Full records are committed as
`results/nuscenes_bev_pilot_full_mini/failure_cases.json` and `.csv`.

1. **Wrong agreement rejected:** frame
   `050b2d9c4bb647b7ab4ee94bdb538e1d:gaussian_blur`, scene
   `e233467e827140efa4b42d2b4c435855`. Proxy STOP, both predictions ACCELERATE;
   camera/BEV confidence .214/.236, gate risk .663. B4 abstains.
2. **Wrong camera accepted:** the same frame under `clean`. Proxy STOP, camera
   MAINTAIN, BEV ACCELERATE; gate risk .611 falls below .660, so B4 accepts.
   A below-threshold risk score is not proof of correctness.
3. **Correct camera rejected:** frame
   `1ddf7a48af3d43be8763f154974f09ce:gaussian_blur`, scene
   `d25718445d89453381c659b9c8734939`. Proxy and both predictions ACCELERATE;
   risk .681 triggers, but BEV confidence .309 fails .6. B4 abstains despite
   the correct camera classification.

Raw scene images are absent from the repository. These are score-level
examples; no unobserved pedestrian, signal, intersection or vehicle behavior
is inferred from an identifier.

## Candidate explanations and limits

- **Input/prompt alignment:** the recorded prompt says the ego vehicle is at
  the bottom center; the renderer puts the ego origin at image center.
- **Category simplification:** vehicle.* is checked before bicycle/motorcycle,
  so those classes receive the general vehicle color despite a bicycle branch.
- **Missing context:** the BEV contains privileged current actor boxes but no
  lanes, signals, route, velocity or history. Its privilege does not make it
  a complete or necessarily informative action input.
- **Target ambiguity:** the rule predicts observed motion, and its speed-change
  threshold is .75 m/s, not .75 m/s^2; near-one-second windows do not make those
  definitions identical. Single-frame evidence cannot resolve every future.
- **Shared model:** both branches use the same frozen backbone. Separate passes
  do not imply independent errors.

The first two are source-code facts; their causal impact was not measured.
The others are plausible contributors. No new run was made to separate them.
The negative result is bounded to this task, data, prompt, renderer and model;
it does not refute map-aware BEV or establish a general safety improvement.

## Implications

Finish the report around this diagnosis. Keep temperature scaling, audited
targets, aligned rendering/prompts, richer semantic/temporal BEV, independent
perception, noisy-BEV tests and more test scenes as future work. The current
deliverable is reproducible evidence and a clear failure explanation, rather
than a retrospectively repaired experiment. The paper cites prior driving,
BEV, calibration and selective-classification work for that interpretation.
