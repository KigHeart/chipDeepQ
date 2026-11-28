# Rev 1.0 engineering reconciliation and executable models

## 1. Loss accounting: closed numerically, still open physically

The six optical-loss entries in the frozen Rev 1.0 snapshot sum to 7.000 dB.
The snapshot total is 7.159 dB. The new
`configs/engineering_assumptions.json` makes the 0.159 dB difference an
explicit **unallocated allowance**. The arithmetic now closes, but this is
not evidence that a physical 0.159 dB component has been identified or
measured. The allowance must be replaced by a named, measured or simulated
term before the insertion-loss budget is signed off.

Run:

```bash
python -m chipdeepq.snapshot
```

The audit reports both the component sum and the allowance separately.

## 2. Detector efficiency: distinct scenarios, not one averaged parameter

The source snapshot contains two different assumptions:

- 18% in the end-to-end optical event budget.
- 65% detector inefficiency in the conditional two-qudit noise inputs,
  implying 35% detection efficiency.

They are now labelled as separate scenarios in the engineering assumptions.
Neither value is silently substituted for the other and they are not
averaged. The detector/die/configuration responsible for the difference is
still an open system-interface decision. Event loss belongs in the
end-to-end probability model; conditional-state noise must not count the
same missed detections again.

## 3. SiN geometry and process-corner matrix

Generate the parameter matrix:

```bash
python -m chipdeepq.design_sweep
```

Output:

`artifacts/sin_780_850nm_geometry_matrix.csv`

The matrix covers:

- Wavelengths: 780, 785, 800, 825 and 850 nm.
- Nominal SiN widths: 600–1200 nm in 50 nm steps.
- Nominal SiN thicknesses: 300–500 nm in 25 nm steps.
- Width corners: -10, 0 and +10 nm.
- Thickness corners: -5%, nominal and +5%.

This produces 5,265 geometries. It is a geometry/design-of-experiments
matrix, not an electromagnetic result table. Some corner points extend
outside the proposed PDK core-width/thickness window; those points are
intentional boundary stress cases and must not be passed to layout as
fabrication-legal geometries without process review.

No neff, ng, dispersion, mode count, confinement, bend loss or propagation
loss is fabricated by this generator. The PDK-001 source itself says the
780–850 nm model requires calibration. A real solver run still requires
wavelength-specific SiN/SiO2 material dispersion, substrate stack, sidewall
angle/roughness assumptions, mesh-convergence evidence and solver/version
provenance. The existing `EigenmodeSolver` interface is the adapter point
for MPB or a validated commercial eigenmode solver.

## 4. Two-qudit d=7 noise model

Run:

```bash
python -m chipdeepq.two_qudit
```

The model starts with the maximally entangled state
`sum_j |j,j>/sqrt(7)` and applies a fixed, documented channel stack:

1. A phenomenological computational-basis coherence mixture parameterized
   by photon indistinguishability.
2. Independent per-bin Gaussian phase dephasing on both photons.
3. Local depolarization for the amplitude-error percentage.
4. Local cyclic-bin shift channels for temporal misidentification and
   feed-forward error.
5. Global two-qudit depolarization for imperfect fusion.

It returns the density matrix's trace and minimum eigenvalue, Bell fidelity,
and the witness `W = I/7 - |Phi_7><Phi_7|` expectation
`1/7 - F`. A negative value witnesses entanglement for this chosen witness.

This is an explicit phenomenological channel stack, not a derived physical
fusion circuit and not a fit to the snapshot's reported Bell fidelity.
The supplied `g2` and dark-count values are not turned into state errors:
that conversion needs photon-number statistics, detection windows,
coincidence selection and false-event handling. Detector inefficiency and
coupling/waveguide loss remain event-loss terms, not conditional-state
decoherence.

## 5. Reproducible QEC toy benchmark

Run:

```bash
python -m chipdeepq.qec
```

This implements a d-ary repetition code with majority decoding for
computational-basis symbol/shift errors and located erasures. It uses a
seeded NumPy generator and reports a Wilson 95% interval for each distance.

**It is not the code behind the snapshot's Eq. 13.** It does not correct
arbitrary phase errors, implement a topological/CSS chain complex, run a
photonic fusion circuit, or perform repeated syndrome extraction. Its
logical-error rates are not comparable to the snapshot's loss-aware P7
points as if they were a reproduction. The exact Eq. 13, code, decoder and
circuit are still required to implement the snapshot QEC model.

## 6. CI

GitHub Actions now runs the unit tests, baseline CLI, snapshot audit,
geometry matrix generator, two-qudit noise model and repetition-code
benchmark. Passing CI establishes software checks for these declared
models only; it does not establish an electromagnetic simulation, a
fabrication-qualified PDK or a fault-tolerance threshold.
