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


# --- Skin eviction --------------------------------------------------------------------------

HEXSTEPS = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1), (0, 0)]


def hexagon(q, r, rad):
    return [(q + x, r + y) for x in range(-rad, rad + 1) for y in range(-rad, rad + 1)
            if max(abs(x), abs(y), abs(x + y)) <= rad]


def lshape(q, r, p=5):
    return [(q + x, r + y) for x in range(p) for y in range(p) if x < 2 or y < 2]


def _skin_flight(shape, steps, T, width, observers=1, policy="skins", obstacles=frozenset()):
    rng = random.Random(7)
    st = S.Spacetime(SEED, 1, 4, obstacles)
    pos = [(9 * i, 0) for i in range(observers)]
    answers = []
    for t in range(T + 1):
        frames = [(shape(q, r), t) for q, r in pos]
        for reg, _ in frames:
            answers.append(st.render(reg, t))
        if policy == "skins":
            st.evict_to_skins(frames, width)
        elif policy == "interior":
            st.evict_interior(width)
        pos = [(q + s[0], r + s[1]) for (q, r), s in zip(pos, (rng.choice(steps) for _ in pos))]
    return st, answers


FASTER = [(1, 1), (2, 0), (-2, 1), (-1, -1)]  # two hex steps a tick, random direction


@pytest.mark.parametrize("shape", [lambda q, r: hexagon(q, r, 2), lshape])
@pytest.mark.parametrize("observers", [1, 3])
def test_skin_theorem_width_two_never_recomputes(shape, observers):
    st, answers = _skin_flight(shape, HEXSTEPS, 12, 2, observers, obstacles=OBST)
    keep_all, ref_answers = _skin_flight(shape, HEXSTEPS, 12, None, observers, policy="none", obstacles=OBST)
    assert answers == ref_answers
    assert st.total.recomputed == 0
    # Same compute as keeping everything: every cell computed exactly once.
    computed = st.total.genesis_cells + st.total.cells_computed
    assert computed == st.cells_seen == keep_all.cells_seen
    assert st.cells_stored < keep_all.cells_stored


def test_skin_eviction_answers_stay_bit_exact_even_when_recomputing():
    # Width 1 is too thin: it recomputes, but every answer still equals the reference cone.
    rng = random.Random(3)
    st = S.Spacetime(SEED, 1, 4, OBST)
    q = r = 0
    for t in range(10):
        frame = hexagon(q, r, 2)
        assert st.render(frame, t) == C.LazyUniverse(SEED, 1, 4, OBST).render(frame, t)
        st.evict_to_skins([(frame, t)], 1)
        dq, dr = rng.choice(HEXSTEPS)
        q, r = q + dq, r + dr
    assert st.total.recomputed > 0
    past = hexagon(0, 0, 2)  # a rewind into the past also recomputes, exactly
    assert st.render(past, 4) == C.LazyUniverse(SEED, 1, 4, OBST).render(past, 4)


def test_faster_than_light_cameras_fall_outside_the_theorem_but_stay_exact():
    st, answers = _skin_flight(lambda q, r: hexagon(q, r, 2), FASTER, 12, 2, 3, obstacles=OBST)
    _, ref_answers = _skin_flight(lambda q, r: hexagon(q, r, 2), FASTER, 12, None, 3, policy="none",
                                  obstacles=OBST)
    assert answers == ref_answers
    assert st.total.recomputed > 0


def test_late_joiner_inside_an_old_cone_recomputes_nothing():
    st = S.Spacetime(SEED, 1, 4)
    for t in range(9):
        st.render(hexagon(0, 0, 2), t)
        st.evict_to_skins([(hexagon(0, 0, 2), t)], 2)
    st.render(hexagon(3, -1, 2), 8)  # joins at the current tick, deep inside the first cone's past
    assert st.stats.recomputed == 0


def test_skin_memory_is_much_smaller_than_the_cone():
    st, _ = _skin_flight(lambda q, r: hexagon(q, r, 2), HEXSTEPS, 30, 2)
    assert st.total.recomputed == 0
    assert st.cells_stored * 4 < st.cells_seen


def test_observer_blind_policy_recomputes_on_non_convex_frames():
    st, _ = _skin_flight(lshape, HEXSTEPS, 12, 2, policy="interior")
    assert st.total.recomputed > 0


def test_eviction_bad_width():
    st = S.Spacetime(SEED, 1, 4)
    st.render([(0, 0)], 2)
    with pytest.raises(ValueError):
        st.evict_to_skins([([(0, 0)], 2)], 0)
    with pytest.raises(ValueError):
        st.evict_interior(-1)
