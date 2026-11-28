import json
from pathlib import Path

from chipdeepq.design_sweep import generate_geometry_matrix


def test_geometry_matrix_covers_wavelength_and_process_corners():
    config = json.loads(Path("configs/engineering_assumptions.json").read_text())
    rows = generate_geometry_matrix(config)
    assert len(rows) == 5 * 13 * 9 * 9
    assert {row["wavelength_nm"] for row in rows} == {780, 785, 800, 825, 850}
    assert min(row["actual_width_nm"] for row in rows) == 590
    assert max(row["actual_width_nm"] for row in rows) == 1210
    assert min(row["actual_thickness_nm"] for row in rows) == 285
    assert max(row["actual_thickness_nm"] for row in rows) == 525
    assert all(row["solver_result"] == "NOT_RUN" for row in rows)
    assert any(not row["within_proposed_pdk_core_window"] for row in rows)
    assert any(row["within_proposed_pdk_core_window"] for row in rows)
