import math

import pytest

from chipdeepq.optics import (
    db_to_power_ratio, delay_length, power_ratio_to_db,
    pulse_overlap_gaussian, total_loss_db,
)


def test_one_ns_delay_length_at_ng_two():
    assert delay_length(1e-9, 2.0) == pytest.approx(0.149896229)


def test_db_conversion_round_trip():
    assert power_ratio_to_db(db_to_power_ratio(3.0)) == pytest.approx(3.0)


def test_cascaded_loss_adds_in_db():
    assert total_loss_db([2.5, 0.5, 1.0]) == pytest.approx(4.0)


def test_adjacent_bins_are_temporally_separated():
    overlap = pulse_overlap_gaussian(1e-9, 150e-12)
    assert overlap < 1e-6


def test_invalid_loss_rejected():
    with pytest.raises(ValueError):
        db_to_power_ratio(-1)


def test_math_import_used():
    assert math.isfinite(pulse_overlap_gaussian(0.0, 100e-12))
