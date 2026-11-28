"""Command-line baseline report."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .budgets import end_to_end_probability
from .optics import delay_length, total_loss_db
from .qudit import D, fourier, phase, shift


def run(config_path: Path) -> dict:
    config = json.loads(config_path.read_text(encoding="utf-8"))
    timing = config["time_bin"]
    optical = config["illustrative_loss_budget"]
    losses = optical["losses_db"]
    return {
        "dimension": D,
        "fourier_unitary_error_frobenius": float(
            __import__("numpy").linalg.norm(fourier() @ fourier().conj().T - __import__("numpy").eye(D))
        ),
        "pauli_commutation_error_frobenius": float(
            __import__("numpy").linalg.norm(phase() @ shift() - __import__("numpy").exp(2j * __import__("numpy").pi / D) * shift() @ phase())
        ),
        "nominal_delay_length_m": delay_length(
            timing["bin_spacing_s"], timing["assumed_group_index"]
        ),
        "illustrative_total_loss_db": total_loss_db(list(losses.values())),
        "illustrative_chain_probability": end_to_end_probability(
            optical["efficiencies"], losses
        ),
        "status": "analytical screening only; not a device simulation or PDK sign-off",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run ChipDeepQ-P7 baseline calculations")
    parser.add_argument("--config", type=Path, default=Path("configs/baseline.json"))
    args = parser.parse_args()
    print(json.dumps(run(args.config), indent=2))


if __name__ == "__main__":
    main()
