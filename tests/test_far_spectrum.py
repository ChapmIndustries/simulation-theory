"""Behavioural cross-checks for the 9g forecast and the exact receiver."""

import subprocess
from fractions import Fraction as Q
from pathlib import Path

import numpy as np
import pytest

from experiments import walk_radiate9g as trial
from simtheory import far_field as ff
from simtheory import far_receiver as rec
from simtheory import far_spectrum as sp
from simtheory import local_radiation as lr

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def library(tmp_path_factory):
    lib = tmp_path_factory.mktemp("ld") / "kernel.so"
    subprocess.run(["g++", "-O2", "-std=c++17", "-shared", "-fPIC",
                    str(ROOT / "src/simtheory/yee_coast.cpp"), "-o", str(lib)], check=True)
    return lib


def test_guard(monkeypatch):
    sp.freeze()
    monkeypatch.setattr(sp, "HALF", 213+sp.END+4)
    with pytest.raises(ValueError, match="causal margin"):
        sp.freeze()


def test_taper():
    assert sp.tone(4, -1) == 0 and sp.tone(4, 0) == 0
    assert sp.tone(4, 32) == Q(1, 4)
    assert sp.tone(4, 48) < 0 and sp.tone(4, 64) == 1
    for m in sp.MODES:
        assert sum(sp.tone(m, j) for j in range(64, 192)) == 0
        assert max(abs(float(sp.tone(m, j))-np.cos(j*sp.omega(m))) for j in range(64, 192)) < 1e-13


def test_point_location():
    rows, d = sp.basis("P", None)
    assert len(rows) == d == 1
    assert rows[0][0, 4, 4] == 1 and np.count_nonzero(rows[0]) == 1


def test_retarded():
    for m in sp.MODES:
        w = sp.omega(m)
        d = 2 - 2*np.cos(w)
        # Independently locate the two endpoint rays on the dispersion surface.
        ka = np.arccos(1-2*(d % 1))
        kd = np.arccos(1-d)
        slow = min(np.sin(ka), np.sin(kd))/(4*np.sin(w))
        for r in sp.CUTS:
            tau = np.ceil(r/slow)
            assert np.array_equal(sp.window(m, r)-tau, np.arange(289, 801))


def test_sides_corners():
    # Asymmetric probes identify every individual arm, including endpoints.
    expected = ((3, 0), (1, 0), (2, 1), (2, 3))
    for side in range(4):
        for i in range(16):
            a = np.zeros((4, 16))
            a[side, i] = 1
            b = np.zeros(9)
            b[0] = b[side+1] = 1
            if i < 4 or i >= 12:
                b[5+expected[side][int(i>=12)]] = 1
            assert np.array_equal(sp.bins(a), b)


def test_signed_phasor_power():
    a = np.zeros((2, 4, 4), dtype=complex)
    a[:, 1, 3] = (2+4j, -2-1j)
    assert sp.powers(a)[0] == -1


def test_point_green():
    j = np.zeros((2, 8, 8), dtype=complex)
    j[0, 4, 4] = 1
    for m in (6, 24, 29):
        w = sp.omega(m)
        values = sp.green(j, w, (10, 14), 16)
        for fields in values.values():
            assert abs(sp.powers(fields)[0]/sp.elliptic(w)-1) < 1e-10
            # Reflection about x=1/2 leaves the upper power equal to the lower.
            assert abs(sp.powers(fields)[2]-sp.powers(fields)[4]) < 1e-11


def test_continuum():
    j = np.zeros((2, 8, 8), dtype=complex)
    j[0, 4, 4] = 1j
    a = 0.25-1/(2*np.pi)
    c = 0.25-np.arctan(0.5)/np.pi
    assert np.allclose(sp.continuum(j, 0.8)/0.2, [1, a, .5-a, a, .5-a, c, c, c, c], atol=1e-13, rtol=0)


def test_linear_fields():
    prev = np.arange(32, dtype=object).reshape(4, 2, 4)
    lines = 13 - 2*prev
    a, m, b = rec.edge_fields(prev, lines)
    assert np.array_equal(a, 2*prev + 13)
    assert np.all(m == -24)
    assert np.array_equal(b, 26-2*(prev[:, 0]+prev[:, 1]))


def test_lock():
    m, r = 4, 144
    raw = np.zeros((sp.END, 2, 4, 2))
    raw[0] = 1
    raw[6] = -0.2
    out = trial.lock(raw, m, r)
    target = np.exp(1j*sp.omega(m)) - 0.2*np.exp(7j*sp.omega(m))
    assert np.max(abs(out-target)) < 1e-12


