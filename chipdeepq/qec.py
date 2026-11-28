"""Reproducible d=7 qudit repetition-code Monte Carlo benchmark.

This is a transparent toy code for computational-basis symbol/shift errors
with located erasures. It is NOT the unknown code/decoder behind the Rev 1.0
snapshot's Eq. 13, and it does not correct arbitrary phase errors.
"""
from __future__ import annotations

import argparse
import json
import math
from typing import Any

import numpy as np


def wilson_interval(errors: int, shots: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if shots <= 0 or not 0 <= errors <= shots:
        raise ValueError("invalid binomial counts")
    p = errors / shots
    denominator = 1.0 + z * z / shots
    centre = (p + z * z / (2.0 * shots)) / denominator
    half = z * math.sqrt(p * (1.0 - p) / shots + z * z / (4.0 * shots * shots)) / denominator
    return max(0.0, centre - half), min(1.0, centre + half)


def simulate_repetition_code(
    distance: int,
    symbol_error_rate: float,
    erasure_rate: float,
    shots: int = 4000,
    seed: int = 701,
    qudit_dimension: int = 7,
) -> dict[str, Any]:
    """Simulate a d-ary repetition code with majority decoding.

    Each physical site independently experiences:
      - a located erasure with probability erasure_rate; or
      - a nonzero cyclic symbol shift with probability symbol_error_rate.
    Erasures are known to the decoder. The logical input is the all-zero
    repetition codeword. Ties and all-erased blocks count as failures.
    """
    if distance < 1:
        raise ValueError("distance must be positive")
    if qudit_dimension < 2:
        raise ValueError("qudit_dimension must be >= 2")
    if not 0.0 <= symbol_error_rate <= 1.0:
        raise ValueError("symbol_error_rate must lie in [0, 1]")
    if not 0.0 <= erasure_rate <= 1.0:
        raise ValueError("erasure_rate must lie in [0, 1]")
    if symbol_error_rate + erasure_rate > 1.0:
        raise ValueError("per-site error and erasure probabilities cannot sum above 1")
    if shots <= 0:
        raise ValueError("shots must be positive")

    rng = np.random.default_rng(seed)
    failures = 0
    erased_sites_total = 0
    symbol_errors_total = 0

    for _ in range(shots):
        erasures = rng.random(distance) < erasure_rate
        erased_sites_total += int(erasures.sum())
        values = np.zeros(distance, dtype=np.int16)
        active = ~erasures
        errors = (rng.random(distance) < symbol_error_rate) & active
        symbol_errors_total += int(errors.sum())
        if np.any(errors):
            values[errors] = rng.integers(1, qudit_dimension, size=int(errors.sum()))
        observed = values[active]
        if observed.size == 0:
            failures += 1
            continue
        counts = np.bincount(observed, minlength=qudit_dimension)
        maximum = counts.max()
        winners = np.flatnonzero(counts == maximum)
        if winners.size != 1 or int(winners[0]) != 0:
            failures += 1

    lower, upper = wilson_interval(failures, shots)
    return {
        "distance": distance,
        "qudit_dimension": qudit_dimension,
        "shots": shots,
        "seed": seed,
        "symbol_error_rate": symbol_error_rate,
        "erasure_rate": erasure_rate,
        "logical_failure_count": failures,
        "logical_error_rate": failures / shots,
        "logical_error_rate_wilson95": [lower, upper],
        "mean_erased_sites_per_shot": erased_sites_total / shots,
        "mean_symbol_errors_per_shot": symbol_errors_total / shots,
        "decoder": "majority vote over non-erased computational-basis symbols; ties fail",
        "scope": "d-ary repetition code: symbol/shift errors and located erasures only; no phase-error correction",
    }


def simulate_distance_sweep(
    distances: list[int] | None = None,
    symbol_error_rate: float = 0.0055,
    erasure_rate: float = 0.022,
    shots: int = 4000,
    seed: int = 701,
    qudit_dimension: int = 7,
) -> dict[str, Any]:
    if distances is None:
        distances = [3, 5, 7, 9]
    if not distances or any(d < 1 for d in distances):
        raise ValueError("distances must be a non-empty list of positive integers")
    points = [
        simulate_repetition_code(
            distance=d,
            symbol_error_rate=symbol_error_rate,
            erasure_rate=erasure_rate,
            shots=shots,
            seed=seed + i,
            qudit_dimension=qudit_dimension,
        )
        for i, d in enumerate(distances)
    ]
    return {
        "model": "ChipDeepQ d=7 repetition-code toy Monte Carlo",
        "status": "new model; not Eq. 13 and not the snapshot's loss-aware QEC code",
        "inputs": {
            "distances": distances,
            "symbol_error_rate": symbol_error_rate,
            "erasure_rate": erasure_rate,
            "shots_per_distance": shots,
            "base_seed": seed,
            "qudit_dimension": qudit_dimension,
        },
        "points": points,
        "limitations": [
            "Protects computational-basis symbol/shift errors only; it does not correct arbitrary phase errors.",
            "Does not implement a 2D/3D topological code, CSS chain complex, fusion circuit, or repeated syndrome extraction.",
            "Does not implement the source snapshot's Eq. 13 or its decoder; its logical error rates must not be compared as if they reproduced the snapshot.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run d=7 repetition-code QEC toy benchmark")
    parser.add_argument("--shots", type=int, default=4000)
    parser.add_argument("--seed", type=int, default=701)
    parser.add_argument("--symbol-error-rate", type=float, default=0.0055)
    parser.add_argument("--erasure-rate", type=float, default=0.022)
    args = parser.parse_args()
    print(json.dumps(simulate_distance_sweep(
        symbol_error_rate=args.symbol_error_rate,
        erasure_rate=args.erasure_rate,
        shots=args.shots,
        seed=args.seed,
    ), indent=2))


if __name__ == "__main__":
    main()
