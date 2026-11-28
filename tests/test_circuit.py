import numpy as np
import pytest

from chipdeepq.circuit import directional_coupler, mach_zehnder, unitarity_error


@pytest.mark.parametrize("kappa", [0.0, 0.1, 0.5, 0.9, 1.0])
def test_directional_coupler_is_unitary(kappa):
    assert unitarity_error(directional_coupler(kappa)) < 1e-12


def test_balanced_coupler_splits_equal_power():
    c = directional_coupler(0.5)
    output = c @ np.array([1.0, 0.0], dtype=complex)
    assert np.abs(output[0]) ** 2 == pytest.approx(0.5)
    assert np.abs(output[1]) ** 2 == pytest.approx(0.5)


def test_mzi_is_unitary():
    u = mach_zehnder(0.5, 0.5, 0.73)
    assert unitarity_error(u) < 1e-12
