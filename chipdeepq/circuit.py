"""Idealized linear-optical circuit primitives.

These unitary models are useful for circuit-level reasoning and tests. They do
not predict fabrication loss, back-reflection, dispersion, parasitic coupling,
electrode effects or wavelength-dependent behaviour; those require EM-derived
compact models.
"""
from __future__ import annotations

import numpy as np


def directional_coupler(kappa: float, phase: float = 0.0) -> np.ndarray:
    """Lossless 2x2 directional-coupler matrix.

    kappa is the cross-coupled power fraction in [0, 1].
    """
    if not 0.0 <= kappa <= 1.0:
        raise ValueError("kappa must be in [0, 1]")
    t = np.sqrt(1.0 - kappa)
    c = np.sqrt(kappa)
    return np.array(
        [[t, 1j * np.exp(-1j * phase) * c],
         [1j * np.exp(1j * phase) * c, t]],
        dtype=complex,
    )


def phase_shifter(phi: float) -> np.ndarray:
    """Single-mode phase shift."""
    return np.array([[np.exp(1j * phi)]], dtype=complex)


def mach_zehnder(
    input_coupling: float,
    output_coupling: float,
    differential_phase: float,
) -> np.ndarray:
    """Lossless 2x2 MZI transfer matrix."""
    c1 = directional_coupler(input_coupling)
    c2 = directional_coupler(output_coupling)
    p = np.diag([np.exp(1j * differential_phase), 1.0])
    return c2 @ p @ c1


def unitarity_error(matrix: np.ndarray) -> float:
    """Frobenius norm of U-dagger*U minus identity."""
    u = np.asarray(matrix, dtype=complex)
    if u.ndim != 2 or u.shape[0] != u.shape[1]:
        raise ValueError("matrix must be square")
    return float(np.linalg.norm(u.conj().T @ u - np.eye(u.shape[0])))
