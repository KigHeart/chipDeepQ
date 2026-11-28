# ChipDeepQ-P7

**Room-temperature, integrated photonic qudit processor — engineering and simulation workspace**

ChipDeepQ-P7 investigates a seven-dimensional photonic qudit processor using time-bin encoding, SiN passive photonics, TFLN electro-optic control, heralded photon sources, room-temperature single-photon detection, and measurement-based computation.

> **Status:** research and simulation baseline. This repository does not claim a fabricated processor, a qualified foundry PDK, or demonstrated fault tolerance.

## Engineering principles

1. No geometry is fabrication-ready until tied to a named PDK revision and validated by simulation.
2. Every simulation records assumptions, units, solver/version, input parameters, and outputs.
3. Device performance is measured end-to-end as well as component-by-component.
4. Measured noise and loss—not idealized assumptions—must drive error-correction analysis.
5. Fault tolerance is claimed only after logical error suppression is experimentally demonstrated.

## Current baseline

- Computational dimension: prime qudit dimension d = 7.
- Encoding candidate: seven temporal modes of a single photon.
- Nominal simulation timing: 1 ns bin spacing; 100–200 ps pulse FWHM (provisional).
- Passive platform candidate: SiN.
- Active platform candidate: thin-film lithium niobate (TFLN).
- Detector candidate: room-temperature silicon SPAD; detector efficiency and noise remain open requirements.
- Computation candidate: measurement-based photonic computation with a native-qudit fusion research track and a qubit-subspace benchmark.

These are architecture choices and starting assumptions, not foundry-qualified specifications.

## Repository map

```
docs/
  TDS-001.md                 System technical design specification
  requirements.csv           Traceable engineering requirements
  process-assumptions.md     PDK and material assumptions / unknowns
  simulation-plan.md         Simulation and validation programme
chipdeepq/
  qudit.py                   d=7 operators and state utilities
  optics.py                  Time-bin and optical-loss calculations
  budgets.py                 End-to-end probability / loss accounting
configs/
  baseline.json              Versioned provisional simulation inputs
tests/
  test_qudit.py
  test_optics.py
  test_budgets.py
```

## Quick start

Python 3.11 or later is recommended.

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# Linux/macOS
source .venv/bin/activate

python -m pip install -e ".[dev]"
pytest
python -m chipdeepq.cli --config configs/baseline.json
```

## Simulation strategy

The first layer provides analytical checks and reproducible numerical models. Subsequent layers will add:

- eigenmode and waveguide cross-section solvers;
- FDTD/FEM electromagnetic simulation;
- coupler and Mach–Zehnder circuit models;
- electro-optic electrode and RF models;
- source, detector, and photon-statistics models;
- density-matrix / quantum-channel simulations;
- native d=7 fusion and fault-tolerance Monte Carlo studies.

Candidate tools include open-source solvers (for example Meep, MPB, gdsfactory and SAX) and commercial solvers where available. No tool is assumed installed or validated yet. Solver selection will be documented before geometry sign-off.

## Design status

See [TDS-001](docs/TDS-001.md), [requirements](docs/requirements.csv), [process assumptions](docs/process-assumptions.md), and [simulation plan](docs/simulation-plan.md).

## Contributions

Every design change should include:
- a requirement ID;
- a physical rationale;
- parameter units and provenance;
- simulation or measurement evidence;
- tests and reproducibility information;
- known limitations.

