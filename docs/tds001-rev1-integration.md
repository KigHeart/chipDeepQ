# TDS-001 Rev 1.0 snapshot integration

## What was imported

The complete design snapshot exported on 28 November 2026 is preserved at
`configs/tds001_rev1_snapshot.json`. It is kept separately from
`configs/baseline.json`: the latter is the earlier provisional screening
configuration, while this file is the Rev 1.0 parameter/result snapshot.

The Rev 1.0 values now available to downstream work include:

- 7-dimensional single-photon time-bin encoding with 1 ns bin spacing.
- 785 nm wavelength; 400 nm SiN core and 400 nm TFLN film; 3 um SiO2
  cladding; 800 nm SiN width; 100 um bend radius.
- 150 ps pulse FWHM; 15 ps RMS clock jitter; 90 ps FWHM detector jitter.
- 3.5 cm routing, 6 mm modulator, 5 um electrode gap, 12-bit DAC and 6 V
  maximum drive.
- Optical loss, two-qudit noise, and distance-3/5/7/9 QEC result tables
  exactly as supplied in the snapshot.

## Reproducible arithmetic audit

Run from the repository root:

```bash
python -m chipdeepq.snapshot
```

or after installation:

```bash
chipdeepq-snapshot
```

The audit recomputes dimensional and accounting relationships without
pretending to rerun the underlying photonic or QEC models.

### Findings

1. **Delay is internally consistent.** Using the supplied group index
   2.1362, the differential path for a 1 ns delay is approximately
   140.34 mm, matching the snapshot.

2. **The listed optical loss components do not sum to the reported total.**
   The listed terms produce
   2.5 + (0.1 x 3.5) + 0.15 + 1.0 + 0.5 + 2.5 = 7.000 dB.
   The snapshot reports 7.159 dB. There is an unexplained 0.159 dB
   contribution. It must be identified (or the total corrected) before this
   budget is treated as closed.

3. **The reported path transmission and end-to-end probability are mutually
   consistent with the reported 7.159 dB total.** The computed transmission
   is approximately 0.1924; multiplying by 0.5 heralding probability and
   0.18 detector efficiency gives approximately 0.0173.

4. **The two detector-efficiency assumptions conflict unless they represent
   different detector configurations.** The optical budget uses 18%
   efficiency. The two-qudit noise inputs specify 65% detector
   inefficiency, which implies 35% efficiency. The model owner must label
   these separately or reconcile them.

5. **Timing jitter can be combined only under an explicit distribution
   assumption.** If the 15 ps RMS clock jitter is Gaussian, it corresponds
   to about 35.3 ps FWHM. In quadrature with 90 ps FWHM detector jitter,
   the combined detector-clock contribution is about 96.7 ps FWHM. This
   excludes pulse width and any unlisted timing-error sources.

## Results that are preserved but not independently reproduced

- Effective group index and modulator Vpi require the actual material
  dispersion, geometry, electrode stack and solver model.
- HOM visibility, Bell-state fidelity and entanglement witness require the
  complete two-photon state, fusion, detector and measurement model.
- The loss-aware QEC acceptance flag and logical-error points require the
  exact Eq. 13 definition, code/circuit, decoder, noise channels, sampling
  implementation and reproducible run environment. The snapshot gives
  shots and seed, but not enough implementation detail to reproduce them.

The QEC table is therefore imported as reported data, not a validated
threshold demonstration. In particular, a decreasing logical-error trend
in a finite set of simulated points does not by itself establish a
fault-tolerant operating regime.

## Engineering consequences

- Use the Rev 1.0 wavelength (785 nm) and geometry as the current
  simulation sweep centre, not as foundry-qualified dimensions.
- Use the 100 um bend radius as the snapshot design point; retain process
  corners and bend-loss simulation as open tasks.
- Do not collapse the optical-budget and two-qudit detector models into
  one number until their detector configurations are identified.
- Resolve the missing 0.159 dB before publishing a closed insertion-loss
  budget.
- Preserve the supplied QEC points with provenance and implement Eq. 13
  plus the underlying Monte Carlo/decoder before using the acceptance flag
  as an engineering gate.

This snapshot does not change the PDK status: the proposed PDK document is
not a released foundry process design kit. The geometry still needs a
selected process, actual material data, electromagnetic simulation,
convergence evidence and foundry DRC.
