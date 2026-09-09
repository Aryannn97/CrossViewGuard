# CrossViewGuard

**Conditional BEV Verification and Calibrated Abstention for Driving VLMs Under Camera Failure**

## Project information

| Item | Details |
|---|---|
| Team member | Aryan Dandwekar |
| Repository maintainer | Aryan Dandwekar |
| Selected course track | Research Track |
| Research lane | Safety and Evaluation |
| Supporting technical area | BEV/Fusion and vision-language models for autonomous driving |
| Project type | Individual, research-oriented, evidence-driven semester project |

## Abstract

Driving vision-language models (VLMs) can return plausible and confident decisions even when their camera inputs are blurred, dark, blocked, or missing. CrossViewGuard investigates whether an independent bird's-eye-view (BEV) representation can serve as an on-demand second opinion for these unreliable cases. A frozen Qwen2.5-VL-3B model first predicts a discrete driving action from surround-view camera images. A lightweight reliability gate uses calibrated action scores and image-quality features to decide whether the camera prediction should be accepted or sent for BEV verification. For triggered samples, the same model independently predicts from a semantic BEV raster derived from nuScenes annotations. Agreement supports acceptance; disagreement or low verifier confidence produces `ABSTAIN` and a safety-fallback signal. The system will be evaluated offline on matched DriveBench/nuScenes scenes under clean and corrupted camera conditions. The study focuses on selective risk, calibration, robustness, verifier-use rate, latency, and memory rather than claiming real-world vehicle safety.

## Research question

> Can conditional BEV verification and calibrated abstention reduce confidently incorrect driving decisions under camera corruption while avoiding the cost of BEV reasoning on every sample?

## Proposed contribution

CrossViewGuard does not claim novelty from BEV, VLMs, corruption testing, or uncertainty estimation individually. Its proposed contribution is their use as a single selective safety layer:

1. **Conditional verification:** BEV reasoning runs only when the camera branch is predicted to be unreliable.
2. **Independent cross-view checking:** Camera and BEV actions are produced separately instead of being fused into one always-on prediction.
3. **Calibrated abstention:** Validation-calibrated thresholds control when the system accepts an action or returns `ABSTAIN`.
4. **Cost-aware evaluation:** Safety improvement is evaluated together with verifier trigger rate, latency, and GPU memory.
5. **Verifier stress testing:** Ground-truth semantic BEV establishes an upper bound, followed by noisy and incomplete BEV ablations.

## System overview

```mermaid
flowchart TD
    A["Surround-view cameras + prompt"] --> B["Camera VLM action scores"]
    B --> C["Calibrated reliability gate"]
    C -->|Low estimated risk| D["Accept camera action"]
    C -->|High estimated risk| E["Semantic BEV verifier"]
    B --> F["Camera-BEV agreement check"]
    E --> F
    F -->|Agree and confident| G["Accept verified action"]
    F -->|Disagree or uncertain| H["ABSTAIN + safety fallback"]
```

## Input and output

**Inputs**

- Six nuScenes camera views, arranged as a consistent surround-view mosaic
- A standardized driving-action prompt
- Ego state when available
- A semantic BEV raster containing lanes, the ego vehicle, and annotated nearby actors, used only when verification is triggered

**Outputs**

- One action from `STOP`, `SLOW_OR_YIELD`, `MAINTAIN`, `ACCELERATE`, `LEFT`, or `RIGHT`
- Calibrated confidence and estimated error risk
- Verification status: camera accepted, BEV verified, or abstained
- Runtime measurements and a structured decision log

## Data and scope

- **Primary sources:** DriveBench evaluation data aligned to nuScenes sample and scene tokens
- **Pilot:** nuScenes mini for end-to-end pipeline validation
- **Main scope:** approximately 200-400 unique frames, expanded across clean plus four corruption families to produce roughly 1,000-2,000 evaluation conditions
- **Camera failures:** blur, low light, partial occlusion, and single/multiple-view camera loss
- **Split:** scene-disjoint calibration, validation, and test partitions to prevent nearly identical frames from leaking across splits
- **Label policy:** use behavior/planning items that map unambiguously to the six-action taxonomy; publish the mapping and manually audit a sample

Large datasets, nuScenes media, and model weights will not be committed to this repository.

## Technical approach

1. Run frozen **Qwen2.5-VL-3B-Instruct** on camera mosaics and score the six candidate actions by conditional log likelihood.
2. Apply temperature scaling on a held-out calibration split.
3. Train a small logistic-regression or multilayer-perceptron gate from calibrated probability, top-two margin, entropy, brightness, contrast, blur, and missing-view fraction.
4. Render an ego-centered semantic BEV image from nuScenes annotations for triggered samples.
5. Score the same action set independently from the BEV image.
6. Accept a triggered prediction only when both branches agree and the BEV score passes its validation threshold; otherwise abstain.
7. Repeat evaluation after perturbing BEV positions, deleting actors, and removing map layers.

