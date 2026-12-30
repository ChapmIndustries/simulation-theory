"""RM-13 and RM-17 independent star enumeration, exact impulse, receipts and ID outcomes."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from fractions import Fraction
from hashlib import blake2b
from itertools import permutations
from math import isqrt
from typing import Any

import pytest

from experiments import reactive_md_rm15 as rm
from experiments.reactive_md_rm11 import PairTracker
from experiments.rm11_paths import _hydrogen
from simtheory import qct
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts import reactive_subcycle as sub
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


def _oracle(s: State, energy: Callable[[Species, Graph], int] = _energy) -> b.Evaluation:
    graph = b.neighbours(s.box, s.x)
    value = energy(s.species, graph)
    forces = [[0, 0, 0] for _ in s.x]
    for (i, j), d in graph.items():
        for k in range(3):
            total = 0
            for sign in (-1, 1):
                g = graph.copy()
                g[i, j] = tuple(x + sign*(axis == k) for axis, x in enumerate(d))
                total -= sign * energy(s.species, g)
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


def _encounter(case: int, transition: bool = False) -> State:
    # Fixed asymmetric internal displacements, including a compressed HOOH arm.
    points: tuple[tuple[float, float, float], ...] = (
        ((2.12, 0.24, 0.07), (1.316, -0.02, 0.01), (0, 0, 0), (-0.13, 0.958, 0.03)),
        ((0, 0, 0), (1.219, -0.02, 0.01), (2.10, 0.05, -0.04)),
        ((-0.27, 0.95, -0.04), (0, 0, 0), (1.36, 0.03, -0.01)),
        ((1.64, -0.47, 0.72), (-0.27, 0.95, -0.04), (0, 0, 0), (1.36, 0.03, -0.01)),
        ((1.96, -0.63, 1.27), (1.67, -0.27, 0.37), (-0.28, 0.95, 0.04), (0, 0, 0), (1.38, 0.02, 0.03)),
    )[case]
    if transition:
        # Partial spectator, strained OH arms, and a screened mixed star.
        points = {
            0: ((2.33, 0.14, 0.02), (1.15, 0.01, -0.03), (0, 0, 0), (-0.23, 1.26, 0.07)),
            3: ((1.89, -0.53, 0.95), (-0.29, 1.11, 0.07), (0, 0, 0), (1.605, 0.01, -0.01)),
            4: ((0, 0, 0), (1.29, 0.01, -0.02), (2.17, 0.105, 0.02), (-1.80, 0.02, 0.03), (1.4, 1.54, 0)),
        }[case]
    pos = tuple(sub.vector(*(qct.BOX // 2 + round(Q * d) for d in point)) for point in points)
    return State(qct.BOX, qct.SP[case], pos, (ZERO,) * len(pos))


@pytest.mark.parametrize(
    "case,atct,transfer",
    [
        (0, "f084c40dd586710b12111522b8a380aff281cb37ac1335216e769fff46251805",
         "ac71436b0913be4373708bbb116f56af71da33a74e5f37c6752ffac55efb807a"),
        (1, "84a0132bd4e9aa9b714c4ac93c1178989e3ce1335ba132006f27df1299355c34",
         "b1c297d41e4fe7abc584cb301bf1a0b8792327debaa1ab1ebfcdb4aaaeb845c0"),
        (3, "ce2a1bccc90c21a923b56724fbac2d6363337702bd7eb8ee76c5b37e2619bb3b",
         "9568a0b03cc0983feed2d98c871057e9267a3014ee558ef4c16b3ec38a98ad8b"),
    ],
)
def test_legacy_transfer_receipts(case: int, atct: str, transfer: str) -> None:
    # Parent/child, schedule and entire audit from unmodified 0cdfbb2.
    s = _encounter(case)
    band = Fraction(1, 10)
    assert ATCT.audit_block(ATCT.start(s, band)).root() == atct
    assert TRANSFER.audit_block(TRANSFER.start(s, band)).root() == transfer


def test_saddle_receipt() -> None:
    law = md.TRANSFER_SADDLE
    for case in (0, 1, 3):
        parent = law.start(_encounter(case), Fraction(1, 10))
        r = law.audit_block(parent)
        assert law.RULESET == r.ruleset == 0x434D000A and r.domain == b"st-chem-v10"
        assert law.verify(parent, r) == r.state and law.undo(r) == parent
        assert r.energies[0] == parent.reference and r.parent == parent.root()
        with pytest.raises(ValueError):
            law.verify(parent, replace(r, energies=(*r.energies[:-1], r.energies[-1] + 1)))
    # On a free atom only receipt typing and domain distinguish the laws.
    parent = law.start(State(BOX, (H,), (ZERO,), ((1, 2, 3),)), Fraction(1, 10))
    new: Any = law.audit_block(parent)
    old: Any = TRANSFER.audit_block(parent)
    assert new.state == old.state and new.root() != old.root()
    with pytest.raises(ValueError):
        law.verify(parent, old)
    with pytest.raises(ValueError):
        TRANSFER.verify(parent, new)


_FRAMES = [(case, False) for case in range(5)] + [(case, True) for case in (0, 3, 4)]


@pytest.mark.parametrize("case,transition", _FRAMES)
def test_saddle_graph(case: int, transition: bool) -> None:
    law = md.TRANSFER_SADDLE
    s = _encounter(case, transition)
    f = law.forces(s)
    assert f == _oracle(s, law.potential)
    if case == 2:
        assert f == TRANSFER.forces(s)
    else:
        assert f.kick != TRANSFER.forces(s).kick
    assert all(sum(axis) == 0 for axis in zip(*f.kick, strict=True))
    # Rotate by a quarter turn, move across the periodic seam and reverse IDs.
    mid = s.box // 2
    moved = tuple(((mid - y) % s.box, (x - mid) % s.box, (z - mid) % s.box) for x, y, z in reversed(s.x))
    g = law.forces(replace(s, x=moved, species=s.species[::-1]))
    assert g.potential == f.potential and g.kick == tuple((-y, x, z) for x, y, z in reversed(f.kick))
    far = replace(s, x=(*s.x, ZERO), p=(*s.p, ZERO), species=(*s.species, O))
    assert law.forces(far) == replace(f, kick=(*f.kick, ZERO))


def test_saddle_cutoffs() -> None:
    law = md.TRANSFER_SADDLE
    for delta in range(-2, 3):
        hh, oh, oo = ((round(Fraction(t * Q, 100)) + delta, 0, 0) for t in (140, 168, 200))
        for sp, points in (
            ((O, H, H), (_xyz(-1.23), ZERO, hh)),
            ((H, H, O), (_xyz(-0.86), ZERO, oh)),
            ((H, O, O, H), (_xyz(-0.25, 0.89), ZERO, oo, _xyz(2.24, -0.59, 0.72))),
        ):
            s = State(BOX, sp, points, (ZERO,) * len(sp))
            assert law.forces(s) == _oracle(s, law.potential)


@pytest.mark.parametrize("case,transition", _FRAMES)
def test_saddle_native(case: int, transition: bool) -> None:
    pytest.importorskip("experiments._qct")
    s = _encounter(case, transition)
    cycle = sub.Subcycle(8, s)
    for _ in range(8):
        f = md.TRANSFER_SADDLE.forces(cycle.frame)
        assert f.kick == rm.advance(10, case, cycle.frame, -1)
        cycle = cycle._advance(f)[0]
    assert rm.advance(10, case, s, 8)[-2:] == (cycle.frame.x, cycle.frame.p)


def test_saddle_targets() -> None:
    # Direct Cartesian targets from Kraka et al. Fig 1 and Zanchet et al. Table II.
    for species, points, target in (
        ((O, H, H), (ZERO, _xyz(1.217637), _xyz(2.107713)), 591000 - 4478000),
        ((O, H, H, H), (ZERO, _xyz(1.329), _xyz(2.12092576, 0.24514197),
                        _xyz(-0.11964623, 0.96057732)), 243706 - 8889000),
    ):
        frame = State(BOX, species, points, (ZERO,) * len(points))
        ev = md.TRANSFER_SADDLE.forces(frame)
        assert abs(ev.potential * 1000000 - target * U) < U // 1000
        assert max(abs(x) for row in ev.kick for x in row) < 100  # < 4e-7 eV/Å
