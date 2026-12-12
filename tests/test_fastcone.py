"""The vectorised cone engine must equal the reference cone engine and box mode bit for bit."""

import random

import pytest

np = pytest.importorskip("numpy")

from simtheory import fastcone as FC
from simtheory import ledger as L
from simtheory import lightcone as C

SEED = bytes.fromhex("33" * 32)
OBST = frozenset({(3, 3), (4, 3), (5, 3), (7, 1), (-2, 5)})


@pytest.mark.parametrize("obstacles", [frozenset(), OBST])
def test_open_mode_equals_reference_cone(obstacles):
    rng = random.Random(7)
    for _ in range(6):
        T = rng.randrange(0, 12)
        q, r = rng.randrange(-6, 6), rng.randrange(-6, 6)
        region = [(q + rng.randrange(4), r + rng.randrange(4)) for _ in range(5)]
        ref = C.LazyUniverse(SEED, 1, 4, obstacles).render(region, T)
        got = FC.FastCone(SEED, 1, 4, obstacles).render(region, T)
        assert got == ref


# Box mode: obstacles must lie inside the box (SPEC_CoreLedger v0.3 section 6), so drop (-2, 5).
OBST_BOX = frozenset(o for o in OBST if o[0] >= 0)


@pytest.mark.parametrize("obstacles", [frozenset(), OBST_BOX])
def test_box_mode_equals_ledger_including_wraparound(obstacles):
    w, h, T = 10, 8, 14  # cone wider than the box: wraps several times
    ch = L.Chain.start(SEED, w, h, 1, 4, obstacles)
    worlds = [ch.world.copy()]
    for _ in range(T):
        ch.advance()
        worlds.append(ch.world.copy())
    eng = FC.FastCone(SEED, 1, 4, obstacles, w, h)
    rng = random.Random(9)
    for _ in range(8):
        t = rng.randrange(T + 1)
        region = [(rng.randrange(-20, 20), rng.randrange(-20, 20)) for _ in range(3)]
        for (q, r), v in eng.render(region, t).items():
            assert v == worlds[t].get(q, r)


def test_cost_is_rectangle_cone():
    for p, T in [(1, 0), (1, 5), (3, 4), (6, 7)]:
        eng = FC.FastCone(SEED, 1, 4)
        eng.render([(x, y) for x in range(p) for y in range(p)], T)
        st = eng.stats
        assert st.genesis_cells + st.cells_computed == FC.rect_cone_cells(p, T)
        assert st.layer_sizes == [(p + 2 * k) ** 2 for k in range(T, -1, -1)]


def test_overhead_versus_hexagonal_cone_tends_to_four_thirds():
    T = 400
    ratio = FC.rect_cone_cells(1, T) / C.single_cell_cone_cost(T)
    assert 1.32 < ratio < 4 / 3


def test_box_checkpoints_give_same_answer_and_bound_cost():
    w = h = 24
    cps = FC.box_checkpoint(SEED, w, h, 1, 4, [8, 16], OBST_BOX)
    cold = FC.FastCone(SEED, 1, 4, OBST_BOX, w, h)
    warm = FC.FastCone(SEED, 1, 4, OBST_BOX, w, h)
    for cp in cps:
        warm.add_checkpoint(cp)
    region = [(5, 5), (6, 5), (5, 6)]
    for T in (3, 8, 11, 19):
        assert warm.render(region, T) == cold.render(region, T)
        assert warm.stats.start_tick == max([0] + [c.tick for c in cps if c.tick <= T])
        assert (warm.stats.genesis_cells == 0) == (T >= 8)
        assert warm.stats.cells_computed <= FC.rect_cone_cells(2, T - warm.stats.start_tick)


def test_open_checkpoint_used_only_when_it_covers_the_cone():
    eng = FC.FastCone(SEED, 1, 4)
    big = eng.render([(x, y) for x in range(-10, 11) for y in range(-10, 11)], 4)
    arr = np.zeros((21, 21), dtype=np.uint8)
    for (q, r), v in big.items():
        arr[r + 10, q + 10] = v
    eng.add_checkpoint(FC.Checkpoint(4, arr, q0=-10, r0=-10))
    cold = FC.FastCone(SEED, 1, 4)
    # depth 3 from tick 4: needs [-3, 3]^2 around the origin, inside the checkpoint
    assert eng.render([(0, 0)], 7) == cold.render([(0, 0)], 7)
    assert eng.stats.start_tick == 4 and eng.stats.genesis_cells == 0
    # depth 12 from tick 4 would need [-12, 12]^2: not covered, so it starts from genesis
    assert eng.render([(0, 0)], 16) == cold.render([(0, 0)], 16)
    assert eng.stats.start_tick == 0


def test_wide_cone_switches_to_box_mode_and_never_costs_more():
    w, h = 10, 8
    ch = L.Chain.start(SEED, w, h, 1, 4, OBST_BOX)
    worlds = [ch.world.copy()]
    for _ in range(20):
        ch.advance()
        worlds.append(ch.world.copy())
    for use_cp in (False, True):
        eng = FC.FastCone(SEED, 1, 4, OBST_BOX, w, h)
        if use_cp:
            for cp in FC.box_checkpoint(SEED, w, h, 1, 4, [6], OBST_BOX):
                eng.add_checkpoint(cp)
        for T in range(21):
            got = eng.render([(1, 2), (-3, 9)], T)
            assert got == {(q % w, r % h): worlds[T].get(q % w, r % h) for q, r in [(1, 2), (-3, 9)]}
            st = eng.stats
            k = T - st.start_tick
            cone = sum((5 + 2 * j) * (8 + 2 * j) for j in range(k + 1))  # region spans 5 x 8 cells
            assert st.box_mode == (cone > w * h * (k + 1))
            if k >= 4:
                assert st.box_mode
            assert st.genesis_cells + st.cells_computed <= w * h * (T - st.start_tick + 1)


def test_box_mode_rejects_obstacles_outside_the_box():
    with pytest.raises(ValueError):
        FC.FastCone(SEED, 1, 4, OBST, 10, 8)
