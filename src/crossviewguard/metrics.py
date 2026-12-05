"""Small dependency-free metrics for selective action prediction."""

from __future__ import annotations

from collections.abc import Sequence


def accuracy(labels: Sequence[str], predictions: Sequence[str]) -> float:
    _check_lengths(labels, predictions)
    return sum(y == p for y, p in zip(labels, predictions)) / len(labels) if labels else 0.0


def macro_f1(labels: Sequence[str], predictions: Sequence[str]) -> float:
    _check_lengths(labels, predictions)
    classes = sorted(set(labels) | set(predictions))
    if not classes:
        return 0.0
    scores = []
    for label in classes:
        tp = sum(y == label and p == label for y, p in zip(labels, predictions))
        fp = sum(y != label and p == label for y, p in zip(labels, predictions))
        fn = sum(y == label and p != label for y, p in zip(labels, predictions))
        denom = 2 * tp + fp + fn
        scores.append(2 * tp / denom if denom else 0.0)
    return sum(scores) / len(scores)


def selective_metrics(
    labels: Sequence[str], predictions: Sequence[str | None]
) -> dict[str, float | int | None]:
    """Summarize acceptance; conditional error/accuracy are undefined if none pass."""
    _check_lengths(labels, predictions)
    accepted = [(y, p) for y, p in zip(labels, predictions) if p is not None]
    n = len(labels)
    correct = sum(y == p for y, p in accepted)
    return {
        "n": n,
        "accepted": len(accepted),
        "coverage": len(accepted) / n if n else 0.0,
        "selective_risk": 1.0 - correct / len(accepted) if accepted else None,
        "accepted_accuracy": correct / len(accepted) if accepted else None,
        "forced_accuracy": accuracy(
            labels,
            [p if p is not None else "__ABSTAIN__" for p in predictions],
        ),
        "macro_f1_accepted": macro_f1(
            [y for y, p in accepted], [p for _, p in accepted]  # type: ignore[list-item]
        ) if accepted else 0.0,
    }


def risk_at_coverage(
    labels: Sequence[str], predictions: Sequence[str], confidence: Sequence[float],
    target_coverage: float = 0.8,
) -> float:
    """Wrong-action risk among top-confidence examples at the requested coverage."""
    _check_lengths(labels, predictions, confidence)
    if not 0.0 < target_coverage <= 1.0:
        raise ValueError("target_coverage must be in (0, 1]")
    if not labels:
        return 0.0
    count = max(1, int(len(labels) * target_coverage + 0.5))
    selected = sorted(range(len(labels)), key=lambda i: (-confidence[i], i))[:count]
    return sum(labels[i] != predictions[i] for i in selected) / count


def _check_lengths(*sequences: Sequence[object]) -> None:
    if sequences and any(len(s) != len(sequences[0]) for s in sequences[1:]):
        raise ValueError("all input sequences must have the same length")
