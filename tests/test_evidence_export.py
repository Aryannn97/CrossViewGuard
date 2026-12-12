import csv
import hashlib
import json
import unittest

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCORES = ROOT / "results/nuscenes_bev_pilot_full_mini/nuscenes_bev_pilot_scores.csv"
FAILURES = ROOT / "results/nuscenes_bev_pilot_full_mini/failure_cases.json"
PROVENANCE = ROOT / "docs/assets/evidence/provenance.json"


class EvidenceExportTests(unittest.TestCase):
    @staticmethod
    def rows():
        with SCORES.open(newline="") as handle:
            return {row["sample_id"]: row for row in csv.DictReader(handle)}

    def test_declared_failure_matches_frozen_score_row(self):
        rows = self.rows()
        failure_doc = json.loads(FAILURES.read_text())
        case = next(item for item in failure_doc["cases"] if item["case"] == "triggered_wrong_agreement")
        row = rows[case["sample_id"]]
        self.assertEqual(row["label"], case["label"])
        self.assertEqual(row["camera_action"], case["camera_action"])
        self.assertEqual(row["bev_action"], case["bev_action"])
        self.assertEqual(row["corruption"], "gaussian_blur")

    def test_documented_success_is_a_real_held_out_camera_success(self):
        rows = self.rows()
        row = rows["ed2e7d24f2ad41abb3d37cd9a0ca8e89:clean"]
        self.assertEqual(row["split"], "test")
        self.assertEqual(row["camera_action"], row["label"])
        self.assertEqual(row["corruption"], "clean")

    def test_committed_visuals_match_provenance_hashes(self):
        provenance = json.loads(PROVENANCE.read_text())
        for case in provenance["cases"]:
            for relative_path, expected in case["outputs"].items():
                actual = hashlib.sha256((ROOT / relative_path).read_bytes()).hexdigest()
                self.assertEqual(actual, expected, relative_path)
        study = provenance["result_case_study"]
        actual = hashlib.sha256((ROOT / study["output"]).read_bytes()).hexdigest()
        self.assertEqual(actual, study["sha256"], study["output"])


if __name__ == "__main__":
    unittest.main()
