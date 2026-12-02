# Dataset feasibility under the current deadline

**Review date:** 2026-12-02. This is a feasibility check, not evidence that the data were downloaded, licensed by the team, or run through a model.

## Best topical candidate: DriveBench

The [official DriveBench repository](https://github.com/worldbench/DriveBench) describes 19,200 frames across clean, corrupted, and text-only conditions. Its [data-preparation guide](https://github.com/worldbench/DriveBench/blob/main/docs/DATA_PREPAER.md) splits text annotations from images: JSON annotations are linked from Hugging Face, while images are supplied in a Google Drive archive. The public [Hugging Face `drive-bench/arena` dataset](https://huggingface.co/datasets/drive-bench/arena) exposes DriveBench annotations; the clean `drivebench-test.json` is about 1.87 MB and the JSON files together are about 31.8 MB. The HF card labels the annotation dataset CC BY 4.0. Its records identify 200 keyframes and contain QA plus image-path references; they are not camera image files or VLM predictions.

This is the best conceptual match because it includes driving-VLM questions and corruption conditions. It is not yet a ready-to-run CrossViewGuard experiment. The official setup expects separate image assets and a `nuscenes/samples` tree. The project also needs scene-level correspondence to nuScenes annotations to build semantic BEV, plus a defensible action-label mapping and model predictions. A community report notes clean nuScenes images may be missing from the DriveBench archive; treat that as a warning to verify archive contents, not as an official guarantee.

## nuScenes mini

The official [nuScenes tutorial](https://www.nuscenes.org/tutorials/nuscenes_tutorial.html) documents a direct `v1.0-mini` archive URL and describes the tables needed for annotations and maps. The mini split has 10 scenes and is intended as an operation check; common documentation reports an archive around 4 GB. It is suitable for validating a loader or BEV-rendering prototype, but there is no assurance its scenes overlap DriveBench's 200 sampled frames. It also lacks the DriveBench action questions required by this proposal. nuScenes has noncommercial-use terms that the team must follow.

## DriveLM sample and DriveQA alternatives

The official [DriveLM repository](https://github.com/OpenDriveLab/DriveLM/blob/main/challenge/README.md)
offers a small `train_sample.json` and sampled images for a demo; its
[Hugging Face dataset page](https://huggingface.co/datasets/OpenDriveLab/DriveLM)
describes a larger image subset. We downloaded only the official demo
annotation and its referenced images to temporary storage to verify the paths:
2 scene tokens, 9 keyframes, 54 unique camera JPEGs (about 6.1 MB), including
behavior QA. This is a genuine image-input smoke-test candidate, but two scenes
cannot support the required calibration/validation/test scene-disjoint split.
It is not a drop-in CrossViewGuard evaluation: its task is graph-based visual
QA, not the proposal's six-class action; the sample has no paired semantic BEV
rasters, and DriveBench corruption conditions are absent. The dataset page
lists CC BY-NC-SA 4.0, and underlying nuScenes imagery remains subject to
nuScenes terms. The images and annotation are outside this Git repository and
must not be pushed.

The [DriveQA dataset page](https://huggingface.co/datasets/DriveQA/DriveQA_Dataset)
lists a 42.7 GB dataset, with image archives ranging from hundreds of MB to
tens of GB, and CC BY-NC-SA 4.0. It is not a reliable overnight path to a small,
matched camera/BEV action benchmark.

## Recommendation

Do not promise real CrossViewGuard performance numbers tonight based on these sources alone. The fastest path to actual empirical evidence requires all of the following to succeed: obtain the DriveBench image archive and clean images, confirm terms, find exact nuScenes annotation matches, choose and audit a narrow behavior-action subset, start the RunPod GPU, load the VLM, and complete camera plus BEV inference. The annotation JSON is readily obtainable; the image/annotation/model chain is the blocker and cannot be assumed to finish by tonight. The DriveLM demo sample may validate image-QA loading, but it cannot validate the proposed action/BEV experiment.

If the team already has accessible images or a running RunPod environment, begin with a tiny, auditable pilot: 5–10 matched keyframes, one behavior task, deterministic corruptions, exact scene/frame IDs, and cached outputs. Do not combine an unmatched nuScenes-mini subset with DriveBench QA or call generated labels benchmark ground truth. Otherwise, present the synthetic stress test only as a methods/sensitivity demonstration and state plainly that real-data evaluation remains future work.

## Candidate suitability

| Source | Useful now | Main mismatch/blocker |
|---|---|---|
| DriveBench annotations | Small downloadable JSON, 200 keyframe IDs, corruption QA, behavior items | Image assets are separate; no model score cache or paired BEV predictions; mapping and clean imagery need verification |
| nuScenes mini | Six cameras, sample/scene metadata, map and object annotations for a small pipeline smoke check | 10 scenes; no DriveBench questions; overlap with DriveBench is unestablished; dataset terms apply |
| DriveLM sample | Small official QA/image sample may support a model-loading smoke test | Different task; paired BEV/action labels are not established; underlying image terms apply |
| DriveQA | Driving-image QA annotations and image archives | 42.7 GB total; image archives are large; does not remove matched BEV/action label gap |
| Synthetic stress test | Runs locally in seconds; controlled shared-error sensitivity and reproducible policy logic | Simulated outcomes are not real VLM or driving-data results |

Do not commit licensed images, credentials, gated dataset content, or model weights. Store only permitted code, source citations, and derived summaries allowed by each dataset's terms.
