# CrossViewGuard presentation-preparation handoff

This document is for Harshit and any agent helping create speaker notes, practice questions, or a four-minute presentation. It explains what was built, why it was built, what difficulties occurred, what the results mean, and how to speak about them accurately.

## The 20-second explanation

CrossViewGuard asks whether a driving vision-language model should trust its camera decision, call a bird's-eye-view second opinion, or abstain when camera evidence may have failed. We implemented an exploratory frozen-Qwen pilot on nuScenes-mini. Camera corruptions clearly hurt the model, but our actor-only BEV was also weak, and the risk gate was not reliably calibrated. The project therefore produced a diagnosed negative result and a clear path toward better labels and semantic BEV.

## Why the problem matters

A VLM can produce a fluent, plausible action even when an important camera is dark, blurred, or missing. For autonomous-driving reasoning, plausible language is not enough: the system must know when its evidence is unreliable. Always running a second perception/reasoning branch costs latency and computation. CrossViewGuard studies a selective alternative: accept easy camera cases, invoke BEV only for suspected failures, and abstain when the views cannot support a confident agreement.

## Proposed system versus implemented pilot

Be explicit about this distinction.

### Proposed research system

- Surround-camera VLM with calibrated action probabilities.
- Learned failure-risk gate using confidence and image-quality features.
- Independent semantic BEV verifier with actors, lanes and map topology.
- Agreement and confidence checks.
- Abstention plus a safety fallback.

### Implemented pilot

- Frozen Qwen2.5-VL-3B-Instruct.
- Six nuScenes camera images arranged as a 3×2 mosaic.
- Four camera conditions: clean, blur, low light and front-camera loss.
- Six restricted action candidates.
- Small logistic camera-error gate fitted on calibration data.
- BEV raster made from current-frame ground-truth actor boxes only; no lanes or map.
- Accept/verify/abstain policy and five baselines evaluated from exported scores.

The implemented actor-box BEV is a pipeline probe, not the independent semantic verifier promised by the full design.

## What happened during implementation

The starting repository mainly contained proposal-stage material. Because the presentation deadline was extremely close, the work was narrowed to an evidence-driven pilot that could finish and produce inspectable artifacts.

1. The proposal and rubric were translated into a concrete experimental interface: six actions, camera scores, BEV scores, a failure-risk estimate, an abstention policy, coverage/risk metrics, and resource profiling.
2. A deterministic synthetic study first validated the policy plumbing and B0–B4 comparisons without pretending the simulated numbers were real driving evidence.
3. A small DriveLM sample run confirmed real Qwen multi-camera inference, but it had only nine keyframes and no BEV branch.
4. nuScenes-mini was selected because it provides synchronized surround cameras, ego poses and 3D actor annotations and is small enough for an emergency full run.
5. Weak proxy actions were derived from future ego motion because human action-intent labels were unavailable in the accessible mini data.
6. Actor boxes were rasterized into BEV because the mini archive did not provide the desired map expansion layers and there was no time to train a BEV perception model.
7. The runner was debugged, including an annotation-category lookup error.
8. An initial 80-frame pilot exposed poor label/model alignment but verified the complete score/evaluation path.
9. A RunPod RTX 4090 environment was configured; official mini data and Qwen weights were downloaded to temporary storage.
10. A 10-keyframe smoke run verified all six cameras, schema, GPU use and evaluator compatibility.
11. The full eligible mini run processed 364 keyframes and 1,820 model forwards.
12. Results were evaluated using scene-disjoint calibration, validation and test partitions.
13. A plot-generation bug was caught: the first expanded plots still displayed old 16-frame labels. The generator was fixed to calculate labels dynamically, and plots were regenerated and validated.
14. Only derived CSV, JSON and vector plots were committed. The GPU pod was stopped after retrieval.

## The data and experimental protocol

- Official nuScenes-mini: 10 scenes.
- 364 eligible keyframes.
- Scene-disjoint split: 6 calibration scenes / 2 validation scenes / 2 test scenes.
- Frame counts: 218 / 73 / 73.
- Four paired camera conditions per keyframe.
- One actor-box BEV pass per keyframe.
- 1,820 frozen-model forwards total.
- 1,456 score CSV rows because each frame has four camera conditions.
- Test evidence: 73 frames from only two scenes.
- Weak label distribution: STOP 97, SLOW_OR_YIELD 11, MAINTAIN 208, ACCELERATE 34, LEFT 7, RIGHT 7.

