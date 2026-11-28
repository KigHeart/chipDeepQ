"""PDK-agnostic waveguide parameter sweeps.

This module deliberately does not estimate effective index or loss. Those require
material data and a validated eigenmode solver. It prepares auditable geometries
and defines the adapter boundary for MPB/Meep or a foundry-qualified solver.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import csv
from pathlib import Path
from typing import Iterable, Protocol


@dataclass(frozen=True)
class WaveguideCrossSection:
    wavelength_m: float
    core_width_m: float
    core_thickness_m: float
    lower_cladding_thickness_m: float
    upper_cladding_thickness_m: float
    platform: str = "SiN_on_SiO2"
    provenance: str = "provisional sweep point; not PDK-qualified"

    def __post_init__(self) -> None:
        for name in (
            "wavelength_m", "core_width_m", "core_thickness_m",
            "lower_cladding_thickness_m", "upper_cladding_thickness_m",
        ):
            value = getattr(self, name)
            if value <= 0:
                raise ValueError(f"{name} must be positive")


class EigenmodeSolver(Protocol):
    """Adapter contract; implementations must report solver and material provenance."""

    def solve(self, geometry: WaveguideCrossSection) -> dict[str, float | str]:
        """Return neff, ng, confinement and convergence metadata."""


def cartesian_sweep(
    wavelengths_m: Iterable[float],
    widths_m: Iterable[float],
    thicknesses_m: Iterable[float],
    lower_cladding_m: float,
    upper_cladding_m: float,
) -> list[WaveguideCrossSection]:
    """Create a deterministic geometry sweep without fabricating optical results."""
    return [
        WaveguideCrossSection(w, width, thick, lower_cladding_m, upper_cladding_m)
        for w in wavelengths_m
        for width in widths_m
        for thick in thicknesses_m
    ]


def run_sweep(
    geometries: Iterable[WaveguideCrossSection], solver: EigenmodeSolver
) -> list[dict[str, float | str]]:
    results = []
    for geometry in geometries:
        result = solver.solve(geometry)
        required = {"neff", "ng", "solver", "material_model", "mesh_convergence"}
        missing = required.difference(result)
        if missing:
            raise ValueError(f"solver result missing required provenance/fields: {sorted(missing)}")
        results.append({**asdict(geometry), **result})
    return results


def write_csv(results: Iterable[dict[str, object]], path: Path) -> None:
    rows = list(results)
    if not rows:
        raise ValueError("refusing to write an empty sweep")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
