# ChipDeepQ simulation and verification plan

## Simulation hierarchy

### S0 — Analytical checks (implemented)
- d=7 generalized Pauli operators.
- Fourier transform unitarity.
- time-bin delay length.
- dB loss and probability budget.
- unit tests and configuration versioning.

### S1 — Material and eigenmode simulation
For each candidate PDK cross-section:
- solve TE/TM modes;
- effective and group indices;
- confinement and substrate leakage;
- mode count and cutoff;
- dispersion versus wavelength;
- sensitivity to width, thickness, etch and cladding variation.

Deliverable: validated cross-section sweep with convergence study.

### S2 — Passive component electromagnetic simulation
- directional couplers: coupling ratio versus gap, length and wavelength;
- bends: excess loss versus radius;
- crossings: insertion loss and crosstalk;
- tapers and SiN/TFLN transitions;
- MZI imbalance and phase response.

Deliverable: component compact models fitted to EM results.

### S3 — TFLN electro-optic and RF simulation
- optical mode overlap with RF field;
- electrode gap and thickness sweep;
- Vpi-L product;
- impedance and S-parameters;
- microwave/optical velocity mismatch;
- RF attenuation;
- electrode absorption;
- thermal and bias drift.

Deliverable: electrode geometry and RF compact model.

### S4 — Circuit and time-bin simulation
- seven temporal modes;
- pulse shape and dispersion;
- delay and phase stability;
- MZI mesh transfer matrices;
- modulator switching windows;
- temporal-bin cross-talk;
- source spectral/temporal envelope.

Deliverable: calibrated circuit-level model and timing budget.

### S5 — Source and detector simulation
- SPDC/SFWM pair statistics;
- multi-pair contamination;
- heralding probability;
- spectral purity and indistinguishability;
- detector efficiency, dark counts, dead time, afterpulsing and jitter.

Deliverable: photon-event model with calibrated parameters.

### S6 — Quantum channel and fusion simulation
- d=7 state preparation and gates;
- two-qudit entanglement;
- fusion outcome probabilities;
- loss and erasure channels;
- distinguishability and detector errors;
- resource-state overhead.

Deliverable: P7 fusion protocol and full noise channel.

### S7 — Error correction and threshold studies
- native d=7 stabilizer candidates;
- qubit-subspace benchmark;
- decoder design;
- Monte Carlo threshold sweeps;
- finite-size scaling;
- logical error versus code distance and resource overhead.

Deliverable: architecture-specific threshold report.

## Toolchain selection

Start with Python, NumPy and pytest for analytical and quantum-channel models. Evaluate:
- MPB for eigenmode calculations;
- Meep for FDTD;
- gdsfactory for parametric layout and GDS generation;
- SAX or another circuit simulator for compact photonic networks;
- a suitable FEM/RF solver for TFLN electrodes.

Tool choice is conditional on installation, version, validation examples and compatibility with the selected PDK. Commercial solvers may be substituted where available. Never treat a layout generator as an electromagnetic solver.

## Reproducibility

Every run must record:
- Git commit;
- configuration file and hash;
- solver name and version;
- mesh and boundary conditions;
- material dispersion source;
- convergence criterion;
- random seed;
- output artifacts;
- pass/fail against requirement IDs.

## Simulation sign-off

A component cannot be promoted to design-approved until:
1. analytical sanity checks pass;
2. numerical convergence is demonstrated;
3. tolerance sweeps are complete;
4. compact model is validated against full-wave simulation;
5. layout is checked against the selected PDK;
6. a test structure is defined to measure the same parameter.
