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
    with pytest.raises(ValueError):
        st.evict_to_skins([([(0, 0)], 2), ([(5, 0)], 1)])
    with pytest.raises(ValueError):
        st.evict_to_skins([([(0, 0)], 1)])
    with pytest.raises(ValueError):
        st.evict_to_skins([])
    with pytest.raises(ValueError):
        st.evict_to_skins([([(0, 0)], 2)], 1.5)


def B(R):
    return 3 * R * R + 3 * R + 1


def test_width_one_minimal_counterexample():
    # Stationary one-cell observer: width 1 forgets the genesis origin, which tick 2 needs again.
    for width, expect in ((1, True), (2, False)):
        st = S.Spacetime(SEED, 1, 4)
        for t in range(3):
            st.render([(0, 0)], t)
            st.evict_to_skins([([(0, 0)], t)], width)
        assert (st.total.recomputed > 0) is expect


@pytest.mark.parametrize("r", [0, 2, 3])
def test_closed_form_cone_and_skin_counts(r):
    # Stationary hexagon of radius r: cone V = sum_j B(r + j); skin S = B(r + T) + B(r + T - 1).
    st = S.Spacetime(SEED, 1, 4)
    frame = hexagon(0, 0, r)
    for T in range(12):
        st.render(frame, T)
        st.evict_to_skins([(frame, T)])
        assert st.cells_seen == sum(B(r + j) for j in range(T + 1))
        assert st.cells_stored == (B(r) if T == 0 else B(r + T) + B(r + T - 1))
    assert st.total.recomputed == 0


def test_hex_distance_matches_axial_formula():
    rng = random.Random(5)
    for _ in range(20):
        region = list({(rng.randrange(-9, 9), rng.randrange(-9, 9)) for _ in range(rng.randrange(1, 5))})
        reach = rng.randrange(0, 6)
        q0, r0, dist = S._hex_distance(region, reach)
        for y in range(dist.shape[0]):
            for x in range(dist.shape[1]):
                q, r = q0 + x, r0 + y
                d = min(max(abs(q - a), abs(r - b), abs(q - a + r - b)) for a, b in region)
                assert dist[y, x] == min(d, reach + 1)


def test_three_converging_observers_and_a_late_joiner_match_reference():
    st = S.Spacetime(SEED, 1, 4, OBST)
    pos = [(-8, 0), (8, 0), (0, 8)]
    for t in range(10):
        frames = [(hexagon(q, r, 1), t) for q, r in pos]
        if t >= 5:
            frames.append((lshape(-2, -2, 4), t))  # joins across the merged skins, stays put
        for reg, _ in frames:
            assert st.render(reg, t) == C.LazyUniverse(SEED, 1, 4, OBST).render(reg, t)
        st.evict_to_skins(frames)
        pos = [(q + (q < 0) - (q > 0), r - (r > 0)) for q, r in pos]  # one step toward the origin
    assert st.total.recomputed == 0


def test_outside_the_hypotheses_recomputation_is_possible_but_answers_stay_exact():
    # (a) A frame that shrinks breaks causal containment; (b) an observer dropped from the registry.
    st = S.Spacetime(SEED, 1, 4)
    big, small = hexagon(0, 0, 4), [(0, 0)]
    assert not S.causally_contained(big, small) and S.causally_contained(small, big)
    st.render(big, 0)
    st.render(small, 1)
    st.evict_to_skins([(small, 1)])
    assert st.render([(4, 0)], 1) == C.LazyUniverse(SEED, 1, 4).render([(4, 0)], 1)
    assert st.stats.recomputed > 0
    st = S.Spacetime(SEED, 1, 4)
    a, b = hexagon(0, 0, 1), hexagon(20, 0, 1)
    for t in range(4):
        st.render(a, t)
        st.render(b, t)
        st.evict_to_skins([(a, t)] if t == 3 else [(a, t), (b, t)])
    st.render(b, 4)
    assert st.stats.recomputed > 0


def test_eviction_frees_tiles_and_memory_follows_the_skin():
    full = S.Spacetime(SEED, 1, 4, audit=False)
    skin = S.Spacetime(SEED, 1, 4, audit=False)
    frame = hexagon(0, 0, 2)
    for t in range(40):
        full.render(frame, t)
        skin.render(frame, t)
        skin.evict_to_skins([(frame, t)])
    assert full.total.cells_computed == skin.total.cells_computed  # no recomputation, audit off
    assert skin.bytes_stored * 5 < full.bytes_stored
    assert skin.render(frame, 40) == full.render(frame, 40)
    with pytest.raises(ValueError):
        _ = skin.cells_seen
    with pytest.raises(ValueError):
        skin.evict_interior(2)


