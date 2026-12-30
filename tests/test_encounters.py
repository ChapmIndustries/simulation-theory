"""Independent boundary, graph and projection checks for fine-frame box replay."""

import math
import random

import numpy as np
import pytest

from simtheory import encounter_trials as et
from simtheory import encounters as e
from simtheory import ho2_episodes as ho
from simtheory import rm9_trace as tr
from simtheory.bond_events import Graph
from simtheory.contracts.reactive_bend import H, O, Q, ZERO
from simtheory.contracts.reactive_subcycle import Vecs
from simtheory.encounter_forces import Parts

P = e.Pair(0, (0, 1), (2, 3))
INIT = et.INITIAL
WATER = et.PRODUCTS[0]


def _geometry(d: int) -> Vecs:
    return ((d, 0, Q // 3), (d, 0, e.BOX - Q // 3), (0, 0, 0), (0, 0, 0))


def test_cut_equality_and_id_clock() -> None:
    x = np.array([_geometry(d) for d in [e.CUT - 1, e.CUT, e.CUT + 1, e.CUT - 1, e.CUT - 2, e.CUT - 3]])
    timeline = tr.Timeline([(0, INIT), (4, WATER), (5, INIT)])
    assert e.find(x, et.SP, timeline) == [
        e.Spell(P, 0, 1, "initial"), e.Spell(P, 3, 4, "entry"), e.Spell(P, 5, 6, "relabel")
    ]


def test_center_periodicity_and_mass() -> None:
    rng = random.Random(999)
    for _ in range(100):
        x = tuple(tuple(rng.randrange(e.BOX) for _ in range(3)) for _ in range(4))
        u = tuple(tuple(rng.randrange(-10**12, 10**12) for _ in range(3)) for _ in range(4))
        a = e.motion(P, et.SP, x, u)
        assert (a.r2, a.v2, a.rv) == et.incidence(x, u)
        z = e.motion(e.Pair(0, P.c, P.a), et.SP, x, u)
        assert z.kinetic == a.kinetic and z.impact == a.impact
        mag = math.sqrt(a.v2) / (a.ma * a.mb)
        assert 0 <= a.impact <= a.distance
        assert a.kinetic <= a.ma * a.mb / (a.ma + a.mb) * mag**2 / (1024 * 2**59)


def test_all_channels_vectorized_matches_scalar() -> None:
    sp = (H, H, O, H, H, H, O, O, H, O)
    init = (*INIT, (5, 6), (6, 7), (8, 9))
    parts = ho.components(sp, init)
    x = np.random.default_rng(117).integers(-2 * Q, 2 * Q, (128, len(sp), 3), dtype=np.int64) % e.BOX
    pairs = [e.Pair(0, (0, 1), (2, 3)), e.Pair(0, (0, 1), (9, 8)), e.Pair(1, (4,), (5, 6, 7)),
             e.Pair(2, (2, 3), (5, 6, 7)), e.Pair(2, (9, 8), (5, 6, 7))]
    for frame, values in zip(x, e.nearby(x, sp, parts), strict=True):
        actual = set()
        for pair in pairs:
            m = e.motion(pair, sp, tuple(map(tuple, frame.tolist())), (ZERO,) * len(sp))
            if m.r2 < (e.CUT * m.ma * m.mb) ** 2:
                actual.add(pair)
        assert values == actual


def test_radial_kinetic_and_sign() -> None:
    x = _geometry(2 * Q)
    u = ((-1, 23, 0), (-1, 22, 0), ZERO, ZERO)
    m = e.motion(P, et.SP, x, u)
    assert m.rv < 0
    assert m.kinetic == 4 * m.mb / ((m.ma + m.mb) * m.ma * 1024 * 2**59)
    assert m.impact == pytest.approx(2 * 45 / math.hypot(45, 2))
    z: Parts = (ZERO, ZERO, ZERO, ZERO)
    parts = dict.fromkeys(P.ids, z)
    parts[0] = ((2**28, 0, 0), (9, 9, 9), ZERO, ZERO)
    parts[1] = (ZERO, (-9, -9, -9), ZERO, ZERO)
    parts[2] = ((-(2**28), 0, 0), ZERO, ZERO, ZERO)
    assert e.radial(P, m, parts) == pytest.approx((1, 0, 0, 0))


def test_persistence_identity_and_contamination() -> None:
    s = e.Spell(P, 0, 8, "initial")
    rows = [(0, INIT), (8, WATER), (20, (*WATER, (4, 5)))]
    assert e.follow(s, tr.Timeline(rows), 134).label == "non-reactive"
    assert e.follow(s, tr.Timeline(rows), 135).label == "reactive"
    switched = tr.Timeline([*rows, (100, et.PRODUCTS[1])])
    assert e.follow(s, switched, 135).terminal == 36
    assert e.follow(s, switched, 135).longest == 92
    assert e.product(P, (*WATER, (1, 5))) == "."
    assert e.product(P, ((0, 2), (1, 2))) == "."


def test_censor_and_recross() -> None:
    s = e.Spell(P, 0, 8, "initial")
    assert e.follow(s, tr.Timeline([(0, INIT)]), 7).censored == 1
    back = e.follow(s, tr.Timeline([(0, INIT), (8, WATER), (136, INIT)]), 3000)
    assert (back.label, back.restored, back.longest, back.terminal) == ("recrossing", 136, 128, 0)
    later = e.follow(s, tr.Timeline([(0, INIT), (9, WATER)]), 3000)
    assert (later.label, later.follow, later.first_cross) == ("non-reactive", 8, -1)
    late = e.follow(s, tr.Timeline([(0, INIT), (8, ()), (2056, WATER)]), 3000)
    assert late.follow == 2055 and late.first_product == -1


@pytest.mark.parametrize(("g", "kind"), [
    (((0, 1), (2, 3)), "H2+O2"), (((0, 2), (1, 3)), "2OH"), (((0, 2), (1, 2)), "H2O+O"),
    (((0, 2), (1, 3), (2, 3)), "H2O2"), (((0, 2), (1, 2), (2, 3)), "."),
])
def test_ho2(g: Graph, kind: str) -> None:
    assert e.product(e.Pair(1, (0,), (1, 2, 3)), g) == kind


def test_oh_ho2() -> None:
    p = e.Pair(2, (0, 1), (2, 3, 4))
    assert e.product(p, ((0, 1), (0, 2), (3, 4))) == "H2O+O2"
    assert e.product(p, ((3, 1), (3, 2), (0, 4))) == "."
    assert e.cross(p, ((0, 2),))
    assert not e.cross(p, ((0, 1),))


def test_candidate_halo_and_connected_environment() -> None:
    # A three-edge dependency across the periodic boundary. The last atom
    # crosses the box between frames, so first-frame distance alone would fail.
    x = np.zeros((2, 6, 3), dtype=np.int64)
    x[0, :, 0] = [0, e.BOX - 2 * Q - 1, e.BOX - 3 * Q, e.BOX - 9 * Q // 2, 11 * Q, 12 * Q]
    x[1] = x[0]
    x[1, 5, 0] = Q
    a, c = e.candidates(x)
    assert e.local_edges(a, {0}) == ((0, 1), (1, 2), (2, 3))
    assert e.local_edges(c, {0}) == ((0, 1), (0, 5), (1, 2), (2, 3))
