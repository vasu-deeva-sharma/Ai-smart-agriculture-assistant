"""Temperature scaling and abstention for a vision-to-advice pipeline."""

from math import exp, isfinite, log
from typing import Sequence


def _validated_logits(logits: Sequence[Sequence[float]]) -> tuple[tuple[float, ...], ...]:
    rows = tuple(tuple(float(value) for value in row) for row in logits)
    if not rows or len(rows[0]) < 2 or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("logits must be a non-empty batch with at least two classes")
    if any(not isfinite(value) for row in rows for value in row):
        raise ValueError("logits must all be finite")
    return rows


def _validated_labels(labels: Sequence[int], count: int, classes: int) -> tuple[int, ...]:
    result = tuple(labels)
    if len(result) != count or any(type(label) is not int or not 0 <= label < classes for label in result):
        raise ValueError("labels must match the batch and contain valid class indices")
    return result


def _nll_at_inverse_temperature(logits: tuple[tuple[float, ...], ...], labels: tuple[int, ...], beta: float) -> float:
    total = 0.0
    for row, label in zip(logits, labels):
        peak = max(row)
        scaled = tuple(beta * (value - peak) for value in row)
        total += log(sum(exp(value) for value in scaled)) - scaled[label]
    return total / len(logits)


def negative_log_likelihood(logits: Sequence[Sequence[float]], labels: Sequence[int], temperature: float = 1.0) -> float:
    """Return mean multiclass NLL for logits divided by temperature."""
    rows = _validated_logits(logits)
    targets = _validated_labels(labels, len(rows), len(rows[0]))
    if not isfinite(temperature) or temperature <= 0:
        raise ValueError("temperature must be finite and greater than zero")
    return _nll_at_inverse_temperature(rows, targets, 1.0 / temperature)


def fit_temperature(logits: Sequence[Sequence[float]], labels: Sequence[int]) -> float:
    """Fit one positive temperature by minimizing NLL on a calibration split."""
    rows = _validated_logits(logits)
    targets = _validated_labels(labels, len(rows), len(rows[0]))
    if all(len(set(row)) == 1 for row in rows):
        return 1.0

    # NLL is convex in inverse temperature; bounded search avoids extra dependencies.
    low, high = 0.001, 1000.0
    ratio = (5**0.5 - 1) / 2
    left, right = high - ratio * (high - low), low + ratio * (high - low)
    left_loss = _nll_at_inverse_temperature(rows, targets, left)
    right_loss = _nll_at_inverse_temperature(rows, targets, right)
    for _ in range(120):
        if left_loss < right_loss:
            high, right, right_loss = right, left, left_loss
            left = high - ratio * (high - low)
            left_loss = _nll_at_inverse_temperature(rows, targets, left)
        else:
            low, left, left_loss = left, right, right_loss
            right = low + ratio * (high - low)
            right_loss = _nll_at_inverse_temperature(rows, targets, right)
    beta = min((low, left, right, high), key=lambda value: _nll_at_inverse_temperature(rows, targets, value))
    return 1.0 / beta


def gate_prediction(logits: Sequence[float], temperature: float, threshold: float) -> dict:
    """Return advice with a class index, or abstain with the top two candidates."""
    row = _validated_logits((logits,))[0]
    if not isfinite(temperature) or temperature <= 0:
        raise ValueError("temperature must be finite and greater than zero")
    if not isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError("threshold must be between zero and one")

    peak = max(row)
    scaled = tuple((value - peak) / temperature for value in row)
    weights = tuple(exp(value) for value in scaled)
    confidence = max(weights) / sum(weights)
    ranked = sorted(range(len(row)), key=lambda index: (-row[index], index))
    if confidence >= threshold:
        return {"action": "advise", "class_index": ranked[0], "confidence": confidence, "candidate_indices": []}
    return {"action": "ask", "class_index": None, "confidence": confidence, "candidate_indices": ranked[:2]}
