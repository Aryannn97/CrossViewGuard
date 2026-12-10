"""Protect the frozen pilot's provenance and scene/condition accounting."""
import csv
import json
import tempfile
import unittest
from collections import defaultdict
from pathlib import Path

from scripts.verify_recorded_provenance import MANIFEST, SCORES, verify


class RecordedProvenanceTests(unittest.TestCase):
    def test_committed_score_hash_matches_manifest(self):
        expected = json.loads(MANIFEST.read_text())["scores_sha256"]
        self.assertEqual(verify(), expected)

    def test_changed_score_archive_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            changed = Path(directory) / "scores.csv"
            changed.write_bytes(SCORES.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                verify(score_path=changed)

    def test_recorded_splits_and_paired_conditions_match_manifest(self):
        manifest = json.loads(MANIFEST.read_text())
        with SCORES.open(newline="", encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 1456)
        scenes, frames, conditions = defaultdict(set), defaultdict(set), defaultdict(set)
        for row in rows:
            frame = row["sample_id"].split(":", 1)[0]
            scenes[row["split"]].add(row["scene_id"])
            frames[row["split"]].add(frame)
            conditions[frame].add(row["corruption"])
        for split in manifest["frame_counts"]:
            self.assertEqual(len(frames[split]), manifest["frame_counts"][split])
            self.assertEqual(len(scenes[split]), manifest["scene_counts"][split])
        splits = list(scenes)
        for i, left in enumerate(splits):
            for right in splits[i+1:]:
                self.assertTrue(scenes[left].isdisjoint(scenes[right]))
                self.assertTrue(frames[left].isdisjoint(frames[right]))
        for variants in conditions.values():
            self.assertEqual(variants, {"clean", "gaussian_blur", "low_light", "front_camera_loss"})
