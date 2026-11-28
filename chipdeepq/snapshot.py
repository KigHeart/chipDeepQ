"""Audit a frozen TDS-001 Rev 1.0 design snapshot.

This module reproduces simple dimensional/accounting checks only. It does not
re-run the photonic, fusion, or QEC simulations represented in the snapshot.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

from .optics import delay_length, db_to_power_ratio


def audit_snapshot(snapshot: dict[str, Any]) -> dict[str, Any]:
    timing = snapshot["timingAndEncoding"]
    wg = snapshot["waveguideAndTfln"]
    optical = snapshot["opticalLossBudget"]
    inputs = optical["inputs"]

    delay_mm = delay_length(
        timing["binSpacingNs"] * 1e-9, optical["nGroup"]
    ) * 1e3
    listed_loss_db = (
        inputs["inputCouplingDb"]
        + inputs["passiveRoutingDbPerCm"] * wg["routingLengthCm"]
        + inputs["tflnTransitionDb"]
        + inputs["activeModulationDb"]
        + inputs["interferometerDb"]
        + inputs["outputCouplingDb"]
    )
    eta_from_reported_loss = db_to_power_ratio(optical["totalPathLossDb"])
    pdet_from_reported_budget = (
        eta_from_reported_loss
        * inputs["sourceHeraldingProb"]
        * inputs["detectorEfficiency"]
    )

    clock_jitter_fwhm_ps = timing["clockJitterPsRms"] * 2.0 * math.sqrt(
        2.0 * math.log(2.0)
    )
    combined_jitter_fwhm_ps = math.hypot(
        timing["detectorJitterPsFwhm"], clock_jitter_fwhm_ps
    )

    two_qudit = snapshot["twoQuditAndNoise"]
    two_qudit_detector_efficiency = (
        1.0 - two_qudit["inputs"]["detectorInefficiencyPct"] / 100.0
    )

    discrepancies: list[str] = []
    if not math.isclose(delay_mm, optical["delay1NsMm"], abs_tol=0.02):
        discrepancies.append(
            "Reported 1 ns delay length does not match c*delay/ng."
        )
    if not math.isclose(listed_loss_db, optical["totalPathLossDb"], abs_tol=0.01):
        discrepancies.append(
            f"Listed optical loss components sum to {listed_loss_db:.3f} dB, "
            f"but totalPathLossDb reports {optical['totalPathLossDb']:.3f} dB "
            f"(unaccounted difference {optical['totalPathLossDb'] - listed_loss_db:.3f} dB)."
        )
    if not math.isclose(pdet_from_reported_budget, optical["endToEndPdet"], abs_tol=5e-5):
        discrepancies.append(
            "Reported end-to-end detection probability does not match "
            "reported path transmission × heralding probability × detector efficiency."
        )
    if not math.isclose(
        inputs["detectorEfficiency"], two_qudit_detector_efficiency, abs_tol=1e-9
    ):
        discrepancies.append(
            f"Optical budget uses detector efficiency {inputs['detectorEfficiency']:.2%}, "
            f"while the two-qudit noise inputs imply {two_qudit_detector_efficiency:.2%}; "
            "the two models need an explicit reconciliation or distinct detector labels."
        )

    return {
        "document": snapshot.get("document"),
        "status": "snapshot audit; no device or QEC simulation rerun",
        "derived": {
            "delay1NsMm_recomputed": round(delay_mm, 4),
            "listedOpticalLossDb_recomputed": round(listed_loss_db, 4),
            "unaccountedOpticalLossDb": round(
                optical["totalPathLossDb"] - listed_loss_db, 4
            ),
            "etaPath_from_reported_loss": round(eta_from_reported_loss, 6),
            "endToEndPdet_from_reported_budget": round(pdet_from_reported_budget, 6),
            "clockJitterFwhmPs_assumingGaussian": round(clock_jitter_fwhm_ps, 3),
            "combinedDetectorClockJitterFwhmPs_assumingGaussian": round(
                combined_jitter_fwhm_ps, 3
            ),
            "twoQuditImpliedDetectorEfficiency": round(
                two_qudit_detector_efficiency, 4
            ),
        },
        "discrepancies": discrepancies,
        "not_reproduced": [
            "nGroup and Vpi require the actual electromagnetic/electro-optic solver model, material dispersion and electrode stack.",
            "HOM visibility, Bell fidelity and entanglement witness require the state-preparation, fusion, and measurement model.",
            "QEC acceptance Eq. 13 and logical-error points require the exact decoder, code, circuit, noise channels and sampling implementation.",
        ],
    }


def run(snapshot_path: Path) -> dict[str, Any]:
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    return audit_snapshot(snapshot)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Audit ChipDeepQ TDS-001 Rev 1.0 snapshot arithmetic"
    )
    parser.add_argument(
        "--snapshot",
        type=Path,
        default=Path("configs/tds001_rev1_snapshot.json"),
    )
    args = parser.parse_args()
    print(json.dumps(run(args.snapshot), indent=2))


if __name__ == "__main__":
    main()