# --- Sparse layer storage against a dictionary oracle -----------------------------------------


def _check_layer(lay, oracle, q0, r0, h, w):
    val, known = lay.window(q0, r0, h, w)
    for y in range(h):
        for x in range(w):
            c = (q0 + x, r0 + y)
            assert bool(known[y, x]) == (c in oracle)
            if c in oracle:
                assert val[y, x] == oracle[c]
    assert lay.stored == len(oracle)


@pytest.mark.parametrize("base", [(0, 0), (-32760, 32750), (40000, -70000)])
def test_sparse_layer_matches_dictionary_oracle(base):
    rng = random.Random(base[0])
    lay = S._Layer(audit=False)
    oracle = {}
    bq, br = base
    went_sparse = 0
    for step in range(30):
        q0, r0 = bq + rng.randrange(-30, 30), br + rng.randrange(-30, 30)
        mask = np.array([[rng.random() < 0.3 for _ in range(9)] for _ in range(7)])
        for (y, x) in zip(*np.nonzero(mask)):
            if (q0 + int(x), r0 + int(y)) in oracle:
                mask[y, x] = False  # the engine never rewrites a stored cell
        vals = np.array([[rng.randrange(128) for _ in range(9)] for _ in range(7)], dtype=np.uint8)
        lay.write(q0, r0, mask, vals)
        for (y, x) in zip(*np.nonzero(mask)):
            oracle[(q0 + int(x), r0 + int(y))] = int(vals[y, x])
        if step % 5 == 4:  # forget a random half-plane; the layer goes sparse when that is smaller
            keep = np.array([[rng.random() < 0.15 for _ in range(80)] for _ in range(80)])
            lay.keep_only(bq - 40, br - 40, keep)
            oracle = {c: v for c, v in oracle.items()
                      if 0 <= c[1] - br + 40 < 80 and 0 <= c[0] - bq + 40 < 80 and keep[c[1] - br + 40, c[0] - bq + 40]}
        went_sparse += lay.keys is not None
        _check_layer(lay, oracle, bq - 35, br - 35, 76, 76)
    assert went_sparse >= 5
    if lay.keys is not None:
        assert (np.diff(lay.keys.astype(np.int64)) > 0).all()  # sorted and unique


def test_sparse_write_far_outside_key_range_falls_back_to_dense_without_aliasing():
    lay = S._Layer(audit=True)
    a = np.ones((3, 3), dtype=bool)
    lay.write(0, 0, a, np.full((3, 3), 5, dtype=np.uint8))
    lay.keep_only(0, 0, np.eye(3, dtype=bool))
    lay.keep_only(-200, -200, np.ones((400, 400), dtype=bool))
    assert lay.keys is not None  # sparse now
    far = 65536  # same 16-bit key as (0, 0) would alias without the range check
    lay.write(far, 0, np.ones((1, 1), dtype=bool), np.full((1, 1), 9, dtype=np.uint8))
    assert lay.keys is None  # fell back to dense
    oracle = {(0, 0): 5, (1, 1): 5, (2, 2): 5, (far, 0): 9}
    for (q, r), v in oracle.items():
        val, known = lay.window(q, r, 1, 1)
        assert known[0, 0] and val[0, 0] == v
    val, known = lay.window(far + 1, 1, 1, 1)
    assert not known[0, 0]
    assert lay.stored == 4


def test_empty_sparse_layer_and_far_lookups_are_safe_misses():
    lay = S._Layer(audit=False)
    lay.write(5, 5, np.ones((1, 1), dtype=bool), np.ones((1, 1), dtype=np.uint8))
    lay.keep_only(0, 0, np.zeros((20, 20), dtype=bool))
    assert lay.stored == 0
    _, known = lay.window(-10**6, 10**6, 3, 3)
    assert not known.any()


def test_audit_off_reports_recomputation_as_unknown_and_contained_handles_empty_frames():
    st = S.Spacetime(SEED, 1, 4, audit=False)
    st.render([(0, 0)], 2)
    assert st.stats.recomputed is None and st.total.recomputed is None
    assert S.causally_contained([], [(0, 0)]) and S.causally_contained([], [])
    assert not S.causally_contained([(0, 0)], [])
