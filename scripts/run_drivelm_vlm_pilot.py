#!/usr/bin/env python3
"""Run a small Qwen2.5-VL camera-corruption pilot on the DriveLM demo sample.

This is a descriptive image-input smoke test, not a CrossViewGuard benchmark:
the official demo has only two scenes and no paired BEV outputs. Its annotations
support a deliberately narrow 2-way target-action mapping (stop / go straight).
No calibration, test split, or safety claim is produced here.
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
import time
from pathlib import Path

MODEL_ID = "Qwen/Qwen2.5-VL-3B-Instruct"
CAMERA_ORDER = (
    "CAM_FRONT_LEFT", "CAM_FRONT", "CAM_FRONT_RIGHT",
    "CAM_BACK_LEFT", "CAM_BACK", "CAM_BACK_RIGHT",
)
ACTION_CODES = {"1": "STOP", "2": "GO_STRAIGHT"}
PROMPT = """You are classifying a recorded driving scene for an offline research pilot.
Use the six camera views in the labeled mosaic and the annotation task definition.
Choose exactly one code:
1 = STOP: the target action is to remain stationary / stop.
2 = GO_STRAIGHT: the target action is to proceed straight.
Do not infer a turn, acceleration, or other class. If visual evidence is unclear,
still choose the most likely of these two codes. Output only the single digit.
Action code:"""


def target_action_label(answer: str) -> str:
    """Map only explicit DriveLM target-action answers to two pilot classes."""
    text = " ".join(answer.lower().replace("/", " ").split())
    if "stationary" in text or "stop" in text:
        return "STOP"
    if "go straight" in text:
        return "GO_STRAIGHT"
    raise ValueError(f"DriveLM target-action answer has no supported pilot label: {answer!r}")


def load_samples(annotation_path: Path, dataset_root: Path) -> list[dict]:
    raw = json.loads(annotation_path.read_text(encoding="utf-8"))
    rows = []
    for scene_id, scene in raw.items():
        for sample_id, sample in scene["key_frames"].items():
            planning = sample.get("QA", {}).get("planning", [])
            target_actions = [item for item in planning
                              if item.get("Q", "").strip().lower() == "what is the target action of the ego vehicle?"]
            if len(target_actions) != 1:
                raise ValueError(f"expected one target-action QA for {sample_id}; found {len(target_actions)}")
            answer = target_actions[0]["A"]
            paths = sample["image_paths"]
            missing_cameras = set(CAMERA_ORDER) - set(paths)
            if missing_cameras:
                raise ValueError(f"sample {sample_id} is missing cameras: {sorted(missing_cameras)}")
            image_paths = {
                camera: dataset_root / "nuscenes" / "samples" / camera / Path(paths[camera]).name
                for camera in CAMERA_ORDER
            }
            missing = [str(path) for path in image_paths.values() if not path.is_file()]
            if missing:
                raise FileNotFoundError(f"sample {sample_id} is missing image files: {missing}")
            rows.append({
                "scene_id": scene_id,
                "sample_id": sample_id,
                "label": target_action_label(answer),
                "annotation": answer,
                "image_paths": image_paths,
            })
    if not rows:
        raise ValueError("annotation file contains no keyframes")
    return rows


def make_mosaic(image_paths: dict[str, Path]):
    """Build a labeled 3x2 surround-view mosaic; inputs remain unmodified."""
    from PIL import Image, ImageDraw, ImageFont

    tile_w, tile_h, label_h = 320, 180, 26
    canvas = Image.new("RGB", (3 * tile_w, 2 * (tile_h + label_h)), (24, 31, 43))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()
    for i, camera in enumerate(CAMERA_ORDER):
        x, y = (i % 3) * tile_w, (i // 3) * (tile_h + label_h)
        with Image.open(image_paths[camera]) as source:
            tile = source.convert("RGB").resize((tile_w, tile_h), Image.Resampling.LANCZOS)
        canvas.paste(tile, (x, y + label_h))
        draw.text((x + 7, y + 6), camera, fill=(245, 248, 255), font=font)
    return canvas


def corrupt_mosaic(image, condition: str):
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

    out = image.copy()
    if condition == "clean":
        return out
    if condition == "gaussian_blur":
        return out.filter(ImageFilter.GaussianBlur(radius=3.5))
    if condition == "low_light":
        return ImageEnhance.Brightness(out).enhance(0.35)
    if condition == "front_camera_loss":
        draw = ImageDraw.Draw(out)
        # CAM_FRONT is the middle tile in the upper row.
        left, top = 320, 26
        draw.rectangle((left, top, left + 319, top + 179), fill=(9, 13, 20))
        draw.text((left + 120, top + 80), "CAMERA LOST", fill=(255, 180, 80))
        return out
    raise ValueError(f"unknown corruption: {condition}")


def quality_features(image, missing_view_fraction: float) -> dict[str, float]:
    from PIL import ImageFilter, ImageStat

    gray = image.convert("L")
    stat = ImageStat.Stat(gray)
    edge_stat = ImageStat.Stat(gray.filter(ImageFilter.FIND_EDGES))
    return {
        "brightness": stat.mean[0] / 255.0,
        "contrast": stat.stddev[0] / 128.0,
        "edge_energy": edge_stat.mean[0] / 255.0,
        "missing_view_fraction": missing_view_fraction,
    }


def score_actions(model, processor, image) -> tuple[dict[str, float], float, float]:
    import torch

    messages = [{"role": "user", "content": [
        {"type": "image", "image": image},
        {"type": "text", "text": PROMPT},
    ]}]
    inputs = processor.apply_chat_template(
        messages,
        tokenize=True,
        add_generation_prompt=True,
        return_dict=True,
        return_tensors="pt",
    ).to(model.device)
    token_ids = {}
    for code in ACTION_CODES:
        ids = processor.tokenizer(code, add_special_tokens=False)["input_ids"]
        if len(ids) != 1:
            raise ValueError(f"action code {code!r} is not a single token: {ids}")
        token_ids[code] = ids[0]
    torch.cuda.synchronize()
    started = time.perf_counter()
    with torch.inference_mode():
        logits = model(**inputs).logits[0, -1].float()
        option_logits = torch.stack([logits[token_ids[c]] for c in ACTION_CODES])
        probs = torch.softmax(option_logits, dim=0).cpu().tolist()
    torch.cuda.synchronize()
    latency_ms = (time.perf_counter() - started) * 1000.0
    peak_memory_mb = torch.cuda.max_memory_allocated() / (1024.0**2)
    scores = {ACTION_CODES[code]: float(prob) for code, prob in zip(ACTION_CODES, probs)}
    return scores, latency_ms, peak_memory_mb


def run(args: argparse.Namespace) -> dict:
    import torch
    from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration

    rows = load_samples(args.annotations, args.dataset_root)
    processor = AutoProcessor.from_pretrained(MODEL_ID)
    model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
        MODEL_ID,
        torch_dtype=torch.bfloat16,
        device_map="auto",
        attn_implementation="sdpa",
    ).eval()
    conditions = ("clean", "gaussian_blur", "low_light", "front_camera_loss")
    predictions = []
    torch.cuda.reset_peak_memory_stats()
    for row in rows:
        clean_mosaic = make_mosaic(row["image_paths"])
        for condition in conditions:
            input_image = corrupt_mosaic(clean_mosaic, condition)
            missing_fraction = 1.0 / 6.0 if condition == "front_camera_loss" else 0.0
            scores, latency_ms, peak_memory_mb = score_actions(model, processor, input_image)
            prediction = max(scores, key=scores.get)
            features = quality_features(input_image, missing_fraction)
            predictions.append({
                "scene_id": row["scene_id"],
                "sample_id": row["sample_id"],
                "condition": condition,
                "label": row["label"],
                "prediction": prediction,
                "correct": prediction == row["label"],
                "restricted_action_probabilities": scores,
                "top_action_probability": max(scores.values()),
                "latency_ms_model_forward_only": latency_ms,
                "peak_gpu_memory_mb_including_model": peak_memory_mb,
                **features,
            })

    clean_prediction = {r["sample_id"]: r["prediction"] for r in predictions if r["condition"] == "clean"}
    by_condition = {}
    for condition in conditions:
        subset = [r for r in predictions if r["condition"] == condition]
        by_condition[condition] = {
            "n_keyframes": len(subset),
            "accuracy_descriptive_only": sum(r["correct"] for r in subset) / len(subset),
            "mean_restricted_action_probability": statistics.fmean(r["top_action_probability"] for r in subset),
            "prediction_flip_rate_vs_clean": sum(
                r["prediction"] != clean_prediction[r["sample_id"]] for r in subset
            ) / len(subset),
            "mean_model_forward_latency_ms": statistics.fmean(
                r["latency_ms_model_forward_only"] for r in subset
            ),
            "peak_gpu_memory_mb_including_model": max(
                r["peak_gpu_memory_mb_including_model"] for r in subset
            ),
            "label_counts": {
                label: sum(r["label"] == label for r in subset) for label in ACTION_CODES.values()
            },
        }

    args.output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = args.output_dir / "drivelm_vlm_pilot_predictions.csv"
    csv_fields = [
        "scene_id", "sample_id", "condition", "label", "prediction", "correct",
        "top_action_probability", "latency_ms_model_forward_only",
        "peak_gpu_memory_mb_including_model", "brightness", "contrast", "edge_energy",
        "missing_view_fraction", "restricted_action_probabilities",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=csv_fields)
        writer.writeheader()
        for row in predictions:
            writer.writerow({**row, "restricted_action_probabilities": json.dumps(row["restricted_action_probabilities"], sort_keys=True)})
    summary = {
        "evidence_type": "real frozen VLM inference on the official DriveLM demo images; descriptive smoke pilot only",
        "model": MODEL_ID,
        "device": torch.cuda.get_device_name(0),
        "dataset": "OpenDriveLab/DriveLM challenge train_sample.json and sampled nuScenes images",
        "n_scenes": len({r["scene_id"] for r in rows}),
        "n_keyframes": len(rows),
        "label_mapping": {
            "STOP": "planning QA target action is stationary",
            "GO_STRAIGHT": "planning QA target action is go straight",
        },
        "conditions": list(conditions),
        "results_by_condition": by_condition,
        "limitations": [
            "Only 9 keyframes from 2 scenes; rows are not independent samples.",
            "Only STOP and GO_STRAIGHT target actions occur; slow/accelerate/left/right are absent.",
            "No scene-disjoint calibration/validation/test evaluation is supported.",
            "Action probabilities are normalized over two allowed next-token codes, not calibrated probabilities.",
            "No BEV branch or conditional verification was run in this pilot.",
            "Synthetic image corruptions are controlled perturbations, not measured sensor failures.",
            "This pilot does not establish vehicle safety or real-world performance.",
        ],
        "outputs": [csv_path.name, "drivelm_vlm_pilot_summary.json"],
    }
    summary_path = args.output_dir / "drivelm_vlm_pilot_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--annotations", type=Path, required=True)
    parser.add_argument("--dataset-root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("results/drivelm_vlm_pilot"))
    args = parser.parse_args()
    summary = run(args)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
