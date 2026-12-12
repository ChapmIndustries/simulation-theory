"""Tie-source comparison (experiments/fhp_tie_source.py): pipeline checks on a tiny box."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_green_kubo as gk  # noqa: E402
import fhp_tie_source as ts  # noqa: E402

from simtheory import fast  # noqa: E402

needs_cc = pytest.mark.skipif(shutil.which("cc") is None and shutil.which("gcc") is None, reason="no C compiler")


def test_ledger_stress_series_follows_the_hashed_engine() -> None:
    seed = (3).to_bytes(32, "little")
    cells = gk.equilibrium(seed, 12)
    s, last = ts.ledger_stress_series(cells, seed, 5, 6)
    ref = cells
    for t in range(6):
        n = [int(((ref >> i) & 1).sum()) for i in range(6)]
        assert tuple(s[t]) == (n[1] + n[4] - n[2] - n[5], 2 * (n[0] + n[3]) - n[1] - n[2] - n[4] - n[5])
        ref, _ = fast.step(ref, fast.tie_bits(seed, 5 + t, 12, 12))  # the full, non-lazy hash
    assert np.array_equal(ref, last) and s.shape == (7, 2)


@needs_cc
def test_stress_tables_match_the_kernel() -> None:
    cells = gk.equilibrium((4).to_bytes(32, "little"), 12)
    assert tuple(gk.stress_series(cells, 1, 0)[0]) == (ts.S1TAB[cells].sum(), ts.S2TAB[cells].sum())


@needs_cc
@pytest.mark.parametrize("arm", ["B", "P"])
def test_run_gives_a_normalised_kernel(arm: str) -> None:
    r = ts.run((arm, 1, 16, 50, 3000))
    assert len(r["c"]) == ts.MAXLAG + 1 and 0.2 < r["c"][0] < 0.3


def test_boltzmann_transient_value_and_job_list() -> None:
    assert ts.X_BOLTZMANN == pytest.approx(0.037674, abs=2e-6)
    assert len(ts.all_jobs()) == 64
    with pytest.raises(ValueError):
        ts.analyse([])
