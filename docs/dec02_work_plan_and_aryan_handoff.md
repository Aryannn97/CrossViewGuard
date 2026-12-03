# CrossViewGuard: Dec 2–15 work plan and team handoff

**Purpose:** Coordinate the three-hour GPU/results block and give Aryan a self-contained task brief. This document records a plan; proposed runs below are not results until executed and checked in.

## Project state at handoff

- **Project:** CrossViewGuard: Conditional BEV Verification and Calibrated Abstention for Driving VLMs Under Camera Failure.
- **Team:** Harshit Jangam and Aryan Dandwekar.
- **Repo:** <https://github.com/Aryannn97/CrossViewGuard>
- **Current verified backend commit on `main`:** `0f408993b77e689a3de99262b96737a83faedd82` (`Record nuScenes mini pilot results and figures`). The commit was authored and committed by Harshit. Do not create commits in another person's name.
- **Presentation:** Thursday, Dec 3, 2026; 4 minutes for a two-person team. Course logistics say to upload slides before class; Canvas screenshot lists the Dec 3 11:59 PM deadline and extension to Dec 10. Follow the instructor's latest Canvas instructions.
- **Final submission deadline:** Dec 15, per the team's current understanding. It includes a LaTeX conference-style PDF report (50 points), GitHub repo/reproducibility and individual commit history (30), and a <=2-minute accessible demo video (20). The in-class presentation is a separate immediate deliverable.

## What exists and what it does not establish

- Frozen `Qwen/Qwen2.5-VL-3B-Instruct` inference has run on an RTX 4090 using official nuScenes-mini data. The RunPod was stopped and its temporary data/model cache was lost. Derived scores, evaluation JSON, and SVGs remain committed.
- The existing pilot has 80 keyframes across 10 scenes: scene-disjoint 6/2/2 calibration/validation/test; four camera conditions plus one actor-box BEV score per keyframe; 400 VLM forwards. The score CSV has 320 camera-condition rows and repeats the BEV result for each keyframe's four conditions.
- Labels are weak six-way proxies from future ego-motion, not human intent. The BEV raster uses current-frame ground-truth actor boxes/categories, no lane/map layers, and is asymmetric/oracle-like relative to camera perception. It is not an independent BEV perception model.
- Existing held-out test has only 16 keyframes from two scenes. Clean camera accuracy is 5/16 (31.3%) vs 8/16 (50%) majority; blur 1/16, low light 5/16, front-camera loss 3/16; actor-box BEV 1/16. Fitted gate Brier .204, ECE .249, failure AUROC .680. On 64 repeated test rows B0 risk is 78.1% at full coverage; B4 risk is 74.5% at 73.4% coverage and 26.6% verifier triggers. These are exploratory/negative results, not safety evidence or a successful calibration result.
- A larger run can improve the amount of descriptive evidence from this ten-scene mini split, but does not add independent scenes or turn proxy labels into ground truth. Preserve a scene-disjoint split and never tune thresholds on the test set.
- Repo contains the proposal, literature survey, AI novelty/feasibility audit, synthetic policy/stress studies, DriveLM smoke pilot, nuScenes-mini runner/evaluator, unit tests, README, protocol notes, and derived pilot artifacts. See `README.md` and `docs/nuscenes_bev_pilot.md`.
- Existing local verification: 15 tests pass; pilot/evaluator/summarizer compile; evaluator output matched the downloaded run JSON; SVGs parse; Git working tree was clean on `main` after `0f40899`.

## Harshit's three-hour block: 4:00–7:00 PM, Dec 2

**Primary objective:** Attempt a larger run over all eligible nuScenes-mini frames, while preserving the 80-frame run as a fallback. Use a separate output directory; do not overwrite or mix with the committed 80-frame pilot.

### 4:00–4:15 — Start and verify the GPU environment

- Start one RunPod RTX 4090-class pod; record pod name, start time, GPU, free disk, and current hourly rate.
- Clone/pull the reviewed repository and check out the intended branch/commit. Confirm the runner and evaluator are present.
- Install the CUDA-matched PyTorch build and `requirements-nuscenes-pilot.txt`; record exact versions. The previous tested stack was PyTorch 2.8.0+cu128, Transformers 4.57.6, Accelerate 1.16.0, qwen-vl-utils 0.0.14, Pillow 13.0.0, plus nuScenes devkit/pyquaternion.

### 4:15–4:40 — Restore data/model cache and smoke test

- Obtain official nuScenes-mini under its terms; arrange the data root with `v1.0-mini/` and `samples/`. Do not place raw data, credentials, or weights in GitHub.
- Load/download `Qwen/Qwen2.5-VL-3B-Instruct` and inspect all six camera paths.
- Run a tiny smoke test first, e.g. `--frames-per-scene 1`, to verify loading, annotation lookup, GPU memory, output schema, and evaluator compatibility. Stop and debug if it fails; do not start the full run on an unverified setup.

