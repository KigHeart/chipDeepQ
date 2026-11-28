"""Audit a frozen TDS-001 Rev 1.0 design snapshot.

This module reproduces arithmetic/accounting checks only. It does not re-run
the photonic, fusion, or QEC simulations represented in the snapshot.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

from .optics import delay_length, db_to_power_ratio


def audit_snapshot(
    snapshot: dict[str, Any],
    engineering_assumptions: dict[str, Any] | None = None,
) -> dict[str, Any]:
    timing = snapshot["timingAndEncoding"]
    wg = snapshot["waveguideAndTfln"]
    optical = snapshot["opticalLossBudget"]
    inputs = optical["inputs"]

    delay_mm = delay_length(timing["binSpacingNs"] * 1e-9, optical["nGroup"]) * 1e3
    component_sum_db = (
        inputs["inputCouplingDb"]
        + inputs["passiveRoutingDbPerCm"] * wg["routingLengthCm"]
        + inputs["tflnTransitionDb"]
        + inputs["activeModulationDb"]
        + inputs["interferometerDb"]
        + inputs["outputCouplingDb"]
    )
    eta_from_reported_loss = db_to_power_ratio(optical["totalPathLossDb"])
    pdet_from_reported_budget = (
        eta_from_reported_loss * inputs["sourceHeraldingProb"] * inputs["detectorEfficiency"]
    )
    clock_jitter_fwhm_ps = timing["clockJitterPsRms"] * 2.0 * math.sqrt(2.0 * math.log(2.0))
    combined_jitter_fwhm_ps = math.hypot(
        timing["detectorJitterPsFwhm"], clock_jitter_fwhm_ps
    )
    two_qudit = snapshot["twoQuditAndNoise"]
    two_qudit_detector_efficiency = (
        1.0 - two_qudit["inputs"]["detectorInefficiencyPct"] / 100.0
    )

    discrepancies: list[str] = []
    if not math.isclose(delay_mm, optical["delay1NsMm"], abs_tol=0.02):
        discrepancies.append("Reported 1 ns delay length does not match c*delay/ng.")
    if not math.isclose(component_sum_db, optical["totalPathLossDb"], abs_tol=0.01):
        discrepancies.append(
            f"Listed optical loss components sum to {component_sum_db:.3f} dB, "
            f"but totalPathLossDb reports {optical['totalPathLossDb']:.3f} dB."
        )
    if not math.isclose(pdet_from_reported_budget, optical["endToEndPdet"], abs_tol=5e-5):
        discrepancies.append(
            "Reported end-to-end detection probability does not match "
            "reported path transmission × heralding probability × detector efficiency."
        )

    reconciliation = None
    detector_scenarios = None
    if engineering_assumptions is not None:
        accounting = engineering_assumptions["opticalLossAccounting"]
        allowance = accounting["unallocatedAllowanceDb"]
        accounted_total = component_sum_db + allowance
        if not math.isclose(accounted_total, optical["totalPathLossDb"], abs_tol=1e-9):
            discrepancies.append("Engineering reconciliation allowance does not close the reported loss budget.")
        reconciliation = {
            "component_sum_db": round(component_sum_db, 6),
            "unallocated_allowance_db": allowance,
            "accounted_total_db": round(accounted_total, 6),
            "physical_origin_status": accounting["status"],
            "required_action": accounting["requiredAction"],
        }
        detector_scenarios = engineering_assumptions["detectorScenarios"]
        optical_eff = detector_scenarios["endToEndOpticalBudget"]["efficiency"]
        two_qudit_eff = detector_scenarios["twoQuditNoiseModel"]["efficiency"]
        if not math.isclose(optical_eff, inputs["detectorEfficiency"], abs_tol=1e-12):
            discrepancies.append("End-to-end detector scenario does not match snapshot optical input.")
        if not math.isclose(two_qudit_eff, two_qudit_detector_efficiency, abs_tol=1e-12):
            discrepancies.append("Two-qudit detector scenario does not match snapshot inefficiency input.")
    elif not math.isclose(inputs["detectorEfficiency"], two_qudit_detector_efficiency, abs_tol=1e-9):
        discrepancies.append(
            f"Optical budget uses detector efficiency {inputs['detectorEfficiency']:.2%}, "
            f"while two-qudit inputs imply {two_qudit_detector_efficiency:.2%}; "
            "provide separate detector scenario definitions."
        )

    return {
        "document": snapshot.get("document"),
        "status": "snapshot audit; no device or QEC simulation rerun",
        "derived": {
            "delay1NsMm_recomputed": round(delay_mm, 4),
            "listedOpticalLossDb_recomputed": round(component_sum_db, 4),
            "unaccountedOpticalLossDb": round(optical["totalPathLossDb"] - component_sum_db, 4),
            "unaccountedOpticalLossDb_before_allowance": round(
                optical["totalPathLossDb"] - component_sum_db, 4
            ),
            "etaPath_from_reported_loss": round(eta_from_reported_loss, 6),
            "endToEndPdet_from_reported_budget": round(pdet_from_reported_budget, 6),
            "clockJitterFwhmPs_assumingGaussian": round(clock_jitter_fwhm_ps, 3),
            "combinedDetectorClockJitterFwhmPs_assumingGaussian": round(
                combined_jitter_fwhm_ps, 3
            ),
            "twoQuditImpliedDetectorEfficiency": round(two_qudit_detector_efficiency, 4),
        },
        "reconciliation": reconciliation,
        "detector_scenarios": detector_scenarios,
        "discrepancies": discrepancies,
        "not_reproduced": [
            "nGroup and Vpi require wavelength-specific material dispersion, geometry, electrode stack and a validated solver.",
            "HOM visibility, Bell fidelity and entanglement witness require the state-preparation, fusion, detector and measurement model.",
            "QEC acceptance Eq. 13 and logical-error points require the exact code, circuit, decoder, noise channels and sampling implementation.",
        ],
    }


def run(snapshot_path: Path, assumptions_path: Path | None = None) -> dict[str, Any]:
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    assumptions = None
    if assumptions_path is not None:
        assumptions = json.loads(assumptions_path.read_text(encoding="utf-8"))
    return audit_snapshot(snapshot, assumptions)


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit ChipDeepQ TDS-001 Rev 1.0 snapshot arithmetic")
    parser.add_argument("--snapshot", type=Path, default=Path("configs/tds001_rev1_snapshot.json"))
    parser.add_argument(
        "--engineering-assumptions",
        type=Path,
        default=Path("configs/engineering_assumptions.json"),
    )
    args = parser.parse_args()
    print(json.dumps(run(args.snapshot, args.engineering_assumptions), indent=2))


if __name__ == "__main__":
    main()
