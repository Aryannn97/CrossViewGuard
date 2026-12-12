#!/usr/bin/env python3
"""Export genuine nuScenes inputs for rows in the frozen score archive.

This utility does *not* run the VLM. It reconstructs camera mosaics and the
actor-box BEV using official nuScenes v1.0-mini files and joins them to model
outputs already preserved in the reviewed score CSV. A provenance JSON records
the exact dataset filenames and SHA-256 digests used for every visual.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
from typing import Optional

from PIL import Image, ImageDraw, ImageFont

from run_nuscenes_bev_pilot import (
    CAMERA_ORDER,
    build_camera_mosaic,
    corrupt_camera,
    make_actor_bev,
)

ROOT = Path(__file__).resolve().parents[1]
SCORES = ROOT / "results/nuscenes_bev_pilot_full_mini/nuscenes_bev_pilot_scores.csv"
FAILURES = ROOT / "results/nuscenes_bev_pilot_full_mini/failure_cases.json"
MANIFEST = ROOT / "configs/measured_pilot_manifest.json"
DEFAULT_OUTPUT = ROOT / "docs/assets/evidence"
OFFICIAL_ARCHIVE = "https://www.nuscenes.org/data/v1.0-mini.tgz"
OFFICIAL_CDN_OBJECT = "https://d36yt3mvayqw5m.cloudfront.net/public/v1.0/v1.0-mini.tgz"

# A real recorded failure plus a real recorded camera success from the held-out
# test scenes. These values are keys into the frozen CSV, never hand-authored
# predictions.
DEFAULT_ROWS = (
    "050b2d9c4bb647b7ab4ee94bdb538e1d:gaussian_blur",
    "ed2e7d24f2ad41abb3d37cd9a0ca8e89:clean",
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_table(root: Path, name: str) -> list[dict]:
    path = root / "v1.0-mini" / f"{name}.json"
    if not path.exists():
        raise FileNotFoundError(f"missing official nuScenes table: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def keyed(rows: list[dict]) -> dict[str, dict]:
    return {row["token"]: row for row in rows}


def yaw(rotation: list[float]) -> float:
    w, x, y, z = rotation
    return math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))


def score_rows(path: Path) -> dict[str, dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        return {row["sample_id"]: row for row in csv.DictReader(handle)}


def category_group(name: str) -> str:
    if name.startswith("vehicle."):
        return "bicycle" if name.startswith(("vehicle.bicycle", "vehicle.motorcycle")) else "vehicle"
    if name.startswith("human.pedestrian"):
        return "pedestrian"
    return "other"


def label_font(size: int):
    for candidate in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/SFNS.ttf"):
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def input_pair(camera: Image.Image, bev: Image.Image) -> Image.Image:
    """Place the genuine camera and BEV inputs side by side without annotation."""
    width, image_h = 1480, 520
    canvas = Image.new("RGB", (width, image_h), "white")
    camera = camera.copy()
    camera.thumbnail((930, image_h - 30))
    bev = bev.copy()
    bev.thumbnail((500, image_h - 30))
    canvas.paste(camera, (20, 20))
    canvas.paste(bev, (960, 20))
    return canvas


def result_card(camera: Image.Image, bev: Image.Image, row: dict) -> Image.Image:
    """Compose only real reconstructed inputs and values read from the CSV."""
    width, image_h, footer = 1480, 520, 220
    canvas = Image.new("RGB", (width, image_h + footer), "white")
    canvas.paste(input_pair(camera, bev), (0, 0))
    draw = ImageDraw.Draw(canvas)
    title, body, small = label_font(30), label_font(24), label_font(19)
    sample_token = row["sample_id"].split(":", 1)[0]
    correct = row["camera_action"] == row["label"]
    draw.rectangle((0, image_h, width, image_h + footer), fill=(17, 24, 39))
    draw.text((25, image_h + 18), "GENUINE nuScenes INPUT + FROZEN RECORDED SCORES", font=title, fill=(240, 244, 250))
    draw.text((25, image_h + 66), f"sample {sample_token}  |  condition {row['corruption']}  |  split {row['split']}", font=small, fill=(170, 185, 205))
    draw.text((25, image_h + 105), f"Proxy label: {row['label']}", font=body, fill=(255, 255, 255))
    state = "CORRECT" if correct else "WRONG"
    color = (88, 214, 141) if correct else (255, 111, 111)
    draw.text((430, image_h + 105), f"Camera: {row['camera_action']} ({float(row['camera_confidence']):.3f})  — {state}", font=body, fill=color)
    draw.text((25, image_h + 150), f"Actor-box BEV: {row['bev_action']} ({float(row['bev_confidence']):.3f})", font=body, fill=(252, 190, 86))
    draw.text((760, image_h + 150), "Scores were recorded on RTX 4090; this script does not rerun inference.", font=small, fill=(170, 185, 205))
    return canvas


def run(dataset_root: Path, output: Path, row_ids: tuple[str, ...], archive: Optional[Path] = None) -> None:
    table_rows = {name: load_table(dataset_root, name) for name in (
        "sample", "sample_data", "ego_pose", "sample_annotation", "instance", "category",
        "calibrated_sensor", "sensor",
    )}
    tables = {name: keyed(rows) for name, rows in table_rows.items()}
    sensor_channel = {
        calibrated_token: tables["sensor"][calibrated["sensor_token"]]["channel"]
        for calibrated_token, calibrated in tables["calibrated_sensor"].items()
    }
    scores = score_rows(SCORES)
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    expected_scores = manifest["scores_sha256"]
    actual_scores = sha256(SCORES)
    if actual_scores != expected_scores:
        raise ValueError(f"frozen score archive mismatch: {actual_scores} != {expected_scores}")
    failure_doc = json.loads(FAILURES.read_text(encoding="utf-8"))
    declared_failures = {case["sample_id"]: case for case in failure_doc["cases"]}
    output.mkdir(parents=True, exist_ok=True)
    provenance = {
        "evidence_type": "official dataset inputs regenerated with original deterministic preprocessing; predictions joined from frozen score archive",
        "inference_rerun": False,
        "dataset": "nuScenes v1.0-mini",
        "official_archive": OFFICIAL_ARCHIVE,
        "download_endpoint_used": OFFICIAL_CDN_OBJECT,
        "score_archive": str(SCORES.relative_to(ROOT)),
        "score_archive_sha256": actual_scores,
        "downloaded_archive": ({
            "filename": archive.name,
            "bytes": archive.stat().st_size,
            "sha256": sha256(archive),
        } if archive is not None else None),
        "cases": [],
    }

    for row_id in row_ids:
        if row_id not in scores:
            raise KeyError(f"score row not found: {row_id}")
        row = scores[row_id]
        sample_token, condition = row_id.split(":", 1)
        sample = tables["sample"][sample_token]
        if row["scene_id"] != sample["scene_token"]:
            raise ValueError(f"scene mismatch for {row_id}")
        sample_data = {
            sensor_channel[item["calibrated_sensor_token"]]: item
            for item in table_rows["sample_data"]
            if item["sample_token"] == sample_token and item["is_key_frame"]
        }
        image_paths = {}
        sources = []
        for camera_name in CAMERA_ORDER:
            camera_data = sample_data[camera_name]
            path = dataset_root / camera_data["filename"]
            if not path.exists():
                raise FileNotFoundError(f"missing genuine camera image: {path}")
            image_paths[camera_name] = path
            sources.append({"camera": camera_name, "filename": camera_data["filename"], "sha256": sha256(path)})

        front = sample_data["CAM_FRONT"]
        ego_pose = tables["ego_pose"][front["ego_pose_token"]]
        annotations = []
        category_map = {}
        annotation_rows = [
            item for item in table_rows["sample_annotation"] if item["sample_token"] == sample_token
        ]
        for source_ann in annotation_rows:
            ann = dict(source_ann)
            instance = tables["instance"][ann["instance_token"]]
            category_token = instance["category_token"]
            ann["category_token"] = category_token
            annotations.append(ann)
            category_map[category_token] = category_group(tables["category"][category_token]["name"])

        clean = build_camera_mosaic(image_paths)
        camera = corrupt_camera(clean, condition)
        bev = make_actor_bev(annotations, category_map, ego_pose["translation"], yaw(ego_pose["rotation"]))
        stem = f"{sample_token}_{condition}"
        camera_path = output / f"{stem}_camera.png"
        bev_path = output / f"{sample_token}_actor_bev.png"
        pair_path = output / f"{stem}_input_pair.png"
        card_path = output / f"{stem}_evidence.png"
        camera.save(camera_path, optimize=True)
        bev.save(bev_path, optimize=True)
        input_pair(camera, bev).save(pair_path, optimize=True)
        result_card(camera, bev, row).save(card_path, optimize=True)
        provenance["cases"].append({
            "score_row": row,
            "declared_failure_case": declared_failures.get(row_id),
            "source_camera_files": sources,
            "annotation_tokens": [item["token"] for item in annotation_rows],
            "outputs": {
                str(path.relative_to(ROOT)): sha256(path)
                for path in (camera_path, bev_path, pair_path, card_path)
            },
        })

    provenance_path = output / "provenance.json"
    provenance_path.write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(row_ids)} genuine evidence cases to {output}")
    print(f"Provenance: {provenance_path}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset-root", type=Path, required=True,
                        help="Extracted official nuScenes mini root containing v1.0-mini/ and samples/")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--archive", type=Path,
                        help="Optional downloaded official archive to hash into provenance")
    parser.add_argument("--row", action="append", dest="rows")
    args = parser.parse_args()
    run(args.dataset_root, args.output, tuple(args.rows or DEFAULT_ROWS), args.archive)


if __name__ == "__main__":
    main()