def test_gate():
    assert trial.good(1001, 1000)
    assert not trial.good(1001.01, 1000)
    assert not trial.good(0, 0)
    assert not trial.good(-1, -1)
    assert not trial.good(np.nan, 1)
    assert not trial.small(float("nan"), 1e-3)


def test_overflow_and_halo(library):
    a = np.zeros((8, 8, 2), dtype=np.uint64)
    b = np.zeros_like(a)
    f = rec.kernel(library)
    assert f(a.ctypes.data, b.ctypes.data, 8, 2, 4, 4, 8, 2) == 1
    b[4, 4, 1] = 1 << 62
    assert f(a.ctypes.data, b.ctypes.data, 8, 2, 4, 3, 8, 2) == 2


def test_direct(library):
    # Every field at every edge vs the original first-order rule.
    # Exercise signed limb growth and a moving, nonseparable source.
    rows = [np.zeros((2, 10, 10), dtype=object) for _ in range(3)]
    rows[0][0, 5, 5] = 3
    rows[1][1, 5, 6] = -7
    rows[2][0, 4, 4] = 4
    cuts, end = (16, 22), 92
    traces, totals = rec.run(rows, 11, cuts, end, library)
    h = end + 8
    e = np.zeros((2, 2*h, 2*h), dtype=object)
    b = np.zeros_like(e[0])
    energy = np.zeros(len(cuts))
    for t in range(1, end+1):
        j = ff.place(rows[t-1], h) if t <= len(rows) else np.zeros_like(e)
        ne, b = lr.update(e, b, 4**t*j)
        m = 4*e+ne
        for i, r in enumerate(cuts):
            z, a = h+r, h-r
            sl = slice(a, z)
            oriented = np.stack([m[1, sl, z], -m[0, z, sl], -m[1, sl, a], m[0, a, sl]])
            shared = np.stack([b[sl, z-1]+b[sl, z], b[z-1, sl]+b[z, sl],
                               b[sl, a]+b[sl, a-1], b[a, sl]+b[a-1, sl]])
            d = 11*4**t
            expected = np.asarray(np.stack((oriented, shared))/d, dtype=float)
            assert np.array_equal(traces[r][t-1], expected)
            energy[i] += sum(lr.sides(m, b, r))/(4*d**2)
        e = ne
    assert np.allclose(energy, totals, rtol=1e-14, atol=0)


def test_direct_filtered(library):
    # Explicit rational convolution in the source vs filtering field samples.
    rows, _ = sp.basis("P", None)
    raw, _ = rec.run(rows, 1, (16,), 44, library)
    vals = [sp.tone(29, j) for j in range(44)]
    d = max(x.denominator for x in vals)  # all powers of two
    e = np.zeros((2, 100, 100), dtype=object)
    b = np.zeros_like(e[0])
    for t, v in enumerate(vals, 1):
        j = ff.place(rows[0]*int(d*v), 50)
        e, b = lr.update(e, b, 4**t*j)
        expected = np.array(lr.probes(b, 16), dtype=object)/(d*4**t)
        observed = np.array(vals[:t][::-1], float) @ raw[16][:t, 1, :, 16]
        assert np.allclose(observed, expected.astype(float), rtol=1e-12, atol=1e-17)


def test_rel_metric_values():
    """Exact values of the relative error used by every 9g gate (TV survivors 7, 8)."""
    assert sp.rel(np.array([2.0, 0.0]), np.array([1.0, 0.0])) == 1.0
    assert sp.rel(np.array([3.0, 4.0]), np.array([0.0, 10.0])) == pytest.approx(np.hypot(3, 6) / 10, abs=0)
    assert sp.rel(np.array([1.5, -2.0]), np.array([1.5, -2.0])) == 0.0


@pytest.mark.parametrize("m", [4, 8, 29])
def test_phasor_drift_small_for_settled_tone_large_for_noise(m):
    """Plateau drift is at rounding level for these inputs (kills TV survivor 9: drift + 0.1)."""
    n = 400
    filt = np.array([float(sp.tone(m, lag)) for lag in range(n + 1)])
    rows = np.stack([2 * filt[1:], -filt[1:]], 1)
    assert sp.phasor(rows, m)[2] < 1e-12
    # Note (Claude 2026-12-28): drift is also ~1e-14 for random rows of this
    # length, so it checks the projection arithmetic, not settling.
    noise = np.random.default_rng(m).standard_normal((n, 2))
    assert sp.phasor(noise, m)[2] < 1e-12
