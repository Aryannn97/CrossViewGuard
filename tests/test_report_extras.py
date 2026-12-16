import csv
import hashlib
import json
import math
import tempfile
import unittest
from pathlib import Path

from scripts.generate_report_extras import DEFAULT_OUTPUT, SOURCE, generate


ROOT = Path(__file__).resolve().parents[1]


def csv_rows(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


class ReportExtrasTests(unittest.TestCase):
    def test_committed_outputs_match_provenance(self):
        provenance = json.loads((DEFAULT_OUTPUT / "provenance.json").read_text())
        self.assertEqual(
            hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
            provenance["source_csv_sha256"],
        )
        for name, expected in provenance["output_sha256"].items():
            actual = hashlib.sha256((DEFAULT_OUTPUT / name).read_bytes()).hexdigest()
            self.assertEqual(actual, expected, name)

    def test_key_report_values_are_traceable(self):
        scene_rows = csv_rows(DEFAULT_OUTPUT / "per_scene_test_accuracy.csv")
        moving_clean = next(row for row in scene_rows
                            if row["scene_id"].startswith("d2571844")
                            and row["condition"] == "clean")
        stop_bev = next(row for row in scene_rows
                        if row["scene_id"].startswith("e233467e")
                        and row["condition"] == "actor_box_bev")
        self.assertEqual((moving_clean["n"], moving_clean["correct"]), ("37", "22"))
        self.assertEqual((stop_bev["n"], stop_bev["correct"]), ("36", "0"))

        reliability = csv_rows(DEFAULT_OUTPUT / "reliability_bins.csv")
        ece = sum(float(row["weighted_ece_contribution"]) for row in reliability)
        self.assertAlmostEqual(ece, 0.2133768642407381)

        mcnemar = json.loads((DEFAULT_OUTPUT / "mcnemar_b4_vs_confidence.json").read_text())
        self.assertEqual(mcnemar["b4_accepted_rows"], 228)
        self.assertEqual(mcnemar["confidence_accepted_rows"], 228)
        self.assertEqual(mcnemar["common_accepted_rows"], 172)
        self.assertEqual(mcnemar["b4_accepted_errors"], 163)
        self.assertEqual(mcnemar["confidence_accepted_errors"], 167)
        self.assertEqual((mcnemar["b_confidence_wrong_b4_not_wrong"],
                          mcnemar["c_b4_wrong_confidence_not_wrong"]), (51, 47))

    def test_regeneration_preserves_values_and_valid_provenance(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            generate(SOURCE, target)
            original_provenance = json.loads((DEFAULT_OUTPUT / "provenance.json").read_text())
            regenerated_provenance = json.loads((target / "provenance.json").read_text())
            # Keep committed-byte integrity strict in the separate test above.
            # Allow only last-bit floating-point differences in regenerated bins.
            for name, expected in regenerated_provenance["output_sha256"].items():
                self.assertEqual(hashlib.sha256((target / name).read_bytes()).hexdigest(), expected)
            self.assertEqual(
                {k: v for k, v in original_provenance.items() if k != "output_sha256"},
                {k: v for k, v in regenerated_provenance.items() if k != "output_sha256"})
            for committed in DEFAULT_OUTPUT.iterdir():
                if committed.name == "provenance.json":
                    continue
                if committed.name == "reliability_bins.csv":
                    original, regenerated = csv_rows(committed), csv_rows(target / committed.name)
                    self.assertEqual(len(original), len(regenerated))
                    for a, b in zip(original, regenerated):
                        self.assertEqual(a.keys(), b.keys())
                        for key in a:
                            if key in {"bin", "count"} or not a[key] or not b[key]:
                                self.assertEqual(a[key], b[key])
                            else:
                                self.assertTrue(math.isclose(float(a[key]), float(b[key]),
                                                            rel_tol=1e-12, abs_tol=1e-14),
                                                f"{key}: {a[key]} != {b[key]}")
                    continue
                self.assertEqual(committed.read_bytes(), (target / committed.name).read_bytes(),
                                 committed.name)


if __name__ == "__main__":
    unittest.main()
