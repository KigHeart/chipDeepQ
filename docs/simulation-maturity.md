# Simulation maturity and mask-release evidence gates

A result is never labelled "validated" merely because a solver completed.

## Maturity levels

- **M0 — Analytic:** hand-derived equations and dimensional checks.
- **M1 — Numerical primitive:** tested numerical implementation with unit tests.
- **M2 — Solver model:** geometry solved with documented mesh, boundaries and convergence.
- **M3 — Cross-validated:** independent solver, analytical limit or published benchmark agrees within stated tolerance.
- **M4 — Process-aware:** foundry stack, measured material data and process corners included.
- **M5 — Measurement-correlated:** fabricated test structure agrees with simulation within an agreed error band.

## Mask release minimum

Every mask-critical structure must reach at least M3, with process design rules checked against the selected PDK. High-risk active structures require M4 before production mask release. A prototype shuttle may use lower maturity only with explicit risk acceptance and dedicated test structures.

## Required evidence bundle per component

- Requirement IDs addressed.
- Geometry and parameter source.
- Material dispersion data source and validity range.
- Solver/version and licence.
- Mesh convergence table.
- Boundary conditions and port definitions.
- Nominal and process-corner results.
- Sensitivity derivatives or parameter sweeps.
- Compact-model fit and residual.
- GDS cell and layer mapping.
- Test structure and measurement procedure.
- Reviewer and approval date.

## No invented PDK

Until a foundry and PDK are selected, all geometry remains parameterized. Publicly reported dimensions from another process may be used as initial sweep points only; they cannot be copied into a ChipDeepQ mask as though they were foundry rules.
