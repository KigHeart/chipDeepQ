import json
from pathlib import Path

from chipdeepq.pdk_rules import Geometry, check_geometry, load_profile


PROFILE = Path("configs/pdk001_proposed.json")


def test_profile_is_explicitly_unqualified():
    profile = load_profile(PROFILE)
    assert "not a foundry-released PDK" in profile["status"]
    assert profile["gds_layers"]["sin_core"] == [1, 0]
    assert len(profile["gds_layers"]) == 11


def test_geometry_meets_transcribed_proposed_rules():
    profile = load_profile(PROFILE)
    geometry = Geometry(
        sin_width_m=800e-9, sin_spacing_m=1.2e-6,
        bend_radius_m=60e-6, edge_distance_m=25e-6,
        tfln_ridge_width_m=900e-9, metal_width_m=3e-6,
        metal_spacing_m=3e-6,
    )
    assert check_geometry(geometry, profile) == []


def test_geometry_reports_all_rule_violations():
    profile = load_profile(PROFILE)
    geometry = Geometry(
        sin_width_m=500e-9, sin_spacing_m=500e-9,
        bend_radius_m=20e-6, edge_distance_m=5e-6,
        tfln_ridge_width_m=500e-9, metal_width_m=1e-6,
        metal_spacing_m=1e-6,
    )
    assert len(check_geometry(geometry, profile)) == 7
