import unittest

from crossviewguard import (
    Action,
    BranchPrediction,
    OutcomeStatus,
    evaluate_guard,
)


class GuardPolicyTests(unittest.TestCase):
    def test_low_risk_camera_action_is_accepted(self) -> None:
        outcome = evaluate_guard(
            camera=BranchPrediction(Action.MAINTAIN, 0.91),
            estimated_camera_error_risk=0.12,
            camera_risk_threshold=0.40,
        )
        self.assertIs(outcome.status, OutcomeStatus.ACCEPT_CAMERA)
        self.assertIs(outcome.action, Action.MAINTAIN)

    def test_high_risk_camera_requests_bev(self) -> None:
        outcome = evaluate_guard(
            camera=BranchPrediction(Action.LEFT, 0.51),
            estimated_camera_error_risk=0.72,
            camera_risk_threshold=0.40,
        )
        self.assertIs(outcome.status, OutcomeStatus.REQUEST_BEV)
        self.assertIsNone(outcome.action)

    def test_agreeing_confident_bev_verifies_action(self) -> None:
        outcome = evaluate_guard(
            camera=BranchPrediction(Action.STOP, 0.53),
            estimated_camera_error_risk=0.65,
            camera_risk_threshold=0.40,
            bev=BranchPrediction(Action.STOP, 0.88),
            bev_confidence_threshold=0.60,
        )
        self.assertIs(outcome.status, OutcomeStatus.ACCEPT_VERIFIED)
        self.assertIs(outcome.action, Action.STOP)

    def test_disagreement_or_low_bev_confidence_abstains(self) -> None:
        for bev in (
            BranchPrediction(Action.RIGHT, 0.90),
            BranchPrediction(Action.STOP, 0.40),
        ):
            with self.subTest(bev=bev):
                outcome = evaluate_guard(
                    camera=BranchPrediction(Action.STOP, 0.52),
                    estimated_camera_error_risk=0.65,
                    camera_risk_threshold=0.40,
                    bev=bev,
                    bev_confidence_threshold=0.60,
                )
                self.assertIs(outcome.status, OutcomeStatus.ABSTAIN)
                self.assertIsNone(outcome.action)

    def test_invalid_probability_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            BranchPrediction(Action.LEFT, 1.1)


if __name__ == "__main__":
    unittest.main()
