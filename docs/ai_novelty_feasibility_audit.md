# AI Novelty and Feasibility Audit

## Paste-ready AI critique summary

> Vision-language models for autonomous driving are a red-ocean area, and CrossViewGuard would have weak novelty if it merely added BEV input, measured performance under image corruption, or attached a generic confidence threshold. Recent work already injects BEV features into multimodal language models, uses BEV-HD maps for VLM trajectory planning, benchmarks corrupted driving inputs, mitigates traffic-scene hallucinations, and develops uncertainty-aware language-based driving systems. The defensible contribution is narrower: CrossViewGuard invokes an independent semantic-BEV verifier only when the camera branch is predicted to be unreliable, treats camera-BEV action disagreement as a selective-risk signal, calibrates the accept-or-abstain policy on held-out scenes, and measures safety improvement against verifier usage and latency. The project is feasible for one student only if the VLM remains frozen, semantic BEV is rendered from existing nuScenes annotations, evaluation is limited to a carefully sampled DriveBench subset, and no full BEV perception model is trained. The available laptop has 16 GB RAM and an RTX 3050 Ti Laptop GPU with 4 GB VRAM, so it is suitable for development and lightweight tests but not relied on for the full six-camera VLM workload; primary inference should use a university or cloud GPU with approximately 12-16 GB VRAM. Major risks are data alignment, unreliable VLM confidence scores, label-mapping noise, optimistic results from ground-truth BEV, distribution shift across corruption types, and limited local storage. The proposal addresses these risks with a nuScenes-mini pilot, candidate-action likelihood scoring, scene-disjoint splits, manual label auditing, noisy-BEV ablations, cached inference, and explicit offline-safety limitations.

## Overall audit verdict

| Dimension | Assessment | Reason |
|---|---|---|
| Broad topic novelty | Low | Driving VLMs, BEV grounding, hallucination control, and uncertainty are all active areas |
| Narrow method novelty | Moderate and defensible | Conditional independent BEV verification plus calibrated disagreement-based abstention and compute-aware evaluation is not the focus of the closest reviewed work |
| Solo feasibility | High only under the reduced scope | Frozen 3B model, annotation-rendered BEV, and 200-400 unique frames avoid large-scale training |
| Technical meaning | High | The project tests a clear safety-versus-computation claim with baselines and ablations |
| Hardware risk | Moderate | The local RTX 3050 Ti has 4 GB VRAM, so the full experiment depends on access to a university or cloud GPU with approximately 12-16 GB VRAM |
| Publication claim | Premature | A strong semester result could motivate follow-up research, but the proposal does not promise publication-level novelty |

**Recommendation:** proceed with the scoped design and preserve a simpler fallback: camera-only calibrated abstention plus ground-truth BEV verification on the nuScenes mini split.

## Red-ocean boundaries

The following claims should not appear as novelty claims:

- "Using BEV with a VLM" - already addressed by BEV-InMLLM and BEV-VLM.
- "Testing VLMs on corrupted driving images" - already addressed by DriveBench.
- "Reducing driving-scene hallucinations" - already addressed by HCOENet and later hallucination-mitigation work.
- "Adding uncertainty to language-based driving" - addressed by LUNA-AD and broader uncertain-input VLM research.
- "Using Qwen2.5-VL for autonomous driving" - already used in BEV-VLM and other driving projects.

The proposal should instead claim:

> CrossViewGuard studies whether an independent BEV action prediction should be purchased only for high-risk camera cases, and whether calibrated camera-BEV agreement provides a better accept-or-abstain policy than camera confidence alone.

## Closest-work comparison

| Work | BEV-to-language reasoning | Camera corruption | Explicit uncertainty | Independent view disagreement | Conditional verifier | Abstention/cost tradeoff |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| BEV-InMLLM | Yes | No | No | No | No | No |
| DriveBench | No | Yes | Analysis only | No | No | No |
| HCOENet | No | No | No | Image-entity cross-check | No | No |
| BEV-VLM | Yes | No | No | No | No | No |
| LUNA-AD | No explicit BEV verifier | Not central | Yes | No | No | Efficiency, but not selective BEV use |
| **CrossViewGuard** | **Yes** | **Yes** | **Yes** | **Yes** | **Yes** | **Yes** |

This table is a positioning summary based on public paper descriptions, not proof that no unpublished or proprietary system uses a similar design.

## Feasibility risks and controls

| Risk | Impact | Control or fallback |
|---|---|---|
| DriveBench frames do not align cleanly with nuScenes annotations | BEV cannot be rendered for selected samples | Validate token matching on 20 samples first; fall back to nuScenes mini plus locally generated corruptions |
| Qwen confidence is overconfident or unstable | Gate may not separate correct from incorrect predictions | Score a fixed action set by conditional log likelihood; compare raw confidence, temperature scaling, and a learned error gate |
| Natural-language answers map poorly to six actions | Noisy ground truth weakens conclusions | Restrict to unambiguous behavior/planning items, publish mapping rules, and manually audit at least 10% |
| Ground-truth BEV is unrealistically clean | Safety benefit may be an optimistic upper bound | Label it as privileged information and add actor deletion, position noise, and map-layer removal ablations |
| Corruption split leaks related frames | Calibration looks better than it is | Split by scene before generating or selecting corruptions |
| VLM inference is too slow | Full experiment cannot finish | Cache camera and BEV action scores, use 4-bit inference, begin with 200 frames, and expand only after throughput is measured |
| Local VRAM and storage are limited | Full six-camera inference or large dataset downloads may fail locally | Use the 4 GB RTX 3050 Ti only for lightweight smoke tests, run primary inference on a university/cloud 12-16 GB GPU, begin with nuScenes mini, and cache action scores |
| "Unsafe" is overstated from offline labels | Claims become scientifically misleading | Report wrong accepted action as an offline safety-relevant proxy and explicitly avoid real-world safety claims |

## Go/no-go checkpoints

1. **Data gate:** at least 150 unique frames can be matched to camera data, questions, labels, and nuScenes annotations.
2. **Model gate:** the 3B VLM produces parseable action scores for at least 95% of pilot prompts.
3. **Signal gate:** camera errors under corruption are detectable above random chance by confidence or the learned gate.
4. **Verifier gate:** semantic BEV accuracy is meaningfully above the corrupted-camera branch on triggered cases.
5. **Compute gate:** cached inference for the scoped dataset can finish within the available semester compute budget.

If the verifier gate fails, the project remains valid as a negative study of when cross-view disagreement is not a reliable safety signal. If the compute gate fails, the sample count will be reduced before changing the research question.

## Final feasibility judgment

The project is technically meaningful and implementable as an individual semester project, but only as an **offline selective-prediction study**. Training BEVFusion, building a closed-loop driving simulator, or claiming deployment safety would make the scope infeasible. The minimal viable experiment is a frozen quantized VLM, nuScenes mini or a small DriveBench subset, annotation-rendered semantic BEV, temperature scaling, and four baselines. Everything beyond that is an extension.
