"""End-to-end optical-chain budget utilities."""
from __future__ import annotations

from collections.abc import Mapping

from .optics import db_to_power_ratio


def end_to_end_probability(
    probabilities: Mapping[str, float],
    losses_db: Mapping[str, float] | None = None,
) -> float:
    """Multiply independent efficiencies and optical transmissions.

    Each probability/efficiency must lie in [0, 1]. Losses are non-negative dB.
    The returned value is conditional on the stated chain model; source emission
    probability should be included explicitly if an absolute event probability
    is required.
    """
    result = 1.0
    for name, value in probabilities.items():
        if not 0.0 <= value <= 1.0:
            raise ValueError(f"{name} must be in [0, 1]")
        result *= value
    for name, loss in (losses_db or {}).items():
        result *= db_to_power_ratio(loss)
    return result
