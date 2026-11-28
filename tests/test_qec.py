from chipdeepq.qec import simulate_distance_sweep, simulate_repetition_code


def test_repetition_code_has_zero_failures_without_noise():
    result = simulate_repetition_code(
        distance=5, symbol_error_rate=0.0, erasure_rate=0.0, shots=200, seed=7
    )
    assert result["logical_failure_count"] == 0
    assert result["logical_error_rate"] == 0.0


def test_repetition_code_is_reproducible():
    kwargs = dict(distance=5, symbol_error_rate=0.03, erasure_rate=0.02, shots=500, seed=123)
    assert simulate_repetition_code(**kwargs) == simulate_repetition_code(**kwargs)


def test_qec_sweep_labels_its_scope_and_not_eq13():
    result = simulate_distance_sweep(distances=[3, 5], shots=100, seed=11)
    assert result["status"].startswith("new model; not Eq. 13")
    assert [point["distance"] for point in result["points"]] == [3, 5]
    assert all(len(point["logical_error_rate_wilson95"]) == 2 for point in result["points"])


import pytest
