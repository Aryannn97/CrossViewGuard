from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.analyze_nuscenes_ablation import analyze


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results" / "nuscenes_bev_pilot_full_mini"


class NuScenesAblationTest(unittest.TestCase):
    def test_committed_scores_reproduce_reported_ablation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            for name in ("nuscenes_bev_pilot_scores.csv", "evaluation.json"):
                shutil.copyfile(SOURCE / name, target / name)

            report = analyze(target)

            feature = {row["name"]: row["test_failure_auroc"] for row in report["feature_ablation"]}
            self.assertAlmostEqual(feature["confidence_only"], 0.5631763307687496)
            self.assertAlmostEqual(feature["confidence_plus_margin"], 0.7179896165634578)
            self.assertAlmostEqual(feature["all_four_pilot_gate"], 0.7216175642709701)

            diagnostics = report["verifier_diagnostics"]
            self.assertEqual(diagnostics["triggered_test_rows"], 64)
            self.assertEqual(diagnostics["approved_triggered_rows"], 0)
            self.assertEqual(diagnostics["wrong_agreements_on_triggered_rows"], 41)
            self.assertEqual(diagnostics["camera_bev_agreements_on_triggered_rows"], 45)

            matched = report["matched_coverage"]
            self.assertEqual(matched["accepted_rows"], 228)
            self.assertAlmostEqual(matched["confidence_only_error"], 0.7324561403508771)
            self.assertAlmostEqual(matched["pilot_gate_error"], 0.7149122807017544)

            saved = json.loads((target / "ablation.json").read_text(encoding="utf-8"))
            self.assertEqual(saved["test_keyframes"], 73)
            self.assertEqual(saved["test_scenes"], 2)
            for name in ("ablation_by_condition.csv", "trigger_sweep.csv",
                         "gate_feature_ablation.svg", "trigger_sweep.svg"):
                self.assertTrue((target / name).is_file())


if __name__ == "__main__":
    unittest.main()
