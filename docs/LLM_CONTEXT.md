# CrossViewGuard: authoritative LLM handoff

## December 12 rubric and evidence update

- Canvas displays a due date of **December 15, 2026 at 11:59 p.m.** and a hard
  cutoff of **December 16 at 5:00 p.m.** Confirm the Canvas account timezone.
- The video must be at most two minutes and include at least one full minute of
  a real person speaking on camera, face clearly visible, with full name shown.
  `video/script_and_storyboard.md` now keeps a presenter visible for about 102
  seconds and uses picture-in-picture evidence rather than passive slide reading.
- `docs/measured_run_evidence.md` maps every main result to committed JSON/CSV,
  includes the exact CPU replay transcript, and embeds five genuine vector
  evidence figures. Controlled camera corruptions remain explicitly labeled.
- `scripts/export_nuscenes_evidence.py` reconstructs two genuine held-out input
  cases from the official nuScenes v1.0-mini archive. The wrong-agreement and
  correct-camera panels are committed under `docs/assets/evidence/`; their
  provenance JSON pins the 4,168,148,189-byte archive, all 12 source JPEGs,
  annotation tokens, frozen score CSV and outputs with SHA-256. This is a
  preprocessing reconstruction joined to recorded scores, not fresh inference.
- The README now foregrounds the real 364-keyframe nuScenes/Qwen run and no
  longer contains the sentence describing when either teammate joined.
- All eight bibliography entries were checked against primary publication
  pages. BEV-InMLLM authorship/venue and DriveLM's ECCV metadata were corrected.
- A fresh December 12 audit verified the score SHA-256, reproduced the CPU demo,
  passed all 29 tests, rebuilt the IEEE PDF, and visually inspected every page.
  The PDF remains a review draft only because the hosted video URL is pending.

## December 9 final-integration status

- Aryan's report/demo commit `aa736fd` was reviewed and merged without
  squashing, so both teammates' real authorship remains visible.
- Harshit's follow-up commit `79c2193` corrects the recorded-score provenance,
  identifies the original score-archive commit, refreshes the repository map,
  and adds a regression test for the evidence SHA-256.
- `PYTHONPATH=src python3 -m unittest discover -s tests -v` passes all 29 tests,
  including independent archive-tampering and split/accounting regressions.
- Seven deterministic report exports now live under
  `results/nuscenes_bev_pilot_full_mini/report_extras/`, with source/output
  hashes and byte-identical regeneration tests. The exact paired
  accepted-wrong comparison at equal coverage gives `p=0.7620`.
- `python3 scripts/run_local_demo.py` reproduces the 364-keyframe results and
  central negative finding without a GPU or fresh VLM inference.
- The seven-page IEEE report builds from source with Tectonic; its quantitative
  plots and architecture diagram are vector graphics. A full-width genuine
  nuScenes failure case keeps the clean/blur/BEV decision trace readable at
  paper size. The committed PDF remains a review draft only because the final
  hosted video URL is not yet available.
- The integrated history is on public default branch `main`, including
  acceptance record `9245fd8`; PR #1 is recorded by GitHub as merged. All 47
  relative links in the current main README resolve to local files.
- Remaining human-dependent work: confirm the Canvas account timezone; record
  and upload the <=2-minute on-camera demo; verify its
  public/SJSU viewing permission; insert that URL into the report and README;
  rebuild/inspect the final PDF; then submit the PDF, repository URL and video
  URL. No new model experiment is required for the agreed final scope.

**Latest final-submission scope:** see `docs/final_delivery_plan.md` and
`docs/final_submission_checklist.md`. The December 5 Aryan work completes the
report review draft and CPU demo; earlier completion estimates and pending
prose lists in this historical handoff are superseded by those checklists.

Use this document when a new coding or writing agent takes over the project. Read it together with `README.md`, `docs/nuscenes_bev_pilot.md`, and the committed result JSON files. This is the current state after the Dec 2 expanded experiment; older planning documents may preserve historical plans that have already been completed.

## Project identity

- **Title:** CrossViewGuard: Conditional BEV Verification and Calibrated Abstention for Driving VLMs Under Camera Failure
- **Team:** Harshit Jangam and Aryan Dandwekar
- **Repository:** <https://github.com/Aryannn97/CrossViewGuard>
- **Course track:** Research Track
- **Research lane:** Safety and Evaluation, supported by BEV/fusion and driving VLMs
- **Immediate presentation:** Dec 3, 2026, four minutes for this two-person team
- **Final deadline:** Canvas displays Dec 15, 2026 at 11:59 p.m.; hard cutoff
  Dec 16 at 5:00 p.m. Confirm the account timezone before submission.

