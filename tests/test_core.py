import numpy as np
import pytest

from reindexed import ambiguity, merge, pseudosym, validity
from reindexed.config import Cell, Experiment
from reindexed.signal import IntensityTable

CELL, EXP = Cell(), Experiment()
T = np.array([[0, 0, 1], [0, -1, 0], [1, 0, 0]])


def test_pseudosym_finds_T_from_metric_only():
    ops = pseudosym.detect(CELL, exp=EXP)
    assert len(ops) == 1
    P = ops[0].matrix
    assert round(np.linalg.det(P)) == 1
    group = pseudosym.metric_symmetry(CELL)
    assert len(group) == 4                                     # 2/m lattice holohedry
    same = pseudosym.canonical(np.array([[1, 2, 3]]) @ P.T, group) == \
        pseudosym.canonical(np.array([[1, 2, 3]]) @ T.T, group)
    assert same.all()
    assert ops[0].distortion < 0.01 and ops[0].max_shift_px < 1.0


def test_T_is_an_involution_and_nearly_preserves_the_metric():
    assert (T @ T == np.eye(3, dtype=int)).all()
    G = CELL.reciprocal_metric
    assert np.linalg.norm(T.T @ G @ T - G) / np.linalg.norm(G) < 0.005


def test_no_pseudo_symmetry_for_a_generic_cell():
    assert pseudosym.detect(Cell(10.0, 7.0, 13.0, 90, 101.0, 90)) == []


def test_canonical_keys_round_trip():
    H = np.array([[1, -2, 3], [-1, 2, -3], [3, 2, 1], [0, 0, 5]])
    group = pseudosym.metric_symmetry(CELL)
    k = pseudosym.canonical(H, group)
    assert k[0] == k[1]                         # Friedel mates share a key
    assert (pseudosym.decode(pseudosym.encode(H)) == H).all()


def test_theta_series_matches_enumeration():
    r = validity.theta_check(CELL, 1.0)
    assert abs(r["relative_deficit"]) < 1e-6


def test_lorentz_precession_factor():
    g = np.array([0.1, 0.5, 1.0])
    L = merge.lorentz_precession(g, EXP)
    R0 = EXP.r0
    assert np.allclose(L, g * np.sqrt(1 - (g / (2 * R0)) ** 2))
    assert (np.diff(L) > 0).all()


def test_hklf4_format(tmp_path):
    m = merge.Merged(np.array([[1, 0, 0], [-2, 1, 3]]), np.array([123.4, 5000.0]),
                     np.array([2.0, 10.0]), np.array([2, 3]), np.array([0.1, 0.4]), {})
    f = merge.write_hklf4(tmp_path / "x.hkl", m)
    lines = (tmp_path / "x.hkl").read_text().splitlines()
    assert all(len(line) == 28 for line in lines)
    assert lines[-1].split() == ["0", "0", "0", "0.00", "0.00"]
    assert lines[0][:12] == "  -2   1   3"
    assert abs(float(lines[0][12:20]) - 9999.0) < 0.01
    assert abs(f - 9999.0 / 5000.0) < 1e-9


def _synthetic_tables(n_frames, n_refl, pair_corr, noise, seed):
    """Frames indexed at random as h or T h; intensities depend on the true h only."""
    rng = np.random.default_rng(seed)
    H, G = CELL.hkl_table(1.2)
    g = np.linalg.norm(G, axis=1)
    group = pseudosym.metric_symmetry(CELL)
    keys = pseudosym.canonical(H, group)
    uk, inv = np.unique(keys, return_inverse=True)
    invT = np.searchsorted(uk, pseudosym.canonical(H @ T.T, group))
    base = rng.exponential(1.0, len(uk))
    F = base.copy()
    pair = np.full(len(uk), -1)
    pair[inv] = invT
    for i in range(len(uk)):
        if pair[i] > i:
            F[pair[i]] = pair_corr * base[i] + (1 - pair_corr) * base[pair[i]]
    F = F[inv] * np.exp(-1.5 * g ** 2)            # resolution falloff, as in real data
    tabs, truth = [], []
    for f in range(n_frames):
        idx = rng.choice(len(H), n_refl, replace=False)
        I = F[idx] * np.exp(rng.normal(0, 0.3)) * np.exp(rng.normal(0, noise, n_refl))
        flip = bool(rng.random() < 0.5)
        hkl = H[idx] @ T.T if flip else H[idx]
        z = np.zeros(n_refl)
        tabs.append(IntensityTable(f"f{f}", hkl, I, 0.05 * I + 0.01, z, z, g[idx], z, np.ones(n_refl, bool)))
        truth.append(flip)
    return tabs, np.array(truth), group


@pytest.mark.parametrize("n_frames,n_refl,noise,min_acc", [(120, 60, 0.3, 0.97), (150, 40, 0.5, 0.9)])
def test_ambiguity_resolution_on_synthetic_frames(n_frames, n_refl, noise, min_acc):
    tabs, truth, group = _synthetic_tables(n_frames, n_refl, 0.36, noise, seed=n_refl)
    dec, info = ambiguity.resolve(tabs, T, group, n_boot=30)
    got = np.array([d.flip for d in dec])
    consistency = max((got == truth).mean(), (got != truth).mean())
    assert consistency >= min_acc
    stable = np.array([d.stability >= 0.8 for d in dec])
    agree = (got == truth) if (got == truth).mean() > 0.5 else (got != truth)
    assert agree[stable].mean() >= 0.97                     # stable decisions are right


def test_frame_flags():
    d = ambiguity.Decision("f", False, 1.0, 0.6, 0.5, 10, 0.3, 0.2, 0.5, 0.4, 0.1, 0.3)
    flags = validity.frame_flags({"chance_corrected": 0.1, "zone_angle_deg": 1.0}, d)
    assert set(flags) == {"weak-indexing", "zone-axis-dynamical", "unstable-AB", "low-margin-AB",
                          "small-overlap", "rank-disagrees"}
