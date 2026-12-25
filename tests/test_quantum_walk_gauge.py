"""TC-AB-1 and general four-channel walk tests. All comparisons are exact."""

from __future__ import annotations

from fractions import Fraction
from itertools import product

import pytest

from experiments import walk_aharonov_bohm as ab
from simtheory.contracts.lattice_em import EMState
from simtheory.contracts.quantum_walk import ZERO
from simtheory.contracts.quantum_walk_gauge import (
    EMPTY,
    Coin,
    GaugeWalk,
    Layer,
    Links,
    rotate,
)

ONE = (1, 0)
FOUR: Coin = ((2, -3), (1, 1), (-2, 4), (0, 1))


def textured(w: int, h: int) -> EMState:
    em = EMState.vacuum(w, h)
    em.bz = [[7 * x * y - 5 * y + x - 1 for x in range(w)] for y in range(h)]
    em.bz[-1][-1] += 4 - sum(map(sum, em.bz))  # exactly one full turn on the torus
    return em


def test_powers_of_i_and_negative_exponents() -> None:
    cycle = ((2, -3), (3, 2), (-2, 3), (-3, -2))
    for k in range(-8, 9):
        assert rotate((2, -3), k) == cycle[k % 4]


@pytest.mark.parametrize("w,h", [(3, 3), (3, 8), (7, 5), (10, 4)])
def test_lift_and_oriented_edges_including_both_seams(w: int, h: int) -> None:
    em = textured(w, h)
    before = em.state_root()
    links = Links.from_em(em)
    assert em.state_root() == before
    assert sum(links.ax[0]) == sum(row[0] for row in links.ay) == 0
    for x, y in product(range(w), range(h)):
        p = (x, y)
        loop = 0
        for d in range(4):
            dest, phase = links.hop(p, d)
            back, reverse = links.hop(dest, (d + 2) % 4)
            assert back == p and (phase + reverse) % 4 == 0
            p, loop = dest, loop + phase
        assert p == (x, y)
        assert loop % 4 == links.curl(x, y) == em.bz[y][x] % 4
    em.bz[0][0] -= 1
    with pytest.raises(ValueError, match="total flux"):
        Links.from_em(em)


def test_seam_directions_and_one_hop_light_cone() -> None:
    # An arbitrary connection with all four outward exponents at (0,0) known by hand.
    links = Links(((1, 0, 1), (0, 0, 0), (0, 0, 0)), ((2, 0, 0), (0, 0, 0), (3, 0, 0)))
    initial = GaugeWalk.start(links, {(0, 0): (ONE, ONE, ONE, ONE)})
    assert initial.step(Layer()).cells == {
        (1, 0): ((0, 1), ZERO, ZERO, ZERO),
        (0, 1): (ZERO, (-1, 0), ZERO, ZERO),
        (2, 0): (ZERO, ZERO, (0, -1), ZERO),
        (0, 2): (ZERO, ZERO, ZERO, (0, 1)),
    }
    # Change only a distant link and route. Neither can affect this transition.
    changed = Links((links.ax[0], (0, 2, 0), links.ax[2]), links.ay)
    other = GaugeWalk.start(changed, initial.cells)
    assert other.step(Layer(routes={(1, 1): (3, 2, 1, 0)})).cells == initial.step(Layer()).cells


def inner(left: GaugeWalk, right: GaugeWalk) -> tuple[int, int]:
    re = im = 0
    for p, c in left.cells.items():
        for (a, b), (u, v) in zip(c, right.cells.get(p, EMPTY), strict=True):
            re += a * u + b * v
            im += a * v - b * u
    return re, im


@pytest.mark.parametrize("mix", [False, True])
def test_complete_one_tick_gram_matrix(mix: bool) -> None:
    links = Links.from_em(textured(3, 3))
    layer = Layer(mix, {(0, 0): (1, 3, 0, 2), (2, 1): (3, 1, 0, 2)})
    columns = []
    for x, y, d in product(range(3), range(3), range(4)):
        c = list(EMPTY)
        c[d] = ONE
        cols: Coin = c[0], c[1], c[2], c[3]
        columns.append(GaugeWalk.start(links, {(x, y): cols}, charge=-1).step(layer))
    assert len(columns) == 36
    for i, left in enumerate(columns):
        for j, right in enumerate(columns):
            assert inner(left, right) == ((1 << int(mix), 0) if i == j else ZERO)


