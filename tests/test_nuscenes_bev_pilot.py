import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "run_nuscenes_bev_pilot.py"
spec = importlib.util.spec_from_file_location("nuscenes_bev_pilot", SCRIPT)
pilot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pilot)


class NuScenesPilotHelpersTest(unittest.TestCase):
    def test_scene_split_is_deterministic_disjoint_and_complete(self):
        scenes = [f"scene-{i}" for i in range(10)]
        first = pilot.assign_scene_splits(scenes, seed=23)
        self.assertEqual(first, pilot.assign_scene_splits(scenes, seed=23))
        self.assertEqual(set(first), set(scenes))
        self.assertEqual({s: sum(v == s for v in first.values()) for s in set(first.values())},
                         {"calibration": 6, "validation": 2, "test": 2})

    def test_trajectory_proxy_stop_and_maintain(self):
        self.assertEqual(pilot.trajectory_label((0, 0), (1, 0), (1.2, 0), 0, 1, 2), "STOP")
        self.assertEqual(pilot.trajectory_label((0, 0), (5, 0), (10, 0), 0, 1, 2), "MAINTAIN")

    def test_trajectory_proxy_acceleration_and_turn_direction(self):
        self.assertEqual(pilot.trajectory_label((0, 0), (2, 0), (8, 0), 0, 1, 2), "ACCELERATE")
        self.assertEqual(pilot.trajectory_label((0, 0), (4, 0), (7, 3), 0, 1, 2), "LEFT")
        self.assertEqual(pilot.trajectory_label((0, 0), (4, 0), (7, -3), 0, 1, 2), "RIGHT")

    def test_trajectory_requires_valid_time_order(self):
        with self.assertRaises(ValueError):
            pilot.trajectory_label((0, 0), (1, 0), (2, 0), 2, 1, 3)


if __name__ == "__main__":
    unittest.main()