### 4:40–6:00 — Larger full-mini inference (conditional on healthy smoke test)

- Run with a high `--frames-per-scene` (e.g. 100) so the script selects every eligible sample in each scene; the runner caps this at available frames. Keep `--seed 17` so the 6/2/2 scene assignment remains fixed.
- Write to a new temporary output such as `/workspace/cvg_full_mini`, not over `results/nuscenes_bev_pilot`. The run should score clean, blur, low-light, front-camera-loss, and actor-box BEV; expect about five forwards per selected keyframe.
- Save stdout/stderr and run metadata. Check keyframe/scene counts, class counts, split disjointness, row counts, errors, and GPU memory. If it is still running at 6:00 or produces malformed/biased outputs, stop and use the existing checked-in pilot for tomorrow.

### 6:00–6:35 — Evaluate and retrieve only derived artifacts

- Run `scripts/evaluate_scores.py` on the new score CSV with `--risk-source fit`, using calibration labels to fit and validation rows to select thresholds; test labels are for final scoring only.
- Run `scripts/summarize_nuscenes_bev_pilot.py --results-dir <new-output-dir>` after checking its plot subtitles/counts match the expanded run. Update/fix any hard-coded pilot-size labels before using the new plots.
- Download only score CSV, summary/evaluation JSON, logs, and vector SVG/CSV analyses. Do not download/upload the raw image archive or weights into the repo.
- Compare old and new results descriptively. Report the new test frame count and still name the number of held-out scenes (only two); do not present repeated corruption rows as independent samples.

### 6:35–7:00 — Review, update, stop

- If the expanded run passes checks, add it in a separate clearly named results directory, update protocol/README with exact new sample counts and limitations, run tests and `git diff --check`, and review the exact staged path list.
- Commit only reviewed artifacts under the actual contributor's Git identity. Do not stage `context.md`, raw data, checkpoints, temporary outputs, or unrelated files.
- Stop the RunPod and verify it is Not Running / `$0.00 per hour` before leaving. If the run cannot finish, retain the existing committed results and record why; do not leave the pod billing.

**Run command template** (adjust dataset root and output paths to the pod):

```bash
python scripts/run_nuscenes_bev_pilot.py \
  --dataset-root /workspace/data/nuscenes \
  --frames-per-scene 100 --seed 17 \
  --output-dir /workspace/cvg_full_mini
python scripts/evaluate_scores.py \
  /workspace/cvg_full_mini/nuscenes_bev_pilot_scores.csv \
  --risk-source fit \
  --output /workspace/cvg_full_mini/evaluation.json
python scripts/summarize_nuscenes_bev_pilot.py \
  --results-dir /workspace/cvg_full_mini
```

## Aryan's parallel work, Dec 2–3

### By 6:30 PM Dec 2: four-minute slide draft

Prepare a concise deck using the committed artifacts first; Harshit can send updated results if the expanded run succeeds. Suggested five-slide flow:

1. **Title and problem (0:00–0:35):** project name, both team members, why camera failure matters.
2. **Question and design (0:35–1:15):** when should an uncertain camera VLM call for a second opinion or abstain? Diagram must distinguish proposed full system from implemented actor-box pilot.
3. **Data and method (1:15–2:00):** nuScenes-mini, scene split, six-camera mosaic, corruptions, weak future-motion proxy labels, actor-only BEV; say what the BEV actually is.
4. **Evidence (2:00–3:20):** one vector accuracy plot and one coverage/risk plot. Use the expanded run only if verified; otherwise use the existing 80-frame results. Say counts and test-scene count aloud.
5. **What we learned (3:20–4:00):** negative findings, failure reasons as hypotheses, limits, next step. Avoid any claim of proven safety or successful calibration.

Keep text sparse, show team names on slide 1, cite the repo and sources, and rehearse to <=4:00. Do not include an inaccessible live RunPod dependency in the talk. Keep the PPTX/PDF ready for the course submission channel; do not add it to Git unless both teammates decide it belongs there.

### After Harshit sends checked new-run outputs

- Update result numbers/plots only from the verified output directory; preserve the old 80-frame pilot as a separate baseline/archive.
- Independently inspect the score/evaluation artifacts. Own a compact tracked `docs/pilot_failure_analysis.md` with (a) the exact evaluated split and class counts, (b) representative camera/BEV disagreements, (c) what evidence supports each hypothesis, and (d) limitations. Do not infer causes from a handful of examples.
- Make and push that commit using Aryan's own GitHub account after the actual analysis is complete. This is a genuine contribution for the rubric's individual commit-history criterion; never alter or fabricate authorship.

## Harshit and Aryan: Dec 4–15 final work split

- **Harshit:** own inference/evaluation scripts, environment/run instructions, result tables/plots, experiment setup and reproducibility audit; later lead methodology and experiments/results sections of the LaTeX paper.
- **Aryan:** own the four-minute deck and video storyboard/recording; later lead related work/intro and independent failure analysis, and make a meaningful code or documentation contribution based on work he actually performs.
- **Joint:** audit every claim against committed data, write limitations/negative results, rehearse/record the demo, final-render the LaTeX PDF, ensure vector figures remain sharp, and confirm repo visibility/access and each member's real commit history.

