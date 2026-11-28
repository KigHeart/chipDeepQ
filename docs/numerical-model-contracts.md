# Numerical model contracts

## What is implemented now

- Generalized Pauli/Fourier algebra for a seven-level qudit.
- Ideal lossless 2x2 coupler and Mach–Zehnder matrix.
- Explicit uniform time-bin dephasing and mode-independent erasure channels.
- PDK-agnostic waveguide geometry sweep generation and a solver adapter contract.
- Analytical timing and illustrative loss arithmetic.

## What is not implemented

No eigenmode, FDTD, FEM, RF, electro-optic, source, detector, fusion, or fault-tolerance solver has yet produced results. Geometry sweep rows are inputs, not optical performance predictions. The solver adapter refuses results without effective index, group index, solver identity, material-model identity, and mesh-convergence metadata.

## Numerical toolchain selection

The intended first open-source electromagnetic path is MPB for lossless eigenmode/dispersion calculations and Meep for time-domain scattering, spectra, and transient response. MPB is a frequency-domain Maxwell eigenmode solver; Meep is an FDTD solver. They are complementary, not interchangeable. Material dispersion, anisotropy, loss, and TFLN electro-optic tensor treatment require explicit model validation before any simulation is accepted.

References:
- [MPB manual](https://mpb.readthedocs.io/en/stable/)
- [Meep documentation](https://meep.readthedocs.io/en/stable/)

## Acceptance rules

1. Every material value has a source, temperature, wavelength range, tensor convention, and uncertainty.
2. Every simulation records code version, solver version, geometry, mesh, boundary conditions, and convergence.
3. Mesh refinement must demonstrate stable quantities of interest, not merely stable-looking field plots.
4. Loss and fabrication corners are separate from nominal geometry.
5. No GDS or mask release is inferred from a geometry sweep.
6. Experimental correlation is required before a model is called process-qualified.
