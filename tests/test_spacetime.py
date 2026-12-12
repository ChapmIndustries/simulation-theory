"""Memoised space-time renderer: bit-exact answers, exact cost accounting, observer theorem."""

import random

import pytest

np = pytest.importorskip("numpy")

from simtheory import fastcone as FC
from simtheory import lightcone as C
from simtheory import spacetime as S

SEED = bytes.fromhex("33" * 32)
OBST = frozenset({(3, 3), (4, 3), (5, 3), (7, 1), (-2, 5)})


def patch(q, r, p):
    return [(q + x, r + y) for x in range(p) for y in range(p)]


@pytest.mark.parametrize("obstacles", [frozenset(), OBST])
def test_answers_equal_reference_cone_across_shared_queries(obstacles):
    rng = random.Random(11)
    st = S.Spacetime(SEED, 1, 4, obstacles)
    for _ in range(12):
        T = rng.randrange(0, 10)
        q, r = rng.randrange(-6, 6), rng.randrange(-6, 6)
        region = [(q + rng.randrange(4), r + rng.randrange(4)) for _ in range(5)]
        ref = C.LazyUniverse(SEED, 1, 4, obstacles).render(region, T)
        assert st.render(region, T) == ref


def test_equals_fastcone_on_larger_patch():
    region = patch(-3, 2, 9)
    assert S.Spacetime(SEED, 1, 4, OBST).render(region, 15) == FC.FastCone(SEED, 1, 4, OBST).render(region, 15)


def test_fresh_query_cost_is_exact_hexagonal_cone():
    # One cell at tick T: layer at depth k is a hex ball of 3k^2 + 3k + 1 cells.
    for T in (0, 1, 4, 9):
        st = S.Spacetime(SEED, 1, 4)
        st.render([(0, 0)], T)
        assert st.stats.genesis_cells + st.stats.cells_computed == C.single_cell_cone_cost(T)
        assert S.hex_cone_cells([(0, 0)], T) == C.single_cell_cone_cost(T)


def test_repeat_query_costs_nothing_and_plan_matches_render():
    st = S.Spacetime(SEED, 1, 4)
    region = patch(0, 0, 4)
    planned = st.plan(region, 6)
    st.render(region, 6)
    assert st.stats.genesis_cells + st.stats.cells_computed == planned
    assert st.plan(region, 6) == 0
    st.render(region, 6)
    assert st.stats.cells_computed == st.stats.genesis_cells == 0
    assert st.cells_stored == planned


def _flight(step, frames, p=4):
    st = S.Spacetime(SEED, 1, 4)
    q = r = 0
    for t in range(frames):
        st.render(patch(q, r, p), t)
        q, r = q + step[0], r + step[1]
    last = patch(q - step[0], r - step[1], p)
    return st.total.genesis_cells + st.total.cells_computed, S.hex_cone_cells(last, frames - 1)


@pytest.mark.parametrize("step", [(0, 0), (1, 0), (0, -1), (1, -1), (-1, 1)])
def test_observer_theorem_subluminal_flight_costs_one_cone(step):
    # Every step here is one hex step or none: the whole flight costs exactly the last frame's cone.
    total, last_cone = _flight(step, 10)
    assert total == last_cone


@pytest.mark.parametrize("step", [(1, 1), (2, 0), (3, -1)])
def test_superluminal_camera_pays_more(step):
    total, last_cone = _flight(step, 10)
    assert total > last_cone


def test_bad_arguments():
    with pytest.raises(ValueError):
        S.Spacetime(b"x", 1, 4)
    with pytest.raises(ValueError):
        S.Spacetime(SEED, 1, 4).render([], 3)
    with pytest.raises(ValueError):
        S.Spacetime(SEED, 1, 4).render([(0, 0)], -1)
