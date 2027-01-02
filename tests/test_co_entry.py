"""Behavioral regression checks for RM-48. No source pins or native kernels."""

from __future__ import annotations

import math
from dataclasses import replace
from fractions import Fraction

import pytest

from simtheory.contracts import reactive_bend as b, reactive_md as md, reactive_subcycle as sub
from simtheory.contracts.reactive_md import (
    abstraction,
    bond_order as bo,
    carbon,
    co_entry as ce,
    hoco_path,
    mixed,
    valence,
)

Q, BOX, Z = b.Q, 20 * b.Q, b.ZERO
LAW = md.CO_ENTRY
TRANS = (Z, (-709, 939, 0), (1339, 0, 0), (1633, -915, 0))
ACID = (*TRANS, (-550, -953, 0))
METHANOL = (Z, (1370, 0, 0), (-363, 1028, 0), (-363, -514, 890), (-363, -514, -890), (1700, -904, 0))
FORMYL = ((-1090, 0, 0), Z, (1200, 0, 0))


def sp(kinds: str) -> tuple[int, ...]:
    return tuple(map("HONC".index, kinds))


def place(points: sub.Vecs) -> sub.Vecs:
    return tuple(sub.vector(*(BOX // 2 + b.nearest(v * Q, 1000) for v in p)) for p in points)


def test_parent_energies() -> None:
    # A half-contact competitor probes the pi ration, methanol the OH norm.
    for names, points, expected in (
        ("CCC", (Z, (1250, 0, 0), (3050, 0, 0)), -4822989842697682944),
        ("COHHHH", METHANOL, -12669568115235295922),
        (
            "NNHHHH",
            (Z, (1420, 0, 0), (-380, 624, 712), (-380, 624, -712), (1800, -712, 624), (1800, 712, 624)),
            -9577236517851496448,
        ),
    ):
        assert bo.evaluate(sp(names), mixed.neighbours(BOX, place(points)), seed=7).potential == expected


def test_parent_stagger() -> None:
    x = place((Z, (1200, 0, 0), (-1060, 0, 0), (2260, 0, 0)))
    f = bo.Frame(BOX, sp("CCHH"), x, (Z,) * 4, seed=29, temperature=2500)
    law = bo.BOND_ORDER_VALENCE
    state = law.start(f, Fraction(1, 10))
    assert f.forces().potential == -10175900056064884736
    assert state.frame.p == sub.scale(f.forces().kick, law.N - 1)
    assert state.reference == -10026376386356003391234424523724654


@pytest.mark.parametrize(
    "names, points",
    [
        ("HCO", ((-1550, 60, 0), Z, (1150, 0, 0))),
        ("CCO", ((-1770, 25, -23), Z, (1190, 0, 0))),
        ("NCO", ((-1630, 50, 0), Z, (1250, 0, -40))),
        ("HCOH", ((-1530, 95, 0), Z, (1170, 25, 0), (2710, 0, 0))),
        ("COHH", (Z, (1190, 0, 0), (-1340, 0, 0), (0, 1640, 70))),
        ("COOH", TRANS),
        ("COOH", (Z, (-709, 939, 0), (1690, 0, 0), (1984, -915, 0))),
        ("COOH", (Z, (-709, 939, 0), (1339, 0, 0), (1800, -1410, 10))),
        ("COOHH", (*TRANS, (-850, -1410, 50))),
        ("COOHH", ACID),
    ],
)
def test_gradient(names: str, points: sub.Vecs) -> None:
    x = place(points)
    species = sp(names)
    graph = mixed.neighbours(BOX, x)
    ev = ce.evaluate(species, graph, seed=7)
    assert all(sum(col) == 0 for col in zip(*ev.kick, strict=True))
    assert ev == ce.evaluate(species, dict(reversed(list(graph.items()))), seed=7)
    rev = ce.evaluate(species[::-1], mixed.neighbours(BOX, x[::-1]), seed=7, ids=tuple(reversed(range(len(x)))))
    assert ev.potential == rev.potential and ev.kick == rev.kick[::-1]
    h = Q >> 15
    for i, p in enumerate(x):
        for k in range(3):
            values: list[int] = []
            for shift in (-h, h):
                y = list(x)
                y[i] = sub.vector(*(v + (shift if j == k else 0) for j, v in enumerate(p)))
                values.append(LAW.potential(species, mixed.neighbours(BOX, tuple(y)), seed=7))
            fd = (values[0] - values[1]) * Q / (2 * h * b.U)
            assert math.isclose(ev.kick[i][k] / (1 << 28), fd, abs_tol=4e-4, rel_tol=4e-4), (
                i,
                k,
                fd,
                ev.kick[i][k] / (1 << 28),
            )


def test_isolation_and_exact_subtraction() -> None:
    g = mixed.neighbours(BOX, place(TRANS))
    assert ce.evaluate(sp("COOH"), g) == valence.evaluate(sp("COOH"), g)
    g = mixed.neighbours(BOX, place(ACID))
    species = sp("COOHH")
    a = ce.evaluate(species, g)
    parent = abstraction.evaluate(species, g)
    path = hoco_path._path_evaluate(species, g, set(range(5)))
    bare = carbon._evaluate(species, g, set(range(5)))
    assert path.potential < bare.potential - 2 * b.U
    assert a.potential == parent.potential - path.potential + bare.potential
    assert a.kick == b.plus(b.plus(parent.kick, path.kick, -1), bare.kick)
    far = place((*TRANS, (7100, 0, 0)))
    diag = ce.evaluate(species, mixed.neighbours(BOX, far))
    alone = ce.evaluate(species[:-1], mixed.neighbours(BOX, far[:-1]))
    assert diag.potential == alone.potential and diag.kick == (*alone.kick, Z)


def test_spectator_mark() -> None:
    species = sp("HCON")
    graph = mixed.neighbours(BOX, place((*FORMYL, (2450, 0, 0))))
    seen: set[bool] = set()
    for j in range(30):
        ids = (99, 100, 101, j)
        spectator = mixed.marks(species, 9, 2500, ids)[3] == 6
        seen.add(spectator)

        def correction(g: dict[b.Edge, b.Vector], ids: tuple[int, ...] = ids) -> int:
            return (
                ce.evaluate(species, g, seed=9, temperature=2500, ids=ids).potential
                - abstraction.evaluate(species, g, seed=9, temperature=2500, ids=ids).potential
            )

        assert (correction(graph) == correction({e: d for e, d in graph.items() if e != (2, 3)})) is spectator
    assert seen == {False, True}


def test_boundary_and_domain() -> None:
    assert (LAW.ID, LAW.RULESET, LAW.DOMAIN) == (31, 0x434D001E, b"st-chem-v30")
    args = BOX, sp("HCO"), place(FORMYL), (Z,) * 3
    f = ce.Frame(*args, seed=31)
    prev = abstraction.Frame(*args, seed=31)
    assert f.root() != prev.root()
    state = LAW.start(f, Fraction(1, 100))
    block = LAW.audit_block(state)
    assert LAW.verify(state, block) == block.state
    assert LAW.undo(block) == state
    assert block.state.frame.momentum() == state.frame.momentum()
    with pytest.raises(ValueError):
        LAW.start(prev, 1)
    with pytest.raises(ValueError):
        LAW.verify(state, replace(block, parent="0" * 64))


@pytest.mark.parametrize(
    "names, points, expected",
    [
        ("COOH", TRANS, -9764802106956958507),
        ("COOHH", ACID, -12799899276281367339),
        ("HCO", FORMYL, -6963292288049479680),
        ("HCO", ((-1635, 0, 0), Z, (1160, 0, 0)), -6324322016685981696),
        ("CCO", ((-1720, 0, 0), Z, (1128, 0, 0)), -6652011918344585216),
        ("NCO", ((-1665, 0, 0), Z, (1128, 0, 0)), -6763919268207656960),
    ],
)
def test_entry_energies_and_seams(names: str, points: sub.Vecs, expected: int) -> None:
    x = place(points)
    wrapped = tuple(sub.vector(*((k + BOX // 2) % BOX for k in p)) for p in x)
    ev = ce.evaluate(sp(names), mixed.neighbours(BOX, x), seed=7)
    assert ev.potential == expected
    assert ce.evaluate(sp(names), mixed.neighbours(BOX, wrapped), seed=7) == ev


def test_disconnected_and_inactive() -> None:
    # A remote CH4 subgraph and an aligned HCO across a periodic seam.
    left = place(FORMYL)
    right = place(((6000, 0, 0), (6615, 615, 615), (6615, -615, -615), (5385, 615, -615), (5385, -615, 615)))
    a = ce.evaluate(sp("HCO"), mixed.neighbours(BOX, left))
    b0 = ce.evaluate(sp("CHHHH"), mixed.neighbours(BOX, right))
    assert b0 == abstraction.evaluate(sp("CHHHH"), mixed.neighbours(BOX, right))
    both = ce.evaluate(sp("HCOCHHHH"), mixed.neighbours(BOX, left + right))
    assert both.potential == a.potential + b0.potential and both.kick == a.kick + b0.kick
    # Guard the last Q32 radial knot, where a switched attraction may round to zero.
    e = (0, 1)
    zero = bo._Weight(0, {e: 0})
    assert ce._ratio(e, {e}, {e: zero}) == bo._ZERO
    assert ce.evaluate(sp("CO"), {}) == b.Evaluation(0, (Z, Z), ())


def test_partial_hoco_does_not_release_the_calibrated_pair_term() -> None:
    # At s = 1.68 Å a second multiplication by the contact function
    # used to create a false minimum with a disconnected bond census.
    for shift in (200, 340, 450, 600, 740):
        points = (*TRANS[:2], (1339 + shift, 0, 0), (1633 + shift, -915, 0))
        graph = mixed.neighbours(BOX, place(points))
        assert ce.evaluate(sp("COOH"), graph) == valence.evaluate(sp("COOH"), graph)
