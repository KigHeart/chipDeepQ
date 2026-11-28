# Next experiments: executable sequence

This sequence is deliberately PDK-agnostic until a process is chosen.

| ID | Experiment | Output | Exit criterion |
|---|---|---|---|
| E01 | d=7 algebra and channel invariants | pytest report | all invariants pass |
| E02 | waveguide geometry grid generation | CSV input matrix | deterministic, dimensionally valid |
| E03 | material-data intake | versioned material JSON + source manifest | no placeholder coefficients |
| E04 | MPB eigenmode convergence | neff/ng vs resolution | predefined convergence tolerance met |
| E05 | Meep bend/coupler/MZI scattering | S-parameters and field data | energy balance and mesh convergence |
| E06 | time-bin propagation/crosstalk | 7x7 transfer matrix | crosstalk and insertion loss quantified |
| E07 | detector/source Monte Carlo | event-level dataset | calibrated distributions and confidence intervals |
| E08 | two-photon interference/fusion | coincidence distributions | protocol and success/heralding probability specified |
| E09 | loss-aware logical code simulation | logical error vs physical error | logical suppression over repeated rounds |

E01 and E02 have code scaffolding in the current repository. E03–E09 are not claimed complete.

## Immediate execution blocker

A material model and a specific process stack are prerequisites for meaningful eigenmode numbers. Do not silently substitute handbook refractive indices or generic values for a foundry process. The first physical sweep should be labelled a research-parameter study until measured or PDK-provided data are available.
