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
@pytest.mark.parametrize("shape", [(12, 12), (9, 14), (3, 5), (16, 3)])
def test_c_ledger_kernel_matches_the_hashed_engine_bit_for_bit(shape: tuple[int, int]) -> None:
    seed = bytes(range(32))
    cells = np.random.default_rng(shape[0]).integers(0, 64, shape, dtype=np.uint8)
    ref = cells
    for t in range(30):
        ref, _ = fast.step(ref, fast.tie_bits(seed, 2 ** 40 + t, shape[1], shape[0]))
    assert np.array_equal(ts.c_ledger(cells, seed, 2 ** 40, 30, "state"), ref)
    s_py, _ = ts.ledger_stress_series(cells, seed, 5, 20)
    assert np.array_equal(ts.c_ledger(cells, seed, 5, 20, "stress"), s_py)


@needs_cc
@pytest.mark.parametrize("args", [["2", "8", "00" * 32, "0", "1", "state"], ["8", "8", "zz" * 32, "0", "1", "state"],
                                  ["8", "8", "00" * 32, "0", "1", "mode"], ["8", "8", "00" * 31, "0", "1", "state"],
                                  ["8", "8", "00" * 32, "-1", "1", "state"]])
def test_c_ledger_kernel_rejects_bad_arguments(args: list[str]) -> None:
    import subprocess
    res = subprocess.run([str(ts.ledger_kernel()), *args], input=bytes(64), capture_output=True)
    assert res.returncode == 2 and res.stdout == b""


@needs_cc
def test_c_ledger_kernel_rejects_bad_input() -> None:
    import subprocess
    good = ["8", "8", "00" * 32, "0", "1", "state"]
    for data in (bytes(63), bytes(65), bytes([64]) + bytes(63)):
        assert subprocess.run([str(ts.ledger_kernel()), *good], input=data, capture_output=True).returncode == 2


@needs_cc
@pytest.mark.parametrize("arm", ["B", "C", "P"])
def test_run_gives_a_normalised_kernel(arm: str) -> None:
    r = ts.run((arm, 1, 16, 50, 3000))
    assert len(r["c"]) == ts.MAXLAG + 1 and 0.2 < r["c"][0] < 0.3


def test_boltzmann_transient_value_and_job_list() -> None:
    assert ts.X_BOLTZMANN == pytest.approx(0.037674, abs=2e-6)
    assert len(ts.all_jobs()) == 64 and len(ts.all_jobs(True)) == 64
    assert {j[0] for j in ts.all_jobs(True)} == {"C", "P"} and not set(ts.SEEDS) & set(ts.R_SEEDS)
    with pytest.raises(ValueError):
        ts.analyse([])
    with pytest.raises(ValueError):
        ts.analyse([], True)


def test_analysis_runs_on_synthetic_records_and_pools() -> None:
    rng = np.random.default_rng(0)
    base = 0.25 * 0.68 ** np.arange(65)

    def rows(replication: bool, shift: float) -> list[dict]:
        return [{"arm": j[0], "seed": j[1], "L": j[2], "T": j[4],
                 "c": (base + (shift if j[0] != "P" else 0.0) / 65 + rng.normal(0, 1e-5, 65)).tolist()}
                for j in ts.all_jobs(replication)]

    first, second = rows(False, 0.0), rows(True, 0.02)
    assert any("E1" in x and "SAME" in x for x in ts.analyse(first))
    out = ts.analyse(second, True)
    assert any(x.startswith("R-E1") and "DIFFERENT" in x for x in out)
    d = ts.differences(second, True)["nu64"]
    assert d[0] == pytest.approx(0.02, abs=1e-4)
    assert len(ts.pooled(first, second)) == 2
