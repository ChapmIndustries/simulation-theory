"""Rollback over the dependency graph repairs a history exactly."""

import pytest

from simtheory import ledger as L
from simtheory import rollback as RB

SEED = bytes(range(32))


def history(world, first_tick, n):
    out = [world]
    for i in range(n):
        out.append(L.step(out[-1], SEED, first_tick + i)[1])
    return out


@pytest.mark.parametrize("bad_cells", [[(5, 7)], [(0, 0), (15, 15), (3, 9)]])
def test_repair_equals_full_honest_replay(bad_cells):
    chain = L.Chain.start(SEED, 16, 16, 1, 4)
    chain.advance()
    first = chain.blocks[-1].height
    honest = history(chain.world, first, 12)
    # A cheat corrupts tick 2's state; the chain accepts it and builds 10 more ticks on top.
    bad = honest[2].copy()
    for q, r in bad_cells:
        bad.cells[bad.idx(q, r)] ^= 1
    accepted = honest[:2] + history(bad, first + 2, 10)
    assert accepted[-1].cells != honest[-1].cells
    repaired, rep = RB.repair(accepted, first, SEED, 2, honest[2])
    assert [w.cells for w in repaired] == [w.cells for w in honest]
    diff = sum(a != b for a, b in zip(accepted[-1].cells, honest[-1].cells))
    assert rep.changed_per_tick[-1] == diff > 0
    assert 0 < rep.cells_recomputed <= rep.box_replay_cells


def test_no_change_costs_nothing():
    chain = L.Chain.start(SEED, 8, 8, 1, 4)
    hist = history(chain.world, 0, 4)
    repaired, rep = RB.repair(hist, 0, SEED, 1, hist[1])
    assert rep.cells_recomputed == 0 and [w.cells for w in repaired] == [w.cells for w in hist]
