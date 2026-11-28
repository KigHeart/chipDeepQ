"""Analytical optical and time-bin calculations.

All distances are SI metres, times seconds, wavelengths metres, and losses dB.
These functions are first-order engineering calculators; they do not replace
eigenmode, FDTD, FEM, dispersion, or thermal simulations.
"""
from __future__ import annotations

import math


def delay_length(delay_s: float, group_index: float) -> float:
    """Differential waveguide length c*delay/ng for a uniform waveguide."""
    if delay_s < 0 or group_index <= 0:
        raise ValueError("delay must be >= 0 and group index > 0")
    return 299_792_458.0 * delay_s / group_index


def pulse_overlap_gaussian(separation_s: float, intensity_fwhm_s: float) -> float:
    """Normalized intensity overlap of equal Gaussian pulses.

    The result is exp(-ln(2) * (separation/FWHM)^2 / 2) for the
    normalized field-mode overlap magnitude squared under the chosen convention.
    This is a screening estimate; actual mode overlap must use measured waveforms.
    """
    if intensity_fwhm_s <= 0:
        raise ValueError("FWHM must be positive")
    ratio = separation_s / intensity_fwhm_s
    return math.exp(-math.log(2.0) * ratio * ratio / 2.0)


def db_to_power_ratio(loss_db: float) -> float:
    """Convert non-negative insertion loss in dB to transmitted power fraction."""
    if loss_db < 0:
        raise ValueError("loss must be non-negative")
    return 10.0 ** (-loss_db / 10.0)


def power_ratio_to_db(ratio: float) -> float:
    """Convert a power ratio in (0, 1] to positive insertion loss in dB."""
    if not 0 < ratio <= 1:
        raise ValueError("power ratio must be in (0, 1]")
    return -10.0 * math.log10(ratio)


def total_loss_db(losses_db: list[float]) -> float:
    """Sum independent cascaded insertion losses expressed in dB."""
    if any(loss < 0 for loss in losses_db):
        raise ValueError("all losses must be non-negative")
    return float(sum(losses_db))
