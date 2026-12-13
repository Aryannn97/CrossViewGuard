# CrossViewGuard

**Conditional BEV Verification and Calibrated Abstention for Driving VLMs Under Camera Failure**

CrossViewGuard is a reproducible negative-results study of whether an
annotation-derived actor-box bird's-eye view can verify a frozen driving VLM
under camera failure. On 292 paired held-out conditions, conditional routing
reduced accepted error from 75.0% at full coverage to 71.5% at 78.1% coverage,
but the BEV verifier approved **0 of 64** triggered rows: the observed selection
effect came from abstention, not successful cross-view correction.

| Frozen-score policy | Coverage | Accepted error | BEV calls |
|---|---:|---:|---:|
| B0 forced camera | 100.0% | 75.0% | 0.0% |
| B4 conditional verification | 78.1% | 71.5% | 21.9% |

**Links:** [report review PDF](paper/CrossViewGuard-report-review.pdf) ·
[public repository](https://github.com/Aryannn97/CrossViewGuard) ·
video URL pending recording and permission verification

Reproduce the committed evidence on CPU—these commands replay frozen scores;
they do not rerun Qwen inference:

```bash
python scripts/verify_recorded_provenance.py
python scripts/run_local_demo.py
PYTHONPATH=src python -m unittest discover -s tests -v
```

All headline numbers map to the frozen CSV and provenance manifest. See the
[measured-run evidence map](docs/measured_run_evidence.md),
[report-only derived tables](results/nuscenes_bev_pilot_full_mini/report_extras/),
and [team contribution record](CONTRIBUTIONS.md).

## Final study and deliverables

The final study is the existing **364-keyframe negative-results pilot**. The
original subtitle above records the proposal; calibration and a semantic/map-aware
verifier were not achieved. The current report is titled *CrossViewGuard: A
Negative-Results Study of Conditional BEV Verification for Driving VLMs*.

- [IEEE report review draft](paper/CrossViewGuard-report-review.pdf): complete
  sections, references and vector figures; team review and video URL are pending.
- [LaTeX source and build instructions](paper/README.md).
- [Independent failure analysis](docs/pilot_failure_analysis.md) and
  [traceable score records](results/nuscenes_bev_pilot_full_mini/failure_cases.json).
- [On-camera video script/storyboard](video/script_and_storyboard.md): target
  1:55, with at least one minute of a real presenter speaking on camera, face
  visible and full name displayed; recording and accessible hosting are pending.
- [Agreed scope and dates](docs/final_delivery_plan.md): Canvas due December 15,
  2026 at 11:59 p.m.; hard cutoff December 16 at 5:00 p.m. The Canvas account
  timezone should still be checked before submission.
- [Submission audit](docs/submission_audit.md): verified checks,
  provenance correction, and remaining human/publication steps.

The CPU demo below replays recorded model scores. No fresh VLM inference or
semantic-BEV expansion is planned for this final submission.

## Project information

| Item | Details |
|---|---|
| Team members | Aryan Dandwekar; Harshit Jangam |
| Repository maintainers | Aryan Dandwekar; Harshit Jangam |
| Selected course track | Research Track |
| Research lane | Safety and Evaluation |
| Supporting technical area | BEV/Fusion and vision-language models for autonomous driving |
| Project type | Two-person, research-oriented, evidence-driven semester project |

## Abstract

Driving vision-language models (VLMs) can return plausible decisions when camera inputs are blurred, dark, blocked, or missing. CrossViewGuard studies whether a bird's-eye-view (BEV) representation can serve as an on-demand second opinion, with abstention when evidence is weak. The proposed design uses a camera VLM, an error-risk gate, and a separate BEV action score. The current implementation is a limited pilot: frozen Qwen2.5-VL-3B inference on nuScenes-mini camera mosaics and an annotation-derived actor-box BEV, with weak future-motion proxy labels and controlled camera corruptions. Its fitted risk gate did not produce a reliable calibrated system, and the actor-only BEV performed poorly. The results are exploratory and do not support a safety claim; a mapped semantic BEV, larger scene-disjoint evaluation, and probability-calibration improvements remain open work.

## Measured run evidence

The figures below come from the committed **364-keyframe nuScenes-mini run**
with frozen Qwen2.5-VL-3B scores. They are regenerated from
`results/nuscenes_bev_pilot_full_mini/`; they are not the synthetic demo.
Camera degradations (blur, low light, and front-camera blackout) are controlled
synthetic corruptions applied to real nuScenes images. The actor-box BEV uses
real nuScenes annotations but is not a camera-derived perception output.

### Implemented inference and replay path

![Implemented camera/BEV inference and CPU replay architecture](paper/figures/architecture.svg)

### Held-out input accuracy

![Held-out accuracy across clean, degraded-camera, and actor-BEV inputs](paper/figures/accuracy.svg)

### Gate feature ablation

![Failure-detection AUROC for risk-gate feature subsets](paper/figures/feature_ablation.svg)

### Trigger-rate, coverage, error, and latency trade-off

![Validation-selected routing sweep on the held-out test split](paper/figures/trigger_sweep.svg)

### Genuine held-out input examples

These are reconstructed from the official nuScenes v1.0-mini files using the
same repository preprocessing functions, then joined to the frozen recorded
score rows. They are not AI-generated scene illustrations and they are not a
fresh inference rerun. SHA-256 hashes for every source JPEG and output are in
[`docs/assets/evidence/provenance.json`](docs/assets/evidence/provenance.json).

**Recorded wrong agreement:** proxy `STOP`; camera `ACCELERATE`; actor-box BEV
`ACCELERATE`; final policy `ABSTAIN`.

![Genuine nuScenes clean/blur/BEV case study with recorded conditional decision trace](docs/assets/evidence/050b2d9c4bb647b7ab4ee94bdb538e1d_result_case_study.png)

**Recorded correct clean-camera classification:** proxy and camera both
`MAINTAIN`; actor-box BEV `ACCELERATE`.

![Genuine nuScenes camera mosaic and actor-box BEV for a recorded correct camera classification](docs/assets/evidence/ed2e7d24f2ad41abb3d37cd9a0ca8e89_clean_evidence.png)

Fresh CPU replay on December 12, 2026 produced the following summary after
verifying the recorded-score SHA-256:

```text
CrossViewGuard | OFFLINE SCORE REPLAY
Recorded Qwen scores; no new VLM inference; no vehicle safety claim.
Source: 364 keyframes / 10 scenes; test: 73 keyframes / 2 scenes.

Policy                              Coverage  Accepted error   BEV use
B0 camera forced                      100.0%           75.0%      0.0%
B1 confidence-only abstention          88.0%           75.5%      0.0%
B2 BEV-only                           100.0%           90.4%    100.0%
B3 always-on agreement                  0.0%       undefined    100.0%
B4 conditional verification            78.1%           71.5%     21.9%

BEV approvals: 0/64 triggered cases.
Wrong camera-BEV agreements: 41/45 triggered agreements.
Matched 78.1% coverage: confidence-only error 73.2%; gate error 71.5%.
```

Reproduce that evidence locally with:

```bash
python scripts/verify_recorded_provenance.py
python scripts/run_local_demo.py
PYTHONPATH=src python -m unittest discover -s tests -v
```

The current verification result is **29/29 tests passing**. See the
[measured-run evidence map](docs/measured_run_evidence.md) for provenance,
artifact-to-paper traceability, and deterministic failure examples.

## Research question

> Can conditional BEV verification and calibrated abstention reduce confidently incorrect driving decisions under camera corruption while avoiding the cost of BEV reasoning on every sample?

## Proposed contribution

CrossViewGuard does not claim novelty from BEV, VLMs, corruption testing, or uncertainty estimation individually. Its proposed contribution is their use as a single selective safety layer:

1. **Conditional verification:** BEV reasoning runs only when the camera branch is predicted to be unreliable.
2. **Independent cross-view checking:** Camera and BEV actions are produced separately instead of being fused into one always-on prediction.
3. **Calibrated abstention:** Validation-calibrated thresholds control when the system accepts an action or returns `ABSTAIN`.
4. **Cost-aware evaluation:** Safety improvement is evaluated together with verifier trigger rate, latency, and GPU memory.
5. **Verifier stress testing:** Ground-truth semantic BEV establishes an upper bound, followed by noisy and incomplete BEV ablations.

## Proposed system overview

This diagram records the research design. The pilot implements camera and actor-box BEV scoring plus an exploratory fitted error gate; it does not yet realize the full calibrated semantic-BEV system below.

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

## Proposed input and output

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

## Proposed technical approach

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
|-- configs/       # historical proposal config and measured-pilot provenance
|-- docs/          # protocol, literature, limitations, handoffs and checklists
|-- paper/         # IEEE LaTeX source, bibliography, vector figures and review PDF
|-- proposal/      # original proposal source and submitted document
|-- results/       # committed score exports, metrics, ablations and vector plots
|-- scripts/       # inference, CPU replay, evaluation, analysis and figure generation
|-- src/           # reusable routing policy and metric primitives
|-- tests/         # policy, data, evaluator, provenance and end-to-end replay tests
|-- video/         # <=2-minute storyboard and vector recording cards
|-- pyproject.toml
|-- requirements*.txt
`-- README.md
```

The measured pilot is described by
`configs/measured_pilot_manifest.json`. Its recorded score archive is
`results/nuscenes_bev_pilot_full_mini/nuscenes_bev_pilot_scores.csv`; the
manifest pins that file's SHA-256. `scripts/run_local_demo.py` reads the
archive and writes all regenerated outputs under ignored `outputs/`, leaving
the committed evidence unchanged.

## Environment and quick start

**Python:** 3.10 or newer. The synthetic demos and score-file evaluator use only the Python standard library; they do not need a GPU, model checkpoint, or dataset.

### Run the recorded-score demo on your laptop

From the repository root, one command refits the error gate, evaluates the
recorded expanded nuScenes scores, and regenerates the ablations and vector plots:

```bash
python scripts/run_local_demo.py
```

This is an **offline replay of recorded Qwen scores**, using CPU only. It writes
JSON/CSV/SVG outputs, logs, provenance and a terminal summary to
`outputs/local_demo/`. Before writing outputs it checks the frozen score archive
against the SHA-256 in the measured-pilot manifest and stops on a mismatch.
Check provenance independently with `python scripts/verify_recorded_provenance.py`.
On Windows, a virtual environment can be used without
changing PowerShell's activation policy:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe scripts\run_local_demo.py
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The demo exposes the central negative result: BEV approves 0/64 triggered test
rows, including 41 wrong predictions among 45 camera-BEV agreements. A policy
that accepts no predictions has undefined accepted error, displayed as
`undefined` in the terminal and `null` in newly generated JSON. Historical result
files retain their original zero-acceptance encoding; interpret it using their
accepted count and coverage.

For fresh image/model inference, follow [the nuScenes pilot instructions](docs/nuscenes_bev_pilot.md).
That path needs the official dataset, model weights and a suitable GPU runtime.
The [final submission checklist](docs/final_submission_checklist.md) maps the
report, repository and video to the course rubric.

### Optional editable installation and synthetic studies

```bash
python -m venv .venv
source .venv/bin/activate        # macOS/Linux
python -m pip install -e .
python scripts/run_synthetic_demo.py
python scripts/run_synthetic_stress_test.py
```

On Windows PowerShell, activate the environment with `.venv\Scripts\Activate.ps1` instead of the `source` command. To run the existing decision-policy unit tests:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

`requirements.txt` lists planned research dependencies, but the PyTorch/CUDA/quantization stack is not pinned to a tested GPU runtime. It is not required for the two synthetic scripts. Do not treat installing it as a working VLM setup.

## Implemented versus planned model work

The repository contains the policy primitive, synthetic studies, an evaluator for **precomputed** camera/BEV scores, and an exploratory nuScenes-mini pilot runner. The pilot builds six-view camera mosaics, controlled camera corruptions, weak trajectory-derived labels, and an annotation-derived actor-box BEV; frozen Qwen scores both modalities. The mini split has only ten scenes, labels are motion proxies, and no HD map expansion is included. The evaluator fits a small logistic error-risk gate on calibration rows, selects its trigger threshold on validation, and reports test metrics. In the current pilot the gate is poorly calibrated and conditional verification does not meaningfully reduce error. None of this is safety validation or a well-powered benchmark. See [the protocol and measured results](docs/nuscenes_bev_pilot.md).

For team/agent continuation, use the [authoritative LLM handoff](docs/LLM_CONTEXT.md). For presentation understanding, speaker-note preparation, and likely questions, use the [presentation-preparation handoff](docs/PRESENTATION_PREP_HANDOFF.md).

The score evaluator checks schema and scene leakage; it does not itself generate VLM scores. The pilot runner is separate and writes a paired camera/BEV score CSV. There are no model checkpoints or driving images in this repository. The proposed model is [Qwen2.5-VL-3B-Instruct](https://huggingface.co/Qwen/Qwen2.5-VL-3B-Instruct); inference requires a compatible GPU runtime and legally obtained data.

Dataset starting points are the [DriveBench QA annotations](https://huggingface.co/datasets/drive-bench/arena), its [official image/data preparation instructions](https://github.com/worldbench/DriveBench/blob/main/docs/DATA_PREPAER.md), and the [official nuScenes download/tutorial site](https://www.nuscenes.org/tutorials/nuscenes_tutorial.html). These sources have separate image/annotation access and use terms; read [the feasibility note](docs/dataset_feasibility.md) before combining them. No dataset content is vendored here.

## Current status

- [x] Topic and scope selected
- [x] Initial literature and SOTA survey
- [x] AI novelty and feasibility audit
- [x] Proposal and experiment specification
- [x] Decision-policy skeleton and unit tests
- [x] Calibration-split logistic camera-error gate for precomputed score exports; validation-only trigger selection and held-out reliability metrics
- [x] Device details confirmed
- [x] Deterministic synthetic policy demonstration and vector output
- [x] Scene-disjoint synthetic sensitivity analysis with a fitted synthetic risk gate and shared-error stress test
- [x] nuScenes-mini matched camera/actor-BEV pilot pipeline and weak-label audit trail implemented
- [x] nuScenes-mini subset prepared and 80-keyframe pilot plus 364-keyframe all-eligible frozen-VLM camera/actor-BEV study
- [x] Exploratory camera-only baseline and controlled corruption measurements
- [x] Conditional accept/verify/abstain policy primitive implemented and tested
- [x] Exploratory calibration-split logistic error gate and actor-box BEV score integration; calibration quality is poor
- [x] Reproducible post-hoc feature, condition, matched-coverage, verifier and trigger-rate ablations
- [x] Final-scope ablations and complete IEEE report review draft (team approval pending)
- [x] Exploratory real VLM inference, real-data pilot metrics, and RTX 4090 profiling
- [ ] Reviewed report with real video URL, and final video of at most two minutes
  containing at least one minute of real-person on-camera speaking with a visible
  face and displayed full name
- [x] Report/demo branch merged into `main`; public default-branch links checked

Temperature scaling, semantic/map-aware BEV, and a reliably calibrated verifier
remain **unachieved proposal goals**, outside the agreed final negative-results
scope. They are not silently marked complete.

## Proposal-stage verification

The current decision-policy skeleton uses only the Python standard library. Run its smoke tests with:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

Install the research dependencies in `requirements.txt` only when beginning dataset and VLM integration; GPU-specific PyTorch and quantization versions should be pinned after the CUDA environment is confirmed.

## Reproducible policy demonstration

The repository includes a deterministic **synthetic** demonstration of the five proposal baselines and the conditional accept/verify/abstain flow. It uses Python's standard library; no model weights or datasets are downloaded.

```bash
python scripts/run_synthetic_demo.py
```

The script writes `results/synthetic_demo/metrics.json`, `test_predictions.csv`, and the vector chart `coverage.svg`. These results exercise policy plumbing only: they are **not** measurements from Qwen, DriveBench, nuScenes, or a vehicle. See [Synthetic demo notes](docs/synthetic_demo.md) for assumptions and interpretation.

The existing decision policy is a routing primitive, not an end-to-end driving system. The nuScenes-mini pilot adds real VLM inference and matched actor-box BEV scoring, but its held-out slice contains only two scenes and its labels are weak motion proxies. Do not use either pilot or synthetic scores as real-world safety evidence.

## DriveLM real-image VLM smoke pilot

The repo includes a script for running frozen `Qwen/Qwen2.5-VL-3B-Instruct` on the official DriveLM challenge demo images. It maps only two annotation actions (`STOP`, `GO_STRAIGHT`), creates a six-camera mosaic, and compares clean images with Gaussian blur, low-light, and front-camera blackout perturbations. The pilot is real model inference on real sample images; the corruptions are synthetic.

To reproduce it, use a CUDA GPU environment with PyTorch installed for that CUDA version, then install the tested VLM-side packages:

```bash
python -m pip install -r requirements-vlm-pilot.txt
python scripts/run_drivelm_vlm_pilot.py \
  --annotations /path/to/train_sample.json \
  --dataset-root /path/to/DriveLM_sample_images \
  --output-dir results/drivelm_vlm_pilot
```

The dataset root is expected to contain `nuscenes/samples/<CAMERA_NAME>/...` images referenced by the annotation JSON. The demo annotations and sample images are provided separately from the larger DriveLM data; follow the [official DriveLM challenge instructions](https://github.com/OpenDriveLab/DriveLM/blob/main/challenge/README.md). The run downloads the model from the [Qwen2.5-VL-3B-Instruct model page](https://huggingface.co/Qwen/Qwen2.5-VL-3B-Instruct).

The committed pilot results are in [`results/drivelm_vlm_pilot/`](results/drivelm_vlm_pilot/), including a [vector accuracy chart](results/drivelm_vlm_pilot/accuracy_by_condition.svg). On nine keyframes from two scenes, descriptive accuracy was 4/9 clean, 4/9 with blur, 1/9 in low light, and 4/9 after front-camera blackout. The clean first forward pass was a 1.51 s cold-start outlier; warmed forward passes were about 90–173 ms. The RTX 4090 peak allocated memory, including the model, was about 7.39 GB. These values are descriptive only: frames are not independent, class coverage is limited to two actions, and this pilot does not include BEV, a train/calibration/test split, calibrated probabilities, or a safety evaluation. See [`drivelm_vlm_pilot_summary.json`](results/drivelm_vlm_pilot/drivelm_vlm_pilot_summary.json) for the complete conditions and caveats.

## nuScenes-mini camera / actor-BEV pilot

The frozen Qwen model was run on 80 keyframes from all ten scenes, with scene-disjoint 48/16/16 keyframe calibration/validation/test splits. Each keyframe has four paired camera conditions (clean, blur, low light, front-view loss) and one current-frame actor-box BEV input: 400 forward passes total. Labels are six-way proxies from future ego-motion, not human intent. The BEV is rendered from current nuScenes object annotations (oracle-like box input; no lane/map layers), so this is not a fair standalone sensor comparison or a deployable BEV perception system.

| Held-out test input | Correct / 16 | Accuracy | Test majority baseline |
|---|---:|---:|---:|
| Camera, clean | 5 / 16 | 31.3% | 50.0% |
| Camera, blur | 1 / 16 | 6.3% | 50.0% |
| Camera, low light | 5 / 16 | 31.3% | 50.0% |
| Camera, front view lost | 3 / 16 | 18.8% | 50.0% |
| Actor-box BEV | 1 / 16 | 6.3% | 50.0% |

### Expanded all-eligible mini run

A separate run covered 364 keyframes from the same ten scenes (218/73/73 calibration/validation/test frames; 6/2/2 scenes). Its held-out test has 73 frames but still only two scenes. Clean camera accuracy was 28/73 (38.4%) vs a 49.3% majority baseline; blur 6/73 (8.2%), low light 22/73 (30.1%), front-view loss 17/73 (23.3%), and actor-box BEV 7/73 (9.6%). The fitted error gate had Brier 0.207, ECE 0.213, and failure AUROC 0.722. On 292 paired test rows, B0 error was 75.0% at 100% coverage; B4 error was 71.5% at 78.1% coverage with a 21.9% BEV trigger rate. This is an exploratory, modest difference with lower coverage, not established risk reduction. Forward latency medians were 89.6 ms (camera) and 94.8 ms (BEV); peak allocated memory was 7.39 GB on an RTX 4090.

The 364 keyframes do not create 364 independent scenes: only two scenes are held out. Labels remain weak future-motion proxies, BEV remains current-frame ground-truth actor boxes without map layers, and candidate-token scores are not inherently calibrated. See [`results/nuscenes_bev_pilot_full_mini/`](results/nuscenes_bev_pilot_full_mini/) for the separate score export, metrics, JSON and vector plots, and [the expanded protocol/results](docs/nuscenes_bev_pilot.md#expanded-full-mini-run-2026-12-02).

The reproducible post-hoc analysis shows that the top-two action margin carries most of the gate's failure-ranking signal: confidence plus margin reaches 0.718 test AUROC versus 0.722 for the full pilot gate. B4 triggers 64 test rows but approves none; camera and BEV agree on 45 triggered rows and 41 of those agreements are wrong. At matched 78.1% coverage, camera confidence alone has 73.2% accepted-action error versus 71.5% for the pilot gate. These are descriptive results from two test scenes, not evidence of generalizable improvement. Reproduce the analysis with:

```bash
python scripts/analyze_nuscenes_ablation.py
```

See [the ablation protocol and interpretation](docs/nuscenes_ablation.md) and the committed `ablation.json`, CSV and SVG outputs in the expanded results directory.

**Historical 80-keyframe run (not the expanded final study):** its 16-frame test
slice contains eight STOP, six MAINTAIN, one LEFT, and one ACCELERATE label.
That earlier gate reached Brier 0.204, ECE 0.249 and AUROC 0.680. Across its
64 paired rows, B0 error was 78.1%; B4 accepted 73.4% with 74.5% error and
26.6% BEV use. Do not pool these numbers with the 364-keyframe study above.

![Expanded full-mini held-out test accuracy by input condition](results/nuscenes_bev_pilot_full_mini/test_accuracy_by_condition.svg)

![Expanded full-mini held-out test policy coverage and accepted-action error](results/nuscenes_bev_pilot_full_mini/test_policy_coverage_risk.svg)

Reproduce score generation with the instructions in [`docs/nuscenes_bev_pilot.md`](docs/nuscenes_bev_pilot.md). Aggregate the score outputs with:

```bash
python scripts/summarize_nuscenes_bev_pilot.py
```

Raw nuScenes media and model weights are not included. See the [complete score CSV](results/nuscenes_bev_pilot/nuscenes_bev_pilot_scores.csv), [run metadata](results/nuscenes_bev_pilot/nuscenes_bev_pilot_summary.json), [fitted-gate evaluation](results/nuscenes_bev_pilot/evaluation.json), and [protocol/limitations](docs/nuscenes_bev_pilot.md).

## Synthetic shared-error stress test

This separate stress test fits a logistic gate on synthetic calibration scenes, selects trigger and abstention thresholds on validation scenes, and evaluates held-out synthetic scenes. A Gaussian copula varies camera/BEV residual error dependence, including cases where both branches agree on the same wrong action. It compares feature ablations, reports matched-coverage scene-bootstrap intervals, and writes vector risk and risk-coverage charts.

```bash
python scripts/run_synthetic_stress_test.py
```

Outputs are written to `results/synthetic_stress_test/`. The varied dependence parameter is a sensitivity setting, not an estimate from data. Every input, label, model score, and error is simulated. These outputs support a methods demonstration and an honest discussion of assumptions; they do not show that CrossViewGuard improves a driving VLM. See [stress-test notes](docs/synthetic_stress_test.md) and [dataset feasibility](docs/dataset_feasibility.md).

The script's concise terminal table is designed for a short live run; it uses the same `evaluate_guard` function as the policy unit tests. See the [live demo run card](docs/live_demo_card.md) for the four-minute speaking flow and limitations to state.

## Real score evaluation interface

When camera/BEV predictions and measured runtime data are available, evaluate a precomputed CSV with:

```bash
python scripts/evaluate_scores.py /path/to/scores.csv --output results/real_evaluation.json
```

Use `--risk-source fit` to fit the error-risk gate from the calibration split:

```bash
python scripts/evaluate_scores.py /path/to/scores.csv --risk-source fit --output results/real_evaluation.json
```

The required columns, optional gate features, split rules, and interpretation limits are documented in [the score export schema](docs/score_export_schema.md). This evaluator does not run a VLM or generate camera/BEV scores; it checks scene leakage and compares B0–B4 on score files prepared by the team.

## Project documents

- [Literature and SOTA survey](docs/literature_survey.md)
- [AI novelty and feasibility audit](docs/ai_novelty_feasibility_audit.md)
- [Synthetic demo notes](docs/synthetic_demo.md)
- [Real score export schema](docs/score_export_schema.md)
- [DriveBench paper memo](docs/paper_memo_drivebench.md)
- [Dataset feasibility review](docs/dataset_feasibility.md)
- [Expanded nuScenes-mini ablation analysis](docs/nuscenes_ablation.md)
- [Proposal source](proposal/Project_Proposal.md)

## Safety limitation

CrossViewGuard is an offline academic prototype. A wrong benchmark action is used as a safety-relevant error proxy, but this evaluation cannot establish collision avoidance or readiness for deployment in a real vehicle.