The split is scene-disjoint to prevent near-duplicate frames from the same scene crossing calibration, validation and test. The four corruptions from one frame remain paired and are not independent observations.

## Exact results to remember

### Test accuracy

- Clean camera: 28/73 = 38.4%.
- Gaussian blur: 6/73 = 8.2%.
- Low light: 22/73 = 30.1%.
- Front-camera loss: 17/73 = 23.3%.
- Actor-box BEV: 7/73 = 9.6%.
- Majority baseline: 36/73 = 49.3%.

The clean model does not beat the majority baseline. Do not hide this; it is central to the negative result.

### Gate diagnostics

- Brier score: 0.207.
- Expected calibration error: 0.213.
- Failure-detection AUROC: 0.722.

Interpretation: modest failure-ranking ability, but poor evidence for calibrated probabilities.

### Policy comparison

- B0 camera forced: 100% coverage, 75.0% accepted-action error.
- B1 confidence abstention: 88.0% coverage, 75.5% error.
- B2 BEV only: 100% coverage, 90.4% error.
- B3 always-on agreement: accepted no test rows because camera and BEV agreement/confidence criteria were not met.
- B4 conditional verification: 78.1% coverage, 71.5% accepted-action error, 21.9% BEV trigger rate.

B4's error is 3.5 percentage points lower than B0, but coverage falls by 21.9 points. With only two test scenes, this is descriptive and inconclusive.

### Runtime

- Peak allocated GPU memory: approximately 7.39 GB.
- Median camera forward: 89.6 ms.
- Median BEV forward: 94.8 ms.
- B0 mean forward latency: 107.2 ms.
- B4 mean forward latency: 131.5 ms.
- B4 p95 forward latency: 255.6 ms.
- Always-on agreement mean: 217.4 ms.

The latency supports the cost-aware idea: conditional routing costs less than always-on dual inference. It does not show that the resulting decisions are good.

## What was learned

1. Camera corruption sensitivity is real in this pilot; blur is especially damaging.
2. A VLM's restricted token confidence is not a trustworthy calibrated safety probability.
3. Actor presence alone does not provide enough context to infer driving action. Road topology, lanes, traffic controls, route intent and temporal context matter.
4. The error gate can rank some failures but is not well calibrated.
5. Conditional computation reduces BEV invocation, but the current verifier is too weak to demonstrate reliable risk reduction.
6. Negative results are useful because they isolate what a future verifier actually needs.

## Difficulties and how to explain them

### Proposal-stage starting point

The available repository was at proposal stage, so the experiment, evaluation interface, code, data setup and results had to be assembled under a short recovery timeline. In class, keep this focused on engineering scope: “We narrowed the proposal into a reproducible pilot that could produce honest evidence by the deadline.” Do not discuss interpersonal issues.

### Data access and label mismatch

The ideal DriveBench/nuScenes action annotations were not immediately available as one clean downloadable package. The accessible mini data had cameras and geometry but not the desired human action labels. The compromise was a transparent weak ego-motion proxy, documented as a limitation.

### BEV mismatch

The intended verifier was semantic/map-aware and independent. The available mini setup supported current ground-truth actor boxes. This let the team test the cross-view interface but created an oracle-like, context-poor BEV. Its failure is informative but cannot evaluate the full proposal.

### Compute and time

The local laptop could not reasonably run the full VLM study. A cloud RTX 4090 was used. A smoke-first workflow prevented spending GPU time on a broken full run. Raw data and model weights stayed outside Git.

### Plot correctness

The expanded plot initially retained old hard-coded pilot counts. The issue was caught during artifact review, the summarizer was made dynamic, and both SVGs were regenerated. This is a useful example of why experiment outputs require validation beyond merely finishing inference.

## Four-minute speaking structure

### 0:00–0:35 — Harshit or Aryan: problem

“Driving VLMs can return plausible actions even when a camera is blurred, dark, or missing. CrossViewGuard asks when the system should trust the camera, request a BEV second opinion, or abstain.”

### 0:35–1:15 — system idea

Show the pipeline. Explain that low-risk camera cases are accepted, high-risk cases invoke BEV, and disagreement causes abstention. Immediately label the implemented BEV as actor-box only.

### 1:15–2:00 — experiment

