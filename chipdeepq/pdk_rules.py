"""Preliminary checks against proposed PDK-001 geometry rules.

These checks validate numerical design inputs only. They are not foundry DRC.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path


@dataclass(frozen=True)
class Geometry:
    sin_width_m: float
    sin_spacing_m: float
    bend_radius_m: float
    edge_distance_m: float
    tfln_ridge_width_m: float | None = None
    metal_width_m: float | None = None
    metal_spacing_m: float | None = None


def load_profile(path: Path) -> dict:
    profile = json.loads(path.read_text(encoding="utf-8"))
    if "geometry_rules_m" not in profile or "status" not in profile:
        raise ValueError("not a recognized ChipDeepQ PDK profile")
    return profile


def check_geometry(geometry: Geometry, profile: dict) -> list[str]:
    """Return violations; an empty list means only that these proposed rules pass."""
    r = profile["geometry_rules_m"]
    violations: list[str] = []
    checks = [
        ("sin_width_m", geometry.sin_width_m, r["sin_min_width"]),
        ("sin_spacing_m", geometry.sin_spacing_m, r["sin_min_spacing"]),
        ("bend_radius_m", geometry.bend_radius_m, r["sin_min_bend_radius"]),
        ("edge_distance_m", geometry.edge_distance_m, r["sin_min_edge_distance"]),
    ]
    if geometry.tfln_ridge_width_m is not None:
        checks.append(("tfln_ridge_width_m", geometry.tfln_ridge_width_m, r["tfln_min_ridge_width"]))
    if geometry.metal_width_m is not None:
        checks.append(("metal_width_m", geometry.metal_width_m, r["metal_min_width"]))
    if geometry.metal_spacing_m is not None:
        checks.append(("metal_spacing_m", geometry.metal_spacing_m, r["metal_min_spacing"]))
    for name, value, minimum in checks:
        if value < minimum:
            violations.append(f"{name}: {value:g} m is below proposed minimum {minimum:g} m")
    return violations