## Course deliverables and grading

The final submission totals 100 points:

1. **Conference-style LaTeX report PDF — 50 points.** It needs title/authors/links, a 150–250-word abstract, introduction and contributions, related work, methodology and mathematical/system details, experiments and ablations, resource profiling, failure/negative analysis, conclusion/future work, and references. Architecture diagrams and plots must be vector graphics.
2. **GitHub repository and individual contribution history — 30 points.** The repository must be public or shared with `kaikai.liu@sjsu.edu`, have a clear README and reproducible setup/inference/evaluation instructions, and show meaningful real commits by both teammates.
3. **Accessible video demo — 20 points.** Maximum two minutes; at least one full
   minute must show a real presenter speaking on camera with a clear face and
   displayed full name. Host on public/unlisted YouTube or accessible Google
   Drive; pitch the project and show working or visual results.

The separate Dec 3 presentation is four minutes. It should cover problem/application, landscape/baselines, method, controlled evidence, resource tradeoffs, negative findings, and limitations. Both names must be on slide 1.

## Research question and intended design

The research question is:

> Can conditional BEV verification and calibrated abstention reduce confidently incorrect driving decisions under camera corruption while avoiding the cost of BEV reasoning on every sample?

The proposed system is:

1. A frozen driving VLM scores six actions from surround-view cameras.
2. A calibrated reliability/error-risk gate decides whether camera evidence is trustworthy.
3. Low-risk cases accept the camera action without BEV cost.
4. High-risk cases invoke an independent semantic BEV verifier.
5. Agreement plus adequate verifier confidence accepts the action; disagreement or uncertainty produces `ABSTAIN` and a safety fallback.

The six action labels are `STOP`, `SLOW_OR_YIELD`, `MAINTAIN`, `ACCELERATE`, `LEFT`, and `RIGHT`.

This complete proposed system is not implemented. Always distinguish the proposal from the pilot described below.

## What is actually implemented

The repository contains:

- A conditional accept/verify/abstain policy primitive in `src/crossviewguard/decision.py`.
- Metrics utilities in `src/crossviewguard/metrics.py`.
- A standard-library evaluator in `scripts/evaluate_scores.py` for precomputed camera and BEV score CSV files. It fits a small L2 logistic camera-error gate on calibration rows, selects thresholds on validation rows, and reports held-out test metrics.
- Deterministic synthetic policy and shared-error sensitivity studies in `scripts/run_synthetic_demo.py` and `scripts/run_synthetic_stress_test.py`.
- A small DriveLM real-image smoke runner in `scripts/run_drivelm_vlm_pilot.py`.
- A nuScenes-mini inference runner in `scripts/run_nuscenes_bev_pilot.py`.
- A result summarizer and SVG generator in `scripts/summarize_nuscenes_bev_pilot.py`.
- Unit tests for routing policy, data helpers, annotation loading, gate fitting, and prevention of test-label leakage.
- Proposal, literature survey, novelty/feasibility audit, dataset feasibility analysis, experimental protocol, result CSV/JSON, and vector figures.

## Implemented nuScenes-mini pilot

### Model and inputs

- Frozen model: `Qwen/Qwen2.5-VL-3B-Instruct`.
- Camera input: six synchronized nuScenes camera views combined into a labeled 3×2 mosaic.
- Camera conditions: clean, Gaussian blur, low light, and complete loss/blackout of the front camera view.
- BEV input: an ego-centered raster of current-frame ground-truth 3D actor boxes and coarse categories.
- The BEV has no HD-map, lane, road-topology, or independent perception output. Because it uses ground-truth actor annotations, it is oracle-like and asymmetric with the camera branch.
- Action scores are softmax-normalized logits over six restricted candidate tokens. They are not naturally calibrated probabilities.

### Weak target labels

nuScenes-mini does not provide the intended human driving-action labels. The runner derives weak six-way proxy labels from changes in future ego speed and course over consecutive time windows. These labels are useful for pipeline testing but are noisy and must not be described as human intent, driving commands, or ground-truth policy actions.

### Data split

- Dataset: official nuScenes `v1.0-mini`.
- Ten scenes total.
- Deterministic seed: 17.
- Scene-disjoint split: 6 calibration scenes, 2 validation scenes, and 2 test scenes.
- Expanded run: 364 eligible keyframes; 218 calibration, 73 validation, 73 test.
- Four camera conditions per keyframe create 1,456 CSV rows. These are paired repeated conditions, not 1,456 independent frames.
- One actor-box BEV forward pass is run per keyframe and reused across its four camera-condition rows.
- Total model forwards: 364 × 5 = 1,820.

