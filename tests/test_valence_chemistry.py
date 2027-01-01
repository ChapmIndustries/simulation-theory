"""Law 24 VALENCE_CHEMISTRY: worked examples of CONTRACT_ValenceChemistry_v0.1."""

from __future__ import annotations

import math
import random
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import mixed, valence

Q, U, BOX = b.Q, b.U, 16 * b.Q
H, O, N, C = 0, 1, 2, 3
LAW = md.VALENCE_CHEMISTRY


def _place(xs: list[tuple[float, ...]]) -> tuple[b.Vector, ...]:
    return tuple(tuple(round((8 + v) * Q) % BOX for v in p) for p in xs)


def _tet(n: int, r: float) -> list[tuple[float, ...]]:
    dirs = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]
    return [(0, 0, 0)] + [tuple(r * c / math.sqrt(3) for c in d) for d in dirs[:n]]


def _binding(evaluate, sp: tuple[int, ...], xs: list[tuple[float, ...]]) -> float:
    x = _place(xs)
    return -evaluate(sp, mixed.neighbours(BOX, x), seed=7).potential / U


def test_identity_and_export() -> None:
    assert (LAW.ID, LAW.RULESET, LAW.DOMAIN) == (24, 0x434D0017, b"st-chem-v23")
    sp = (C, H)
    x = _place([(0, 0, 0), (1.1, 0, 0)])
    old = mixed.Frame(BOX, sp, x, (b.ZERO,) * 2)
    new = valence.Frame(BOX, sp, x, (b.ZERO,) * 2)
    assert old.root() != new.root()


@pytest.mark.parametrize("sp, xs", [
    ((C, O, O), [(0, 0, 0), (1.16, 0, 0), (-1.2, 0.1, 0)]),
    ((N, N, O), [(0, 0, 0), (1.1, 0, 0), (2.3, 0.2, 0)]),
    ((O, H, H, C, O), [(0, 0, 0), (0.96, 0, 0), (-0.3, 0.9, 0), (3.5, 0, 0), (4.6, 0, 0)]),
    ((H, H, O, H), [(0, 0, 0), (0.75, 0, 0), (2.0, 0, 0), (2.9, 0.3, 0)]),
])
def test_equals_law_23_without_ch_or_nh(sp: tuple[int, ...], xs: list[tuple[float, ...]]) -> None:
    """Only C-H and N-H bonds change: other graphs are bit-identical to law 23."""
    x = _place(xs)
    edges = mixed.neighbours(BOX, x)
    assert valence.evaluate(sp, edges, seed=7) == mixed.evaluate(sp, edges, seed=7)


def test_methane_and_ammonia_wells() -> None:
    """Worked example 1: CH4 and NH3 near their relaxed geometry give the measured De (fitted; NH3 here uses tetrahedral angles)."""
    assert _binding(valence.evaluate, (C, H, H, H, H), _tet(4, 1.063)) == pytest.approx(18.228, abs=0.01)
    assert _binding(valence.evaluate, (N, H, H, H), _tet(3, 0.997)) == pytest.approx(12.924, abs=0.05)
    # Law 23 at the same geometry binds far less.
    assert _binding(mixed.evaluate, (C, H, H, H, H), _tet(4, 1.063)) < 4


def test_fifth_hydrogen_is_pushed_off() -> None:
    """Worked example 2: past full valence the extra H costs energy at bonding range."""
    ch4 = _tet(4, 1.063)
    far = _binding(valence.evaluate, (C, H, H, H, H, H), [*ch4, (0, 0, -3.0)])
    near = _binding(valence.evaluate, (C, H, H, H, H, H), [*ch4, (0, 0, -1.15)])
    assert near < far
    nh3 = _tet(3, 0.997)
    far = _binding(valence.evaluate, (N, H, H, H), nh3)
    near = _binding(valence.evaluate, (N, H, H, H, H), [*nh3, (-0.58, -0.58, -0.58)])
    assert near < far


