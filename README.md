# ChipDeepQ-P7

**Room-temperature, integrated photonic qudit processor — engineering and simulation workspace**

ChipDeepQ-P7 investigates a seven-dimensional photonic qudit processor using time-bin encoding, SiN passive photonics, TFLN electro-optic control, heralded photon sources, room-temperature single-photon detection, and measurement-based computation.

> **Status:** research and simulation baseline. This repository does not claim a fabricated processor, a qualified foundry PDK, or demonstrated fault tolerance.

## Rev 1.0 design centre

- Qudit dimension: d = 7; seven temporal modes.
- Time-bin spacing: 1 ns; pulse FWHM: 150 ps.
- Clock jitter: 15 ps RMS; detector jitter: 90 ps FWHM.
- Optical centre: 785 nm; SiN core: 400 nm thick × 800 nm wide.
- SiO2 lower cladding: 3 um; TFLN film: 400 nm.
- Bend radius: 100 um; nominal routing length: 3.5 cm; modulator length: 6 mm.

These are snapshot design inputs, not foundry-qualified dimensions or measured performance.

## Implemented tools

| Command | Function |
|---|---|
| `python -m chipdeepq.snapshot` | Audits Rev 1.0 delay, loss accounting and detector scenarios |
| `python -m chipdeepq.design_sweep` | Generates a 5,265-row 780–850 nm SiN geometry/process-corner CSV |
| `python -m chipdeepq.two_qudit` | Runs a d=7 two-qudit density-matrix noise model |
| `python -m chipdeepq.qec` | Runs a seeded d-ary repetition-code benchmark with located erasures |

Install and test:

```bash
python -m pip install -e ".[dev]"
pytest
python -m chipdeepq.cli --config configs/baseline.json
python -m chipdeepq.snapshot
python -m chipdeepq.design_sweep
python -m chipdeepq.two_qudit
python -m chipdeepq.qec
```

## Important model boundaries

- The 0.159 dB loss discrepancy is represented as an explicit unallocated
  allowance. The accounting closes; the physical origin remains open.
- The 18% end-to-end detector efficiency and 35% conditional two-qudit
  scenario are kept separate. The detector configuration difference remains
  open; the values are not averaged.
- The geometry sweep generates process-corner geometries only. It does not
  fabricate effective index, group index, dispersion, confinement, loss or
  single-mode results. Those require a validated eigenmode solver and
  wavelength-specific material data.
- The two-qudit model is a declared phenomenological channel stack. It does
  not yet model multiphoton contamination or dark-count post-selection.
- The QEC benchmark is a d-ary repetition code for symbol/shift errors and
  located erasures. It is not the source snapshot's Eq. 13, does not correct
  arbitrary phase errors, and is not a fault-tolerance threshold result.

See [Rev 1.0 engineering models](docs/rev1-engineering-models.md),
[PDK-001 assessment](docs/pdk001-assessment.md), and
[the snapshot integration report](docs/tds001-rev1-integration.md).

## Scientific acceptance rule

No geometry is fabrication-ready until tied to a named PDK revision and
validated by simulation and foundry DRC. No fault-tolerance claim is made
without a specified code, noise model, decoder, repeated syndrome
extraction and logical-error suppression evidence.