@pytest.mark.parametrize("charge", [-1, 0, 1, 2])
def test_exact_unitarity_gauge_and_inverse_every_tick(charge: int) -> None:
    links = Links.from_em(textured(7, 5))
    chi = tuple(tuple(3 * x - y * y + x * y for x in range(7)) for y in range(5))
    initial = GaugeWalk.start(links, {(0, 0): FOUR, (3, 1): ab.INPUTS["Y"]}, charge)
    w, g = initial, initial.gauge(chi)
    layers = [Layer(t % 4 != 0, {(t % 7, t % 5): (1, 3, 0, 2), (5, 2): (3, 0, 1, 2)})
              for t in range(120)]
    sites = list(product(range(7), range(5)))
    for t in range(121):
        if t:
            w, g = w.step(layers[t - 1]), g.step(layers[t - 1])
        assert w.t == t and w.n0 == 38  # 13 + 2 + 20 + 1 + 2
        assert w.mixes == t - (t + 3) // 4
        assert w.weight() == g.weight() == 38 << w.mixes
        assert sum(w.probability(p) for p in sites) == 1
        assert all(w.probability(p) == g.probability(p) for p in sites)
        assert w.gauge(chi) == g
        for (x, y), c in w.cells.items():
            k = charge * chi[y][x] % 4
            assert g.cells[x, y] == tuple(((a, b), (-b, a), (-a, -b), (b, -a))[k] for a, b in c)
    for layer in reversed(layers):
        w = w.unstep(layer)
        assert w.weight() == w.denominator
    assert w == initial


@pytest.mark.parametrize("f", range(4))
def test_registered_cases_and_arm_phases(f: int) -> None:
    em = ab.snapshot(f)
    links = Links.from_em(em)
    assert all(links.ax[y][x] == 0 for x, y in product(range(12), range(10)))
    for x, y in product(range(12), range(10)):
        assert links.ay[y][x] == (f if y == 4 and 5 <= x <= 8 else 0)
    assert ab.audit_links(em, links) == f
    assert links != links.gauge(ab.CHI)
    # Independent literals, including the sign-sensitive quadrature and denominator.
    table = {"K": (12, (8, 10, 4, 2)), "X": (4, (4, 2, 0, 2)), "Y": (8, (4, 8, 4, 0))}
    targets = ab.predictions()
    for name, (den, plus) in table.items():
        got = ab.observe(em, ab.INPUTS[name])
        assert got == targets[name, f] == (plus[f], den - plus[f], den)
    w = GaugeWalk.start(links, {ab.START: ab.INPUTS["K"]})
    for layer in ab.SCHEDULE[:8]:
        w = w.step(layer)
    incoming = (ONE, (0, 1), (-1, 0), (0, -1))[f]
    assert w.cells == {ab.MEET: ((1, 2), incoming, ZERO, ZERO)}
    assert w.probability(ab.MEET) == 1
    assert w.step(ab.MIX).probability(ab.PLUS) == Fraction((8, 10, 4, 2)[f], 12)


def test_flux_relocation_periodicity_and_exterior_control() -> None:
    for core, f, expected in [((3, 3), 1, 10), ((4, 4), 5, 10), ((4, 4), -1, 2), ((9, 4), 1, 8)]:
        em = EMState.vacuum(12, 10)
        x, y = core
        em.bz[y][x], em.bz[4][8] = f, -f
        assert ab.observe(em, ab.INPUTS["K"]) == (expected, 12 - expected, 12)


def test_neutral_and_negative_charge_controls() -> None:
    for f, q in product(range(4), (0, -1)):
        w = GaugeWalk.start(Links.from_em(ab.snapshot(f)), {ab.START: ab.INPUTS["K"]}, charge=q)
        for layer in ab.SCHEDULE:
            w = w.step(layer)
        assert w.site_weight(ab.PLUS) == (8, 10, 4, 2)[q * f % 4]


def test_no_interference_with_one_arm() -> None:
    for f in range(4):
        w = GaugeWalk.start(Links.from_em(ab.snapshot(f)), {ab.START: (ONE, ONE, ZERO, ZERO)})
        for layer in ab.SCHEDULE:
            w = w.step(layer)
        assert w.site_weight(ab.PLUS) == w.site_weight(ab.MINUS) == 4
        assert w.weight() == 8


