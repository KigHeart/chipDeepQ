import numpy as np
import pytest

from chipdeepq.noise import (
    dephasing_channel,
    erasure_channel,
    pure_density,
    state_fidelity,
    uniform_time_bin_state,
)


def test_uniform_seven_bin_state_is_normalized_and_coherent():
    psi = uniform_time_bin_state(7)
    rho = pure_density(psi)
    assert np.isclose(np.trace(rho), 1)
    assert np.isclose(rho[0, 1], 1 / 7)


def test_dephasing_preserves_trace_populations_and_hermiticity():
    rho = pure_density(uniform_time_bin_state(7))
    out = dephasing_channel(rho, 0.35)
    assert np.isclose(np.trace(out), 1)
    assert np.allclose(np.diag(out), np.diag(rho))
    assert np.allclose(out, out.conj().T)
    assert np.linalg.eigvalsh(out).min() >= -1e-12
    assert np.isclose(out[0, 1], 0.35 / 7)


def test_zero_and_full_dephasing_limits():
    rho = pure_density(uniform_time_bin_state(7))
    assert np.allclose(dephasing_channel(rho, 1), rho)
    assert np.allclose(dephasing_channel(rho, 0), np.eye(7) / 7)


def test_uniform_loss_reports_erasure_without_changing_conditional_state():
    rho = pure_density(uniform_time_bin_state(7))
    survivor, erasure = erasure_channel(rho, 0.8)
    assert np.allclose(survivor, rho)
    assert np.isclose(erasure, 0.2)


def test_invalid_coherence_rejected():
    with pytest.raises(ValueError):
        dephasing_channel(np.eye(2) / 2, 1.1)


def test_ideal_state_fidelity():
    psi = uniform_time_bin_state(7)
    assert np.isclose(state_fidelity(pure_density(psi), psi), 1)