State 364 frames, 10 scenes, scene-disjoint 6/2/2 split, 1,820 forwards, four camera conditions, weak motion labels and frozen Qwen. Mention the RTX 4090 and 7.39 GB peak memory only if it fits.

### 2:00–3:10 — results

Lead with the accuracy plot: clean 38.4%, blur 8.2%, front loss 23.3%, actor-BEV 9.6%. Then summarize B0 versus B4: 75.0% error at full coverage versus 71.5% at 78.1% coverage, with only 21.9% BEV calls. State that this is not a reliable gain.

### 3:10–4:00 — insight and next step

“The pilot confirms failure sensitivity but rejects our simplified verifier. Actor boxes do not provide road topology or driving intent, and our token scores are not well calibrated. The next version needs human-aligned labels, map-aware semantic BEV, more scenes and stronger calibration.”

Aim to finish at 3:40–3:50.

## Likely professor questions and short answers

### Why is BEV worse than camera if it uses ground-truth boxes?

The boxes are geometrically accurate but omit lanes, traffic controls, route intent, static road layout and temporal context. Accurate actors alone do not determine the correct six-way action. The abstract raster also differs from the VLM's image pretraining.

### Why use a VLM instead of a conventional driving model?

The project studies reliability of general-purpose multimodal reasoning systems proposed for driving QA and decision support. The pilot is a diagnostic layer around a frozen VLM, not a claim that a VLM should directly control a vehicle.

### Are the labels ground truth?

No. They are weak future ego-motion proxies used to make the pipeline measurable. This is a major limitation and a reason the results are exploratory.

### Did CrossViewGuard improve accuracy?

No convincing improvement was established. B4 had lower accepted-action error descriptively but also lower coverage, and the test has only two scenes. The honest conclusion is that the current verifier is inadequate.

### Is the gate calibrated?

No. It is a small logistic error gate fit on calibration rows; the restricted token probabilities were not temperature-calibrated. Test ECE was about 0.213, so “calibrated abstention” remains a proposed goal rather than an achieved result.

### Why only ten scenes?

The official mini split was selected for a feasible end-to-end pilot under the time and compute constraints. Scene-disjoint splitting prevents direct leakage, but two test scenes are not enough for generalization claims.

### Why not run BEV for every frame?

Always-on dual inference roughly doubled forward latency in this study. The research idea is to reserve that cost for uncertain camera cases. The current conditional gate triggered BEV on 21.9% of test rows.

### What is the main contribution if the result is negative?

An end-to-end, reproducible diagnostic framework connecting camera corruptions, cross-view scoring, failure gating, abstention, resource profiling and matched baselines, plus evidence showing why actor-only BEV is insufficient.

## Phrases to use

- “Exploratory frozen-VLM pilot.”
- “Weak future-motion proxy labels.”
- “Actor-box BEV without map layers.”
- “Scene-disjoint 6/2/2 split, but only two test scenes.”
- “Modest discrimination, not reliable calibration.”
- “A diagnosed negative result.”
- “Conditional routing reduced verifier calls, but the verifier was too weak.”

## Phrases to avoid

- “We proved safety.”
- “CrossViewGuard reduced risk.”
- “The confidence is calibrated.”
- “Ground-truth driving intent.”
- “Independent BEV perception.”
- “Full nuScenes benchmark.”
- “1,456 independent samples.”
- “Production-ready” or “deployable.”

## Source artifacts for preparation

- Architecture: `docs/assets/crossviewguard_architecture.svg`.
- Accuracy plot: `results/nuscenes_bev_pilot_full_mini/test_accuracy_by_condition.svg`.
- Coverage/error plot: `results/nuscenes_bev_pilot_full_mini/test_policy_coverage_risk.svg`.
- Concise results: `results/nuscenes_bev_pilot_full_mini/pilot_results.json`.
- Complete policy metrics: `results/nuscenes_bev_pilot_full_mini/evaluation.json`.
- Protocol: `docs/nuscenes_bev_pilot.md`.
- Complete project handoff: `docs/LLM_CONTEXT.md`.

## Preparation checklist

- Verify both names on slide 1.
- Keep the implemented/proposed distinction visible.
- Use expanded 73-test-frame figures.
- Say “two test scenes” aloud.
- Rehearse three times and time each run.
- Decide speaker handoff points before rehearsal.
- Check slide upload and display format.
- Prepare the professor-question answers above in your own words.
