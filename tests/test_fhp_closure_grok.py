"""Killer tests for the shared FHP closure library (src/simtheory/fhp_closure.py).

Written by Grok (brief IB, 2026-12-22), re-indented and checked by Claude.
Each test passes on the unchanged module. Mutants that swap the shear factors,
change the Student multiplier, shift the excess lag window, skip the
conservation gate, or drop the owner-PID guard on the kernel build each make
one of these tests fail.
"""
from __future__ import annotations

import inspect
from unittest.mock import patch

import numpy as np
import pytest

import simtheory.fhp_closure as fc


def test_kernels_factors_not_swapped() -> None:
    """3/16 belongs to the first (xy) sum, 1/16 to the second (normal)."""
    sums = np.array([[1600.0, 800.0], [400.0, 200.0]])
    ticks, sites, d = 15, 64, 0.25
    got = fc.kernels_from_sums(sums, ticks, sites, d)
    pairs = ticks + 1 - np.arange(sums.shape[1])
    chi = 3 * d * (1 - d)
    expected = np.stack([3 / 16 * sums[0] / pairs, 1 / 16 * sums[1] / pairs]) / (sites * chi)
    np.testing.assert_allclose(got, expected, rtol=1e-12)
    swapped = np.stack([1 / 16 * sums[0] / pairs, 3 / 16 * sums[1] / pairs]) / (sites * chi)
    assert not np.allclose(got, swapped)


def test_student_factor_exactly_2_25() -> None:
    """Half-width uses the preregistered Student factor 2.25, not 2.0 or 1.96."""
    n, lag = 8, 64
    rng = np.random.default_rng(42)
    raw = 0.25 + 0.01 * rng.standard_normal((n, 2, lag + 1))
    rows = [(i, 100_000, raw[i]) for i in range(n)]
    ids = tuple(range(n))
    report = fc.joint_report(rows, False, ids, 100_000, 0.25, np.zeros(2), np.full(2, 1.0), "TEST/")
    errors = fc.excess(raw.mean(axis=1), 0.25)
    spread = errors.std(axis=0, ddof=1) / np.sqrt(n)
    np.testing.assert_allclose(report["half"], 2.25 * spread, rtol=1e-12)
    assert not np.allclose(report["half"], 2.0 * spread)


def test_excess_lag_window_not_off_by_one() -> None:
    """Cumulative excess starts after the first return (lag 3) and samples at 16 and 64."""
    c = np.linspace(0.25, 0.20, 65)
    got = fc.excess(c, 0.25)
    departures = (c - fc.boltzmann(0.25, 64))[3:].cumsum()
    np.testing.assert_allclose(got, departures[[13, 61]], rtol=1e-12)
    assert not np.allclose(got, departures[[12, 60]])
    assert not np.allclose(got, departures[[11, 59]])


def test_measure_conservation_gate_raises() -> None:
    """measure must raise on a conservation failure; a skipped gate lets bad data through."""
    lag = 4
    n = 2 * (lag + 1)
    fake = np.zeros(n + 8, dtype=np.int64)
    fake[n + 2:] = 1
    with patch.object(fc, "acf_sums", return_value=(fake[:n].reshape(2, lag + 1), fake[n:n + 2], fake[n + 2:])):
        with pytest.raises(RuntimeError, match="conservation failure"):
            fc.measure(b"test-conservation", 10, lag, 0.25, 4)


def test_kernel_build_has_owner_pid_guard() -> None:
    """The atexit handler must delete the binary only from the process that built it."""
    src = inspect.getsource(fc._kernel.__wrapped__)
    assert "os.getpid() == owner" in src
    assert "atexit.register" in src
