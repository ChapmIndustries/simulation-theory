"""experiments/c/fhp_modes.c against the bit-packed kernel (state, bit for bit) and the NumPy reference (mode
amplitudes, series, correlation sums). Short runs on unregistered seeds."""

import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_green_kubo as gk  # noqa: E402
from simtheory import fhp_tail_box as tb
import fhp_tail_fourpoint as fp  # noqa: E402
import fhp_tail_measured as fm  # noqa: E402

from simtheory import fast  # noqa: E402

L, T, KCUT = 64, 40, 0.3


def _start(seed_i: int = 99164) -> tuple[np.ndarray, int]:
    seed = seed_i.to_bytes(32, "little")
    cells = tb.evolve(tb.equilibrium_zero(seed, L), gk.key_for(seed, "burn"), 200)
    return cells, gk.key_for(seed, "meas4")


def _dump(cells: np.ndarray, key: int, ticks: int) -> tuple[np.ndarray, np.ndarray]:
    o, n = fp.run_kernel(cells, key, ticks, "dump", maxlag=0, stride=1, kcut=KCUT)
    a = o.reshape(ticks + 1, 10 * n + 7)
    return (a[:, 0:10 * n:2] + 1j * a[:, 1:10 * n:2]).reshape(ticks + 1, 5, n), a[:, 10 * n:]


def test_amplitudes_and_series_equal_the_numpy_reference_and_the_state_equals_the_kernel():
    cells, key = _start()
    x, s = _dump(cells, key, T)
    rows, cols, _ = fm.half_plane(L, KCUT)
    sig = [fm.sigma(L, 0), fm.sigma(L, 1)]
    c = cells.copy()
    for t in range(T + 1):
        f = fm.fields(c, sig[t & 1], rows, cols).astype(complex)
        assert abs(f - x[t]).max() <= 2e-6 * abs(f).max()
        ref = [float(fm.T_J[0][c].sum(dtype=float)) / fp.J_SCALE[0], float(fm.T_J[1][c].sum(dtype=float)) / fp.J_SCALE[1],
               float((x[t, 0] * x[t, 1].conj()).real.sum()), float(((abs(x[t, 0]) ** 2 - abs(x[t, 1]) ** 2) / 2).sum())]
        ref += [float((abs(x[t, 2 + a]) ** 2 - L * L * fm.CHI_S).sum()) for a in range(3)]
        assert s[t] == pytest.approx(ref, rel=1e-6, abs=1e-3)
        if t < T:
            c, _ = fast.step(c, tb.word_bits(key, t, L, L))
    # the dynamics are the bit-packed kernel's: same counts at the end as its state after T ticks
    o, n = fp.run_kernel(cells, key, T, "corr", maxlag=8, stride=3, kcut=KCUT)
    r = fp.unpack(o, n, 8)
    end = tb.evolve(cells, key, T)
    assert np.array_equal(c, end)
    assert [int(v) for v in r["final"]] == [int(((end >> i) & 1).sum()) for i in range(6)]
    assert fp.conserved(r["final"], L)
    assert not fp.conserved(r["final"] + np.array([1, 0, 0, 0, 0, 0]), L)


def test_correlation_sums_equal_direct_sums():
    cells, key = _start(99165)
    ticks, maxlag, stride = 300, 24, 4
    x, s = _dump(cells, key, ticks)
    o, n = fp.run_kernel(cells, key, ticks, "corr", maxlag=maxlag, stride=stride, kcut=KCUT)
    r = fp.unpack(o, n, maxlag)
    assert r["ssum"] == pytest.approx(s.sum(axis=0), rel=1e-12)
    for lag in (0, 1, 7, maxlag):
        ref = np.einsum("ti,tj->ij", s[lag:], s[:ticks + 1 - lag])          # i later, j earlier
        assert r["acc"][:, :, lag] == pytest.approx(ref, rel=1e-10, abs=1e-9 * abs(ref).max())
        ts = np.arange(0, ticks + 1, stride)
        ts = ts[ts >= lag]
        assert r["gcount"][lag] == len(ts)
        for p, (a, b) in enumerate(fm.PAIRS7):
            ref = (x[ts, a] * x[ts - lag, b].conj()).sum(axis=0)
            assert abs(r["g"][p, :, lag] - ref).max() <= 1e-6 * abs(ref).max()


def test_bad_arguments_are_refused():
    cells, key = _start()
    with pytest.raises(subprocess.CalledProcessError):
        fp.run_kernel(cells, key, 5, "corr", maxlag=8)          # T < MAXLAG
    with pytest.raises(subprocess.CalledProcessError):
        fp.run_kernel(cells[:, :32], key, 5, "dump", maxlag=0)   # width not a multiple of 64
