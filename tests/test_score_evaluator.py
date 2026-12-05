from __future__ import annotations

import copy
import csv
import tempfile
import unittest
from pathlib import Path

from scripts.evaluate_scores import load_rows, run


def score_rows() -> list[dict]:
    rows = []
    for split in ("calibration", "validation", "test"):
        for index in range(8):
            wrong = index >= 4
            confidence = .9 - .08 * index
            rows.append({
                "sample_id": f"{split}-{index}",
                "scene_id": f"{split}-scene-{index // 2}",
                "split": split,
                "corruption": "blur" if index % 2 else "clean",
                "label": "LEFT" if wrong else "MAINTAIN",
                "camera_action": "RIGHT" if wrong else "MAINTAIN",
                "camera_confidence": confidence,
                "estimated_camera_error_risk": .1 if not wrong else .9,
                "camera_margin": confidence - .05,
                "quality_score": .1 if not wrong else .9,
                "missing_view_fraction": 0.0,
                "bev_action": "MAINTAIN",
                "bev_confidence": .8,
                "camera_latency_ms": 10.0,
                "bev_latency_ms": 3.0,
                "camera_peak_gpu_memory_mb": 100.0,
                "bev_peak_gpu_memory_mb": 20.0,
            })
    return rows


class ScoreEvaluatorTests(unittest.TestCase):
    def test_no_accepted_actions_has_undefined_risk_in_report(self) -> None:
        rows = score_rows()
        for row in rows:
            row["bev_confidence"] = .5
        report = run(rows, .8, .3, .6, "fit")
        always_on = next(m for m in report["methods"] if m["method"] == "B3 always-on agreement")
        self.assertEqual(always_on["accepted"], 0)
        self.assertEqual(always_on["coverage"], 0.0)
        self.assertIsNone(always_on["selective_risk"])
        self.assertIsNone(always_on["accepted_accuracy"])

    def test_optional_features_load_as_numeric_values(self) -> None:
        rows = score_rows()
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "scores.csv"
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
            loaded = load_rows(path)
        self.assertEqual(loaded[0]["quality_score"], .1)
        self.assertEqual(loaded[0]["missing_view_fraction"], 0.0)

    def test_fitted_gate_reports_held_out_calibration_metrics(self) -> None:
        report = run(score_rows(), .8, .3, .6, "fit")
        self.assertEqual(report["risk_gate"]["fit_split"], "calibration")
        self.assertEqual(report["risk_gate"]["fit_rows"], 8)
        self.assertIn("quality_score", report["risk_gate"]["features"])
        metrics = report["camera_error_calibration_metrics_test"]
        self.assertIsNotNone(metrics["brier_score"])
        self.assertIsNotNone(metrics["expected_calibration_error"])
        self.assertEqual(metrics["failure_detection_auroc"], 1.0)

    def test_test_labels_do_not_change_fitted_gate(self) -> None:
        original = score_rows()
        changed = copy.deepcopy(original)
        for row in changed:
            if row["split"] == "test":
                row["label"] = "RIGHT" if row["label"] == "LEFT" else "LEFT"
        first = run(original, .8, .3, .6, "fit")
        second = run(changed, .8, .3, .6, "fit")
        self.assertEqual(first["risk_gate"], second["risk_gate"])


if __name__ == "__main__":
    unittest.main()