### Full-dataset label distribution

| Proxy label | Count |
|---|---:|
| STOP | 97 |
| SLOW_OR_YIELD | 11 |
| MAINTAIN | 208 |
| ACCELERATE | 34 |
| LEFT | 7 |
| RIGHT | 7 |

This is severely imbalanced. The test split contains STOP 36, MAINTAIN 29, ACCELERATE 7, and LEFT 1; SLOW_OR_YIELD and RIGHT are absent.

## Experiment process and operational history

The project initially had proposal-stage material and no completed backend experiment. Under the short recovery timeline, the work was narrowed to a reproducible exploratory pilot rather than attempting to train a new model.

1. Existing literature, proposal claims, data feasibility, and repository state were audited.
2. A policy/evaluator interface and deterministic synthetic study were built so all baselines and abstention behavior could be tested without a GPU.
3. A nine-frame DriveLM sample smoke study confirmed real frozen-Qwen image inference but was too small and had no BEV branch.
4. A nuScenes-mini runner was built to align six camera views, generate controlled corruptions, derive weak motion labels, render actor-box BEV, and export paired score rows.
5. An annotation category lookup bug was found and fixed before the measured run.
6. An initial 80-keyframe pilot was executed and preserved in `results/nuscenes_bev_pilot/`.
7. A RunPod RTX 4090 environment was started. Official nuScenes-mini data and Qwen weights were downloaded only to ephemeral pod storage/cache.
8. A 10-keyframe smoke run completed 50 forwards and confirmed schema, GPU memory, camera paths, BEV rendering, and evaluator compatibility.
9. The all-eligible run completed 364 keyframes and 1,820 forwards.
10. The evaluator fitted the risk gate on calibration rows, selected thresholds on validation rows, and evaluated the frozen choices on test rows.
11. Only derived CSV/JSON/SVG artifacts were retrieved. Raw images, annotation archives, and model weights were not committed.
12. The SVG summarizer was found to contain old hard-coded 16-frame plot labels. It was fixed to derive test frame/scene counts and B4 risk dynamically, and the expanded plots were regenerated.
13. CSV counts, split disjointness, JSON parsing, SVG XML, Git paths, authorship, and tests were checked before pushing to `main`.
14. The GPU pod was stopped and verified at $0/hour. Its ephemeral dataset and model cache no longer exist.
15. On December 12, the official mini archive was downloaded again locally to
    reconstruct exact held-out inputs by sample token. No VLM inference was
    rerun; the resulting images are traceable qualitative context for the frozen
    score rows and are covered by a provenance-hash regression.

## Verified expanded results

### Input accuracy on 73 keyframes from two held-out scenes

| Input | Correct | Accuracy |
|---|---:|---:|
| Clean camera mosaic | 28/73 | 38.4% |
| Gaussian blur | 6/73 | 8.2% |
| Low light | 22/73 | 30.1% |
| Front-camera loss | 17/73 | 23.3% |
| Actor-box BEV | 7/73 | 9.6% |
| Test majority baseline | 36/73 | 49.3% |

The clean camera branch does not beat the majority baseline. Blur causes the largest observed drop. The actor-box BEV is not a useful standalone action predictor in this setup.

### Error-gate diagnostics on test

- Brier score: 0.2068.
- Expected calibration error: 0.2134.
- Failure-detection AUROC: 0.7216.

The AUROC indicates modest discrimination between camera success and failure. The Brier/ECE values and restricted token scores do not support calling the system well calibrated.

### Policy comparison on 292 paired test rows

| Method | Coverage | Accepted-action error | BEV trigger | Mean forward latency | p95 forward latency |
|---|---:|---:|---:|---:|---:|
| B0 camera forced | 100.0% | 75.0% | 0.0% | 107.2 ms | 161.5 ms |
| B1 confidence abstention | 88.0% | 75.5% | 0.0% | 107.2 ms | 161.5 ms |
| B2 BEV only | 100.0% | 90.4% | 100.0% | 110.2 ms | 169.9 ms |
| B3 always-on agreement | 0.0% | N/A: accepted nothing | 100.0% | 217.4 ms | 312.7 ms |
| B4 conditional verification | 78.1% | 71.5% | 21.9% | 131.5 ms | 255.6 ms |

B4 has a 3.5 percentage-point lower descriptive accepted-action error than B0, but it also abstains on about 21.9% of rows. The test contains 73 source frames from only two scenes and four repeated conditions per frame. This is not convincing evidence of reliable risk reduction and does not meet the proposal-level success claim.

### Hardware profile

