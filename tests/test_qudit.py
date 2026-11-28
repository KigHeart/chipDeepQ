import numpy as np

from chipdeepq.qudit import (
    D, controlled_phase, equal_superposition, fourier, phase,
    shift, state_fidelity,
)


def test_fourier_is_unitary():
    f = fourier()
    assert np.allclose(f @ f.conj().T, np.eye(D), atol=1e-12)


def test_generalized_pauli_commutation():
    x, z = shift(), phase()
    w = np.exp(2j * np.pi / D)
    assert np.allclose(z @ x, w * x @ z, atol=1e-12)


def test_controlled_phase_is_unitary():
    u = controlled_phase()
    assert np.allclose(u @ u.conj().T, np.eye(D * D), atol=1e-12)


def test_equal_superposition_normalized():
    state = equal_superposition()
    assert np.isclose(np.linalg.norm(state), 1.0)
    assert np.isclose(state_fidelity(state, state), 1.0)
