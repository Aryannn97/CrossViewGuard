"""Exercise the complete user-facing CPU command from outside the checkout."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results/nuscenes_bev_pilot_full_mini/nuscenes_bev_pilot_scores.csv"
MANIFEST = ROOT / "configs/measured_pilot_manifest.json"


class LocalDemoTests(unittest.TestCase):
    def test_recorded_score_hash_matches_provenance_manifest(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        digest = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
        self.assertEqual(manifest["scores_sha256"], digest)
        self.assertEqual(
            manifest["score_archive_commit"],
            "88fde33694a8583a2e5682ae73f49ba61ade217f",
        )

    def test_recorded_score_replay_preserves_source_and_exposes_negative_result(self):
        digest = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "demo"
            result = subprocess.run([sys.executable, str(ROOT / "scripts/run_local_demo.py"),
                                     "--output-dir", str(output)], cwd=directory,
                                    capture_output=True, text=True, timeout=120)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("no new VLM inference", result.stdout)
            self.assertIn("BEV approvals: 0/64", result.stdout)
            report = json.loads((output / "evaluation.json").read_text())
            b3 = next(m for m in report["methods"] if m["method"].startswith("B3"))
            self.assertEqual(b3["accepted"], 0)
            self.assertIsNone(b3["selective_risk"])
            cases = json.loads((output / "failure_cases.json").read_text())["cases"]
            self.assertEqual([c["b4_outcome"] for c in cases], ["ABSTAIN", "ACCEPT", "ABSTAIN"])
            self.assertEqual(cases[0]["sample_id"].split(":")[0], cases[1]["sample_id"].split(":")[0])
            provenance = json.loads((output / "demo_provenance.json").read_text())
            self.assertEqual(provenance["score_sha256"], digest)
            self.assertTrue(provenance["manifest_verified"])
            for name in ("test_accuracy_by_condition.svg", "test_policy_coverage_risk.svg",
                         "gate_feature_ablation.svg", "trigger_sweep.svg"):
                ET.parse(output / name)
        self.assertEqual(hashlib.sha256(SOURCE.read_bytes()).hexdigest(), digest)

    def test_demo_rejects_writing_inside_recorded_results(self):
        result = subprocess.run([sys.executable, str(ROOT / "scripts/run_local_demo.py"),
                                 "--output-dir", str(ROOT / "results/_demo_must_not_write")],
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 2)
        self.assertIn("outside the recorded results/ archive", result.stderr)
        self.assertFalse((ROOT / "results/_demo_must_not_write").exists())
