"""PC. Compare both diagnostics and serialized state against ReactiveMD v0.2."""
from dataclasses import replace
from hashlib import sha256
from random import Random

import pytest

from simtheory import reactive_fast as fast
from simtheory.contracts import reactive_bend as m

Q = m.Q


def at(species, points, size=16):
    """Input in hundredths of an angstrom. Negative coordinates wrap."""
    box = size * Q
    x = tuple(tuple(m.nearest(a * Q, 100) % box for a in p) for p in points)
    return m.State(box, tuple(species), x, (m.ZERO,) * len(x))


def check(s):
    f = fast.forces(s)
    assert f == s.forces()
    assert all(sum(k[a] for k in f.kick) == 0 for a in range(3))
    t = fast.step(s)
    assert t.root() == s.step().root()
    assert fast.unstep(t) == s
    return f


def test_worked_water():
    a, b, c = 2549675538, 3292951572, 8 * Q
    x = ((c, c, c), (c + a, c + b, c), (c + a, c - b, c))
    s = m.State(2 * c, (1, 0, 0), x, (m.ZERO,) * 3)
    assert s.root().hex() == "a45fca760c16663b202befbaba7268d8e257de46afb90f866b2a93023a2057bf"
    assert check(s) == m.Evaluation(-5327650273006865502,
                                    ((2, 0, 0), (-1, -2, 0), (-1, 2, 0)), ((0, 1), (0, 2)))
    assert fast.step(s).x == x


@pytest.mark.parametrize(("delta", "bins"), [(-2, 3), (0, 4), (2, 4)])
def test_four_cell_threshold_and_periodic_halo(monkeypatch, delta, bins):
    """Pin the partition itself. A coarser grid can still give identical forces."""
    halo = 2 * Q + 1
    box = 4 * halo + delta  # Box length is even. Straddle the first 4-bin box.
    points = (m.ZERO, (box - halo, 0, 0), (box - halo - 1, 0, 0))
    gas = m.State(box, (m.O,) * 3, points, (m.ZERO,) * 3)
    near = fast._near
    widths: set[int] = set()

    def observe(cell: int, count: int) -> tuple[int, int, int]:
        widths.add(count)
        return near(cell, count)

    monkeypatch.setattr(fast, "_near", observe)
    edges = list(fast._edges(gas))
    assert widths == {bins}
    assert len(edges) == 2
    assert {pair: d for pair, d, _, _ in edges} == {
        (0, 1): (halo, 0, 0), (1, 2): (1, 0, 0),
    }


@pytest.mark.parametrize("elements,points", [
    ((1, 0, 0), [(0, 0, 0), (97, 0, 0), (0, 97, 0)]),  # transverse force at zero coordinate
    ((0, 1, 0), [(0, 0, 0), (60, 70, 0), (120, 0, 0)]),  # screening onset
    ((1, 0, 0, 0), [(0, 0, 0), (146, 0, 0), (90, 120, 0), (100, 210, 0)]),
    ((0, 0, 1, 1, 1), [(0, 0, 0), (140, 0, 0), (65, 127, 0), (67, -117, 0), (55, 0, 135)]),
    ((0, 0, 1, 1), [(0, 0, 0), (79, 45, 0), (-52, 132, 10), (25, 12, 146)]),
    ((1, 1, 0), [(0, 0, 0), (177, 10, 20), (-142, 30, 10)]),
    ((0, 0, 0, 0), [(0, 0, 0), (80, 10, 0), (216, 10, 0), (340, 20, 10)]),
])
def test_coupled_stencils(elements, points):
    check(at(elements, points))


@pytest.mark.parametrize("offset", [690, -10])
def test_third_neighbour_across_wallet(offset):
    s = at((1,) * 4, [(offset + 175 * k, 0, 0) for k in range(4)], 35)
    f = check(s)
    far = replace(s, x=s.x[:3] + ((20 * Q, 20 * Q, 20 * Q),))
    assert check(far).kick[0] != f.kick[0]


@pytest.mark.parametrize("pair", [(0, 0), (0, 1), (1, 1)])
def test_one_unit_switches(pair):
    for cutoff in m.PARAM[sum(pair)][3:]:
        radius = cutoff * Q // 100
        for dx in (-1, 0, 1):
            d = radius + dx
            s = m.State(7 * Q, pair, (m.ZERO, (7 * Q - d, 0, 0)), (m.ZERO,) * 2)
            assert bool(check(s).bonds) == (100 * d < m.PARAM[sum(pair)][3] * Q)


def test_closed_oxygen_halo() -> None:
    # Only OO has an integral outer cutoff. Exercise the documented candidate
    # set separately from forces: the exact outer endpoint has zero weight.
    box = 8 * Q + 4
    for d in (2 * Q, 2 * Q + 1, 2 * Q + 2):
        s = m.State(box, (m.O, m.O), (m.ZERO, (box - d, 0, 0)), (m.ZERO,) * 2)
        edge = ((0, 1), (d, 0, 0), 2, d * d)
        assert list(fast._edges(s)) == ([edge] if d <= 2 * Q + 1 else [])
        check(s)


