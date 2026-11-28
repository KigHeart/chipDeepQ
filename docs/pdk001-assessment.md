# PDK-001 assessment and integration decision

## Decision

Adopt the uploaded ChipDeepQ-P7 PDK-001 Rev 0.1 as the **proposed process-requirements baseline** for repository simulations. Do not label it a foundry PDK, use its values as certified design rules, or release mask data from it.

The source itself states that no foundry supplies the complete process and that the document is a specification, not a fabrication-ready kit.

## What it contributes

- Candidate passive platform: LIGENTEC AN350/AN800 SiN.
- Proposed wavelength: 780–850 nm.
- SiN core thickness range: 300–500 nm; width range: 600–1200 nm.
- Proposed TFLN film range: 300–600 nm.
- Eleven proposed GDS layer assignments.
- Preliminary geometry, electrical and thermal rule tables.
- A staged calibration and test-chip roadmap.
- Explicit acknowledgement that SPAD integration and short-wavelength calibration are open work.

## Conflicts and decisions

1. The existing baseline config used 800 nm and 400 nm SiN thickness. These are inside the PDK-001 proposed ranges, but remain unvalidated geometry assumptions.
2. The PDK-001 wavelength range conflicts with the stated AN350/AN800 telecom C/O-band baseline. The document itself identifies this as a major gap. We therefore keep 780–850 nm as a research target, not as a proven platform capability.
3. TFLN integration is described as demonstrated at a platform level, but the required ChipDeepQ modulator specifications are design targets and require new calibration.
4. The SPAD module is not a standard part of the proposed passive PDK. The source reports a greater-than-6% demonstrated efficiency reference and a 50% stretch target; neither should be represented as a guaranteed integrated detector.
5. A 1 ns delay at group index 2 requires approximately 150 mm of optical path. The first prototype should retain external fibre delay as the low-risk baseline while we compare on-chip spiral loss and footprint.
6. The source's proposed layer map and design rules are useful for a software checker, but must be confirmed with the foundry before any DRC sign-off.

## Repository implementation

- `configs/pdk001_proposed.json` stores transcribed ranges, proposed geometry rules, layer map, and target values with an explicit unqualified status.
- `chipdeepq/pdk_rules.py` checks basic geometry against those proposed minima.
- `tests/test_pdk_rules.py` tests the checker.
- These checks are preliminary rule screening, not foundry DRC/LVS.

## Next technical work

1. Obtain the actual AN350/AN800 PDK and process stack under the appropriate access/NDA.
2. Confirm whether the process supports 780–850 nm operation and obtain measured optical constants.
3. Build MPB cross-section sweeps over the proposed width/thickness/wavelength ranges with convergence studies.
4. Build Meep models for couplers, bends and interferometers using validated material data.
5. Model TFLN as an anisotropic electro-optic material with a process-specific tensor and electrode stack.
6. Keep SPAD as a separate detector die/interface until the foundry confirms an integration flow.
7. Compare on-chip delay against fibre delay using measured group index, dispersion and loss.

## Source

Uploaded: ChipDeepQ-P7, Process Design Kit Specification PDK-001, Revision 0.1, 28 November 2026. All source-derived parameter values remain proposed until independently confirmed.
