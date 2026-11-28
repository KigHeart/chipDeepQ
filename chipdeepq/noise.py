"""Small, explicit quantum-channel models for d-dimensional time-bin qudits.

These are idealized channel primitives, not a model of a complete fusion gate.
"""
from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

ComplexArray = NDArray[np.complex128]


def _density_matrix(rho: ComplexArray, d: int) -> ComplexArray:
    rho = np.asarray(rho, dtype=np.complex128)
    if rho.shape != (d, d):
        raise ValueError(f"rho must have shape ({d}, {d})")
    if not np.allclose(rho, rho.conj().T, atol=1e-10):
        raise ValueError("rho must be Hermitian")
    if not np.isclose(np.trace(rho), 1.0, atol=1e-10):
        raise ValueError("rho must have unit trace")
    if np.linalg.eigvalsh(rho).min() < -1e-10:
        raise ValueError("rho must be positive semidefinite")
    return rho


def pure_density(state: ComplexArray) -> ComplexArray:
    state = np.asarray(state, dtype=np.complex128)
    if state.ndim != 1 or state.size == 0:
        raise ValueError("state must be a non-empty vector")
    norm = np.linalg.norm(state)
    if not np.isclose(norm, 1.0, atol=1e-10):
        raise ValueError("state must be normalized")
    return np.outer(state, state.conj())


def uniform_time_bin_state(d: int = 7) -> ComplexArray:
    if d < 2:
        raise ValueError("d must be at least 2")
    return np.ones(d, dtype=np.complex128) / np.sqrt(d)


def dephasing_channel(rho: ComplexArray, coherence: float) -> ComplexArray:
    """Apply rho_ij -> coherence*rho_ij for i != j; preserve populations."""
    d = np.asarray(rho).shape[0]
    rho = _density_matrix(rho, d)
    if not 0.0 <= coherence <= 1.0:
        raise ValueError("coherence must lie in [0, 1]")
    result = coherence * rho
    np.fill_diagonal(result, np.diag(rho))
    return result


def erasure_channel(rho: ComplexArray, survival_probability: float) -> tuple[ComplexArray, float]:
    """Return conditional surviving state and vacuum/erasure probability.

    Uniform, mode-independent loss leaves the normalized conditional state rho
    unchanged. The returned scalar is the probability of the erased outcome.
    """
    d = np.asarray(rho).shape[0]
    rho = _density_matrix(rho, d)
    if not 0.0 <= survival_probability <= 1.0:
        raise ValueError("survival_probability must lie in [0, 1]")
    return rho.copy(), 1.0 - survival_probability


def state_fidelity(rho: ComplexArray, target: ComplexArray) -> float:
    target_rho = pure_density(target)
    rho = _density_matrix(rho, target.size)
    return float(np.real(np.trace(rho @ target_rho)))
