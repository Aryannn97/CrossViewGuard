# CrossViewGuard

## Conditional BEV Verification and Calibrated Abstention for Driving VLMs Under Camera Failure

**Student:** Aryan Dandwekar  
**Selected track:** Research Track  
**Research lane:** Safety and Evaluation  
**Supporting area:** BEV/Fusion and VLM-based autonomous driving  
**Repository maintainer:** Aryan Dandwekar

## Abstract

Vision-language models can explain driving scenes and recommend actions, but their fluent outputs may remain plausible even when camera evidence is corrupted or missing. CrossViewGuard investigates a selective safety-monitoring strategy in which a bird's-eye-view representation is used as an independent second opinion only when a camera-based prediction is likely to be wrong. A frozen Qwen2.5-VL-3B model produces a six-class driving action from surround-view camera images. Candidate-action likelihoods are calibrated, and a lightweight gate combines the calibrated scores with simple image-quality measurements. Triggered cases are evaluated independently from an annotation-rendered semantic BEV image. Camera-BEV agreement supports acceptance; disagreement or low verifier confidence produces an abstention and safety-fallback signal. The system will be tested offline on scene-matched DriveBench and nuScenes data under clean, blurred, dark, occluded, and missing-camera conditions. The primary success measure is a reduction in selective wrong-action risk at fixed coverage, evaluated together with macro-F1, calibration, failure detection, verifier-use rate, latency, and memory.

## 1. Motivation and Domain Problem

Driving VLMs promise interpretable perception and decision support, but language fluency is not the same as visual grounding. DriveBench reports that popular VLMs can generate plausible responses from language priors when camera content is degraded or absent [6]. In a safety-critical setting, a system should recognize when the available evidence is inadequate rather than force a confident action.

BEV representations offer complementary information because they place lanes, vehicles, pedestrians, and the ego vehicle in one top-down coordinate frame. Recent work shows that BEV features can improve multimodal driving understanding [2] and VLM trajectory planning [9]. However, processing both perspective and BEV representations for every frame adds cost, and always fusing the inputs can hide disagreement between them. CrossViewGuard treats BEV as a conditional, independent verifier so that disagreement remains observable and the added inference is paid only on suspected failures.

## 2. Problem Formulation

### 2.1 Research question

Can conditional BEV verification and calibrated abstention reduce confidently incorrect driving decisions under camera corruption while avoiding the cost of BEV reasoning on every sample?

### 2.2 Inputs and outputs

| Element | Specification |
|---|---|
| Camera input | Six synchronized nuScenes camera views in a fixed surround-view mosaic; clean or corrupted |
| Text input | Standardized behavior/planning question requesting one action from a fixed taxonomy |
| Optional state | Ego speed or motion state when present in the selected record |
| Verification input | Ego-centered semantic BEV raster rendered from nuScenes annotations and map layers |
| Action output | `STOP`, `SLOW_OR_YIELD`, `MAINTAIN`, `ACCELERATE`, `LEFT`, or `RIGHT` |
| Safety output | Camera accepted, BEV verified, or `ABSTAIN` with a fallback flag |
| Diagnostic output | Calibrated probability, estimated error risk, agreement state, trigger reason, and latency |

The task is offline action classification and selective prediction. It is not closed-loop vehicle control.

### 2.3 Hypotheses

- **H1:** A gate using calibrated action scores plus image-quality features will detect corrupted-camera errors more accurately than maximum VLM confidence alone.
- **H2:** On high-risk camera cases, agreement with an independent semantic-BEV prediction will reduce accepted wrong actions compared with camera-only abstention at the same coverage.
- **H3:** Conditional verification will approach always-on dual-view selective risk while requiring substantially fewer BEV VLM calls.
- **H4:** The benefit will decline as actors or geometry are removed from the BEV, revealing the verifier's own failure boundary.

### 2.4 Metrics and success criteria

The primary metric is **selective wrong-action risk at 80% coverage**: the fraction of accepted predictions that are wrong when the system is required to answer 80% of test cases. This is an offline safety-relevant proxy, not a measured collision rate.

Secondary metrics are action macro-F1, failure-detection AUROC, risk-coverage area under the curve, expected calibration error, Brier score, clean false-abstention rate, BEV trigger rate, mean and p95 latency, and peak GPU memory. Scene-level bootstrap confidence intervals will be reported for the primary comparisons.

| Success target | Threshold |
|---|---|
| Selective risk improvement | At least 20% relative reduction versus calibrated camera-only at 80% coverage |
| Clean performance retention | At least 95% of camera-only clean macro-F1 |
| Conditional-compute saving | At least 50% fewer BEV VLM calls than always-on dual inference |
| Average latency | No greater than 1.6 times camera-only inference |
| Scientific completeness | All planned baselines, noisy-BEV ablation, confidence intervals, and failure analysis reported |

