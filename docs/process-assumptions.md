# Process assumptions and PDK selection record

**Status:** no foundry selected; no PDK qualified.

## Current candidate stack

- Passive core: SiN.
- Lower/upper cladding: SiO2.
- Active region: TFLN bonded or heterogeneous-integrated with SiN.
- Electrical routing: foundry-qualified metal stack, not yet specified.
- Detector: separate room-temperature silicon SPAD die/module initially.

## Why dimensions are not frozen

Waveguide width and thickness depend on wavelength, polarisation, material dispersion, sidewall angle, etch depth, cladding, bend radius, process variation and foundry design rules. Coupler gaps and lengths depend on the actual supermode coupling coefficient. TFLN electrode geometry depends on optical mode overlap, microwave impedance, RF loss and velocity matching.

Therefore a nominal 800 nm waveguide width or 400 nm film thickness is only a parameter-sweep centre point. It is not a mask instruction.

## PDK selection checklist

A candidate process must provide:
- layer names, thicknesses and tolerances;
- refractive-index and dispersion data;
- lithography and etch design rules;
- minimum spacing and density rules;
- bend and crossing constraints;
- metal stack and keep-out zones;
- bonding/alignment rules for TFLN;
- thermal budget;
- optical loss reference structures;
- GDS/OASIS conventions and verification deck;
- wafer test and packaging options.

## Candidate process evaluation

Evaluate at least two accessible SiN processes and one SiN/TFLN heterogeneous option. Compare wafer availability, PDK completeness, wavelength range, propagation loss, active device availability, detector integration path, packaging, design-rule support, cost and lead time.

Do not choose a foundry based solely on a published best-case propagation-loss number.
