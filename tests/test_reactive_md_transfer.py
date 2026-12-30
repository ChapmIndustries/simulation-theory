"""RM-13 independent star enumeration, exact impulse, receipts and ID outcomes."""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from hashlib import blake2b
from itertools import permutations
from math import isqrt
from typing import Any

import pytest

from experiments.reactive_md_rm11 import PairTracker
from experiments.rm11_paths import _hydrogen
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_bend import H, O, Q, S, U, ZERO, State, Vector
from simtheory.contracts.reactive_md import ATCT, SYNCHRONIZED, TRANSFER
from simtheory.contracts.reactive_md.coordination import Graph, Species, _well8

BOX = 32 * Q


def _xyz(x: float, y: float = 0, z: float = 0) -> Vector:
    return round(Q * x) % BOX, round(Q * y) % BOX, round(Q * z) % BOX


def frame() -> State:
    points = (_xyz(0), _xyz(0.83, 0.25, 0.18), _xyz(-1.15, -0.34, 0.21),
              _xyz(1.99, 0.39, 0.67), _xyz(-0.33, 1.22, -0.46), _xyz(0.39, -1.1, 0.35))
    return State(BOX, (H, H, O, O, O, H), points, (ZERO,) * 6)


def _energy(sp: Species, edges: Graph) -> int:
    # Enumerate ordered donor/transfer/oxygen triples independently of graph storage.
    def w(i: int, j: int) -> Fraction:
        d = edges.get((min(i, j), max(i, j)), ZERO)
        if (min(i, j), max(i, j)) not in edges:
            return Fraction(0)
        return Fraction(_well8(sp[i] + sp[j], isqrt(sum(u*u for u in d) << 128))[1], S)

    value = ATCT.potential(sp, edges)
    for h, t, o in permutations(range(len(sp)), 3):
        if sp[h] == sp[t] == H and sp[o] == O:
            x, y = w(h, t), w(t, o)
            # Expansion in occupied y instead of the vacancy.
            value += round(x * y * (1451 - 1184*y - 406*y*y) * U / 1000)
    return value


def _oracle(s: State) -> b.Evaluation:
    graph = b.neighbours(s.box, s.x)
    value = _energy(s.species, graph)
    forces = [[0, 0, 0] for _ in s.x]
    for (i, j), d in graph.items():
        for k in range(3):
            total = 0
            for sign in (-1, 1):
                g = graph.copy()
                g[i, j] = tuple(x + sign*(axis == k) for axis, x in enumerate(d))
                total -= sign * _energy(s.species, g)
            forces[i][k] += total
            forces[j][k] -= total
    return b.Evaluation(value, tuple((x, y, z) for x, y, z in forces), s.forces().bonds)


def test_stars() -> None:
    s = frame()
    graph = b.neighbours(s.box, s.x)
    exact = _oracle(s)
    f = TRANSFER.forces(s)
    assert TRANSFER.potential(s.species, graph) == exact.potential
    assert f.potential != ATCT.forces(s).potential and f == exact
    assert all(sum(axis) == 0 for axis in zip(*f.kick, strict=True))


def test_corners() -> None:
    sp = (H, H, O)
    # Choose x+y > 1.68 so the second H has no O arm.
    for x, y, mev in ((0.74, 0.96, -139), (0.7, 1.68, 0), (1.4, 0.92, 0), (1.7, 1.8, 0)):
        g = b.neighbours(BOX, (_xyz(-x), ZERO, _xyz(y)))
        assert TRANSFER.potential(sp, g) - ATCT.potential(sp, g) == round(Fraction(mev * U, 1000))
    for x, y in ((0.93, 1.33), (1.399, 1.24), (0.76, 1.679), (1.40, 1.41), (1.01, 1.68)):
        s = State(BOX, sp, (_xyz(-x), ZERO, _xyz(y)), (ZERO,) * 3)
        assert TRANSFER.forces(s) == _oracle(s)


def test_locality() -> None:
    s = frame()
    f = TRANSFER.forces(s)
    for order in ((4, 0, 2, 5, 1, 3), (5, 4, 3, 2, 1, 0)):
        moved = tuple(((s.x[i][0]+Q) % BOX, (s.x[i][1]+Q) % BOX, (s.x[i][2]-Q) % BOX) for i in order)
        t = replace(s, x=moved, species=tuple(s.species[i] for i in order))
        g = TRANSFER.forces(t)
        assert g.potential == f.potential and g.kick == tuple(f.kick[i] for i in order)
    t = replace(s, x=(*s.x, _xyz(12), _xyz(13)), p=(*s.p, ZERO, ZERO), species=(*s.species, O, H))
    assert TRANSFER.forces(t).kick[:6] == f.kick


def test_transfer_block() -> None:
    s = State(BOX, (O, H, H, O), (ZERO, _xyz(1.34), _xyz(2.23), _xyz(10)), (ZERO,) * 4)
    st = TRANSFER.start(s, Fraction(1, 10))
    p = TRANSFER.audit_block(st)
    assert p.counts == (8, 8, 8, 1)
    prev = st.cycle
    for k in range(8):
        f = _oracle(prev.frame)
        assert prev.numerator(f) == p.energies[k]
        prev, _ = prev._advance(f)
    assert prev == p.state.cycle and p.energies[-1] == prev.numerator(_oracle(prev.frame))
    assert TRANSFER.undo(p) == st and TRANSFER.verify(st, p) == p.state
    broken: Any = replace(p, bounds=(*p.bounds[:-1], p.bounds[-1] + 1))
    with pytest.raises(ValueError):
        TRANSFER.verify(st, broken)
    with pytest.raises(ValueError):
        TRANSFER.verify(st, replace(p, counts=(8, 8, 8, True)))


def test_transfer_domain() -> None:
    s = State(BOX, (H,), (ZERO,), ((1, 2, 3),))
    st = TRANSFER.start(s, Fraction(1, 10))
    r = TRANSFER.audit_block(st)
    h = blake2b(digest_size=32, person=b"st-chem-v09")
    h.update((0x434D0009).to_bytes(8, "little"))
    h.update(bytes.fromhex(st.root() + r.state.root()))
    h.update((1).to_bytes(8, "little") + b"\1")
    for number in r.energies + r.bounds:
        h.update(SYNCHRONIZED._integer(number))
    assert r.root() == h.hexdigest()
    other: Any = ATCT.audit_block(st)
    assert r.state == other.state and r.root() != other.root()
    with pytest.raises(ValueError):
        TRANSFER.verify(st, other)


def test_held_contact() -> None:
    t = PairTracker()
    sp = (H, H, O, H, H)
    pair, link = (0, 1), (0, 2)
    t.observe(0, sp, (pair,))
    t.observe(16, sp, (link,))
    t.observe(32, sp, (pair, link))
    t.observe(48, sp, (link, (3, 4)))
    assert not t.consumed
    t.observe(64, sp, ((1, 2),))
    t.observe(80, sp, (pair, (2, 3)))
    t.observe(96, sp, (link, (2, 3)))
    t.observe(112, sp, (link,))
    assert t.report()["consumed_at"] == [[0, 1, 64], [3, 4, 96]]
    assert t.report()["entry_consumed"] == [pair]


def test_sampled_crest() -> None:
    def e(mev: int) -> int:
        return round(Fraction(-mev*U, 1000))

    rows = _hydrogen(TRANSFER.potential, 0.04, e(7200), e(5117), e(4411), e(9513))
    for name, target in (("water", 244), ("oxygen", 590), ("abstraction", 157)):
        assert abs(1000 * rows[name]["barrier_u"] - target * U) <= 50 * U