The principal target is the selective-risk reduction. A well-supported negative finding will still answer the research question if cross-view disagreement does not provide a useful safety signal.

## 3. Proposed Technical Approach

### 3.1 Camera decision branch

Qwen2.5-VL-3B-Instruct will remain frozen and run in 4-bit precision when supported. The six camera views will be placed in a consistent mosaic with explicit view labels. Instead of relying on a free-form confidence statement, each allowed action will be scored by its conditional log likelihood. The normalized candidate scores provide a six-class probability vector, top-two margin, and entropy.

### 3.2 Reliability estimation and calibration

Temperature scaling will be fitted only on the calibration split. A lightweight logistic-regression baseline, with an optional small multilayer perceptron, will estimate camera error risk from calibrated maximum probability, score margin, entropy, brightness, contrast, blur, and missing-view fraction. A validation threshold will be selected for the target coverage; test labels will not be used to choose it.

### 3.3 Conditional semantic-BEV verifier

When estimated camera risk is low, the camera action is accepted without BEV VLM inference. Otherwise, an ego-centered raster will be rendered from nuScenes metadata using lanes, drivable area, the ego vehicle, nearby annotated actors, class labels, heading, and available velocity. The same frozen VLM and action candidates will independently score the BEV representation. Using the same backbone controls model capacity while changing the evidence view.

Ground-truth annotations make this first verifier a privileged-information upper bound. Robustness will therefore be tested by adding position noise, deleting a percentage of actors, and removing map layers. Training a perception-to-BEV network is intentionally outside the semester scope.

### 3.4 Agreement and abstention policy

For triggered samples, the action is accepted only when the camera and BEV branches agree and the BEV prediction exceeds its validation-calibrated threshold. Disagreement, low BEV confidence, or an unparseable output produces `ABSTAIN`. The fallback is represented as a logged safety state; the project will not implement physical braking or steering.

## 4. Data Sources and Preparation

DriveBench is the primary source of driving questions and clean/corrupted images. Its records include nuScenes scene and frame identifiers, enabling alignment with nuScenes metadata [6]. The pilot will use nuScenes mini. The intended main experiment includes approximately 200-400 unique frames and four corruption families, yielding roughly 1,000-2,000 camera conditions.

The selected corruptions are blur, low light, partial occlusion, and one or more lost camera views. If a required DriveBench corruption is unavailable for the matched subset, a deterministic local version will be generated and its parameters recorded. Only behavior and planning examples that map unambiguously to the six-action taxonomy will be retained. Mapping rules will be published, and at least 10% of mapped examples will be manually audited.

All records from a scene will remain in the same partition. Scene-disjoint calibration, validation, and test splits prevent nearly identical frames or alternate corruptions of the same frame from crossing partitions.

## 5. Experimental Design

| Experiment | Configuration | Question answered |
|---|---|---|
| B0 | Camera VLM, forced action | How often is the unprotected VLM wrong? |
| B1 | Camera VLM plus confidence-only abstention | Does ordinary camera confidence detect failures? |
| B2 | BEV-only VLM | How accurate is the independent verifier? |
| B3 | Camera and BEV on every sample | What safety and cost ceiling does always-on verification provide? |
| B4 | Conditional verification without agreement rule | Is triggering alone sufficient? |
| Proposed | Gate plus independent BEV agreement plus calibrated abstention | Does the complete CrossViewGuard policy improve selective risk efficiently? |

Ablations will remove image-quality features, remove temperature scaling, vary the gate threshold, and progressively corrupt BEV geometry. Results will be stratified by corruption family, corruption severity, action class, and clean versus corrupted inputs. All VLM branch outputs will be cached so threshold sweeps and metric calculations do not repeat expensive inference.

## 6. Novelty and SOTA Positioning

The overall driving-VLM area is crowded. BEV-InMLLM already injects BEV features into a multimodal language model [2], BEV-VLM uses BEV-HD maps for VLM planning [9], DriveBench evaluates corrupted inputs [6], HCOENet cross-checks traffic-scene hallucinations [5], and LUNA-AD introduces uncertainty-aware language-based driving [10]. Consequently, none of those individual ingredients is presented as new.

The proposed contribution is the narrow combination of: (1) an independent rather than fused BEV action branch, (2) conditional invocation based on calibrated camera risk, (3) camera-BEV disagreement as an abstention signal, (4) risk-coverage evaluation at a fixed operating point, and (5) explicit measurement of verifier calls, latency, and noisy-verifier failure. The novelty claim will remain qualified because public literature review cannot rule out unpublished or proprietary systems.

## 7. Device, Maintainer, and Feasibility

Development will use an ASUS TUF Gaming A15 laptop running 64-bit Windows 11. The device has an AMD Ryzen 7 6800H processor at 3.20 GHz, 16 GB RAM (15.2 GB usable), an NVIDIA GeForce RTX 3050 Ti Laptop GPU with 4 GB VRAM, and integrated AMD Radeon Graphics. Its 954 GB drive had approximately 95 GB free at the time of the proposal audit.