No large model will be trained from scratch. The VLM remains frozen; only calibration parameters and a small gate are fitted.

## Baselines and ablations

| ID | Method | Purpose |
|---|---|---|
| B0 | Camera VLM, forced prediction | Unprotected baseline |
| B1 | Camera VLM with confidence-only abstention | Tests whether ordinary confidence is sufficient |
| B2 | BEV-only VLM | Measures the verifier as a standalone view |
| B3 | Always-on camera and BEV agreement | Estimates the accuracy and cost ceiling of dual inference |
| B4 | CrossViewGuard conditional verification | Proposed method |

Planned ablations remove image-quality features, remove temperature scaling, vary the trigger threshold, and corrupt the BEV verifier.

## Metrics and success criteria

**Primary metric:** selective wrong-action risk at 80% coverage, computed only over accepted predictions.

**Secondary metrics:** action macro-F1, failure-detection AUROC, risk-coverage AUC, expected calibration error, Brier score, abstention rate, false-abstention rate on clean data, BEV trigger rate, mean/p95 latency, and peak GPU memory.

The proposal-level success targets are:

- At least **20% relative reduction** in selective wrong-action risk at 80% coverage versus the calibrated camera-only baseline
- At least **95% retention** of the camera baseline's clean-input macro-F1
- At least **50% fewer BEV VLM calls** than always-on dual inference
- Average latency no greater than **1.6x** the camera-only baseline
- Results reported with scene-level bootstrap confidence intervals and failure-case analysis

These are experimental targets, not promised results. A negative result remains informative if the evaluation shows when disagreement or semantic BEV fails to predict camera errors.

## Available device and maintainer

- **Development device:** ASUS TUF Gaming A15 laptop running 64-bit Windows 11
- **Processor:** AMD Ryzen 7 6800H with Radeon Graphics, 3.20 GHz
- **Memory:** 16 GB RAM (15.2 GB usable)
- **Graphics:** NVIDIA GeForce RTX 3050 Ti Laptop GPU with 4 GB VRAM, plus integrated AMD Radeon Graphics
- **Storage:** 954 GB total with approximately 95 GB free at the time of the proposal audit
- **Planned experiment compute:** the laptop will handle coding, data preparation, visualization, metrics, and lightweight smoke tests. Full six-camera VLM inference will use one university or cloud NVIDIA GPU with approximately 12-16 GB VRAM. The 4 GB laptop GPU is not treated as sufficient for the full evaluation workload.
- **Physical hardware:** no car, robot, LiDAR, radar, or camera purchase is required
- **Maintainer for Claude Code or other coding assistance:** Aryan Dandwekar

The storage plan uses nuScenes mini and a carefully selected DriveBench subset rather than downloading every available dataset split. Cached VLM scores will be retained, while redundant media and temporary outputs will be removed after validation.

## Repository structure

```text
CrossViewGuard/
|-- README.md
|-- configs/
|   `-- experiment.yaml
|-- docs/
|   |-- ai_novelty_feasibility_audit.md
|   |-- literature_survey.md
|   `-- assets/
|       `-- crossviewguard_architecture.png
|-- proposal/
|   |-- CrossViewGuard_Project_Proposal.docx
|   `-- Project_Proposal.md
|-- src/crossviewguard/
|   |-- __init__.py
|   `-- decision.py
|-- tests/
|   `-- test_decision.py
|-- pyproject.toml
`-- requirements.txt
```

## Current status

- [x] Topic and scope selected
- [x] Initial literature and SOTA survey
- [x] AI novelty and feasibility audit
- [x] Proposal and experiment specification
- [x] Decision-policy skeleton and unit tests
- [x] Device details confirmed
- [ ] DriveBench/nuScenes pilot data prepared
- [ ] Camera-only baseline reproduced
- [ ] Calibration and conditional verifier implemented
- [ ] Full ablations and final report completed

## Proposal-stage verification

The current decision-policy skeleton uses only the Python standard library. Run its smoke tests with:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

Install the research dependencies in `requirements.txt` only when beginning dataset and VLM integration; GPU-specific PyTorch and quantization versions should be pinned after the CUDA environment is confirmed.

## Project documents

- [Literature and SOTA survey](docs/literature_survey.md)
- [AI novelty and feasibility audit](docs/ai_novelty_feasibility_audit.md)
- [Proposal source](proposal/Project_Proposal.md)

## Safety limitation

CrossViewGuard is an offline academic prototype. A wrong benchmark action is used as a safety-relevant error proxy, but this evaluation cannot establish collision avoidance or readiness for deployment in a real vehicle.
