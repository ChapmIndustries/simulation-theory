"""Grok's CF-v1 checks (brief HB, 2026-12-22), adapted by Claude to the shared closure library.

Grok's original four tests targeted the pre-refactor experiment modules (FunctionType rebinding of
fhp_triplet_closure.excess); the same four properties are checked here against simtheory.fhp_closure.
Original file and SHA in handoff/raw/RAW_HB_Grok_2026-12-22.md.
"""
import os
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_density as g  # noqa: E402
import fhp_triplet_closure as fa  # noqa: E402

from simtheory import fhp_closure as fc  # noqa: E402


def test_density_scale_is_twelve_sevenths():
    d = 0.125
    assert abs((9 / 16) / (3 * d * (1 - d)) - 12 / 7) < 1e-12
    sums = np.array([[160, 80, 48], [64, 32, 16]], dtype=np.int64)
    ratio = fc.kernels_from_sums(sums, 10, 7, d) / fc.kernels_from_sums(sums, 10, 7, 0.25)
    assert np.allclose(ratio, 12 / 7, rtol=1e-14)
    assert abs(g.model(d).prediction(4, 0)[0] - 0.25) < 1e-12


def test_vertex_and_boltzmann_depend_on_density():
    assert not np.allclose(g.model(0.125).vertex(), g.model(0.25).vertex(), atol=1e-8)
    b = g.model(0.125).boltzmann()
    assert abs(4 * b[1] - 3067 / 4096) < 1e-12
    assert abs(0.25 / (1 - 4 * b[1]) - 0.125 - 0.870140913508260) < 1e-12


def test_targets_margins_and_boltzmann_excess():
    assert np.allclose(g.TARGET, [0.062646073829441, 0.205567180148864])
    assert np.allclose(g.MARGIN, [0.0025, 0.0075])
    assert not np.allclose(g.TARGET, fa.TARGET)
    assert np.max(np.abs(fc.excess(g.model(0.125).boltzmann(), 0.125))) < 1e-12


def test_seed_domain():
    assert g.seed(42) == b"CF-v1/0042"
    assert len({fc.run_key(g.seed(i)) for i in (0, 1, 9000)}) == 3


def _exists(path):
    return os.path.exists(path)


def test_kernel_survives_forked_workers():
    """Python 3.13 runs atexit handlers in forked pool workers; they must not delete the parent's binary."""
    exe = fc._kernel()
    with Pool(2) as pool:
        assert pool.map(_exists, [exe] * 4, chunksize=1) == [True] * 4
    assert exe.exists()
