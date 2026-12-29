"""RM-H2O cross-checks including outermost screening triangles."""

from fractions import Fraction
from random import Random

import pytest

from simtheory import mixture_shell as ms
from simtheory import reactive_fast as fast
from simtheory.contracts import reactive_bend as m


@pytest.fixture(scope="module")
def initial():
    state = ms.genesis()
    return state, state.energy(fast.forces(state))


def test_heat(initial):
    s, energy = initial
    f = fast.forces(s)
    assert f == s.forces()
    c, water, other = ms.census(s.species, f.bonds)
    assert c == (0, 0, 128, 64, 0, 0, 0, 0)
    assert not water and not other
    assert s.momentum() == m.ZERO
    assert abs(energy-120) <= Fraction(1, 10**6)
    assert s.root() == ms.genesis().root()


def test_component_topology():
    sp = (1, 0, 0)*3
    counts, waters, other = ms.census(sp, ((0, 1), (0, 2), (3, 4), (4, 5), (6, 7), (7, 8), (6, 8)))
    assert counts == (0, 0, 0, 0, 0, 1, 4, 2)
    assert waters == [(0, 1, 2)]
    assert other == {"H2O1/2": 1, "H2O1/3": 1}
    assert ms.balanced(counts, 6, 3)
    assert ms.winner((3, 5, 0, 0, 3, 1, 0, 0)) == "tie"


def test_outer_triangle_regression(initial):
    s, energy = initial
    gas = ms.Shell(s, energy, False)
    rng = Random(987654)
    for _ in range(1094):
        gas.attempt(rng)
    assert ms.balanced(gas.sample(), 256, 128)
    assert set(gas.edges) == set(m.neighbours(ms.BOX, gas.x))


def test_proposal_density(initial):
    s, energy = initial
    gas = ms.Shell(s, energy, False)
    a0, b0, c0 = ((a+gas.w) % ms.BOX for a in gas.x[0])
    point = (a0, b0, c0)
    hits, rows = gas.query(1, point)
    brute = sum(i != 1 and all(min(abs(a-b), ms.BOX-abs(a-b)) <= gas.w
                               for a, b in zip(point, x)) for i, x in enumerate(gas.x))
    assert hits == brute > 0
    assert (0, 1) not in rows
    with pytest.raises(ValueError):
        ms.forecast([])


def test_random_crowded_periodic_cells():
    rng = Random(209151)
    digest_count = 0
    for r in range(96):
        box = (7, 28, 49)[r%3]*m.Q
        # Multiple common oxygens, onsets and overlapping angular neighbourhoods.
        sp = list((0, 0, 0, 1, 1, 1))
        rng.shuffle(sp)
        x: list[m.Vector] = []
        for _ in sp:
            a, b, c = (rng.randint(-m.Q, m.Q) % box for _ in range(3))
            x.append((a, b, c))
        s = m.State(box, tuple(sp), tuple(x), (m.ZERO,)*6)
        assert fast.forces(s) == s.forces()
        assert fast.step(s).root() == s.step().root()
        digest_count += 1
    assert digest_count == 96
