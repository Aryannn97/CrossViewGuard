#!/usr/bin/env python3
"""Small nuScenes-mini camera vs actor-BEV Qwen pilot.

This is an exploratory matched-input smoke experiment, not a validated safety
benchmark. Labels are weak proxies computed from subsequent ego motion; BEV is
rendered from current-frame 3D box annotations (no HD map layers in mini).
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
import statistics
import time
from pathlib import Path

MODEL_ID = "Qwen/Qwen2.5-VL-3B-Instruct"
CAMERA_ORDER = (
    "CAM_FRONT_LEFT", "CAM_FRONT", "CAM_FRONT_RIGHT",
    "CAM_BACK_LEFT", "CAM_BACK", "CAM_BACK_RIGHT",
)
ACTIONS = ("STOP", "SLOW_OR_YIELD", "MAINTAIN", "ACCELERATE", "LEFT", "RIGHT")
ACTION_CODES = {str(i + 1): name for i, name in enumerate(ACTIONS)}
PROMPT = """Classify the ego vehicle's immediate driving behavior from the input.
Choose one code only: 1 STOP, 2 SLOW_OR_YIELD, 3 MAINTAIN, 4 ACCELERATE,
5 LEFT, 6 RIGHT. For camera input, use all labeled views. For top-down input,
the arrow points forward and the ego vehicle is at the bottom center. Predict
the most plausible immediate behavior from visible scene context. Output only
the single digit. Code:"""


def trajectory_label(previous_xy, current_xy, future_xy, previous_t, current_t, future_t):
    """Map ego-motion segments to a documented 6-way weak proxy label.

    Coordinates are global nuScenes x/y meters. Future motion is used only to
    create the evaluation target, never rendered into either model input.
    """
    dt0, dt1 = current_t - previous_t, future_t - current_t
    if dt0 <= 0 or dt1 <= 0:
        raise ValueError("trajectory timestamps must be strictly increasing")
    speed0 = math.dist(previous_xy, current_xy) / dt0
    speed1 = math.dist(current_xy, future_xy) / dt1
    if speed1 < 0.8:
        return "STOP"
    dx, dy = future_xy[0] - current_xy[0], future_xy[1] - current_xy[1]
    if math.hypot(dx, dy) >= 1.5:
        # nuScenes ego frame has +x forward, +y left. Use displacement in
        # global coordinates only for motion magnitude; turns are labeled by
        # change in course between consecutive segments.
        p_dx, p_dy = current_xy[0] - previous_xy[0], current_xy[1] - previous_xy[1]
        cross = p_dx * dy - p_dy * dx
        dot = p_dx * dx + p_dy * dy
        delta_heading = math.atan2(cross, dot)
        if delta_heading > 0.32:
            return "LEFT"
        if delta_heading < -0.32:
            return "RIGHT"
    if speed1 - speed0 > 0.75:
        return "ACCELERATE"
    if speed1 - speed0 < -0.75:
        return "SLOW_OR_YIELD"
    return "MAINTAIN"


def assign_scene_splits(scene_tokens: list[str], seed: int = 17) -> dict[str, str]:
    """Deterministic, scene-disjoint 60/20/20 split for the ten mini scenes."""
    if len(scene_tokens) < 5:
        raise ValueError("at least five scenes are needed for scene-disjoint splits")
    shuffled = sorted(scene_tokens)
    random.Random(seed).shuffle(shuffled)
    n = len(shuffled)
    n_cal = max(1, round(0.6 * n))
    n_val = max(1, round(0.2 * n))
    if n_cal + n_val >= n:
        n_cal, n_val = n - 2, 1
    return ({scene: "calibration" for scene in shuffled[:n_cal]} |
            {scene: "validation" for scene in shuffled[n_cal:n_cal + n_val]} |
            {scene: "test" for scene in shuffled[n_cal + n_val:]})


def build_camera_mosaic(image_paths: dict[str, Path]):
    from PIL import Image, ImageDraw, ImageFont

    tile_w, tile_h, label_h = 320, 180, 26
    canvas = Image.new("RGB", (3 * tile_w, 2 * (tile_h + label_h)), (22, 29, 41))
    draw, font = ImageDraw.Draw(canvas), ImageFont.load_default()
    for i, name in enumerate(CAMERA_ORDER):
        x, y = (i % 3) * tile_w, (i // 3) * (tile_h + label_h)
        with Image.open(image_paths[name]) as image:
            canvas.paste(image.convert("RGB").resize((tile_w, tile_h)), (x, y + label_h))
        draw.text((x + 7, y + 6), name, fill="white", font=font)
    return canvas


def corrupt_camera(image, condition: str):
    from PIL import ImageDraw, ImageEnhance, ImageFilter

    out = image.copy()
    if condition == "clean":
        return out
    if condition == "gaussian_blur":
        return out.filter(ImageFilter.GaussianBlur(3.5))
    if condition == "low_light":
        return ImageEnhance.Brightness(out).enhance(0.35)
    if condition == "front_camera_loss":
        draw = ImageDraw.Draw(out)
        draw.rectangle((320, 26, 639, 205), fill=(9, 13, 20))
        draw.text((425, 105), "CAMERA LOST", fill=(255, 180, 80))
        return out
    raise ValueError(f"unknown camera condition: {condition}")


def make_actor_bev(annotations: list[dict], categories: dict[str, str], ego_translation, ego_yaw: float,
                   extent_m: float = 40.0, pixels: int = 640):
    """Render current-frame 3D boxes in ego coordinates; no future information."""
    from PIL import Image, ImageDraw, ImageFont

    bg, ego = (18, 25, 36), (230, 236, 244)
    image = Image.new("RGB", (pixels, pixels), bg)
    draw = ImageDraw.Draw(image)
    center = pixels // 2
    scale = pixels / extent_m

    def point(x_forward: float, y_left: float):
        return (center - y_left * scale, center - x_forward * scale)

    # Range grid (10 m rings/axes), with forward up.
    for meters in (10, 20, 30):
        r = meters * scale
        draw.ellipse((center - r, center - r, center + r, center + r), outline=(45, 57, 73))
    draw.line((center, 0, center, pixels), fill=(57, 71, 89), width=1)
    draw.line((0, center, pixels, center), fill=(57, 71, 89), width=1)
    colors = {"vehicle": (244, 164, 66), "pedestrian": (82, 190, 145),
              "bicycle": (106, 164, 255), "other": (180, 155, 218)}
    cos_y, sin_y = math.cos(-ego_yaw), math.sin(-ego_yaw)
    for ann in annotations:
        translation = ann["translation"]
        wx, wy = translation[0] - ego_translation[0], translation[1] - ego_translation[1]
        xf, yl = cos_y * wx - sin_y * wy, sin_y * wx + cos_y * wy
        if abs(xf) > extent_m / 2 or abs(yl) > extent_m / 2:
            continue
        # annotation size is [width, length, height], yaw is global z rotation.
        width, length = ann["size"][:2]
        w, x, y, z = ann["rotation"]
        box_yaw = math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))
        yaw = box_yaw - ego_yaw
        c, s = math.cos(yaw), math.sin(yaw)
        corners = []
        for lx, ly in ((length / 2, width / 2), (length / 2, -width / 2),
                       (-length / 2, -width / 2), (-length / 2, width / 2)):
            dx, dy = c * lx - s * ly, s * lx + c * ly
            corners.append(point(xf + dx, yl + dy))
        cat = categories.get(ann["category_token"], "other")
        color = colors[cat]
        draw.polygon(corners, fill=color, outline=(245, 247, 250))
    # Ego icon, plus minimal legend.
    draw.polygon([point(2.4, 0), point(-1.5, 1.0), point(-1.5, -1.0)], fill=ego)
    font = ImageFont.load_default()
    draw.text((8, 8), "CURRENT ANNOTATED ACTORS | +forward", fill=(235, 240, 246), font=font)
    draw.text((8, 25), "vehicle / pedestrian / bicycle / other", fill=(150, 165, 183), font=font)
    return image


def _scene_samples(nusc, scene: dict) -> list[dict]:
    rows, token = [], scene["first_sample_token"]
    while token:
        sample = nusc.get("sample", token)
        rows.append(sample)
        token = sample["next"]
    return rows


def _ego_pose(nusc, sample: dict) -> tuple[tuple[float, float], float, float]:
    from pyquaternion import Quaternion

    sd = nusc.get("sample_data", sample["data"]["CAM_FRONT"])
    pose = nusc.get("ego_pose", sd["ego_pose_token"])
    q = Quaternion(pose["rotation"])
    yaw = q.yaw_pitch_roll[0]
    return (pose["translation"][0], pose["translation"][1]), yaw, sd["timestamp"] / 1e6


def load_frame_records(nusc, dataroot: Path, frames_per_scene: int, seed: int):
    scene_splits = assign_scene_splits([scene["token"] for scene in nusc.scene], seed)
    records = []
    for scene in nusc.scene:
        samples = _scene_samples(nusc, scene)
        # Need a preceding and future keyframe for the motion proxy.
        candidates = samples[:-4]
        if len(candidates) < 1:
            continue
        count = min(frames_per_scene, len(candidates))
        indices = sorted({round(i * (len(candidates) - 1) / max(1, count - 1)) for i in range(count)})
        for index in indices:
            # Equal-duration one-second segments for a less biased speed-change proxy.
            sample = samples[index + 2]
            prev_sample, future_sample = samples[index], samples[index + 4]
            current_xy, current_yaw, current_t = _ego_pose(nusc, sample)
            prev_xy, _, prev_t = _ego_pose(nusc, prev_sample)
            future_xy, _, future_t = _ego_pose(nusc, future_sample)
            label = trajectory_label(prev_xy, current_xy, future_xy, prev_t, current_t, future_t)
            image_paths = {}
            for camera in CAMERA_ORDER:
                sd = nusc.get("sample_data", sample["data"][camera])
                image_paths[camera] = dataroot / sd["filename"]
            annots = [nusc.get("sample_annotation", token) for token in sample["anns"]]
            # nuScenes sample_annotation records identify an instance; the
            # category is stored on that instance, not on the annotation.
            for annotation in annots:
                instance = nusc.get("instance", annotation["instance_token"])
                annotation["category_token"] = instance["category_token"]
            records.append({
                "scene_id": scene["token"], "scene_name": scene["name"],
                "sample_id": sample["token"], "split": scene_splits[scene["token"]],
                "label": label, "image_paths": image_paths, "annotations": annots,
                "ego_translation": nusc.get("ego_pose", nusc.get("sample_data", sample["data"]["CAM_FRONT"])["ego_pose_token"])["translation"],
                "ego_yaw": current_yaw,
            })
    return records


def action_scores(model, processor, image) -> tuple[dict[str, float], float, float]:
    import torch

    messages = [{"role": "user", "content": [{"type": "image", "image": image}, {"type": "text", "text": PROMPT}]}]
    inputs = processor.apply_chat_template(messages, tokenize=True, add_generation_prompt=True,
                                           return_dict=True, return_tensors="pt").to(model.device)
    token_ids = {}
    for code in ACTION_CODES:
        ids = processor.tokenizer(code, add_special_tokens=False)["input_ids"]
        if len(ids) != 1:
            raise ValueError(f"action code {code} is not one token: {ids}")
        token_ids[code] = ids[0]
    torch.cuda.synchronize()
    started = time.perf_counter()
    with torch.inference_mode():
        logits = model(**inputs).logits[0, -1].float()
        selected = torch.stack([logits[token_ids[c]] for c in ACTION_CODES])
        probs = torch.softmax(selected, dim=0).cpu().tolist()
    torch.cuda.synchronize()
    return dict(zip(ACTIONS, map(float, probs))), (time.perf_counter() - started) * 1000, torch.cuda.max_memory_allocated() / 2**20


def run(args: argparse.Namespace) -> dict:
    import torch
    from nuscenes.nuscenes import NuScenes
    from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration

    nusc = NuScenes(version="v1.0-mini", dataroot=str(args.dataset_root), verbose=False)
    records = load_frame_records(nusc, args.dataset_root, args.frames_per_scene, args.seed)
    if not records:
        raise ValueError("no usable records found")
    categories = {}
    for category in nusc.category:
        name = category["name"]
        categories[category["token"]] = ("vehicle" if name.startswith("vehicle.") else
            "pedestrian" if name.startswith("human.pedestrian") else
            "bicycle" if name.startswith("vehicle.bicycle") or name.startswith("vehicle.motorcycle") else "other")
    processor = AutoProcessor.from_pretrained(MODEL_ID)
    model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
        MODEL_ID, torch_dtype=torch.bfloat16, device_map="auto", attn_implementation="sdpa").eval()
    torch.cuda.reset_peak_memory_stats()
    conditions = ("clean", "gaussian_blur", "low_light", "front_camera_loss")
    predictions = []
    for i, record in enumerate(records, 1):
        camera = build_camera_mosaic(record["image_paths"])
        bev = make_actor_bev(record["annotations"], categories, record["ego_translation"], record["ego_yaw"])
        for condition in conditions:
            view = corrupt_camera(camera, condition)
            scores, latency, memory = action_scores(model, processor, view)
            predictions.append({**record, "view": "camera", "condition": condition,
                                "scores": scores, "latency": latency, "memory": memory,
                                "quality": float(condition == "clean"),
                                "missing": float(condition == "front_camera_loss") / 6})
        scores, latency, memory = action_scores(model, processor, bev)
        predictions.append({**record, "view": "bev_actor_boxes", "condition": "clean",
                            "scores": scores, "latency": latency, "memory": memory,
                            "quality": 1.0, "missing": 0.0})
        print(f"[{i}/{len(records)}] sampled keyframes complete", flush=True)

    bev_by_sample = {r["sample_id"]: r for r in predictions if r["view"] == "bev_actor_boxes"}
    out_rows = []
    for r in predictions:
        if r["view"] == "camera":
            camera_row = r
            bev_row = bev_by_sample[r["sample_id"]]
        else:
            continue
        scores = camera_row["scores"]
        bev_scores = bev_row["scores"]
        top, bev_top = max(scores, key=scores.get), max(bev_scores, key=bev_scores.get)
        ordered = sorted(scores.values(), reverse=True)
        out_rows.append({
            "sample_id": f"{r['sample_id']}:{r['condition']}", "scene_id": r["scene_id"],
            "split": r["split"], "corruption": r["condition"], "label": r["label"],
            "camera_action": top, "camera_confidence": max(scores.values()),
            "estimated_camera_error_risk": 1 - max(scores.values()),
            "bev_action": bev_top, "bev_confidence": max(bev_scores.values()),
            "camera_latency_ms": camera_row["latency"], "bev_latency_ms": bev_row["latency"],
            "camera_peak_gpu_memory_mb": camera_row["memory"], "bev_peak_gpu_memory_mb": bev_row["memory"],
            "camera_margin": ordered[0] - ordered[1], "quality_score": camera_row["quality"],
            "missing_view_fraction": camera_row["missing"],
        })
    args.output_dir.mkdir(parents=True, exist_ok=True)
    fields = list(out_rows[0])
    with (args.output_dir / "nuscenes_bev_pilot_scores.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(out_rows)
    summary = {
        "evidence_type": "exploratory frozen-VLM inference on nuScenes mini; weak trajectory proxy labels; actor-box BEV only",
        "model": MODEL_ID, "device": torch.cuda.get_device_name(0), "n_keyframes": len(records),
        "n_scenes": len({r["scene_id"] for r in records}), "frames_per_scene_max": args.frames_per_scene,
        "split_scene_counts": {s: len({r["scene_id"] for r in records if r["split"] == s}) for s in ("calibration", "validation", "test")},
        "split_frame_counts": {s: sum(r["split"] == s for r in records) for s in ("calibration", "validation", "test")},
        "proxy_label_counts": {label: sum(r["label"] == label for r in records) for label in ACTIONS},
        "conditions": list(conditions), "model_forward_calls": len(predictions),
        "peak_gpu_memory_mb_including_model": max(r["memory"] for r in predictions),
        "median_camera_forward_ms": statistics.median(r["latency"] for r in predictions if r["view"] == "camera"),
        "median_bev_forward_ms": statistics.median(r["latency"] for r in predictions if r["view"] == "bev_actor_boxes"),
        "data_limitations": ["10 scenes only", "weak future-trajectory proxy labels, not human intent labels", "no HD map expansion layers",
                             "current annotated object boxes only in BEV", "repeated corruption variants are paired, not independent",
                             "probabilities are restricted candidate-token softmax scores and are not calibrated before evaluator fitting"],
        "split_seed": args.seed, "scores_csv": "nuscenes_bev_pilot_scores.csv",
    }
    (args.output_dir / "nuscenes_bev_pilot_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-root", type=Path, required=True, help="nuScenes root containing v1.0-mini and samples/")
    parser.add_argument("--output-dir", type=Path, default=Path("results/nuscenes_bev_pilot"))
    parser.add_argument("--frames-per-scene", type=int, default=8)
    parser.add_argument("--seed", type=int, default=17)
    args = parser.parse_args()
    if args.frames_per_scene < 1:
        parser.error("--frames-per-scene must be positive")
    print(json.dumps(run(args), indent=2))


if __name__ == "__main__":
    main()
