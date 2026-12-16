# ReIndexED

**Reindexing + Electron Diffraction.** Resolving the a ≈ c indexing ambiguity in serial electron diffraction from intensities, using only the unit-cell metric.

Machine Learning for Microscopy Hackathon 3 · Challenge 1.1, *Resolving Indexing Ambiguity in Electron Diffraction Patterns* (NanoMEGAS).

> **Status (Dec 16, 2026):** project scaffold. The layers below are defined as interfaces; the implementation is in progress. Numbers in [Prototype results](#prototype-results) come from a feasibility test on 4 sample frames, not from this package yet.

## The problem

Aspirin crystallises in P2₁/c with a = 11.429 Å, b = 6.597 Å, c = 11.395 Å, β = 95.750°. Because a and c differ by only 0.3 %, every reflection (h,k,l) has a near-twin

```
T : (h, k, l) → (l, −k, h)        T = [[0,0,1],[0,−1,0],[1,0,0]],   T² = I
```

that lands almost on the same detector pixel. Up to |g| = 1 Å⁻¹ the two indexings differ by at most 0.5 px (mean 0.16 px), so **geometry alone cannot decide**. Their intensities do differ: in X-ray data the correlation between I(h,k,l) and I(l,−k,h) is only 0.36 (Pearson). ReIndexED decides the indexing frame by frame from intensity profiles, then merges and validates.

**Data:** serial ED of aspirin, 664 frames (about half usable), JEOL JEM-F200 at 200 kV (λ = 0.02508 Å), precession semi-angle 1°, 512 × 512 counting detector, 0.00583 Å⁻¹/pixel.

**Output required:** an hkl list with intensities, indexed using only the unit-cell metric (no atomic positions, no space-group information), plus a runnable package with instructions.

## Architecture

![ReIndexED data flow](docs/architecture.svg)

Solid boxes were tested in the prototype on real frames; dashed boxes are planned. The green layer makes the A/B decision.

| Module | Layer | What it does | Status |
|---|---|---|---|
| `quality.py` | Quality Gate | drops empty or saturated frames (spot count, background) | tested |
| `index.py` | Geometric Indexing | spot pairs + TRIAD + least-squares refinement with a precession excitation penalty | tested |
| `pseudosym.py` | Pseudo-Symmetry Detector | finds integer M with MᵀGM ≈ G from the cell metric alone, so T is derived, not hard-coded | planned |
| `signal.py` | Signal Enhancement | integration at predicted positions, Poisson ML profile fitting, radial background, global self-calibration | planned |
| `ambiguity.py` | Ambiguity Resolution | EM over A/B per frame against a leave-one-out merge; cosine + rank correlation | cosine tested |
| `merge.py` | Physics-aware Merging | Lorentz/precession correction, robust per-frame scaling, dynamical-frame flags | planned |
| `validity.py` | Validity Layer | CC½, bootstrap of each A/B decision, chance-corrected reliability flags, theta completeness | planned |
| `agent.py` | Claude Agent | reads the quality report, re-runs weak frames, drafts the per-frame report; Valency MCP for citations | planned |
| `cli.py` | Output | one command from frames to a SHELX HKLF 4 file + per-frame report | planned |

### Hardware sensitivity: same microscope, more signal

`signal.py` squeezes more information out of the existing detector, without new hardware:

- **Poisson ML spot fitting** matched to the electron-counting detector, so weak spots get honest σ.
- **Integration at predicted positions** recovers reflections below the detection threshold.
- **Global self-calibration** of beam centre, camera length (≈ 1 % scale error today) and distortion, refined over all frames.
- **Radial background model** (diffuse scattering + direct beam) instead of a local median.
- **Precession-aware excitation model** (1° semi-angle) for partial intensities.
- **Acquisition feedback:** the report flags dynamical frames near zone axes and suggests settings for the next run.

## Prototype results

Feasibility test on 4 sample frames. Cosine and Spearman compare measured intensities with X-ray intensities from a reference CIF, **used only to validate the prototype**; the method itself compares each frame with the merge of the other frames.

| Frame | Spots indexed | rms (px) | Δrms A vs B (px) | Cosine A / B | Spearman A / B | Decision |
|---|---|---|---|---|---|---|
| …321717 | 46 / 51 | 0.98 | 0.005 | 0.71 / 0.29 | 0.08 / 0.32 | A, low confidence (methods disagree, near zone axis) |
| …353651 | 29 / 33 | 1.01 | 0.033 | 0.41 / 0.90 | 0.62 / 0.86 | B |
| …359687 | – | – | – | – | – | empty, rejected by Quality Gate |
| …364783 | 22 / 26 | 1.04 | 0.031 | 0.84 / 0.69 | 0.78 / 0.40 | A |
| …370693 | 27 / 45 | 0.73 | 0.005 | 0.40 / 0.07 | 0.72 / −0.08 | A |

Other findings that shape the design:

- Indexing beats chance clearly: chance-corrected scores of 0.94 and 0.65 on two frames against random orientations.
- Two frames share only 0–2 reflections, so each frame is compared with the merged rest (leave-one-out), not pairwise.
- The Ramanujan theta factorisation extends exactly to monoclinic (matches brute force to 1e-16), but A and B give identical powder lines, so it is blind to the ambiguity. It is used only for completeness checks.
- Indexing takes about 50 s per frame (≈ 9 h for 664 frames): the search must be bounded and run in parallel.

## Install

```bash
pip install -e .
```

Optional extras: `pip install -e ".[agent]"` for the Claude agent, `pip install -e ".[dev]"` for tests.

## Usage (planned interface)

```bash
reindexed run data/frames --cell 11.429 6.597 11.395 95.750 -o aspirin.hkl --report report/
```

## Repository layout

```
src/reindexed/   package, one module per layer
docs/            architecture diagram and notes
data/            local data only, not committed (see data/README.md)
tests/           tests
```

## Rules we follow

- Only the unit-cell metric enters the method. No atomic positions, no space-group symmetry.
- Reference structures are used only to validate, never inside the pipeline.
- Everything is open source under the MIT License.

## Open questions for the organisers

1. May we merge with Laue 2/m symmetry, or only Friedel pairs?
2. What is the detector exposure time per frame?
3. Is comparing intensities across frames allowed for the indexing decision?
4. May we reuse code from an earlier project of ours (Spectral Identifier)?

## Team

- **Wilmer Gaspar Espinoza**: indexing, signal enhancement, ambiguity core.
- **Adewunmi Olaniyi**: packaging, CLI, Claude agent + Valency, README, summary and video.

Deadline: Thursday Dec 17, 2026, 11:59 PM EST (2-min video, 1–2 page summary, code).

## Credits

Cosine scoring, chance-corrected reliability flags and the Ramanujan theta module are adapted from [spectral-identifier-v1](https://github.com/WilmerGaspar/spectral-identifier-v1) (MIT License, © 2026 Wilmer Gaspar Espinoza Castillo, Adewunmi Olaniyi, Pushpender Kumar, Eugenio Bustamante).
