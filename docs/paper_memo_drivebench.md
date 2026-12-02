# Research memo: DriveBench reliability study

**Paper:** Shaoyuan Xie et al., “Are VLMs Ready for Autonomous Driving? An Empirical Study from the Reliability, Data, and Metric Perspectives,” ICCV 2025. [Paper](https://arxiv.org/abs/2501.04003) · [Code and benchmark](https://github.com/worldbench/DriveBench)

## One-sentence claim

Current driving VLMs can produce plausible answers even when visual evidence is degraded or absent; benchmark imbalance and answer-oriented metrics can make this look like robustness, so reliability evaluation must test visual grounding and failure recognition directly.

## What they did

DriveBench evaluates perception, prediction, planning, behavior, and corruption-awareness questions across clean, corrupted, and text-only conditions. The paper reports 19,200 frames, 20,498 QA pairs, 17 input settings, and 12 VLMs. The study identifies 15 corruption types and analyzes model answers with accuracy and language/GPT-based scores. Its analyses include human comparisons, text-only inputs, and selected failure cases. The public DriveBench repository separates QA JSON from image assets and provides evaluation tooling.

## Evidence and interpretation

The paper reports that some VLMs retain performance when pixels are heavily degraded or removed, and that explicit corruption acknowledgement often requires a direct prompt. The authors interpret this as evidence that fluent answers can follow language priors or dataset regularities rather than visual grounding. They also flag single-frame questions that can require temporal context and imbalance in pre-existing driving QA datasets. This supports CrossViewGuard's motivation to detect unreliable evidence and abstain, but does not by itself establish that BEV verification is an effective remedy.

## Reviewer-style critique

**Strengths**

- Broad reliability diagnosis across multiple tasks, corruptions, text-only inputs, and model families.
- Evaluates dataset imbalance and metric behavior instead of treating benchmark accuracy as a complete reliability measure.
- Human comparisons and concrete failure examples make the visual-grounding concern easier to inspect.

**Limitations relevant to CrossViewGuard**

- DriveBench is primarily an evaluation benchmark; its results do not directly test an independent BEV verifier, confidence calibration, abstention coverage, or conditional compute.
- Several planning and prediction questions depend on temporal or contextual information that a single frame may not contain. Those labels should not be mapped mechanically into a six-action taxonomy.
- A synthetic or text-only evaluation can test policy logic but cannot establish camera/BEV error independence or VLM behavior. Those joint errors require paired real branch predictions.
- The benchmark provides valuable corruption conditions, but use in this project depends on obtaining the separate image files and aligning the exact nuScenes sample annotations. The annotation JSON alone is not an executable model experiment.

## CrossViewGuard relationship and bounded extension

The paper motivates a narrow follow-up question: **when an image-based driving action is unreliable, does a separately computed BEV action provide enough independent evidence to justify a selective accept/abstain decision, and how sensitive is that benefit to shared errors?** A reproducible camera-confidence baseline and shared-error sensitivity analysis are suitable minimal components. A real claim requires paired camera and BEV model outputs on matched scenes, scene-disjoint calibration/validation/test splits, and measured verifier cost. The current repository's simulation exercises those comparisons under explicit assumptions only; it is not a reproduction of DriveBench and has not run Qwen or any DriveBench sample.

## Reproduction status

**Not reproduced.** This repository has not downloaded DriveBench images, run its benchmark code, inferred any VLM outputs, or recomputed a paper table. The current synthetic experiment borrows the problem framing and tests policy plumbing. A future reproduction should begin with a tiny matched sample, verify the source split and question-to-action mapping by hand, reproduce one published baseline, then extend one component at a time.
