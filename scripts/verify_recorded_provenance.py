#!/usr/bin/env python3
"""Fail closed if the frozen score archive differs from its manifest."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "configs/measured_pilot_manifest.json"
SCORES = ROOT / "results/nuscenes_bev_pilot_full_mini/nuscenes_bev_pilot_scores.csv"


def verify(manifest_path: Path = MANIFEST, score_path: Path = SCORES) -> str:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    expected = manifest["scores_sha256"]
    actual = hashlib.sha256(score_path.read_bytes()).hexdigest()
    if actual != expected:
        raise ValueError(f"Recorded-score SHA-256 mismatch: expected {expected}; got {actual}. "
                         "Restore the reviewed archive; do not silently update its hash.")
    return actual


if __name__ == "__main__":
    print(f"Recorded-score SHA-256 verified: {verify()}")