The laptop is sufficient for coding, data preparation, semantic-BEV rendering, metrics, visualization, and lightweight smoke tests. It is not treated as the primary device for full six-camera Qwen2.5-VL-3B evaluation because 4 GB of discrete VRAM provides limited inference headroom. GPU-intensive experiments will use one university or cloud NVIDIA GPU with approximately 12-16 GB VRAM, 4-bit model loading, batch size one, and cached action scores. The data plan begins with nuScenes mini and a selected DriveBench subset to remain within local storage limits. No car, robot, camera, LiDAR, radar, or other physical hardware needs to be purchased.

Aryan Dandwekar is the sole developer, repository maintainer, and maintainer for potential Claude Code assistance.

The largest feasibility risks are frame-to-annotation alignment, noisy action labels, unreliable confidence, optimistic ground-truth BEV, and VLM throughput. The mitigation order is: validate 20 matched samples, complete a nuScenes-mini pilot, benchmark 50 VLM calls, freeze the action mapping, run camera-only calibration, and only then expand the dataset.

## 8. Semester Plan

| Weeks | Milestone | Evidence produced |
|---|---|---|
| 1-2 | Environment, data audit, and 20-sample token match | Reproducible setup and data report |
| 3-4 | Camera-only Qwen baseline and action mapping | Baseline predictions, mapping audit, throughput |
| 5-6 | Semantic-BEV renderer and BEV-only baseline | Paired camera/BEV examples and accuracy |
| 7-8 | Temperature scaling and reliability gate | Calibration plots and failure-detection results |
| 9-10 | Conditional policy and always-on comparison | Main risk-coverage and compute results |
| 11-12 | Corruption strata and noisy-BEV ablations | Robustness tables and failure cases |
| 13 | Statistical analysis and reproducibility pass | Confidence intervals and clean rerun |
| 14 | Final report, presentation, and demo video | Course deliverables |

## 9. Expected Deliverables

- Reproducible codebase and configuration files
- Scene-matched evaluation manifest without redistributing restricted media
- Camera-only, BEV-only, always-on, and conditional-verification results
- Calibration and risk-coverage plots
- Runtime and memory profile
- Noisy-BEV and failure-case analysis
- Final report, presentation, and short offline demonstration

## 10. Limitations and Responsible Claims

The evaluation is open-loop and dataset-based. It cannot show that CrossViewGuard prevents collisions, works under all distribution shifts, or is ready for a production vehicle. Semantic BEV derived from ground-truth annotations is stronger than a real predicted BEV; it is used to test the value of the verification policy before adding controlled verifier errors. Any safety claim will be written as a reduction in accepted wrong benchmark actions under the tested conditions.

## References

[1] C. Sima et al., "DriveLM: Driving with Graph Visual Question Answering," in *Proc. ECCV*, 2024. https://arxiv.org/abs/2312.14150

[2] X. Ding et al., "Holistic Autonomous Driving Understanding by Bird's-Eye-View Injected Multi-Modal Large Models," in *Proc. CVPR*, 2024. https://arxiv.org/abs/2401.00988

[3] X. Tian et al., "DriveVLM: The Convergence of Autonomous Driving and Large Vision-Language Models," arXiv:2402.12289, 2024. https://arxiv.org/abs/2402.12289

[4] S. Wang et al., "OmniDrive: A Holistic Vision-Language Dataset for Autonomous Driving with Counterfactual Reasoning," arXiv:2405.01533, 2024. https://arxiv.org/abs/2405.01533

[5] J. Fan et al., "Hallucination Elimination and Semantic Enhancement Framework for Vision-Language Models in Traffic Scenarios," arXiv:2412.07518, 2024. https://arxiv.org/abs/2412.07518

[6] S. Xie et al., "Are VLMs Ready for Autonomous Driving? An Empirical Study from the Reliability, Data, and Metric Perspectives," in *Proc. ICCV*, pp. 6585-6597, 2025. https://arxiv.org/abs/2501.04003

[7] S. Bai et al., "Qwen2.5-VL Technical Report," arXiv:2502.13923, 2025. https://arxiv.org/abs/2502.13923

[8] X. Wang and E. Nalisnick, "Are Vision Language Models Robust to Uncertain Inputs?" arXiv:2505.11804, 2025. https://arxiv.org/abs/2505.11804

[9] G. Chen, S. Yang, T. Zhan, and J. Wang, "BEV-VLM: Trajectory Planning via Unified BEV Abstraction," arXiv:2509.25249, 2025, revised 2026. https://arxiv.org/abs/2509.25249

[10] R. Yao et al., "LUNA-AD: Lightweight Uncertainty-Aware Language Model with Lifelong Learning for Autonomous Driving," arXiv:2606.08470, 2026. https://arxiv.org/abs/2606.08470
