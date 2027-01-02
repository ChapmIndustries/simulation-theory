"""Native-free behaviour and exact ledger tests for VALENCE_SCREEN."""

from __future__ import annotations

import math
from dataclasses import replace
from fractions import Fraction

import pytest

from simtheory.contracts import reactive_bend as b, reactive_md as md, reactive_subcycle as sub
from simtheory.contracts.reactive_md import valence_screen as vs, mixed, co_entry, abstraction

BOX, Z = 20 * b.Q, b.ZERO
T = (Z, (-709, 939, 0), (1339, 0, 0), (1633, -915, 0))
CASES = [
    ("COOH", T),
    ("COOH", (*T[:3], (1730, 915, 10))),
    ("COOH", (*T[:2], (1690, 0, 0), (1984, -915, 0))),
    ("COOH", (*T[:3], (1790, -1410, 17))),
    ("COOHH", (*T, (-550, -953, 0))),
    ("COOHH", (*T, (-735, -1475, 20))),
    ("COOHH", (*T, (2000, -2050, 30))),
    ("COOHHH", (*T, (-646, -1298, 0), (-976, -1962, 0))),
    ("COOHHH", (*T, (-715, -1435, 20), (-1316, -2638, 50))),
    ("NHHHH", (Z, (1070, 0, 0), (-338, 962, 0), (-338, -481, 833), (2370, 0, 0))),
    ("COOH", (Z, (-1020, 670, 0), (1340, 0, 0), (337, 1210, 0))),
    ("COOHH", (*T, (-1690, 1940, 80))),
    ("COOOH", (Z, (-709, 939, 0), (1339, 0, 0), (-840, -1445, 300), (1633, -915, 0))),
]


