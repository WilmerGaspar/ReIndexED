# ReIndexED: resolving the a ≈ c indexing ambiguity in serial electron diffraction

**Team:** Wilmer Gaspar Espinoza, Adewunmi Olaniyi
**Challenge:** 1.1, Resolving Indexing Ambiguity in Electron Diffraction Patterns (NanoMEGAS)
**Code:** https://github.com/WilmerGaspar/ReIndexED (MIT)
**Builds on:** ideas from Spectral Identifier (https://github.com/WilmerGaspar/spectral-identifier-v1, MIT), an earlier open-source project by Wilmer Gaspar Espinoza, Adewunmi Olaniyi, Pushpender Kumar and Eugenio Bustamante: the chance-corrected reliability score, correlation (centred cosine) scoring of intensities, and the Ramanujan theta completeness check, re-implemented here for electron diffraction.

> Draft for the 1–2 page summary. Paste it into Google Docs. Replace the lines marked **[full data]** with the numbers from `report/report.md` after the run on the 664 frames.

## Problem

Aspirin (P2₁/c, a = 11.429 Å, b = 6.597 Å, c = 11.395 Å, β = 95.75°) has a and c within 0.3 %. Every frame can therefore be indexed in two ways, h = (h,k,l) or T h = (l,−k,h). Up to 1 Å⁻¹ the two labellings place spots within 0.5 px of each other, so geometry cannot tell them apart.

Merging frames with inconsistent labels mixes two different intensity sets, I(h) and I(T h), whose correlation is only about 0.36. The task is an hkl list with intensities, obtained using only the unit-cell metric.

## Approach

ReIndexED is an eight-layer pipeline. One command (`reindexed run frames/`) turns raw frames into a SHELX HKLF 4 file and a per-frame report.

1. **Quality Gate.** Finds spots on the counting detector, refines the beam centre from Friedel pairs, and drops empty or saturated frames.
2. **Pseudo-Symmetry Detector.** Searches the integer matrices M with MᵀG\*M ≈ G\*.
   - The exact solutions give the lattice holohedry, 2/m.
   - The near-solution gives T, with metric distortion 0.0026.
   - T is derived, not hard-coded, so the method carries over to any cell.
3. **Geometric Indexing.** Builds TRIAD candidates from spot pairs and scores thousands of orientations at once. Refines orientation, centre and camera scale by least squares with a 1° precession excitation model. Each frame gets a chance-corrected score against random orientations.
4. **Signal Enhancement.** Fits a Poisson maximum-likelihood profile at every predicted reflection, on a radial background model, with the spot width estimated by profile likelihood.
   - This gives 2.5× more reflections with I/σ > 3 than spot finding on the real frames, with no new hardware.
   - For weak reflections, it reaches the precision of conventional summation integration with about half the electron dose (2.0× against ground truth in simulation).
   - The camera scale is self-calibrated over all frames.
5. **Ambiguity Resolution.** Wilson-normalises the amplitudes, then runs EM: each frame takes the labelling (h or T h) that correlates better with the leave-one-out merge of all other frames. Each decision gets a margin and a bootstrap stability. Unstable frames are left out of the merge.
6. **Physics-aware Merging.** Applies the Lorentz factor for precession, g·√(1 − (g/2R₀)²), and removes reflections cut by the precession cone. Frames near zone axes (dynamical) are down-weighted. Scaling is Huber-robust.
7. **Acquisition feedback.** The data are turned into advice for the microscope operator, each item with a significance check:
   - the corrected camera constant;
   - the ellipticity of the pattern (projector astigmatism);
   - the beam movement between frames (descan);
   - frames near zone axes;
   - preferred orientation (Bingham test);
   - a precession-angle scan;
   - the number of frames needed.

   Injected errors in simulated frames are recovered: ellipticity 1.20 % at 30° → 1.08 ± 0.05 % at 30.0°, camera constant +1.0 % → +0.88 ± 0.02 %.
8. **Validity Layer and Claude agent.**
   - The Validity Layer reports CC½ per resolution shell, completeness, a theta-series check of the reflection list, and per-frame flags.
   - A Claude agent (claude-opus-5-5) reads the report through tools, re-runs weak frames with other parameters, leaves out unreliable ones with a reason, and writes a review.

## Results

**Simulated serial ED with a known answer.** Random orientations, counting noise, the real detector geometry, corr(I(h), I(T h)) ≈ 0.35 and 50–80 % per-reflection dynamical noise:

| Frames | Spots per frame | A/B correct |
|---|---|---|
| 60 | 36 | 98.3 % |
| 150 | 25 | 98.7 % |
| 40 | 18 | 97.5 % (1 frame left out as unstable) |

**Sample frames.** On the 5 sample frames:
- 4 frames index with 0.7–1.05 px rms, 81 % of spots indexed, chance-corrected score 0.81; the empty frame is dropped.
- The (0 1 0) reflection merges to ≈ 0, as expected from the 2₁ axis, although the method never saw the space group.

**[full data]** Frames indexed: … / 664 · flipped to T h: … · left out: … · unique reflections: … · CC½: … · completeness: …

**Instrument feedback from the 5 sample frames:**
- The pattern moves up to 66 px between frames: the descan does not fully compensate the beam shift.
- With the same orientations, a 1.5° precession would sweep 2.3× the reflections per frame and raise the reflections two frames share from 49 to 114. Those shared reflections are what the A/B decision feeds on.

## Physical significance

- The decision uses the physics of the measurement: counting statistics, precession geometry and the Lorentz factor, and resolution-dependent (Wilson) normalisation.
- It also states its uncertainty: every frame carries a margin, a stability and flags. The report shows the user which frames to trust and which acquisition settings to change, such as avoiding zone axes.

## Limitations and next steps

- Elliptical distortion and dynamical corrections are not modelled; affected frames are flagged and down-weighted.
- The global choice between labelling all frames h or all T h rests on a small geometric signal. It is equivalent to choosing the a and c axes.
- Next: run on all 664 frames, compare with an independent structure solution, and add a dynamical-refinement check.
