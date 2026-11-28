"""Phenomenological two-qudit d=7 noise model.

The model is explicit and reproducible, but it is not a reconstruction of a
physical fusion circuit. Source g2 and detector dark-count probability are
reported as inputs and are not converted to state errors without a detection
and post-selection model.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

ComplexArray = NDArray[np.complex128]


def bell_state(d: int = 7) -> ComplexArray:
    """Maximally entangled two-qudit state sum_j |j,j>/sqrt(d)."""
    if d < 2:
        raise ValueError("d must be >= 2")
    state = np.zeros(d * d, dtype=np.complex128)
    for j in range(d):
        state[j * d + j] = 1.0 / np.sqrt(d)
    return state


def _validate_density(rho: ComplexArray, dimension: int) -> ComplexArray:
    rho = np.asarray(rho, dtype=np.complex128)
    if rho.shape != (dimension, dimension):
        raise ValueError(f"rho must have shape ({dimension}, {dimension})")
    if not np.allclose(rho, rho.conj().T, atol=1e-10):
        raise ValueError("rho must be Hermitian")
    if not np.isclose(np.trace(rho), 1.0, atol=1e-10):
        raise ValueError("rho must have unit trace")
    if np.linalg.eigvalsh(rho).min() < -1e-10:
        raise ValueError("rho must be positive semidefinite")
    return rho


def _partial_trace_first(rho: ComplexArray, d: int) -> ComplexArray:
    tensor = rho.reshape(d, d, d, d)
    return np.einsum("abad->bd", tensor)


def _partial_trace_second(rho: ComplexArray, d: int) -> ComplexArray:
    tensor = rho.reshape(d, d, d, d)
    return np.einsum("abcb->ac", tensor)


def local_depolarizing(rho: ComplexArray, d: int, probability: float, subsystem: int) -> ComplexArray:
    """Replace one subsystem by I/d with probability p (local depolarization)."""
    if not 0.0 <= probability <= 1.0:
        raise ValueError("probability must lie in [0, 1]")
    if subsystem == 0:
        replaced = np.kron(np.eye(d) / d, _partial_trace_first(rho, d))
    elif subsystem == 1:
        replaced = np.kron(_partial_trace_second(rho, d), np.eye(d) / d)
    else:
        raise ValueError("subsystem must be 0 or 1")
    return (1.0 - probability) * rho + probability * replaced


def two_photon_dephasing(rho: ComplexArray, d: int, phase_sigma_rad: float) -> ComplexArray:
    """Independent per-bin Gaussian phase offsets on each photon.

    For each photon, an off-diagonal |j><k| term is attenuated by
    exp(-sigma^2) for j != k. This assumes independent, identically distributed
    zero-mean phase offsets across bins and photons; common-mode phase noise is
    not represented by this channel.
    """
    if phase_sigma_rad < 0:
        raise ValueError("phase_sigma_rad must be non-negative")
    indices = [(a, b) for a in range(d) for b in range(d)]
    result = rho.copy()
    for row, (a, b) in enumerate(indices):
        for col, (c, e) in enumerate(indices):
            differing_bins = int(a != c) + int(b != e)
            result[row, col] *= np.exp(-(phase_sigma_rad ** 2) * differing_bins)
    return result


def local_shift_error(rho: ComplexArray, d: int, probability: float, subsystem: int) -> ComplexArray:
    """Apply a uniformly random non-identity cyclic time-bin shift with p."""
    if not 0.0 <= probability <= 1.0:
        raise ValueError("probability must lie in [0, 1]")
    result = (1.0 - probability) * rho
    for shift in range(1, d):
        x = np.zeros((d, d), dtype=np.complex128)
        for j in range(d):
            x[(j + shift) % d, j] = 1.0
        operator = np.kron(x, np.eye(d)) if subsystem == 0 else np.kron(np.eye(d), x)
        if subsystem not in (0, 1):
            raise ValueError("subsystem must be 0 or 1")
        result += probability / (d - 1) * (operator @ rho @ operator.conj().T)
    return result


def indistinguishability_mixture(rho: ComplexArray, visibility: float) -> ComplexArray:
    """Phenomenological visibility mixture: retain fraction V of coherence.

    The incoherent component is the diagonal of rho in the two-qudit
    computational basis. This is a declared modelling proxy, not a universal
    conversion from measured HOM visibility to Bell-state fidelity.
    """
    if not 0.0 <= visibility <= 1.0:
        raise ValueError("visibility must lie in [0, 1]")
    return visibility * rho + (1.0 - visibility) * np.diag(np.diag(rho))


def global_depolarizing(rho: ComplexArray, probability: float) -> ComplexArray:
    """Global depolarizing mixture with the maximally mixed 2-qudit state."""
    if not 0.0 <= probability <= 1.0:
        raise ValueError("probability must lie in [0, 1]")
    dimension = rho.shape[0]
    return (1.0 - probability) * rho + probability * np.eye(dimension) / dimension


def simulate_two_qudit_noise(inputs: dict[str, float], d: int = 7) -> dict[str, Any]:
    """Apply the declared channels in a fixed order and return audit metadata."""
    if d != 7:
        raise ValueError("this ChipDeepQ model is currently parameterized for d=7")
    rho = np.outer(bell_state(d), bell_state(d).conj())
    rho = indistinguishability_mixture(rho, inputs["photonIndistinguishability"])
    rho = two_photon_dephasing(rho, d, inputs["phaseNoiseRadRms"])

    amplitude_p = inputs["amplitudeErrorPct"] / 100.0
    temporal_p = inputs["temporalMisidentificationPct"] / 100.0
    feedforward_p = inputs["feedForwardErrorPct"] / 100.0
    for subsystem in (0, 1):
        rho = local_depolarizing(rho, d, amplitude_p, subsystem)
        rho = local_shift_error(rho, d, temporal_p, subsystem)
        rho = local_shift_error(rho, d, feedforward_p, subsystem)

    rho = global_depolarizing(rho, inputs["imperfectFusionErrorPct"] / 100.0)
    rho = _validate_density(rho, d * d)

    target = bell_state(d)
    fidelity = float(np.real(target.conj() @ rho @ target))
    witness = 1.0 / d - fidelity
    return {
        "dimension": d,
        "bell_fidelity": fidelity,
        "entanglement_witness_I_over_d_minus_phi": witness,
        "entangled_by_this_witness": witness < 0.0,
        "trace": float(np.real(np.trace(rho))),
        "minimum_eigenvalue": float(np.linalg.eigvalsh(rho).min()),
        "channel_order": [
            "HOM-visibility computational-basis coherence mixture",
            "independent per-bin Gaussian phase dephasing on both photons",
            "local depolarization for amplitudeErrorPct on each photon",
            "local cyclic-bin shift channel for temporalMisidentificationPct on each photon",
            "local cyclic-bin shift channel for feedForwardErrorPct on each photon",
            "global two-qudit depolarization for imperfectFusionErrorPct",
        ],
        "not_modelled_as_state_channels": [
            "multiPhotonG2: requires a source photon-number and heralding/post-selection model",
            "detectorDarkCountProb: requires a detection-window and coincidence/post-selection model",
            "detectorInefficiencyPct: treated as event loss, not conditional-state decoherence",
            "waveguideLossDb and couplingLossDb: treated in event budget, not as conditional-state noise",
        ],
        "assumption": "Phenomenological channel stack; not calibrated to or claimed to reproduce the reported snapshot Bell fidelity.",
    }


def run_snapshot(path: Path = Path("configs/tds001_rev1_snapshot.json")) -> dict[str, Any]:
    snapshot = json.loads(path.read_text(encoding="utf-8"))
    result = simulate_two_qudit_noise(snapshot["twoQuditAndNoise"]["inputs"])
    result["snapshot_reported"] = {
        "hom_visibility": snapshot["twoQuditAndNoise"]["homVisibility"],
        "bell_fidelity": snapshot["twoQuditAndNoise"]["bellFidelityPhi7"],
        "entanglement_witness": snapshot["twoQuditAndNoise"]["entanglementWitnessW"],
    }
    return result


def main() -> None:
    print(json.dumps(run_snapshot(), indent=2))


if __name__ == "__main__":
    main()
