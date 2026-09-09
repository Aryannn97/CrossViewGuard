"""Pure decision policy for the CrossViewGuard prototype.

This module intentionally contains no model code. It makes the conditional
verification and abstention behavior testable before expensive VLM inference
is integrated.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Action(str, Enum):
    STOP = "STOP"
    SLOW_OR_YIELD = "SLOW_OR_YIELD"
    MAINTAIN = "MAINTAIN"
    ACCELERATE = "ACCELERATE"
    LEFT = "LEFT"
    RIGHT = "RIGHT"


class OutcomeStatus(str, Enum):
    ACCEPT_CAMERA = "ACCEPT_CAMERA"
    REQUEST_BEV = "REQUEST_BEV"
    ACCEPT_VERIFIED = "ACCEPT_VERIFIED"
    ABSTAIN = "ABSTAIN"


@dataclass(frozen=True)
class BranchPrediction:
    action: Action
    confidence: float

    def __post_init__(self) -> None:
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("confidence must be between 0 and 1")


@dataclass(frozen=True)
class GuardOutcome:
    status: OutcomeStatus
    action: Action | None
    reason: str


def evaluate_guard(
    camera: BranchPrediction,
    estimated_camera_error_risk: float,
    camera_risk_threshold: float,
    bev: BranchPrediction | None = None,
    bev_confidence_threshold: float = 0.55,
) -> GuardOutcome:
    """Apply the proposal-stage conditional verification policy.

    Low-risk camera predictions are accepted. High-risk predictions request
    BEV evidence. Once supplied, BEV must agree with the camera branch and pass
    its confidence threshold; every other triggered case abstains.
    """

    for name, value in (
        ("estimated_camera_error_risk", estimated_camera_error_risk),
        ("camera_risk_threshold", camera_risk_threshold),
        ("bev_confidence_threshold", bev_confidence_threshold),
    ):
        if not 0.0 <= value <= 1.0:
            raise ValueError(f"{name} must be between 0 and 1")

    if estimated_camera_error_risk < camera_risk_threshold:
        return GuardOutcome(
            status=OutcomeStatus.ACCEPT_CAMERA,
            action=camera.action,
            reason="camera risk is below the verification threshold",
        )

    if bev is None:
        return GuardOutcome(
            status=OutcomeStatus.REQUEST_BEV,
            action=None,
            reason="camera risk triggered independent BEV verification",
        )

    if bev.action == camera.action and bev.confidence >= bev_confidence_threshold:
        return GuardOutcome(
            status=OutcomeStatus.ACCEPT_VERIFIED,
            action=camera.action,
            reason="camera and BEV actions agree and the verifier is confident",
        )

    return GuardOutcome(
        status=OutcomeStatus.ABSTAIN,
        action=None,
        reason="camera and BEV evidence disagree or the verifier is uncertain",
    )
