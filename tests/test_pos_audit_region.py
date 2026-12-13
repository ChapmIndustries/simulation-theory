"""Audit cost by region size (experiments/pos_audit_region.py): the machinery, on a small box."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import pos_audit_region as R  # noqa: E402

from simtheory import ledger as L  # noqa: E402
from simtheory import pos as P  # noqa: E402
from simtheory.contracts import lattice_gas as lg  # noqa: E402


@pytest.fixture(scope="module")
def parent():
    return R.parent_state(24)


def test_only_the_three_head_on_pairs_need_a_tie_bit():
    assert R.NEEDS_BIT == {0b001001, 0b010010, 0b100100}
    assert not R.needs_bit(lg.OBSTACLE | 0b001001)


@pytest.mark.parametrize("tile, sources", [(4, 34), (8, 98), (12, 194), (24, 576)])
def test_region_workers_are_exact_and_read_only_their_halo(parent, tile, sources):
    world, ph, tick = parent
    nxt = L.step(world, R.SEED, tick)[1]
    for cells in P.regions(24, 24, tile):
        assert len(R.sources_of(world, cells)) == sources        # (t + 2)^2 - 2, or the whole box
        with R.Counter() as c:
            plain = R.region_worker(world, R.SEED, tick, cells, lazy=False)
        assert c.tie == sources
        with R.Counter() as c:
            lazy = R.region_worker(world, R.SEED, tick, cells, lazy=True)
        assert c.tie == sum(R.needs_bit(world.get(*s)) for s in R.sources_of(world, cells)) < sources
        assert plain == lazy == {x: nxt.get(*x) for x in cells}


def test_worker_reads_nothing_outside_its_sources(parent):
    """Scrambling every cell that is not a source of the region must not change the worker's answer."""
    world, _, tick = parent
    cells = P.regions(24, 24, 8)[4]
    keep = set(R.sources_of(world, cells)) | set(cells)
    other = L.World(24, 24, bytearray(world.cells))
    for r in range(24):
        for q in range(24):
            if (q, r) not in keep:
                other.cells[other.idx(q, r)] ^= 0b111111
    assert R.region_worker(world, R.SEED, tick, cells, False) == R.region_worker(other, R.SEED, tick, cells, False)


def test_counted_hashes_equal_the_pilot_counters(parent):
    world, ph, tick = parent
    s = R.measure_size(world, ph, tick, 12, repeats=1)
    assert s["workers_exact"] and s["lazy_auditor_exact"] and s["nobody_caught"]
    assert s["auditor_tie"] == s["auditor_tie_counter"] == 6 * R.K * 4
    assert s["auditor_hashes"] == s["auditor_hashes_counter"]
    assert s["worker_hashes"] == 2 * 24 * 24
    assert lg.tie_bit.__module__ == lg.__name__ and L.H.__module__ == L.__name__     # wrappers removed


def test_lazy_recompute_matches_and_counts(parent):
    world, _, tick = parent
    nxt = L.step(world, R.SEED, tick)[1]
    for c in [(0, 0), (5, 7), (23, 23), (11, 0)]:
        with R.Counter() as k:
            assert R.lazy_recompute(world, R.SEED, tick, c) == nxt.get(*c)
        assert k.tie == R.needy_sources(world, c)


def test_exact_binomial_test():
    assert R.binom_two_sided(5, 10, 0.5) == pytest.approx(1.0)
    assert R.binom_two_sided(0, 10, 0.5) == pytest.approx(2 / 1024)
    assert R.binom_two_sided(10, 10, 1.0) == 1.0 and R.binom_two_sided(9, 10, 1.0) == 0.0
    assert R.binom_two_sided(29, 450, 0.1) == pytest.approx(0.009, abs=0.002)


def test_verdicts_judge_only_exact_rows_off_the_registered_sizes(parent):
    world, ph, tick = parent
    rows = R.verdicts([R.measure_size(world, ph, tick, 12, repeats=1)], None, None)
    assert [name[:2] for name, _, _ in rows] == ["E1", "E2"] and all(ok for _, ok, _ in rows)


@pytest.mark.parametrize("n, k", [(1, 64), (5, 64), (64, 64), (65, 64), (1000, 64), (40_000, 64), (40_000, 0)])
def test_sparse_pick_equals_the_protocol_pick(n, k):
    for b in range(20):
        ch = R.beacon(9, n, b)
        assert R.sparse_pick(ch, b % 4, n, k) == P.pick_cells(ch, b % 4, n, k)
