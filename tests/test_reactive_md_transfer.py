"""RM-13, RM-17 and RM-19 graph differences, receipts and ID outcomes."""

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
from simtheory.rm11_core import PairTracker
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


@pytest.mark.parametrize("spectator", [False, True])
def test_saddle_axial_curvature(spectator: bool) -> None:
    # RM-17, both motifs. Vary only HH on the full-weight plateau. A
    # symmetric difference cancels all constants and the mixed stretch.
    sp = (O, H, H, H) if spectator else (O, H, H)
    y = 11 * Q // 8

    def energy(n: int) -> int:
        points: tuple[Vector, ...] = (ZERO, (y, 0, 0), (y + n * Q // 8, 0, 0))
        if spectator:
            points += ((0, Q, 0),)
        return md.TRANSFER_SADDLE.potential(sp, b.neighbours(BOX, points))

    # 2 * 8 * (1/8)^2 eV. Rounding the square costs at most 1/2
    # energy unit per sample, multiplied by 8 and weights 1, -2, 1.
    assert abs(energy(6) - 2 * energy(7) + energy(8) - U // 4) <= 16


def test_saddle_window_and_alignment() -> None:
    # At fixed lengths the original radial and mixed terms cancel.
    # The orientation cost in eV is |u-v|^2/5 times the HH window.
    y = 11 * Q // 8

    def energy(dx: int, dy: int) -> int:
        points = (ZERO, (y, 0, 0), (y + dx * Q // 8, dy * Q // 8, 0))
        return md.TRANSFER_SADDLE.potential((O, H, H), b.neighbours(BOX, points))

    assert energy(0, 8) - energy(8, 0) == round(Fraction(2 * U, 5))
    # At 5/8 Å the 0.50–0.68 quintic has argument 25/36. A 3-4-5
    # triangle gives |u-v|^2 = 4/5. Allow the independently rounded
    # directions, switch and two interpolated energies three U-ticks.
    t = Fraction(25, 36)
    weight = 10 * t**3 - 15 * t**4 + 6 * t**5
    assert abs(energy(3, 4) - energy(5, 0) - weight * U * 4 / 25) <= 3


def test_saddle_short_unit_vector() -> None:
    # The patch closes before this floor, so test the RM-17 direction
    # primitive directly. A 1/8 Å arm has half length under the 1/4 Å cap.
    from simtheory.contracts.reactive_md.transfer import _unit

    assert _unit((0, -Q // 8, 0), S // 8) == (0, -U // 2, 0)
    assert _unit((0, -Q // 4, 0), S // 4) == (0, -U, 0)


def test_saddle_screening() -> None:
    # Each added arm alone shuts off the same otherwise active star.
    def correction(*xs: int) -> int:
        sp = (O, H, H) if len(xs) == 3 else (O, H, H, O)
        graph = b.neighbours(BOX, tuple((x * Q // 8 % BOX, 0, 0) for x in xs))
        return md.TRANSFER_SADDLE.potential(sp, graph) - TRANSFER.potential(sp, graph)

    assert correction(0, 11, 19) != 0
    assert correction(0, 11, 19, 17) == 0  # occupied alternative arm on central H
    assert correction(0, 11, 19, -12) == 0  # OO distance 1.50 Å
    assert correction(0, 11, 3) == 0  # fold HH back, distal H only 3/8 Å from O
    assert correction(0, 11, 15) == 0  # HH at the 0.50 Å window onset


def _chain(left: float, oo: float, right: float) -> State:
    # Each H is at the outside of an oxygen pair. Use a bent,
    # noncoplanar arrangement and the case 3 permanent atom order.
    pos = ((oo, 0, right), (0, left, 0), (0, 0, 0), (oo, 0, 0))
    xyz = tuple(sub.vector(*(qct.BOX // 2 + round(Q * d) for d in point)) for point in pos)
    return State(qct.BOX, qct.SP[3], xyz, (ZERO,) * 4)


def test_coupled_asymptotes() -> None:
    from simtheory.rm10_minima import _edges

    for sp, point in (
        ((H, O, O), (0.96966, 1.331, 104.5)),
        ((H, O, O, H), (0.96966, 1.4518, 0.96966, 104.5, 104.5, 113.7)),
        ((H, O, O, H), (0.96966, 5.0, 0.96966, 104.5, 104.5, 113.7)),
    ):
        g = _edges(point, 1)
        assert md.COUPLED.potential(sp, g) == TRANSFER.potential(sp, g)
    for s in (
        _chain(0.96966, 1.4518, 0.96966),
        _chain(0.85, 3.0, 1.19),
        _chain(0.96966, 1.331, 5.0),
        State(BOX, (H, H, O, O), (_xyz(0), _xyz(0.74144), _xyz(5), _xyz(6.20752)), (ZERO,) * 4),
        # A shared H between two O cannot make a two-H alternative.
        State(BOX, (H, O, O), (_xyz(0.6, 0.9), ZERO, _xyz(1.28)), (ZERO,) * 3),
    ):
        assert md.COUPLED.forces(s) == TRANSFER.forces(s)


def test_coupled_signed_work() -> None:
    def delta(r: float) -> int:
        s = _chain(0.96966, r, 1.16)
        return md.COUPLED.forces(s).potential - TRANSFER.forces(s).potential

    assert delta(1.33) > delta(1.44) > 0 > delta(1.46) > delta(1.61)
    assert delta(2.01) == 0
    assert md.COUPLED.forces(_chain(0.82, 1.33, 0.97)) != TRANSFER.forces(_chain(0.82, 1.33, 0.97))


def test_coupled_symmetries() -> None:
    law = md.COUPLED
    for s in (frame(), _chain(0.88, 1.38, 1.11), _chain(1.44, 1.79, 0.96)):
        f = law.forces(s)
        assert f == _oracle(s, law.potential)
        assert all(sum(row) == 0 for row in zip(*f.kick, strict=True))
        mid = s.box // 2
        xyz = tuple(((mid - y) % s.box, (x - mid) % s.box, (z - mid) % s.box) for x, y, z in reversed(s.x))
        g = law.forces(replace(s, x=xyz, species=s.species[::-1]))
        assert g.potential == f.potential
        assert g.kick == tuple((-y, x, z) for x, y, z in reversed(f.kick))
        far = (9 * Q, 8 * Q, 10 * Q)
        t = replace(s, x=(*s.x, far), species=(*s.species, O), p=(*s.p, ZERO))
        assert law.forces(t) == replace(f, kick=(*f.kick, ZERO))


def test_coupled_block() -> None:
    law = md.COUPLED
    s = _chain(0.85, 1.44, 1.13)
    parent = law.start(s, Fraction(1, 10))
    r = law.audit_block(parent)
    assert law.RULESET == r.ruleset == 0x434D000B and r.domain == b"st-chem-v11"
    assert law.verify(parent, r) == r.state and law.undo(r) == parent
    assert r.energies[0] == parent.reference and r.parent == parent.root()
    cycle = parent.cycle
    for j in range(8):
        f = _oracle(cycle.frame, law.potential)
        assert cycle.numerator(f) == r.energies[j]
        cycle = cycle._advance(f)[0]
    assert cycle == r.state.cycle and cycle.numerator(law.forces(cycle.frame)) == r.energies[-1]
    with pytest.raises(ValueError):
        law.verify(parent, replace(r, bounds=(*r.bounds[:-1], r.bounds[-1] + 1)))
    free = law.start(State(BOX, (H,), (ZERO,), ((1, 2, 3),)), Fraction(1, 10))
    new: Any = law.audit_block(free)
    old: Any = TRANSFER.audit_block(free)
    assert new.state == old.state and new.root() != old.root()
    with pytest.raises(ValueError):
        law.verify(free, old)
    with pytest.raises(ValueError):
        TRANSFER.verify(free, new)


@pytest.mark.parametrize("case,transition", _FRAMES)
def test_coupled_native(case: int, transition: bool) -> None:
    pytest.importorskip("experiments._qct")
    s = _encounter(case, transition)
    f = md.COUPLED.forces(s)
    assert f == _oracle(s, md.COUPLED.potential)
    if case < 3:
        assert f == TRANSFER.forces(s)
    st = sub.Subcycle(8, s)
    for _ in range(8):
        result = md.COUPLED.forces(st.frame)
        assert result.kick == rm.advance(11, case, st.frame, -1)
        st = st._advance(result)[0]
    assert (st.frame.x, st.frame.p) == rm.advance(11, case, s, 8)[-2:]
    assert rm.launch(11, case, 1500, 990001) == rm.launch(9, case, 1500, 990001)


def test_coupled_halo_and_dense() -> None:
    from random import Random

    pytest.importorskip("experiments._qct")
    rng = Random(31122026)
    for i in range(-2, 3):
        for s in (_chain(1.68 + i / Q, 1.50, 1.0), _chain(1.2, 2 + i / Q, 0.9)):
            f = md.COUPLED.forces(s)
            assert f == _oracle(s, md.COUPLED.potential)
            assert f.kick == rm.advance(11, 3, s, -1)
    for case in (3, 4):
        frame0 = _encounter(case)
        for j in range(128):
            xyz = tuple(
                sub.vector(*(u + rng.randint(-Q // 2, Q // 2) for u in x)) for x in frame0.x
            )
            s = replace(frame0, x=xyz)
            for code, law in ((8, ATCT), (9, TRANSFER), (10, md.TRANSFER_SADDLE), (11, md.COUPLED)):
                kick = law.forces(s).kick
                assert kick == rm.advance(code, case, s, -1), (case, j, code)


def _coupled_oracle() -> None:
    # Independent rational evaluation of the frozen correction, and
    # unmutated native impulses for its placement in the choice sum.
    from simtheory.contracts.reactive_md import coordination as co

    for oo in (1.14, 1.26, 1.449, 1.56, 1.77, 1.97):
        for a, c in ((0.84, 0.96966), (1.13, 0.96), (0.973, 1.46)):
            r, u, v = (round(t * Q) << 64 for t in (oo, a, c))
            w = _well8(4, r)[1]
            x, y = _well8(1, u)[0], _well8(1, v)[0]
            e = max(0, x + y + round(Fraction(4411 * S, 500)))
            d = round(Fraction(e**2, e + round(Fraction(S, 100))))
            k = round(Fraction(467 * S, 125))
            amp = round(Fraction(d * k, d + k))
            z = Fraction(b.taper(100 * r, 120, 170), S)
            expected = round(Fraction(w, S) * round(amp * (2 * z - 1)))
            assert co._coupling(r, w, x, y) == expected
    for s in (_chain(0.86, 1.36, 1.17), _chain(1.35, 1.71, 0.97), _encounter(3)):
        assert md.COUPLED.forces(s).kick == rm.advance(11, 3, s, -1)


_FLOW_MUTANTS = (
    ("remove", "return nearest(w * signed, S)", "return 0"),
    ("reverse", "w * signed", "-w * signed"),
    ("left", "left + right", "2 * left"),
    ("right", "left + right", "2 * right"),
    ("ground", "8822 * S", "8812 * S"),
    ("rolloff", "10 * S", "100 * S"),
    ("square", "excess * excess", "excess * S"),
    ("cap", "3736 * S", "2114 * S"),
    ("saturation", "cap + smooth", "cap + 2 * smooth"),
    ("onset", "r, 120, 170", "r, 110, 170"),
    ("end", "r, 120, 170", "r, 120, 180"),
    ("offset", "170) - S", "170)"),
    ("occupancy", "w * signed", "S * signed"),
    ("round", "nearest(w * signed, S)", "(w * signed) // S"),
    ("disconnect", "elif self.coupled:", "elif False:"),
    ("double", "well += _coupling", "well += 2 * _coupling"),
    ("wrong_arm", "r, w, left, right", "r, w, right, right"),
    ("omit_weight", "well += _coupling(r, w,", "well += _coupling(r, S,"),
)


@pytest.mark.parametrize("name,before,after", _FLOW_MUTANTS, ids=[v[0] for v in _FLOW_MUTANTS])
def test_coupled_mutant(name: str, before: str, after: str, monkeypatch: pytest.MonkeyPatch) -> None:
    import inspect

    from simtheory.contracts.reactive_md import coordination as co

    pytest.importorskip("experiments._qct")
    _coupled_oracle()
    attr = "_Stencil8" if name in {"disconnect", "double", "wrong_arm", "omit_weight"} else "_coupling"
    source = inspect.getsource(getattr(co, attr))
    assert source.count(before) == 1
    scope = dict(vars(co))
    exec(compile(source.replace(before, after), name, "exec"), scope)
    monkeypatch.setattr(co, attr, scope[attr])
    # Compile errors, unrelated exceptions and skips cannot count as kills.
    with pytest.raises(AssertionError):
        _coupled_oracle()


def _spin_fixture() -> State:
    mid = qct.BOX // 2
    coords = ((0.32, 1.32, 0.4), (-0.56, 0.68, 0.16), (0, 0, 0), (1.75, 0.04, -0.05))
    return State(qct.BOX, qct.SP[3], tuple(sub.vector(*(mid + round(Q * z) for z in p)) for p in coords), (ZERO,) * 4)


def _spin_energy(sp: Species, graph: Graph, spin: int) -> int:
    # Independent nearest-even oracle, including every intermediate rounding.
    def quant(value: int) -> int:
        return round(Fraction(value * U, S))

    def mul(x: int, y: int) -> int:
        return round(Fraction(x * y, U))

    r = {e: isqrt(sum(x*x for x in d) << 128) for e, d in graph.items()}
    w = {e: quant(_well8(sp[e[0]] + sp[e[1]], q)[1]) for e, q in r.items()}
    gate = quant(b.taper(100 * r.get((2, 3), 3*S), 160, 200))
    scale = round(Fraction((265 if spin == 1 else 5105) * U, 1000))
    h = int(spin == 1)
    level = sum(w.get((h, o), 0) for o in (2, 3))
    if h:
        level = mul(w.get((0, 1), 0), level)
    return TRANSFER.potential(sp, graph) + mul(mul(scale, gate), level)


def _draw_oracle() -> None:
    from simtheory.contracts.reactive_md import spin as mod

    for index in range(48):
        seed, counter = index + 2**72, index + 13
        word = blake2b(counter.to_bytes(8, "little"), key=seed.to_bytes(16, "little"),
                       digest_size=32, person=b"st-chem-v13").digest()
        assert mod.draw(seed, counter) == (1, 3, 3, 3)[int.from_bytes(word, "little") % 4]


def _force_oracle() -> None:
    from functools import partial

    from simtheory.contracts.reactive_md import spin as mod

    reference = _spin_fixture()
    for st in (reference, replace(reference, x=(reference.x[0], reference.x[1], reference.x[3], reference.x[2]))):
        graph = b.neighbours(st.box, st.x)
        for spin in (1, 3):
            expected = _spin_energy(st.species, graph, spin)
            assert mod.potential(st.species, graph, spin) == expected
            assert mod.forces(st, spin) == _oracle(st, partial(_spin_energy, spin=spin))


def _contact_oracle() -> None:
    from simtheory.contracts.reactive_md import spin as mod

    for delta in (-1, 0, 1):
        x = ((2*Q+delta, 0, 0), (10*Q, 0, 0), ZERO, (15*Q, 0, 0))
        assert mod.touching(State(BOX, qct.SP[3], x, (ZERO,)*4)) == (delta <= 0)
    seam = ((BOX-Q, 0, 0), (Q, 0, 0), (12*Q, 0, 0), (19*Q, 0, 0))
    assert mod.touching(State(BOX, qct.SP[3], seam, (ZERO,)*4))


_SPIN_MUTANTS = (
    ("half", "draw", "& 3", "& 1"),
    ("wrong_byte", "draw", "word[0]", "word[1]"),
    ("swap_spin", "draw", "1 if", "3 if"),
    ("ignore_counter", "draw", "_unsigned(counter, 8)", "bytes(8)"),
    ("ignore_seed", "draw", "_unsigned(seed, 16)", "bytes(16)"),
    ("domain", "draw", "person=DOMAIN", "person=b'wrong'"),
    ("strict_contact", "touching", "<=", "<"),
    ("outside_contact", "touching", "(2 * b.Q)", "(2 * b.Q + 1)"),
    ("miss_HH", "touching", "i == 0", "i == 0 and _ != 1"),
    ("wrong_gate", "_patch", "160, 200", "150, 200"),
    ("no_gate", "_patch", "gate = _fall(_radius(edges[2, 3]), 160, 200)", "gate = b.U"),
    ("singlet_height", "_patch", "265, 1000", "266, 1000"),
    ("triplet_height", "_patch", "5105, 1000", "5104, 1000"),
    ("wrong_H", "_patch", "weight(0, 2)", "weight(1, 2)"),
    ("lose_far_O", "_patch", "weight(0, 3)", "0"),
    ("lose_resident", "_patch", "weight(1, 3)", "0"),
    ("no_HH", "_patch", "weight(0, 1)", "b.U"),
    ("switch", "_patch", "spin == 1", "spin == 3"),
    ("one_sided", "forces", "edges[e] = _change(d, k, -1)", "edges[e] = d"),
    ("flip_kick", "forces", "kick[i][k] +=", "kick[i][k] -="),
    ("no_reaction", "forces", "kick[j][k] -= diff", "kick[j][k] -= 0"),
)


@pytest.mark.parametrize("name,fn,before,after", _SPIN_MUTANTS, ids=[m[0] for m in _SPIN_MUTANTS])
def test_spin_mutant(name: str, fn: str, before: str, after: str, monkeypatch: pytest.MonkeyPatch) -> None:
    import inspect

    from simtheory.contracts.reactive_md import spin as mod

    oracle = {"draw": _draw_oracle, "touching": _contact_oracle}.get(fn, _force_oracle)
    oracle()
    source = inspect.getsource(getattr(mod, fn))
    assert source.count(before) == 1
    scope = dict(vars(mod))
    exec(compile(source.replace(before, after), name, "exec"), scope)
    monkeypatch.setattr(mod, fn, scope[fn])
    with pytest.raises(AssertionError):
        oracle()


def test_spin_block() -> None:
    from simtheory.contracts.reactive_md import SPIN_WEIGHTED as law

    # The first crossing occurs four ticks into a free-flight block.
    dx = 123456
    x = ((2*Q + 4*dx, 0, 0), ZERO, (12*Q, 0, 0), (17*Q, 0, 0))
    p = ((-dx * 128 * b.MASS[H], 0, 0), ZERO, ZERO, ZERO)
    st = State(BOX, qct.SP[3], x, p)
    a = law.genesis(sub.Subcycle(8, st), 0, 41, 2)
    r = law.audit_block(a)
    assert a.contact == -1 and a.spin == 0 and r.state.contact == 4 and r.state.spin == law.draw(41, 2)
    assert r.domain == b"st-chem-v13" and r.ruleset == law.RULESET == 0x434D000D and law.ID == 14
    assert law.verify(a, r) == r.state and law.undo(r) == a
    assert law.apply_block(r.state).contact == 4
    assert a.root() != replace(a, seed=42).root() != replace(a, counter=1).root()
    assert r.root() != replace(r, state=replace(r.state, contact=3)).root()
    for bad in (replace(r, state=replace(r.state, contact=3)), replace(r, parent="0" * 64),
                replace(r, energies=(1, *r.energies[1:])), replace(r, counts=(1,)*4),
                replace(r, bounds=(False, *r.bounds[1:]))):
        with pytest.raises(ValueError):
            law.verify(a, bad)
    with pytest.raises(ValueError):
        law.verify(replace(a, counter=1), r)
    for bad_seed in (-1, True, 1 << 128, 1.25):
        with pytest.raises(ValueError):
            law.draw(bad_seed)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        law.draw(0, 1 << 64)
    with pytest.raises(ValueError):
        replace(r.state, spin=4-r.state.spin)
    with pytest.raises(ValueError):
        replace(r.state, contact=-1, spin=0)
    with pytest.raises(ValueError):
        law.forces(_encounter(4), 1)
    with pytest.raises(ValueError):
        rm.force(14, st)


def test_spin_history_and_audit() -> None:
    from simtheory.contracts.reactive_md import SPIN_WEIGHTED as law

    for code in (1, 3):
        seed = next(i for i in range(100) if law.draw(i) == code)
        s = _chain(1.16, 1.51, 1.21)
        origin = law.start(s, Fraction(1, 10), seed)
        assert origin.spin == code and origin.contact == 0
        r = law.audit_block(origin)
        assert law.undo(r) == origin
        assert r.state.boundary.cycle.frame.momentum() == s.momentum()
        assert law.apply_block(r.state).spin == code
        with pytest.raises(ValueError, match="energy band"):
            law.audit_block(law.start(s, 0, seed))
        # A recorded hit survives an outward recrossing.
        x = ((2*Q, 0, 0), ZERO, (12*Q, 0, 0), (17*Q, 0, 0))
        p = ((128*b.MASS[H]*Q//32, 0, 0), ZERO, ZERO, ZERO)
        start = law.genesis(sub.Subcycle(8, State(BOX, qct.SP[3], x, p)), 0, seed)
        out = law.audit_block(start)
        assert out.state.spin == code and out.state.contact == 0 and law.undo(out) == start


def test_spin_native() -> None:
    from random import Random

    native = pytest.importorskip("experiments._qct")
    g = Random(212026)
    pts = [_spin_fixture(), _encounter(3)]
    for k in range(-2, 3):
        pts.extend((_chain(1.68 + k/Q, 1.4, 1.15), _chain(1.1, 2+k/Q, 1.12)))
    for _ in range(72):
        xyz = tuple(sub.vector(*(u + g.randint(-Q//3, Q//3) for u in x)) for x in _spin_fixture().x)
        pts.append(replace(pts[0], x=xyz))
    for s in pts:
        for spin in (0, 1, 3):
            kick = md.SPIN_WEIGHTED.forces(s, spin).kick
            assert kick == native.run(14, 3, s.x, s.p, -1, 4, 5, rm.tables(), 0, spin)
            assert all(sum(axis) == 0 for axis in zip(*kick, strict=True))
    for spin in (1, 3):
        st = _chain(1.15, 1.73, 1.07)
        cycle = sub.Subcycle(8, st)
        for _ in range(24):
            cycle, _ = cycle._advance(md.SPIN_WEIGHTED.forces(cycle.frame, spin))
        assert (cycle.frame.x, cycle.frame.p) == native.run(14, 3, st.x, st.p, 24, 4, 5, rm.tables(), 0, spin)[-2:]
        early, late = native.run(14, 3, st.x, st.p, -3, 4, 6, rm.tables(), 24, spin)
        assert early[0] == 6 and late[0] == 24
        assert late[-2:] == (cycle.frame.x, cycle.frame.p)


def test_spin_windows() -> None:
    native = pytest.importorskip("experiments._qct")
    mid = qct.BOX // 2
    for points, expected in (((0, 2.09, -0.97, 3.06), 4), ((0, -0.74, 2.09, 3.30), 5),
                             ((-0.97, 5, 0, 1.33), 2), ((-0.97, 0.97, 0, 4), 6)):
        x = tuple((mid + round(z * Q), mid, mid) for z in points)
        p = tuple((128 * b.MASS[e] * round(.02*Q) if z > 2 else 0, 0, 0)
                  for e, z in zip(qct.SP[3], points, strict=True))
        for law, spin in ((9, 0), (14, 1), (14, 3)):
            short, long = native.run(law, 3, x, p, -3, 4, 5, rm.tables(), 6, spin)
            assert long[1] == expected
            if expected in (4, 5):
                assert short[:4] == (5, 0, 0, -1) and long[:4] == (10, expected, 0, 6)
            else:
                assert short == long and long[:4] == (4, expected, 0, 0)
    # Formed at contact. The outgoing fragment carries its H through OO loss.
    x = tuple((mid + round(z * Q), mid, mid) for z in (-.97, 2.43, 0, 1.46))
    p = tuple((128*b.MASS[e]*round(.02*Q) if i in (1, 3) else 0, 0, 0) for i, e in enumerate(qct.SP[3]))
    short, long = native.run(9, 3, x, p, -3, 4, 5, rm.tables(), 60, 0)
    assert short[4:6] == (0, -1) and long[4] == 0 and 5 < long[5] <= long[3] and long[1] == 4
    with pytest.raises(ValueError):
        native.run(14, 3, x, p, -3, 4, 5, rm.tables(), 60, 0)


def test_spin_decision() -> None:
    from experiments.rm15_score import gate21

    assert gate21(100, 40, True)[-1]
    assert not gate21(100, 40, False)[-1]
    assert not gate21(100, 40, True, extrapolate=True)[-1]
    assert not gate21(60, 20, True)[-1]
    assert not gate21(100, 60, True)[-1]
    assert not gate21(100, 0, True)[-1]
    assert not gate21(100, 10, True)[-1]
    assert not gate21(600, 150, True)[-1]


def test_spin_windows_data(tmp_path: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    """Small synthetic data test of both the scorer and its fail-closed input."""
    import csv
    import math
    from random import Random

    from experiments import rm15_score as scorer

    monkeypatch.setattr(scorer, "N21", (1, 1, 1, 2, 1))
    raw = tmp_path / "observed.tsv"
    lines = ["\t".join(rm.RAW21)]
    for c, n in enumerate(scorer.N21):
        for i in range(n):
            seed = 2120261230000000 + c*1000000 + i
            rng = Random(seed)
            impact = qct.RADIUS[c] * math.sqrt(rng.random())
            energy = -qct.KB * 1500 * (math.log(1-rng.random()) + math.log(1-rng.random()))
            for law, d in scorer.ARMS21:
                fields = (law, c, i, d, seed, f"{seed:064x}", impact, energy)
                obs = (16, 0, -1, -1, -1, -1, -1, 0, 0, 0)
                if c == 3:
                    spin = md.SPIN_WEIGHTED.draw(seed) if law == 14 else 0
                    if i == 0:
                        obs = (rm.WAIT + 30, 5, 20, 10, -1, -1, 8194, 0, spin, 0)
                    elif d == 300:
                        obs = (rm.LIMIT + 20, 0, 20, -1, 29, -1, 8452, 0, spin, 0)
                    else:
                        obs = (rm.WAIT + 40020, 4, 20, 40000, 29, 39000, 260, 0, spin, 0)
                lines.append("\t".join(map(str, fields + obs)))
    raw.write_text("\n".join(lines) + "\n")
    scorer.score21(raw, tmp_path / "summary")
    with (tmp_path / "summary_times.tsv").open() as f:
        times = list(csv.DictReader(f, delimiter="\t"))
    assert len(times) == 8 and times[0]["missing_given_formed"] == "1"
    assert times[-1]["n"] == times[-1]["le500"] == "1"
    for bad in (lines[:-1], lines + lines[-1:]):
        raw.write_text("\n".join(bad) + "\n")
        with pytest.raises(ValueError):
            scorer.read21(raw)
    for column, value in ((4, "1"), (5, "0"*64), (7, "nan"), (9, "3"), (11, "-1"), (13, "28"),
                          (14, "8452"), (16, "0"), (17, "inf")):
        damaged = lines.copy()
        row = damaged[-5].split("\t")
        row[column] = value
        damaged[-5] = "\t".join(row)
        raw.write_text("\n".join(damaged) + "\n")
        with pytest.raises(ValueError):
            scorer.read21(raw)


def test_spin_entry_and_ledger() -> None:
    """Native switch on an internal contact tick and two translated ledgers."""
    native = pytest.importorskip("experiments._qct")
    mid = qct.BOX // 2
    # Start one free step outside 2 Å. The prepared target has no HH contact.
    x = tuple((mid + round(z * Q), mid, mid) for z in (-2.01, 2.30, 0.0, 1.33))
    p = ((128*b.MASS[H]*round(.025*Q), 0, 0), ZERO, ZERO, ZERO)
    st = State(qct.BOX, qct.SP[3], x, p)
    for spin in (1, 3):
        a, z = native.run(14, 3, x, p, -3, 4, 7, rm.tables(), 20, spin)
        assert a[2] == z[2] == 1 and a[0] == 8 and z[0] == 21
        cycle = sub.Subcycle(8, st)
        for tick in range(21):
            f = md.SPIN_WEIGHTED.forces(cycle.frame, spin if tick >= 1 else 0)
            cycle, _ = cycle._advance(f)
            if tick == 7:
                assert a[-2:] == (cycle.frame.x, cycle.frame.p)
        assert z[-2:] == (cycle.frame.x, cycle.frame.p)
        initial = _spin_fixture()
        seam = replace(initial, x=tuple(sub.vector(*((u-mid) % qct.BOX for u in pt)) for pt in initial.x))
        assert md.SPIN_WEIGHTED.forces(initial, spin) == md.SPIN_WEIGHTED.forces(seam, spin)
        assert md.SPIN_WEIGHTED.forces(initial, spin) != md.TRANSFER.forces(initial)