## Honest completion estimate and stop criteria

- The proposed complete research system is **not** 80% complete: temperature-scaled action probabilities, map-aware semantic BEV, strong matched benchmark labels, robust risk calibration, and convincing conditional risk reduction are absent.
- The larger mini run is the best short-term improvement available because data/model assets are obtainable and inference is already implemented. Success means more descriptive evidence and stronger reproducibility, not a validated driving safety method.
- The final submission has 70/100 points assigned to the report and video, both still outstanding; repo points depend on README/reproducibility and real contributions from both people. Do not claim an overall 80% completion unless the actual rubric artifacts support it.
- If downloads/setup consume the first 40 minutes, or smoke fails, fall back to the existing measured pilot. A failed/negative run is reportable if logged and analyzed; unfinished inference is not a reason to overstate results.

## Dec 2 full-mini run outcome and updated handoff

The GPU/results block completed. This section supersedes the earlier planned run/checklist above where they describe the full run as pending.

### Verified compute and data

- RunPod `detaudit-recovery-4090` (`b8ehx3jz1dqhn8`), RTX 4090 24 GB, listed at $0.90/hour while running. Installed the pilot requirements; PyTorch 2.8.0+cu128 and Transformers 4.57.6. Official nuScenes-mini and Qwen weights were stored only on ephemeral pod storage/cache.
- A 10-keyframe smoke completed 50 forwards. The expanded run covered all 364 eligible keyframes in all 10 scenes and made 1,820 forwards (four camera conditions plus one actor-box BEV each). Scene-disjoint calibration/validation/test partitions contain 218/73/73 keyframes from 6/2/2 scenes.
- Full run median forward latency: camera 89.6 ms, BEV 94.8 ms; peak allocated GPU memory: 7.39 GB. These are forward-only timings, excluding initialization and decoding.
- Local derived outputs are in `results/nuscenes_bev_pilot_full_mini/`: score CSV, summary/evaluation JSON, condition metrics, concise pilot results, and two vector SVG plots. No raw dataset or model weights are included. Score CSV has 1,456 rows (364 keyframes × 4 camera conditions) across 10 unique scenes; split scene assignments are disjoint.

### Exploratory held-out results

| Input | Correct / 73 test keyframes | Accuracy |
|---|---:|---:|
| Clean camera | 28/73 | 38.4% |
| Gaussian blur | 6/73 | 8.2% |
| Low light | 22/73 | 30.1% |
| Front-camera loss | 17/73 | 23.3% |
| Actor-box BEV | 7/73 | 9.6% |

The test majority baseline is 36/73 (49.3%). Fitted camera-error gate test metrics: Brier 0.207, ECE 0.213, failure AUROC 0.722; this is not good evidence of calibrated probabilities. On 292 paired test rows (73 frames × 4 conditions), B0 forced-camera error is 75.0% at 100% coverage. B4 has 71.5% accepted-action error at 78.1% coverage and triggers BEV 21.9% of the time. This small descriptive difference comes with reduced coverage and only two test scenes; it does not establish a reliable risk reduction. Treat repeated conditions as paired observations, not independent scenes.

The six-way labels are weak future-motion proxies, not human intent or driving commands. The actor-box BEV uses current ground-truth boxes without lane/map layers and is not an independent perception system. No safety claim is supported. The figure generator now derives frame/scene counts and error labels dynamically; the expanded SVG subtitles have been regenerated and verified.

### Immediate division of work

**Aryan — presentation and independent analysis:** finish a sparse four-minute deck using the full-mini plots and the exact results above. Slide 1 names both team members. Distinguish proposed architecture from implemented actor-box pilot. Include the 73-frame/two-scene test size and proxy-label limitation. Add one slide/note on the negative result. Then independently produce a tracked failure-analysis memo from the CSV, grounded in observed disagreements and clearly labeling causes as hypotheses. Commit using Aryan's own account only for work he actually performs.

**Harshit — backend/reproducibility:** keep the full-mini artifacts separate from the earlier 80-keyframe pilot; finish README/protocol reproducibility instructions, rerun the repo checks, and later lead methodology/results in the LaTeX paper. Practice explaining why B4 is exploratory and why the model/label/BEV setup is not the proposed complete system.

**Joint:** audit deck claims against JSON/CSV and SVGs, rehearse to four minutes, and agree on how to explain limitations. Do not rerun the same ten-scene pilot just to seek a more favorable number. Final report, <=2-minute demo video, and final repository cleanup remain for Dec 15 per current team understanding.

The RunPod was stopped after artifact retrieval; the dashboard showed Not running and $0.00/hour. Its temporary dataset/model cache is gone, so a rerun requires setup and downloads again.
