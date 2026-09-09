"""CrossViewGuard research prototype."""

from .decision import Action, BranchPrediction, GuardOutcome, OutcomeStatus, evaluate_guard

__all__ = [
    "Action",
    "BranchPrediction",
    "GuardOutcome",
    "OutcomeStatus",
    "evaluate_guard",
]
