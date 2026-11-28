import pytest

from chipdeepq.budgets import end_to_end_probability


def test_probability_budget():
    p = end_to_end_probability(
        {"source": 0.5, "detector": 0.5},
        {"path": 3.0},
    )
    assert p == pytest.approx(0.5 * 0.5 * 10 ** (-3 / 10))


def test_invalid_efficiency_rejected():
    with pytest.raises(ValueError):
        end_to_end_probability({"detector": 1.1})
