import pytest

from chipdeepq.waveguide import WaveguideCrossSection, cartesian_sweep, run_sweep


def test_cartesian_sweep_has_expected_cardinality_and_order():
    items = cartesian_sweep([780e-9, 800e-9], [700e-9, 800e-9], [400e-9], 3e-6, 3e-6)
    assert len(items) == 4
    assert items[0].wavelength_m == 780e-9
    assert items[-1].core_width_m == 800e-9


def test_geometry_rejects_nonphysical_dimensions():
    with pytest.raises(ValueError):
        WaveguideCrossSection(800e-9, 0, 400e-9, 3e-6, 3e-6)


def test_solver_must_report_provenance():
    class IncompleteSolver:
        def solve(self, geometry):
            return {"neff": 1.8}

    geometry = WaveguideCrossSection(800e-9, 800e-9, 400e-9, 3e-6, 3e-6)
    with pytest.raises(ValueError, match="provenance"):
        run_sweep([geometry], IncompleteSolver())
