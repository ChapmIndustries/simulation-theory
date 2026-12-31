"""The shared helpers moved out of experiment scripts (simtheory.fhp_obs, simtheory.pos_bench) behave as before."""

import hashlib
from pathlib import Path

import numpy as np
import pytest

from simtheory import fhp_green_kubo as gk
from simtheory import fhp_obs as F
from simtheory import fhp_poiseuille as flow
from simtheory import ledger
from simtheory import pos_bench as B
from simtheory import pos_procs as workers
from simtheory.contracts import lattice_gas as lg


def test_fhp_geometry_and_seeding():
    assert F.D == 0.25 and len(F.CVEC) == len(lg.OFFSETS) == 6
    assert abs(sum(cx for cx, _ in F.CVEC)) < 1e-12 and abs(sum(cy for _, cy in F.CVEC)) < 1e-12
    for direction in F.DIRS:
        s = F.s_field(8, direction)
        assert s.shape == (8, 8) and s.min() == 0 and s.max() == 7
    a = F.rng_for(b"seed", 64, "q", "init").integers(0, 2**32, 4)
    b = F.rng_for(b"seed", 64, "q", "init").integers(0, 2**32, 4)
    c = F.rng_for(b"seed", 64, "r", "init").integers(0, 2**32, 4)
    assert (a == b).all() and not (a == c).all()
    h = hashlib.blake2b(b"seed" + (64).to_bytes(4, "little") + b"q" + b"init", digest_size=16,
                        person=b"st-sound-init").digest()
    expected = np.random.Generator(np.random.PCG64(int.from_bytes(h, "little"))).integers(0, 2**32, 4)
    assert (a == expected).all()  # the registered seed derivation is unchanged


def test_fhp_sample_density_and_run():
    rng = F.rng_for(b"s", 16, "q", "t")
    cells = F.sample(rng, [np.full((16, 16), F.D)] * 6)
    assert cells.dtype == np.uint8 and int(cells.max()) < 64
    total = int(F.density(cells).sum())
    out = F.run(bytes(32), cells, 3, lambda c: int(F.density(c).sum()))
    assert out == [total] * 4  # FHP-I conserves particles


def test_pos_bench_statistics():
    lo, hi = B.wilson(5, 100)
    assert 0 < lo < 0.05 < hi < 0.12
    m, a, b = B.mean_ci([1, 2, 3, 4])
    assert m == 2.5 and a < m < b
    assert B.row_pass(1.0, 0.5, 1.5) and not B.row_pass(2.0, 0.5, 1.5)
    assert B.row_pass(1.0, 0.5, 1.5, sign=1) and not B.row_pass(1.0, -0.5, 1.5, sign=1)
    assert B.row_pass(-1.0, -1.5, -0.5, sign=-1) and not B.row_pass(-1.0, -1.5, 0.5, sign=-1)


def test_pos_bench_world():
    bench = B.Bench()
    assert bench.n == B.TILE * B.TILE and len(bench.truth) == bench.n
    tick = bench.new_tick()
    assert tick is not None


def test_channel_profile_and_small_box() -> None:
    y = np.arange(1, 13) * flow.DY
    top = 13 * flow.DY
    # Constant body force has an exact parabolic solution with velocity zero at the walls.
    nu, lo, hi = flow.fit_nu(y * (top - y) / 1.4, np.ones_like(y))
    assert (nu, lo, hi) == pytest.approx((0.7, 0, top), abs=1e-11)
    with pytest.raises(ValueError, match="zero forcing"):
        flow.fit_nu(y, np.zeros_like(y))
    with pytest.raises(ValueError, match="tabulated"):
        flow.tcrit(1)
    assert flow.tcrit(8) == 2.365
    row = flow.run(12, 0.05, 31, ticks=80, width=32)
    assert row["ledger_checks"] == "exact" and row["flips"] > 0
    assert row["config"] == f"{flow.CONFIG} OVERRIDE T=80 W=32"


def test_bench_paths_and_accounting(monkeypatch: pytest.MonkeyPatch) -> None:
    root = Path(__file__).resolve().parents[1]
    assert gk.KERNEL_SRC == root / "experiments/c/fhp_kernel.c"
    assert Path(workers.HERE) == root / "experiments/pos_procs.py"
    assert [workers.height_for(n) for n in (0, 1, 3, 4, 7, 8)] == [1, 1, 2, 3, 3, 4]
    assert workers.ci([1, 3], z=1) == (2, 1, 3)
    assert workers.ci([5]) == (5, 5, 5)
    original = ledger.H
    monkeypatch.setattr(ledger, "H", original)
    meter = workers.Meter()
    assert ledger.H(b"sample", b"payload") == original(b"sample", b"payload")
    assert meter.n == 1
    (world, parent, tick), (_, child, next_tick) = workers.chain_layers(2)
    assert world is not None and parent != child and (tick, next_tick) == (1, 2)
    bench = B.Bench()
    assert workers.find_bad_cell(bench) in bench.halo
