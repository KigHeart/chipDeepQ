"""Prime-dimensional qudit primitives for d=7.

Conventions:
- Computational basis ordering is |0>, ..., |d-1>.
- X|j> = |j+1 mod d>.
- Z|j> = omega**j |j>, omega = exp(2*pi*i/d).
- F[j,k] = omega**(j*k) / sqrt(d).

These are ideal mathematical operators, not claims about a physical photonic gate.
"""
from __future__ import annotations

import numpy as np

D = 7


def omega(d: int = D) -> complex:
    """Return the primitive d-th root of unity."""
    if d < 2:
        raise ValueError("dimension must be >= 2")
    return np.exp(2j * np.pi / d)


def basis_state(index: int, d: int = D) -> np.ndarray:
    """Return computational basis vector |index>."""
    if not 0 <= index < d:
        raise ValueError("basis index outside dimension")
    state = np.zeros(d, dtype=complex)
    state[index] = 1.0
    return state


def shift(d: int = D) -> np.ndarray:
    """Generalized Pauli shift X."""
    matrix = np.zeros((d, d), dtype=complex)
    for j in range(d):
        matrix[(j + 1) % d, j] = 1.0
    return matrix


def phase(d: int = D) -> np.ndarray:
    """Generalized Pauli phase Z."""
    w = omega(d)
    return np.diag([w**j for j in range(d)]).astype(complex)


def fourier(d: int = D) -> np.ndarray:
    """Discrete qudit Fourier transform."""
    j = np.arange(d)
    return omega(d) ** (np.outer(j, j)) / np.sqrt(d)


def controlled_phase(d: int = D) -> np.ndarray:
    """Diagonal two-qudit controlled-phase operator."""
    w = omega(d)
    diagonal = [w ** (j * k) for j in range(d) for k in range(d)]
    return np.diag(diagonal).astype(complex)


def equal_superposition(d: int = D) -> np.ndarray:
    """Return the normalized equal-amplitude qudit state."""
    return np.ones(d, dtype=complex) / np.sqrt(d)


def state_fidelity(reference: np.ndarray, actual: np.ndarray) -> float:
    """Pure-state fidelity |<reference|actual>|^2."""
    a = np.asarray(reference, dtype=complex)
    b = np.asarray(actual, dtype=complex)
    if a.shape != b.shape or a.ndim != 1:
        raise ValueError("states must be one-dimensional vectors of equal shape")
    na = np.linalg.norm(a)
    nb = np.linalg.norm(b)
    if na == 0 or nb == 0:
        raise ValueError("zero vector is not a valid state")
    return float(abs(np.vdot(a / na, b / nb)) ** 2)