def test_cell_width_transition() -> None:
    # Four cells for the original divisor, three for a divisor one larger.
    # Check completeness and multiplicity, independent of traversal order.
    box = 8 * Q + 4
    xs = (2 * Q + 2, 2 * Q, 2 * Q + 1, 0, box - 1, box - (2 * Q + 1))
    s = m.State(box, (m.O,) * len(xs), tuple((x, 0, 0) for x in xs), (m.ZERO,) * len(xs))
    expected = sorted((e, d) for e, d in m.neighbours(box, s.x).items())
    assert sorted((e, d) for e, d, _, _ in fast._edges(s)) == expected
    assert fast.forces(s) == s.forces()


def test_half_margin_changes_an_oxygen_kick() -> None:
    # With no neighbour except 0, atom 1 detects the change in bond order
    # on 0--3. Its own pair energy rounds to zero even in the inward sample.
    box = 7 * Q
    d = (2 * Q, 92682, 0)
    square = m.dot(d, d)
    assert (4 * Q + 1) ** 2 < 4 * square < (4 * Q + 2) ** 2
    assert m.radial(2, square)[2] == 0
    assert m.radial(2, square - 4 * Q + 1)[2] == 20
    x = (m.ZERO, (box - d[0], box - d[1], 0), (Q, 0, 0), (1073741788, 234380, 149898))
    s = m.State(box, (m.O,) * 4, x, (m.ZERO,) * 4)
    assert s.forces().kick[1] == (-1, 0, 0)
    assert fast.forces(s).kick[1] == (-1, 0, 0)
    check(s)


def test_signed_turns_and_limits():
    check(m.State(7 * Q, (), (), ()))
    s = m.State(2**63 - 2, (0,), (m.ZERO,), ((-1548, 2580, -516),))
    check(s)
    assert fast.step(s).x == ((s.box - 2, 2, 0),)
    check(replace(s, p=((1032 * Q, 0, 0),)))
    with pytest.raises(ValueError):
        fast.step(replace(s, p=((1032 * Q, 1032, 0),)))
    with pytest.raises(ValueError):
        fast.step(replace(s, tick=2**64 - 1))
    with pytest.raises(ValueError):
        fast.unstep(s)


def reactive_start(seed):
    # A perturbed water, separating HH and approaching OH in independent pockets.
    rng = Random(seed)
    size = (16, 35)[seed % 2]
    sites = [(0, 0, 0), (59, 77, 0), (59, -77, 0),
             (500, 0, 0), (609, 0, 0), (0, 500, 0), (134, 500, 0)]
    s = at((1, 0, 0, 0, 0, 1, 0), sites, size)
    shift = [rng.randrange(s.box) for _ in range(3)]
    axes = rng.sample(range(3), 3)
    ids = rng.sample(range(7), 7)
    x = tuple(tuple((s.x[i][a] + shift[a] + rng.randint(-Q // 1000, Q // 1000)) % s.box
                    for a in axes) for i in ids)
    push = (0, 0, 0, -85, 85, 20, -20)
    p = tuple(tuple((push[i] * 10**9 if a == 0 else 0) + rng.randint(-10**9, 10**9)
                    for a in axes) for i in ids)
    return m.State(s.box, tuple(s.species[i] for i in ids), x,
                   tuple((a, b, c) for a, b, c in p)), {ids.index(i) for i in range(3)}


def test_differential():
    digest = sha256()
    roots = changes = water = reverse = 0
    for seed in range(4000, 4064):
        s, trio = reactive_start(seed)
        t = s
        previous = None
        formed = broken = False
        for tick in range(65):
            f = s.forces()
            assert fast.forces(t) == f, (seed, tick)
            root = t.root()
            assert root == s.root(), (seed, tick)
            digest.update(root)
            roots += 1
            incident = {e for e in f.bonds if trio.intersection(e)}
            wet = len(incident) == 2 and all(i in trio and j in trio and s.species[i] != s.species[j]
                                             for i, j in incident)
            assert tick or wet
            water += int(wet)
            current = set(f.bonds)
            if previous is not None and previous != current:
                changes += 1
                formed |= bool(current - previous)
                broken |= bool(previous - current)
            previous = current
            if tick < 64:
                s = s._advance(f)
                t = fast.step(t)
                if tick == 63:
                    before = s.unstep()
                    assert fast.unstep(t) == before
                    reverse += 1
        assert formed and broken, seed
    assert roots == 4160 and reverse == 64
    print(f"64 seeds, {roots} roots, {changes} bond-changing transitions, {water} initial-trio water states, "
          f"{reverse} reverse checks, SHA256(concatenated binary roots)={digest.hexdigest()}")