def place(points: sub.Vecs) -> sub.Vecs:
    return tuple(sub.vector(*(BOX // 2 + b.nearest(v * b.Q, 1000) for v in p)) for p in points)


def species(names: str) -> tuple[int, ...]:
    return tuple(map("HONC".index, names))


PIN = [
    -9764744300422220587,
    -9687372904851731375,
    -9113899823725529899,
    -7172408710828265481,
    -11717001925852384043,
    -10147662966824618795,
    -9722489929356474480,
    -11684599141139712944,
    -10069814279347013857,
    -7053019979274981583,
    -7863166031430579123,
    -10906764041962566832,
    -10654091000962599723,
]


@pytest.mark.parametrize("case", range(len(CASES)))
def test_force_and_energy(case: int) -> None:
    name, points = CASES[case]
    sp, x = species(name), place(points)
    graph = mixed.neighbours(BOX, x)
    ev = vs.evaluate(sp, graph, seed=7)
    assert ev.potential == PIN[case]
    assert ev.bonds == abstraction.evaluate(sp, graph, seed=7).bonds
    assert all(sum(v) == 0 for v in zip(*ev.kick, strict=True))
    assert ev == vs.evaluate(sp, dict(reversed(list(graph.items()))), seed=7)
    rev = vs.evaluate(sp[::-1], mixed.neighbours(BOX, x[::-1]), seed=7, ids=tuple(reversed(range(len(sp)))))
    assert (ev.potential, ev.kick) == (rev.potential, rev.kick[::-1])
    wrapped = tuple(sub.vector(*((k + BOX // 2) % BOX for k in p)) for p in x)
    assert ev == vs.evaluate(sp, mixed.neighbours(BOX, wrapped), seed=7)
    h = b.Q >> 15
    for i, p in enumerate(x):
        for k in range(3):
            vals: list[int] = []
            for dx in (-h, h):
                y = list(x)
                y[i] = sub.vector(*(u + (dx if j == k else 0) for j, u in enumerate(p)))
                vals.append(vs.VALENCE_SCREEN.potential(sp, mixed.neighbours(BOX, tuple(y)), seed=7))
            fd = (vals[0] - vals[1]) * b.Q / (2 * h * b.U)
            assert math.isclose(fd, ev.kick[i][k] / (1 << 28), abs_tol=0.0002, rel_tol=0.0001)


def test_screen_only_on_valence_change() -> None:
    def correction(idx: int) -> tuple[int, sub.Vecs]:
        name, pts = CASES[idx]
        sp = species(name)
        graph = mixed.neighbours(BOX, place(pts))
        before, after = [m.evaluate(sp, graph) for m in (abstraction, vs)]
        return after.potential - before.potential, b.plus(after.kick, before.kick, -1)

    energy, kicks = correction(0)
    # A visitor at the hydroxyl H, or an intact H2 approaching C,
    # cannot switch off the internal residual or move any of its impulses.
    assert correction(6) == (energy, (*kicks, Z))
    assert correction(7) == (energy, (*kicks, Z, Z))
    assert correction(4)[0] != energy
    assert correction(5)[1][-1] != Z
    assert correction(8)[1][-1] != Z
    assert math.isclose(correction(9)[0] / b.U, -1.1899286823454531, abs_tol=1e-10)


def test_unchanged_entry_and_preparation() -> None:
    # O-side spectator preparation is set by id, even in a subgraph.
    sp = species("HCON")
    x = place(((-1530, 0, 0), Z, (1170, 0, 0), (2460, 0, 0)))
    g = mixed.neighbours(BOX, x)
    energies: set[int] = set()
    for temp in (2000, 2500):
        f = vs.Frame(BOX, sp, x, (Z,) * 4, seed=3, temperature=temp)
        ref = co_entry.evaluate(sp, g, seed=3, temperature=temp)
        assert f.forces() == ref
        assert vs.VALENCE_SCREEN.potential(sp, g, seed=3, temperature=temp) == ref.potential
        energies.add(ref.potential)
    assert len(energies) == 2
    ids = (10, 11, 12, 3)
    assert vs.evaluate(sp, g, seed=3, ids=ids) == vs.evaluate(sp, g, seed=3)
    assert vs.evaluate(sp, g, seed=3, ids=(10, 11, 12, 4), temperature=2500) != vs.evaluate(
        sp, g, seed=3, temperature=2500
    )


def test_components_and_zero() -> None:
    x = place(T)
    y = place(((5000, 0, 0), (5741, 0, 0)))
    sp = species("COOHHH")
    first = vs.evaluate(sp[:4], mixed.neighbours(BOX, x))
    second = vs.evaluate(sp[4:], mixed.neighbours(BOX, y))
    both = vs.evaluate(sp, mixed.neighbours(BOX, x + y))
    assert both.potential == first.potential + second.potential
    assert both.kick == first.kick + second.kick
    assert vs.evaluate(sp, {}) == b.Evaluation(0, (Z,) * 6, ())


def test_receipt_and_domain() -> None:
    law = md.VALENCE_SCREEN
    assert (law.ID, law.RULESET, law.DOMAIN) == (32, 0x434D001F, b"st-chem-v31")
    x = place(T)
    args = BOX, species("COOH"), x, (Z,) * 4
    f = vs.Frame(*args, seed=7)
    parent = co_entry.Frame(*args, seed=7)
    assert parent.root() != f.root()
    state = law.start(f, Fraction(1, 100))
    assert state.frame.p == sub.scale(f.forces().kick, law.N - 1)
    block = law.audit_block(state)
    assert law.verify(state, block) == block.state
    assert law.undo(block) == state
    assert block.state.frame.momentum() == state.frame.momentum()
    with pytest.raises(ValueError):
        law.start(parent, 1)
    with pytest.raises(ValueError):
        co_entry.CO_ENTRY.verify(state, block)
    with pytest.raises(ValueError):
        law.verify(state, replace(block, parent="0" * 64))


def test_detaching_oh_keeps_inherited_chain_in_longer_halo() -> None:
    # C-O(H) at 2.130 Å is outside the pair support but inside the chain halo.
    sp = species("COOH")
    x = place((*T[:2], (2130, 0, 0), (2424, -915, 0)))
    g = mixed.neighbours(BOX, x)
    assert (0, 2) in g
    assert vs.evaluate(sp, g) == abstraction.evaluate(sp, g)
    assert vs.evaluate(sp, g) != vs.evaluate(sp, {e: d for e, d in g.items() if e != (0, 2)})