def test_stepwise_hydrogenation_is_downhill() -> None:
    ch = [_binding(valence.evaluate, (C,) + (H,) * n, _tet(n, 1.08)) for n in range(1, 5)]
    assert ch == sorted(ch)
    nh = [_binding(valence.evaluate, (N,) + (H,) * n, _tet(n, 1.01)) for n in range(1, 4)]
    assert nh == sorted(nh)


def _ratios(evaluate, sp: tuple[int, ...], xs: list[tuple[float, ...]]) -> list[float]:
    x = _place(xs)
    ev = evaluate(sp, mixed.neighbours(BOX, x))
    h = Q >> 16
    out = []
    for i in range(len(sp)):
        for k in range(3):
            up = [list(p) for p in x]
            dn = [list(p) for p in x]
            up[i][k] += h
            dn[i][k] -= h
            g = (evaluate(sp, mixed.neighbours(BOX, tuple(map(tuple, up)))).potential
                 - evaluate(sp, mixed.neighbours(BOX, tuple(map(tuple, dn)))).potential) / (2 * h)
            if abs(g) > 0.05 * U / Q:
                out.append(-ev.kick[i][k] / g)
    return out


def test_kick_is_minus_gradient() -> None:
    """Every kick matches the finite-difference gradient with law 23's fixed scale."""
    reference = _ratios(mixed.evaluate, (C, O, O), [(0, 0, 0), (1.2, 0.1, 0), (-1.1, 0, 0.1)])
    scale = sorted(reference)[len(reference) // 2]
    rng = random.Random(3)
    xs = [(0, 0, 0), (1.3, 0, 0), (-0.6, 0.9, 0), (-0.6, -0.9, 0.1), (1.8, 0.9, 0), (-0.2, 0, 1.4), (0.4, 0, 2.1)]
    xs = [tuple(v + rng.uniform(-0.05, 0.05) for v in p) for p in xs]
    got = _ratios(valence.evaluate, (C, N, H, H, H, O, H), xs)
    got += _ratios(valence.evaluate, (C, H, H, H, H, H), [*_tet(4, 1.1), (0.1, 0, -1.3)])
    assert len(got) > 20
    assert all(r == pytest.approx(scale, rel=3e-3) for r in got)


def test_block_conserves_and_replays() -> None:
    sp = (C, H, H, H, N, H, H)
    xs = [(0, 0, 0), (1.1, 0, 0), (-0.4, 1.0, 0), (-0.4, -0.5, 0.9), (3.0, 0, 0), (3.5, 0.9, 0), (3.4, -0.9, 0.2)]
    f = valence.Frame(BOX, sp, _place(xs), (b.ZERO,) * len(sp))
    state = LAW.start(f, Fraction(1, 10))
    receipt = LAW.audit_block(state)
    assert LAW.verify(state, receipt) == receipt.state
    assert LAW.undo(receipt) == state
    assert replace(f, tick=0).forces().kick == f.forces().kick


def test_native_kernel_matches() -> None:
    root = Path(__file__).resolve().parents[1]
    if not (root / "experiments" / "_rm36.so").exists():
        pytest.skip("optional accelerator: build experiments/_rm36.so (runs/2026-12-31_rm36.md)")
    from simtheory import mixed_native as mb

    rng = random.Random(5)
    side = mb.SIDE * Q
    sp = [H] * 60 + [O] * 8 + [C] * 8 + [N] * 4
    rng.shuffle(sp)
    x = [sub.vector(*(rng.randrange(side) for _ in range(3))) for _ in sp]
    # Keep atoms apart at genesis.
    grid = [(i, j, k) for i in range(5) for j in range(5) for k in range(5)]
    rng.shuffle(grid)
    x = [sub.vector(*(((2 * a + 1) * side // 10 + rng.randint(-Q // 5, Q // 5)) % side for a in g))
         for g, _ in zip(grid, sp, strict=False)]
    f = valence.Frame(side, tuple(sp), tuple(x), (b.ZERO,) * len(sp), seed=3, temperature=2000)
    ev = f.forces()
    f, *_ = mb.contact(f, ev)
    for _ in range(3):
        f, ev, _, _ = mb.advance(f, mb.PERIOD)  # raises on any kick or energy mismatch
        f, *_ = mb.contact(f, ev)