- GPU: NVIDIA RTX 4090 24 GB.
- Peak allocated GPU memory including model: 7,392 MB.
- Median camera forward: 89.6 ms.
- Median actor-BEV forward: 94.8 ms.
- Reported latency measures model forwards only. It excludes model loading, image decoding, preprocessing, rendering, file I/O, network, and complete application response time.

## Main research finding

The useful result is negative and diagnostic:

1. Camera failure sensitivity is visible, especially under blur and front-view loss.
2. Candidate-token confidence is not a reliable calibrated probability.
3. Actor-only BEV lacks road topology and goal context and performs poorly as an action verifier.
4. The conditional gate avoids most BEV calls, but the measured risk difference is small and coupled to lower coverage.
5. Weak labels, severe imbalance, VLM modality mismatch, oracle-like BEV annotations, and only two test scenes limit conclusions.

Likely causes must be presented as hypotheses, not proven causal diagnoses.

## Claims that are allowed

- A real frozen VLM was run end to end on official nuScenes-mini camera data and an annotation-derived BEV representation.
- The implementation generates camera failures, scores both views, fits a small error gate without test-label fitting, and evaluates five routing baselines.
- Blur and front-view loss reduced descriptive camera accuracy relative to clean input in this test split.
- The actor-box BEV verifier and calibration approach were inadequate in this pilot.
- Conditional routing reduced BEV calls to 21.9% and increased mean forward latency from 107.2 ms to 131.5 ms in the measured score rows.
- Negative results reveal concrete requirements for a stronger semantic/map-aware verifier and better target labels.

## Claims that are prohibited

- Do not say CrossViewGuard proved or improved vehicle safety.
- Do not say B4 reliably reduced risk or met the proposal success threshold.
- Do not say the probabilities are successfully calibrated.
- Do not say the BEV is independent perception, map-aware, or deployable.
- Do not call proxy labels human intent or ground-truth driving commands.
- Do not treat 1,456 condition rows as independent examples.
- Do not imply that ten mini scenes constitute a full nuScenes or DriveBench benchmark.
- Do not say clean accuracy beats the majority baseline.

## Repository map for the next agent

- `README.md`: public project summary, implemented/planned distinction, setup, results and limitations.
- `proposal/Project_Proposal.md`: proposal claims and original scope.
- `docs/literature_survey.md`: recent related work.
- `docs/ai_novelty_feasibility_audit.md`: novelty and feasibility critique.
- `docs/dataset_feasibility.md`: dataset/access analysis.
- `docs/nuscenes_bev_pilot.md`: protocol and both measured pilot runs.
- `docs/PRESENTATION_PREP_HANDOFF.md`: presentation understanding and speaking preparation.
- `docs/dec02_work_plan_and_aryan_handoff.md`: historical plan plus completed-run addendum.
- `results/nuscenes_bev_pilot_full_mini/nuscenes_bev_pilot_summary.json`: run counts, hardware and limitations.
- `results/nuscenes_bev_pilot_full_mini/pilot_results.json`: concise test metrics.
- `results/nuscenes_bev_pilot_full_mini/evaluation.json`: complete B0–B4 metrics and fitted gate.
- `results/nuscenes_bev_pilot_full_mini/condition_metrics.csv`: split/condition accuracy.
- `results/nuscenes_bev_pilot_full_mini/nuscenes_bev_pilot_scores.csv`: 1,456 paired score rows.
- `results/nuscenes_bev_pilot_full_mini/*.svg`: presentation/report vector plots.
- `scripts/run_nuscenes_bev_pilot.py`: model/data inference runner.
- `scripts/evaluate_scores.py`: fitted gate and baseline evaluator.
- `scripts/summarize_nuscenes_bev_pilot.py`: dynamic result aggregation and SVG generation.
- `tests/`: 15 unit tests at the Dec 2 verification point.

## Verification commands

From the repository root:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
git diff --check
python3 scripts/summarize_nuscenes_bev_pilot.py \
  --results-dir results/nuscenes_bev_pilot_full_mini
