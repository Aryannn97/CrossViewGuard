from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.run_drivelm_vlm_pilot import ACTION_CODES, target_action_label, load_samples


class DriveLMPilotTests(unittest.TestCase):
    def test_target_action_mapping_is_narrow_and_explicit(self) -> None:
        self.assertEqual(target_action_label("Stationary."), "STOP")
        self.assertEqual(target_action_label("Go straight."), "GO_STRAIGHT")
        with self.assertRaises(ValueError):
            target_action_label("Turn left.")

    def test_supported_labels_match_the_action_codes(self) -> None:
        self.assertEqual(set(ACTION_CODES.values()), {"STOP", "GO_STRAIGHT"})

    def test_loader_rejects_missing_target_action_annotation(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            annotation = root / "sample.json"
            annotation.write_text(json.dumps({
                "scene": {"key_frames": {"frame": {"QA": {"planning": []}, "image_paths": {}}}}
            }), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "target-action QA"):
                load_samples(annotation, root)


if __name__ == "__main__":
    unittest.main()
