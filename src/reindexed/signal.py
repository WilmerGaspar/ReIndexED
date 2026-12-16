"""Signal Enhancement: more signal from the same detector.

- integration at predicted positions (also below the detection threshold)
- Poisson maximum-likelihood profile fitting for the counting detector
- radial background model (diffuse scattering + direct beam)
- global self-calibration of beam centre, camera length and distortion
- precession-aware excitation model for partial intensities

In:  frame, Indexing, Experiment
Out: table of (hkl, I, sigma, partiality, flags)
"""


def integrate(frame, indexing, experiment):
    raise NotImplementedError


def self_calibrate(frames, indexings, experiment):
    raise NotImplementedError
