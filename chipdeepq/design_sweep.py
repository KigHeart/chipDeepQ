"""Generate a parameterised 785 nm-centred SiN geometry/process-corner matrix.

This generates geometries only. It deliberately does not estimate neff, ng,
dispersion, confinement, propagation loss, bend loss or single-mode operation.
Those outputs require a validated electromagnetic solver and sourced material
dispersion at 780–850 nm.
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
from pathlib import Path
from typing import Any


def _axis(spec: dict[str, int]) -> list[int]:
    start, stop, step = spec["start"], spec["stop"], spec["step"]
    if step <= 0 or stop < start:
        raise ValueError("invalid sweep axis")
    return list(range(start, stop + 1, step))


def generate_geometry_matrix(config: dict[str, Any]) -> list[dict[str, Any]]:
    sweep = config["electromagneticSweep"]
    widths = _axis(sweep["widthNm"])
    thicknesses = _axis(sweep["thicknessNm"])
    rows: list[dict[str, Any]] = []

    for wavelength, nominal_width, nominal_thickness in itertools.product(
        sweep["wavelengthNm"], widths, thicknesses
    ):
        for width_delta, thickness_fraction in itertools.product(
            sweep["widthCornerNm"], sweep["thicknessCornerFraction"]
        ):
            actual_width = nominal_width + width_delta
            actual_thickness = nominal_thickness * (1.0 + thickness_fraction)
            if actual_width <= 0 or actual_thickness <= 0:
                raise ValueError("process corner generated non-positive geometry")
            in_proposed_window = (
                600 <= actual_width <= 1200 and 300 <= actual_thickness <= 500
            )
            rows.append({
                "wavelength_nm": wavelength,
                "nominal_width_nm": nominal_width,
                "actual_width_nm": round(actual_width, 4),
                "width_corner_delta_nm": width_delta,
                "nominal_thickness_nm": nominal_thickness,
                "actual_thickness_nm": round(actual_thickness, 4),
                "thickness_corner_fraction": thickness_fraction,
                "lower_cladding_um": sweep["lowerCladdingUm"],
                "upper_cladding_um": sweep["upperCladdingUm"],
                "within_proposed_pdk_core_window": in_proposed_window,
                "design_centre": "785 nm TDS-001 Rev 1.0; wavelength sweep 780–850 nm",
                "solver_result": "NOT_RUN",
                "material_model": "NOT_SPECIFIED",
            })
    return rows


def write_matrix(rows: list[dict[str, Any]], output: Path) -> None:
    if not rows:
        raise ValueError("geometry matrix cannot be empty")
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate ChipDeepQ SiN geometry matrix")
    parser.add_argument("--config", type=Path, default=Path("configs/engineering_assumptions.json"))
    parser.add_argument("--output", type=Path, default=Path("artifacts/sin_780_850nm_geometry_matrix.csv"))
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding="utf-8"))
    rows = generate_geometry_matrix(config)
    write_matrix(rows, args.output)
    outside = sum(not row["within_proposed_pdk_core_window"] for row in rows)
    print(json.dumps({
        "rows": len(rows),
        "outside_proposed_core_window": outside,
        "output": str(args.output),
        "status": "geometry matrix generated; electromagnetic solver not run",
        "wavelengths_nm": sorted({row["wavelength_nm"] for row in rows}),
        "nominal_width_range_nm": [min(row["nominal_width_nm"] for row in rows), max(row["nominal_width_nm"] for row in rows)],
        "nominal_thickness_range_nm": [min(row["nominal_thickness_nm"] for row in rows), max(row["nominal_thickness_nm"] for row in rows)],
    }, indent=2))


if __name__ == "__main__":
    main()
