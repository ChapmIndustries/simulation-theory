"""RM-57 worked examples and optional exact accelerator differential."""

from __future__ import annotations

import math
from dataclasses import replace
from fractions import Fraction
from itertools import permutations
from pathlib import Path

import pytest

from simtheory import mixed_box_core as box
from simtheory.contracts import reactive_bend as b, reactive_subcycle as sub
from simtheory.contracts.reactive_md import (
    NITROGEN_THREE_BODY as law,
    nitrogen_recombination as nr,
    nitrogen_three_body as nt,
)

Q = b.Q
NNN, NHH = (2, 2, 2), (2, 0, 0)
NATIVE = Path(__file__).resolve().parents[1] / "experiments/_rm36.so"


def frame(sp: tuple[int, ...], r: float, s: float, a: float) -> nt.Frame:
    t = math.radians(a)
    x = tuple(sub.vector(*(13 * Q + round(v * Q) for v in row))
              for row in ((r, 0, 0), (0, 0, 0), (s * math.cos(t), s * math.sin(t), 0)))
    return nt.Frame(26 * Q, sp, x, (b.ZERO,) * 3, seed=560)


def parent(f: nt.Frame) -> nr.Frame:
    return nr.Frame(f.box, f.species, f.x, f.p, seed=f.seed)


def test_examples_and_separation() -> None:
    box.freeze_57()
    assert (law.ID, law.RULESET) == (34, 0x434D0021)
    for sp in (NNN, NHH, (2, 2, nr.AR), (2, 0, 1)):
        f = frame(sp, 1.15, 4, 180)
        assert f.forces() == parent(f).forces()
        assert f.root() != parent(f).root()
        assert law.potential(sp, law.neighbours(f.box, f.x), seed=f.seed) == f.forces().potential
    assert nt._three(Q, Q, -nt.F // 2) == (b.nearest(9 * nt.F, 5), 0, 0, 0)
    assert nt._three(2 * Q, nt.REACH, 0) == (0, 0, 0, 0)
    assert nt._three(2 * Q, 2 * Q, 0)[0] < 0
    assert nt._bridge(Q, 118 * Q // 100, 0)[0] < 0
    kicks = [[0] * 3 for _ in range(3)]
    with pytest.raises(ValueError, match="coincident"):
        nt._exchange(kicks, 0, 1, 2, b.ZERO, b.ZERO, Q, 0)


def examples() -> list[nt.Frame]:
    return [frame(sp, r, s, a) for sp, r, s, a in (
        (NNN, 1.27, 1.27, 120), (NNN, 1.18, 1.48, 119), (NNN, 1.42, 1.53, 163),
        (NNN, 1.57, 2.13, 116), (NNN, 2.18, 2.37, 71), (NNN, 1.51, 1.51, 60),
        (NHH, 1.12, 1.14, 164), (NHH, 1.44, 1.37, 133), (NHH, 1.19, 1.45, 83),
    )]


def test_cartesian_gradient_and_symmetry() -> None:
    step = round(Q / 100000)
    for f in examples():
        ev = f.forces()
        assert all(sum(v[k] for v in ev.kick) == 0 for k in range(3))
        assert ev.bonds == parent(f).forces().bonds
        for i, vector in enumerate(ev.kick):
            for k, component in enumerate(vector):
                energies = []
                for offset in (-step, step):
                    x = list(f.x)
                    x[i] = sub.vector(*(v + offset * int(t == k) for t, v in enumerate(x[i])))
                    energies.append(replace(f, x=tuple(x)).forces().potential)
                force = (energies[0] - energies[1]) * Q / (2 * step * b.U)
                assert math.isclose(component / (1 << 28), force, abs_tol=5e-4, rel_tol=2e-5)
        for ids in permutations(range(3)):
            sp = tuple(f.species[i] for i in ids)
            moved = tuple(((f.x[i][0] + 13 * Q) % f.box, f.x[i][1], f.x[i][2]) for i in ids)
            other = nt.evaluate(sp, law.neighbours(f.box, moved), seed=f.seed, ids=ids)
            assert (other.potential, other.kick) == (ev.potential, tuple(ev.kick[i] for i in ids))


def test_law_receipts() -> None:
    for f in examples():
        assert f.step().undo() == f
        state = law.genesis(replace(f, p=b.plus(f.p, f.forces().kick, -1)), Fraction(1, 10))
        receipt = law.audit_block(state)
        assert type(state) is nt.Boundary and type(receipt) is nt.Receipt
        assert law.verify(state, receipt) == law.apply_block(state)
        assert law.undo(receipt) == state
        with pytest.raises(ValueError):
            law.genesis(parent(f), 1)
        with pytest.raises(ValueError):
            nr.NITROGEN_RECOMBINATION.audit_block(state)


@pytest.mark.skipif(not NATIVE.is_file(), reason="optional accelerator")
def test_exact_phases() -> None:
    for start in examples():
        for f in (parent(start), start):
            child, ev, wire, _ = box.advance(NATIVE, f, 8)
            for t in range(9):
                if t:
                    f = f.step()
                assert int.from_bytes(wire[t * 32:t * 32 + 16], "little", signed=True) == box.energy(f, f.forces())
            assert child == f and ev == f.forces()


def test_registered_screen_and_exit() -> None:
    from experiments import rm52

    assert rm52.gate(0, 8192, 29, 85, True, rb=True)["screen"] == "slow"
    assert rm52.gate(0, 4096, 29, 85, True, rb=True)["screen"] == "incomplete"
    f = frame(NNN, 2.2, 2.2, 180)
    f = replace(f, p=((100, 0, 0), b.ZERO, (-100, 0, 0)))
    assert not rm52.n3_exit(f, 0)
    assert rm52.n3_exit(replace(f, x=frame(NNN, 2.6, 2.6, 180).x), 0) == "scatter"


@pytest.mark.skipif(not NATIVE.is_file(), reason="optional accelerator")
def test_crowded_hydrogen_center() -> None:
    directions = ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1), (-1, 0, 0), (0, -1, 0))
    for count in (2, 5, 6):
        for outer in (0, 1):
            sp = (0,) * count + (outer,)
            x = tuple(sub.vector(*(13 * Q + v * (Q * (77 + i * 8) // 100) for v in row))
                      for i, row in enumerate(directions[:len(sp)]))
            f = nt.Frame(26 * Q, sp, x, (b.ZERO,) * len(x), seed=73)
            child, ev, wire, _ = box.advance(NATIVE, f, 8)
            for t in range(9):
                if t:
                    f = f.step()
                assert int.from_bytes(wire[t * 32:t * 32 + 16], "little", signed=True) == box.energy(f, f.forces())
            assert child == f and ev == f.forces()
