# Literature and State-of-the-Art Survey

## Scope

This survey covers ten papers and models published from 2024 through 2026. The works were selected to represent the four parts of CrossViewGuard: driving VLM reasoning, BEV-grounded reasoning, reliability under corrupted inputs, and uncertainty-aware selective prediction.

## Survey results

| Year | Paper or model | Summary | Relevance and remaining gap |
|---:|---|---|---|
| 2024 | [DriveLM: Driving with Graph Visual Question Answering](https://arxiv.org/abs/2312.14150) | DriveLM organizes driving reasoning as linked perception, prediction, and planning question-answer pairs. It releases nuScenes- and CARLA-based data and a VLM agent, and reports stronger zero-shot behavior for unseen objects or sensor configurations. | Supplies graph-style driving questions and a possible data source. It does not study calibrated abstention or independent camera-versus-BEV verification. |
| 2024 | [Holistic Autonomous Driving Understanding by Bird's-Eye-View Injected Multi-Modal Large Models](https://arxiv.org/abs/2401.00988) | The paper introduces NuInstruct and BEV-InMLLM, which injects instruction-aware BEV features into a multimodal language model to improve multi-view, temporal, and spatial understanding. The BEV module is designed as an always-available enhancement to the model. | Establishes that BEV features can ground language-based driving tasks. CrossViewGuard instead keeps BEV independent and invokes it selectively as a verifier. |
| 2024 | [DriveVLM: The Convergence of Autonomous Driving and Large Vision-Language Models](https://arxiv.org/abs/2402.12289) | DriveVLM decomposes reasoning into scene description, analysis, and hierarchical planning. DriveVLM-Dual combines language-based reasoning with a conventional autonomous-driving stack to address VLM spatial and computation limitations. | Motivates a hybrid safety architecture, but it does not use calibrated camera-BEV disagreement to accept or abstain. |
| 2024 | [OmniDrive: A Holistic Vision-Language Dataset for Autonomous Driving with Counterfactual Reasoning](https://arxiv.org/abs/2405.01533) | OmniDrive aligns VLM agents with 3D driving tasks using counterfactual reasoning and denser supervision linking language to planning trajectories. Its Omni-L and Omni-Q agents study the relationship between vision-language alignment and 3D perception. | Shows why 3D structure matters to driving reasoning. It targets training and planning performance rather than low-cost selective verification under sensor failure. |
| 2024 | [Hallucination Elimination and Semantic Enhancement Framework for Vision-Language Models in Traffic Scenarios](https://arxiv.org/abs/2412.07518) | HCOENet is a plug-and-play chain-of-thought correction framework that cross-checks entities and extracts missed critical objects from the image. It also introduces traffic-scene description datasets based on CODA and nuScenes. | Closely related to hallucination control, but its cross-check remains in the perspective image and does not provide BEV-based disagreement or calibrated refusal. |
| 2025 | [Are VLMs Ready for Autonomous Driving? An Empirical Study from the Reliability, Data, and Metric Perspectives](https://arxiv.org/abs/2501.04003) | This work introduces DriveBench, covering clean, corrupted, and text-only conditions across 19,200 frames and 20,498 question-answer pairs. It finds that VLMs may rely on language priors and produce plausible answers even when visual evidence is degraded or absent. | Provides the central failure setting and evaluation data for CrossViewGuard. DriveBench diagnoses the problem but does not implement an on-demand BEV verifier. |
| 2025 | [Qwen2.5-VL Technical Report](https://arxiv.org/abs/2502.13923) | Qwen2.5-VL improves visual recognition, localization, video understanding, and dynamic-resolution processing. It is released in multiple sizes, including a 3B variant suitable for constrained experiments. | Selected as the frozen base VLM because its 3B scale supports a one-person project and candidate action scores can be extracted locally. It is a general model, not a driving safety method. |
| 2025 | [Are Vision Language Models Robust to Uncertain Inputs?](https://arxiv.org/abs/2505.11804) | The authors evaluate VLMs on anomaly detection and inherently ambiguous classification. They find that VLMs still give confident answers to unclear inputs, while explicit abstention prompts and caption-diversity signals can improve reliability in some domains. | Supports abstention and uncertainty evaluation. It does not address autonomous driving, BEV evidence, conditional compute, or risk-coverage calibration for driving actions. |
| 2025/2026 | [BEV-VLM: Trajectory Planning via Unified BEV Abstraction](https://arxiv.org/abs/2509.25249) | BEV-VLM visualizes camera-LiDAR BEV features, aligns them with an HD map, and feeds the result to Qwen2.5-VL for waypoint prediction. The revised 2026 paper reports strong nuScenes open-loop planning results but trains on eight A100 GPUs. | The closest BEV-VLM work and a major novelty boundary. CrossViewGuard will not claim that BEV input itself is new; it studies selective second-opinion use, disagreement, abstention, and compute. |
| 2026 | [LUNA-AD: Lightweight Uncertainty-Aware Language Model with Lifelong Learning for Autonomous Driving](https://arxiv.org/abs/2606.08470) | LUNA-AD distills uncertainty-aware decision distributions and explanations into a lightweight model, then refines behavior with a reflection-based lifelong-learning loop. It reports improved nuPlan success rates and lower latency than larger knowledge-driven approaches. | Demonstrates that uncertainty-aware language driving is now an active, crowded area. It does not independently compare perspective-camera and semantic-BEV decisions or condition BEV verification on camera risk. |

## SOTA synthesis

The literature makes three boundaries clear:

1. **BEV plus language is not new.** BEV-InMLLM and BEV-VLM already connect BEV representations to multimodal language models.
2. **Driving-VLM reliability is not new.** DriveBench, HCOENet, and LUNA-AD directly study corruption, hallucination, or uncertainty.
3. **The defensible gap is a narrow systems question.** The reviewed work does not test the exact policy of running an independent semantic-BEV VLM only on high-risk camera cases, using action disagreement as a calibrated abstention signal, and reporting the resulting risk-versus-compute tradeoff.

The project therefore treats novelty as a testable combination and evaluation protocol, not as a claim to invent BEV, VLMs, or uncertainty estimation.

## Planned use of prior work

| Project component | Main source | Planned adaptation |
|---|---|---|
| Corruption benchmark and task questions | DriveBench | Use a scene-matched subset and selected corruption families |
| Scene identities and annotations | DriveBench plus nuScenes metadata | Match frame/sample tokens and render semantic BEV rasters |
| Driving reasoning format | DriveLM | Convert eligible behavior/planning questions to a fixed action taxonomy |
| Base VLM | Qwen2.5-VL-3B-Instruct | Keep frozen and use candidate conditional log likelihoods |
| BEV representation precedent | BEV-InMLLM and BEV-VLM | Use a simpler annotation-rendered BEV upper bound suitable for one GPU |
| Reliability evaluation | DriveBench and uncertain-input study | Evaluate calibration, selective risk, coverage, and corruption sensitivity |
| Novelty boundary | BEV-VLM and LUNA-AD | Avoid claims that BEV grounding or uncertainty-aware driving are independently novel |

## References

[1] C. Sima et al., "DriveLM: Driving with Graph Visual Question Answering," in *Proc. European Conf. Computer Vision (ECCV)*, 2024. [Online]. Available: https://arxiv.org/abs/2312.14150

[2] X. Ding et al., "Holistic Autonomous Driving Understanding by Bird's-Eye-View Injected Multi-Modal Large Models," in *Proc. IEEE/CVF Conf. Computer Vision and Pattern Recognition (CVPR)*, 2024. [Online]. Available: https://arxiv.org/abs/2401.00988

[3] X. Tian et al., "DriveVLM: The Convergence of Autonomous Driving and Large Vision-Language Models," arXiv:2402.12289, 2024. [Online]. Available: https://arxiv.org/abs/2402.12289

[4] S. Wang et al., "OmniDrive: A Holistic Vision-Language Dataset for Autonomous Driving with Counterfactual Reasoning," arXiv:2405.01533, 2024. [Online]. Available: https://arxiv.org/abs/2405.01533

[5] J. Fan, J. Wu, H. Chu, Q. Ge, and B. Gao, "Hallucination Elimination and Semantic Enhancement Framework for Vision-Language Models in Traffic Scenarios," arXiv:2412.07518, 2024. [Online]. Available: https://arxiv.org/abs/2412.07518

[6] S. Xie et al., "Are VLMs Ready for Autonomous Driving? An Empirical Study from the Reliability, Data, and Metric Perspectives," in *Proc. IEEE/CVF Int. Conf. Computer Vision (ICCV)*, pp. 6585-6597, 2025. [Online]. Available: https://arxiv.org/abs/2501.04003

[7] S. Bai et al., "Qwen2.5-VL Technical Report," arXiv:2502.13923, 2025. [Online]. Available: https://arxiv.org/abs/2502.13923

[8] X. Wang and E. Nalisnick, "Are Vision Language Models Robust to Uncertain Inputs?" arXiv:2505.11804, 2025. [Online]. Available: https://arxiv.org/abs/2505.11804

[9] G. Chen, S. Yang, T. Zhan, and J. Wang, "BEV-VLM: Trajectory Planning via Unified BEV Abstraction," arXiv:2509.25249, 2025, revised 2026. [Online]. Available: https://arxiv.org/abs/2509.25249

[10] R. Yao, P. Liu, R. Zhong, M. Peng, R. Yang, and J. Ma, "LUNA-AD: Lightweight Uncertainty-Aware Language Model with Lifelong Learning for Autonomous Driving," arXiv:2606.08470, 2026. [Online]. Available: https://arxiv.org/abs/2606.08470