```

The synthetic studies require only Python's standard library:

```bash
python3 scripts/run_synthetic_demo.py
python3 scripts/run_synthetic_stress_test.py
```

A complete VLM rerun requires the official nuScenes-mini archive, a CUDA-compatible PyTorch environment, packages in `requirements-nuscenes-pilot.txt`, and model download access. Raw data and weights are intentionally absent from Git.

## Current completion status

- Technical/backend package: approximately 85% complete.
- Complete final-submission rubric: approximately 40% complete because the 50-point report and 20-point video artifacts are not yet delivered.
- Presentation evidence: ready.
- Presentation deck/rehearsal: separate remaining work.

The technical gaps are temperature-scaled action probabilities, semantic/map-aware BEV, an independent BEV perception source, stronger labels, more held-out scenes, broader ablations, and a convincing risk improvement. These should be written as limitations/future work unless a carefully scoped additional experiment can be completed without jeopardizing final deliverables.

## Remaining division of work

### Harshit

- Audit presentation numbers and own method/results/limitations speaking segment.
- Lead report methodology, experiment setup, results, tables, latency/memory and reproducibility sections.
- Run a fresh-environment test/setup audit and finish README/report links.
- Review final PDF, citations, vector figures and technical video segment.

### Aryan

- Own the presentation deck and opening/conclusion speaking segments.
- Independently write `docs/pilot_failure_analysis.md` from the expanded CSV and commit it under Aryan's actual Git identity.
- Lead report introduction, related work and conclusion/future work.
- Own the <=2-minute video storyboard, recording/editing, upload and permissions.

### Joint

- Rehearse the four-minute presentation and incorporate instructor feedback.
- Compile and inspect the LaTeX PDF.
- Confirm repository visibility or instructor access, video permissions and final links.
- Audit every claim against committed artifacts.

## Git and authorship rules

- Never attribute work to an LLM or add an LLM as author/co-author/co-committer.
- Never commit in the other teammate's name. Each teammate commits work they actually performed under their own GitHub identity.
- Do not fabricate, backdate or rewrite contribution history.
- Do not commit raw nuScenes/DriveLM media, annotation archives, model weights, caches, secrets, API keys, temporary logs or credentials.
- Before every commit, inspect `git status`, staged paths, `git diff --cached`, author and committer.

## Recommended final schedule

- Dec 2 evening: five-slide presentation, numerical audit and rehearsal.
- Dec 3: present and capture instructor feedback.
- Dec 4–6: first complete LaTeX report draft and Aryan failure analysis.
- Dec 7–8: reproducibility audit, failure examples and revisions.
- Dec 9–10: record/edit/upload video.
- Dec 11–12: joint paper, repository and claim review.
- Dec 13–14: buffer, final PDF render and logged-out link checks.
- Dec 15: submit early and verify all artifacts.

Expected remaining effort is five to seven focused team workdays. No broad new GPU run is needed for the presentation or baseline final submission.

## December 5 technical/report progress

Harshit's first final-submission block is complete on branch
`harshit/report-method-results`, commit `a374b79`.

Added and verified:

- `scripts/analyze_nuscenes_ablation.py`: reproducible post-hoc analysis of
  the committed expanded score CSV. It refits gates on calibration rows,
  keeps threshold selection on validation, and scores test once.
- `results/nuscenes_bev_pilot_full_mini/ablation.json`, condition and trigger
  CSVs, and two new report-ready SVGs.
- `tests/test_nuscenes_ablation.py`: regression checks for the key AUROCs,
  64 triggers, zero approvals, 41/45 wrong agreements, and matched-coverage
  errors. The full suite now has 16 passing tests.
- `docs/nuscenes_ablation.md`: protocol, exact findings and interpretation
  boundaries.
- `paper/`: IEEE conference LaTeX scaffold, preliminary 202-word abstract,
  Harshit's complete methodology/experimental setup/results draft, technical
  failure evidence, and vector-PDF figures. Tectonic compiled it successfully
  to a four-page working draft. Introduction, Related Work, final failure
  interpretation, Conclusion and bibliography remain explicit Aryan handoff
  sections; the current fourth page is intentionally sparse until those are
  written.

Exact newly reproduced findings:

- Feature AUROC: confidence 0.563; condition flags 0.603; confidence plus
  flags 0.619; confidence plus margin 0.718; full pilot gate 0.722.
- At the selected threshold, 64/292 test rows trigger BEV and zero are
  approved. Camera and BEV agree on 45 triggered rows; 41 agreements are
  wrong against the proxy label.
- BEV confidence max is 0.309 among triggered test rows, 0.326 across all test
  rows, and 0.485 on validation/all splits. Do not say triggered test BEV
  confidence reached 0.49.
- At matched 78.1% coverage, confidence-only accepted error is 73.2% and the
  pilot gate is 71.5%; random abstention's expected error is the 75.0% forced
  population error.

The branch was pushed to GitHub. Aryan should branch from it (or wait until it
is merged) and author his assigned files under his own Git identity. Do not
squash away either teammate's substantive commits. The next Harshit task is a
fresh-environment reproducibility/README audit after Aryan's prose lands, then
joint numerical and visual review of the complete paper.