@pytest.mark.parametrize("grid,x,y", [("ex", 1, 2), ("ey", 6, 7), ("bz", 1, 1), ("bz", 7, 6)])
def test_raw_field_contamination_including_incoming_edge_and_output(grid: str, x: int, y: int) -> None:
    em = ab.snapshot(1)
    getattr(em, grid)[y][x] = 4  # invisible mod four
    with pytest.raises(ab.Mismatch, match="field"):
        ab.observe(em, ab.INPUTS["K"])


def test_inputs_and_integer_image_guards() -> None:
    links = Links.from_em(ab.snapshot(0))
    with pytest.raises(ValueError, match="permute"):
        Layer(routes={(0, 0): (0, 1, 1, 3)})
    with pytest.raises(ValueError, match="nonnegative"):
        Layer(routes={(-1, 2): (0, 1, 2, 3)})
    with pytest.raises(ValueError, match="shape"):
        links.gauge(((1,),))
    with pytest.raises(ValueError, match="integer grid"):
        links.gauge(((True,) * 12,) * 10)
    with pytest.raises(ValueError, match="initial norm"):
        GaugeWalk.start(links, {(0, 0): EMPTY})
    with pytest.raises(ValueError, match="outside"):
        GaugeWalk.start(links, {(12, 0): FOUR})
    with pytest.raises(ValueError, match="integer metadata"):
        GaugeWalk.start(links, {(0, 0): FOUR}, charge=True)
    with pytest.raises(ValueError, match="Gaussian"):
        GaugeWalk.start(links, {(0, 0): ((True, 0), ZERO, ZERO, ZERO)})
    with pytest.raises(ValueError, match="injection"):
        GaugeWalk.start(links, {(0, 0): FOUR}).unstep(ab.FLY)
    # Norm is right but these two odd components came from distinct source pairs.
    invalid = GaugeWalk(links, {(0, 0): (ONE, ONE, ZERO, ZERO)}, 1, 1, 1, 1)
    assert invalid.weight() == invalid.denominator
    with pytest.raises(ValueError, match="integer image"):
        invalid.unstep(ab.MIX)


def test_runner_checks_registration_and_schedule(monkeypatch: pytest.MonkeyPatch) -> None:
    assert ab.main() == 0
    with monkeypatch.context() as m:
        m.setattr(ab, "DIGEST", "0" * 64)
        with pytest.raises(ab.Mismatch, match="digest"):
            ab.main()
    monkeypatch.setattr(ab, "SCHEDULE", (ab.MIX,) + (ab.FLY,) * 7 + (ab.MIX,))
    with pytest.raises(ab.Mismatch, match="path at 5"):
        ab.main()


@pytest.mark.parametrize("f", range(4))
def test_link_change_alone_for_a_point_source(f: int) -> None:
    """An unchanged point injection differs from its gauge transform by one global phase."""
    links = Links.from_em(ab.snapshot(f))
    changed = links.gauge(ab.CHI)
    assert changed != links
    source = {ab.START: ab.INPUTS["K"]}
    w = GaugeWalk.start(links, source)
    other = GaugeWalk.start(changed, source)
    for layer in ab.SCHEDULE:
        w, other = w.step(layer), other.step(layer)
        for p in product(range(ab.W), range(ab.H)):
            assert w.probability(p) == other.probability(p)
            assert tuple(a * a + b * b for a, b in w.cells.get(p, EMPTY)) == tuple(
                a * a + b * b for a, b in other.cells.get(p, EMPTY)
            )
    assert w.cells != other.cells


def test_coherent_sources_require_a_matching_change_of_basis() -> None:
    links = Links.from_em(EMState.vacuum(4, 4))
    chi = ((0, 2, 0, 0),) + ((0, 0, 0, 0),) * 3
    # E from (0,1) and N from (1,0) meet at (1,1), then mix.
    src: dict[tuple[int, int], Coin] = {
        (0, 1): (ONE, ZERO, ZERO, ZERO),
        (1, 0): (ZERO, ONE, ZERO, ZERO),
    }
    w = GaugeWalk.start(links, src)
    both = w.gauge(chi)
    links_only = GaugeWalk.start(links.gauge(chi), src)
    assert w.step(ab.FLY).step(ab.MIX).probability((2, 1)) == 1
    assert both.step(ab.FLY).step(ab.MIX).probability((2, 1)) == 1
    assert links_only.step(ab.FLY).step(ab.MIX).probability((2, 1)) == 0
