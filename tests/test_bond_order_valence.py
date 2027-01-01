"""Native-free checks for the law-28 contract and its force derivatives."""

from __future__ import annotations

import math
from dataclasses import replace
from fractions import Fraction

import pytest

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts.reactive_md import bond_order as bo, mixed, valence
from simtheory.contracts.reactive_subcycle import Vecs, vector

Q, BOX = b.Q, 20 * b.Q
LAW = md.BOND_ORDER_VALENCE
Z = b.ZERO
ACETYLENE = (Z, (1200, 0, 0), (-1060, 0, 0), (2260, 0, 0))
HYDRAZINE = (Z, (1420, 0, 0), (-380, 624, 712), (-380, 624, -712), (1800, -712, 624), (1800, 712, 624))
METHANOL = (Z, (1370, 0, 0), (-363, 1028, 0), (-363, -514, 890), (-363, -514, -890), (1700, -904, 0))


def _place(points: Vecs) -> Vecs:
    return tuple(vector(*(BOX // 2 + b.nearest(v * Q, 1000) for v in p)) for p in points)


def _sp(symbols: str) -> tuple[int, ...]:
    return tuple(map("HONC".index, symbols))


def _at(symbols: str, x: Vecs) -> b.Evaluation:
    return bo.evaluate(_sp(symbols), mixed.neighbours(BOX, x), seed=7)


@pytest.mark.parametrize("symbols,points", [
    ("CCHH", ACETYLENE), ("NNHHHH", HYDRAZINE), ("COHHHH", METHANOL),
])
def test_worked_examples(symbols: str, points: Vecs) -> None:
    x = _place(points)
    ev = _at(symbols, x)
    assert (0, 1) in ev.bonds and len(ev.bonds) == len(x) - 1
    assert -ev.potential > 16 * b.U
    assert all(sum(v) == 0 for v in zip(*ev.kick, strict=True))
    edges = mixed.neighbours(BOX, x)
    assert ev == bo.evaluate(_sp(symbols), dict(reversed(list(edges.items()))), seed=7)
    assert ev.potential == LAW.potential(_sp(symbols), edges, seed=7)
    assert ev.potential < valence.evaluate(_sp(symbols), edges, seed=7).potential


@pytest.mark.parametrize("symbols,points", [
    ("CHHHH", (Z, (615, 615, 615), (615, -615, -615), (-615, 615, -615), (-615, -615, 615))),
    ("NHHH", (Z, (575, 575, 575), (575, -575, -575), (-575, 575, -575))),
    ("OCO", ((-1160, 0, 0), Z, (1190, 40, 0))),
    ("HOH", ((970, 0, 0), Z, (-250, 930, 0))),
])
def test_unchanged_subgraphs(symbols: str, points: Vecs) -> None:
    x = _place(points)
    assert _at(symbols, x) == valence.evaluate(_sp(symbols), mixed.neighbours(BOX, x), seed=7)


def test_permanent_marks_and_spectators() -> None:
    sp = _sp("NOH")
    edges = mixed.neighbours(BOX, _place((Z, (1250, 10, 0), (-1050, 0, 0))))
    marks: set[int] = set()
    for i in range(30):
        ids = (i, 100, 101)
        marks.add(mixed.marks(sp, 9, 2500, ids)[0])
        assert bo.evaluate(sp, edges, seed=9, temperature=2500, ids=ids) == valence.evaluate(
            sp, edges, seed=9, temperature=2500, ids=ids)
    assert 6 in marks and len(marks) > 1


@pytest.mark.parametrize("symbols,points", [
    ("CCHH", (Z, (1320, 25, -15), (-1610, 110, 20), (3010, 150, 40))),
    ("NCHH", (Z, (1430, -100, 30), (-1230, 10, 140), (2750, 400, 0))),
    ("CCCH", (Z, (1310, 20, 0), (3100, 70, 0), (-1520, 10, 10))),
    ("CCNN", (Z, (1750, 80, 0), (-1350, 120, 20), (3400, -170, 210))),
    ("COHHHH", METHANOL), ("NNHHHH", HYDRAZINE),
    ("HCOOH", ((-1040, 0, 0), Z, (1100, 230, 35), (-50, 1540, 5), (1800, 600, 20))),
    ("CHHHHH", (Z, (615, 615, 615), (615, -615, -615), (-615, 615, -615),
                 (-615, -615, 615), (50, 120, -1610))),
])
def test_energy_gradient(symbols: str, points: Vecs) -> None:
    x = _place(points)
    ev = _at(symbols, x)
    h = Q >> 14
    for i, p in enumerate(x):
        for k in range(3):
            def energy(shift: int, i: int = i, p: b.Vector = p, k: int = k) -> int:
                y = list(x)
                y[i] = vector(*(v + (shift if j == k else 0) for j, v in enumerate(p)))
                return _at(symbols, tuple(y)).potential
            fd = (energy(-h) - energy(h)) * Q / (2 * h * b.U)
            assert math.isclose(ev.kick[i][k] / (1 << 28), fd, rel_tol=4e-4, abs_tol=4e-4)


def test_disconnected_and_reordered() -> None:
    points = (*ACETYLENE, (6000, 0, 0), (7010, 0, 0))
    ev = _at("CCHHNH", _place(points))
    left = _at("CCHH", _place(ACETYLENE))
    right = _at("NH", _place(points[-2:]))
    assert ev.potential == left.potential + right.potential
    assert ev.kick == left.kick + right.kick
    a = _at("COHHHH", _place(METHANOL))
    c = _at("HHHHOC", _place(METHANOL[::-1]))
    assert a.potential == c.potential and a.kick == c.kick[::-1]


def test_integrator_and_domain_separation() -> None:
    assert (LAW.ID, LAW.RULESET, LAW.DOMAIN) == (28, 0x434D001B, b"st-chem-v27")
    args = (BOX, _sp("CCHH"), _place(ACETYLENE), (Z,) * 4)
    f = bo.Frame(*args, seed=29, temperature=2500)
    prev = valence.Frame(*args, seed=29, temperature=2500)
    assert f.root() != prev.root()
    state = LAW.start(f, Fraction(1, 10))
    assert state.frame == replace(f, p=state.frame.p)
    receipt = LAW.audit_block(state)
    assert LAW.verify(state, receipt) == receipt.state
    assert LAW.undo(receipt) == state
    with pytest.raises(ValueError):
        LAW.start(prev, 1)
    with pytest.raises(ValueError):
        LAW.start(f.step(), 1)
    with pytest.raises(ValueError):
        LAW.verify(state, replace(receipt, parent="0" * 64))
