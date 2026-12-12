"""Cone mode must equal box mode bit for bit (roadmap Phase 2 exit test 2a), and its cost is exact."""

import random

import pytest

from simtheory import ledger as L
from simtheory import lightcone as C
from simtheory.contracts import lattice_gas as lg

SEED = bytes.fromhex("22" * 32)


def box_states(w, h, ticks, obstacles=frozenset(), a=1, d=4):
    ch = L.Chain.start(SEED, w, h, a, d, obstacles)
    out = [ch.world.copy()]
    for _ in range(ticks):
        ch.advance()
        out.append(ch.world.copy())
    return out


def test_genesis_refactor_unchanged():
    w = L.genesis_world(SEED, 9, 7, 1, 4, frozenset({(2, 3)}))
    assert all(w.get(q, r) == L.genesis_cell(SEED, q, r, 1, 4, frozenset({(2, 3)}))
               for r in range(7) for q in range(9))


@pytest.mark.parametrize("obstacles", [frozenset(), frozenset({(3, 3), (4, 3), (5, 3), (7, 1)})])
def test_box_cone_equals_box_mode_including_wraparound(obstacles):
    w, h, T = 10, 8, 14  # T > box size: cones wrap round the torus several times
    worlds = box_states(w, h, T, obstacles)
    u = C.LazyUniverse(SEED, 1, 4, obstacles, w, h)
    rng = random.Random(5)
    for _ in range(12):
        t = rng.randrange(T + 1)
        region = [(rng.randrange(-20, 20), rng.randrange(-20, 20)) for _ in range(3)]
        got = u.render(region, t)
        for (q, r), v in got.items():
            assert v == worlds[t].get(q, r)


def test_open_cone_equals_box_far_from_walls():
    # Open mode has no walls. A box whose wrap never reaches the cone must agree with it.
    w, h, T = 24, 24, 6
    worlds = box_states(w, h, T)
    u = C.LazyUniverse(SEED, 1, 4)
    region = [(q, r) for q in range(10, 14) for r in range(10, 14)]
    got = u.render(region, T)
    assert got == {c: worlds[T].get(*c) for c in region}


def test_single_cell_cone_cost_is_cube():
    for T in range(0, 9):
        u = C.LazyUniverse(SEED, 1, 4)
        u.render([(0, 0)], T)
        assert u.updates == C.single_cell_cone_cost(T) == (T + 1) ** 3


def test_cone_layers_are_hex_balls():
    u = C.LazyUniverse(SEED, 1, 4)
    cone = u.cone([(3, -2)], 5)
    for t, layer in enumerate(cone):
        k = 5 - t
        assert layer == {(3 + dq, -2 + dr) for dq in range(-k, k + 1) for dr in range(-k, k + 1)
                         if C.hex_distance((dq, dr), (0, 0)) <= k}


def test_subluminal_observer_history_costs_only_final_cone():
    # An observer moving at most one cell per tick sees its whole history inside its last cone.
    T = 8
    path = [(t // 2, -(t // 3)) for t in range(T + 1)]  # speed <= 1 in hex metric
    assert all(C.hex_distance(path[t], path[t + 1]) <= 1 for t in range(T))
    once = C.LazyUniverse(SEED, 1, 4)
    once.render([path[T]], T)
    watch = C.LazyUniverse(SEED, 1, 4)
    for t, c in enumerate(path):
        watch.render([c], t)
    assert watch.updates == once.updates


def test_overlapping_queries_share_work():
    u = C.LazyUniverse(SEED, 1, 4)
    u.render([(0, 0)], 6)
    first = u.updates
    u.render([(1, 0)], 6)
    assert first < u.updates < 2 * first
    fresh = C.LazyUniverse(SEED, 1, 4)
    fresh.render([(0, 0), (1, 0)], 6)
    assert fresh.updates == u.updates


def test_cone_conserves_mass_of_closed_box():
    # In a box whose cone covers everything, cone-mode totals equal the conserved genesis totals.
    w, h, T = 8, 8, 10
    u = C.LazyUniverse(SEED, 1, 4, frozenset(), w, h)
    every = [(q, r) for r in range(h) for q in range(w)]
    m0 = sum(lg.mass(v) for v in u.render(every, 0).values())
    mT = sum(lg.mass(v) for v in u.render(every, T).values())
    assert m0 == mT


def test_claim_roots_and_local_spot_audit():
    u = C.LazyUniverse(SEED, 1, 4)
    region = [(0, 0), (1, 0), (0, 1)]
    claim = u.claim(region, 5)
    assert len(claim.layer_roots) == 6
    # Deterministic: an independent worker makes the identical claim.
    assert C.LazyUniverse(SEED, 1, 4).claim(region, 5) == claim
    cone = u.cone(claim.region, 5)
    t = 3
    cells = {c: u.layers[t][c] for c in cone[t]}
    prev = {c: u.layers[t - 1][c] for c in cone[t - 1]}
    assert C.verify_layer(u, claim, t, cells, prev)
    # A single wrong cell is caught by the audit of its layer.
    bad = dict(cells)
    c0 = next(iter(bad))
    bad[c0] ^= 1
    assert not C.verify_layer(u, claim, t, bad, prev)


def test_open_mode_has_no_edge():
    u = C.LazyUniverse(SEED, 1, 4)
    far = (10**12, -(10**12))
    assert set(u.render([far], 3)) == {far}
    assert u.updates == 64


def test_generator_region_and_out_of_box_obstacles_match_ledger():
    u = C.LazyUniverse(SEED, 1, 4)
    assert u.render(((q, 0) for q in range(2)), 2) == u.render([(0, 0), (1, 0)], 2)
    # Spec v0.3: an obstacle outside the box is rejected in box mode, as in the ledger.
    with pytest.raises(ValueError):
        C.LazyUniverse(SEED, 1, 4, frozenset({(-1, 0), (3, 3)}), 8, 8)
    obst = frozenset({(3, 3)})
    worlds = box_states(8, 8, 4, obst)
    b = C.LazyUniverse(SEED, 1, 4, obst, 8, 8)
    assert b.params_hash() == L.genesis_params_hash(SEED, 8, 8, 1, 4, obst)
    every = [(q, r) for r in range(8) for q in range(8)]
    assert b.render(every, 4) == {c: worlds[4].get(*c) for c in every}
