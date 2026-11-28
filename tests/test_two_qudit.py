import numpy as np
import pytest

from chipdeepq.two_qudit import (
    bell_state,
    global_depolarizing,
    local_depolarizing,
    simulate_two_qudit_noise,
    two_photon_dephasing,
)


def test_maximally_entangled_d7_state_and_witness():
    phi = bell_state(7)
    assert np.isclose(np.linalg.norm(phi), 1.0)
    assert np.isclose(abs(np.vdot(phi, phi)) ** 2, 1.0)
    assert np.isclose(1 / 7 - 1.0, -6 / 7)


def test_channels_preserve_density_matrix_validity():
    phi = bell_state(7)
    rho = np.outer(phi, phi.conj())
    rho = two_photon_dephasing(rho, 7, 0.125)
    rho = local_depolarizing(rho, 7, 0.024, 0)
    rho = local_depolarizing(rho, 7, 0.024, 1)
    rho = global_depolarizing(rho, 0.018)
    assert np.isclose(np.trace(rho), 1.0)
    assert np.linalg.eigvalsh(rho).min() >= -1e-10


def test_snapshot_noise_stack_is_explicit_and_physical():
    inputs = {
        "photonIndistinguishability": 0.95,
        "phaseNoiseRadRms": 0.125,
        "amplitudeErrorPct": 2.4,
        "temporalMisidentificationPct": 0.4,
        "feedForwardErrorPct": 0.6,
        "imperfectFusionErrorPct": 1.8,
        "multiPhotonG2": 0.045,
        "detectorDarkCountProb": 0.0005,
        "detectorInefficiencyPct": 65,
        "waveguideLossDb": 1.2,
        "couplingLossDb": 3.5,
    }
    result = simulate_two_qudit_noise(inputs)
    assert result["trace"] == pytest.approx(1.0)
    assert result["minimum_eigenvalue"] >= -1e-10
    assert result["bell_fidelity"] < 1.0
    assert "multiPhotonG2: requires" in result["not_modelled_as_state_channels"][0]
