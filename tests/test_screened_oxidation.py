"""Native-free law-24 differential, ledger and frozen sampling checks."""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from hashlib import sha256

import pytest

from experiments import mixed_box as run
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts.reactive_md import mixed
from simtheory.contracts.reactive_md import screened_oxidation as so

Q = b.Q
SIDE = 18 * Q
LAW = md.SCREENED_OXIDATION
SP = (1, 3, 1, 1)
X = tuple[int, int, int]


def line(r: int = 9 * Q // 4, s: int = 5 * Q // 4, t: int = 5 * Q // 4) -> tuple[X, ...]:
    return ((SIDE - s, 0, 0), b.ZERO, (r, 0, 0), (r + t, 0, 0))


def extra(x: tuple[X, ...], sp: tuple[int, ...] = SP) -> tuple[int, tuple[X, ...]]:
    edges = mixed.neighbours(SIDE, x)
    left = LAW.evaluate(sp, edges)
    right = md.MIXED_CHEMISTRY.evaluate(sp, edges)
    assert left.bonds == right.bonds
    assert LAW.potential(sp, edges) == left.potential
    assert LAW.evaluate(sp, dict(reversed(list(edges.items())))) == left
    assert sum(a for a, _, _ in left.kick) == sum(a for _, a, _ in left.kick) == sum(a for _, _, a in left.kick) == 0
    return left.potential - right.potential, b.plus(left.kick, right.kick, -1)


def test_peak_tapers_and_closed_support() -> None:
    h = b.nearest(2068 * (1 << 40), 1000)
    assert extra(line()) == (h << 19, (b.ZERO,) * 4)
    for x in (line(2 * Q), line(5 * Q // 2), line(s=2 * Q), line(t=2 * Q), line(t=3 * Q)):
        assert extra(x) == (0, (b.ZERO,) * 4)
    assert extra(line(t=7 * Q // 4))[0] == b.nearest(h, 2) << 19
    assert extra(line(s=7 * Q // 4, t=7 * Q // 4))[0] == b.nearest(b.nearest(h, 2), 2) << 19
    assert extra(line(17 * Q // 8))[0] == b.nearest(27 * h, 64) << 19
    # Reflect through the seam and permute endpoints.
    x = line(17 * Q // 8, 7 * Q // 4, 7 * Q // 4)
    value, kick = extra(x)
    order = (3, 2, 0, 1)
    assert extra(tuple(x[j] for j in order), tuple(SP[j] for j in order)) == (value, tuple(kick[j] for j in order))
    # Two equally strong outward oxygen arms both contribute.
    z = (*x, (x[2][0], 7 * Q // 4, 0))
    assert extra(z, (*SP, 1))[0] == 2 * value


def test_product_rule_all_three_edges_and_kick_signs() -> None:
    x = line(17 * Q // 8, 7 * Q // 4, 7 * Q // 4)
    x = (x[0], x[1], x[2], (x[2][0], 7 * Q // 4, 0))
    _, pulse = extra(x)
    step = Q // (1 << 16)
    for j in range(4):
        for k in range(3):

            def value(delta: int, i: int = j, axis: int = k) -> int:
                moved = list(x)
                u, v, w = ((v + delta * (h == axis)) % SIDE for h, v in enumerate(x[i]))
                moved[i] = (u, v, w)
                return extra(tuple(moved))[0]

            slope = (value(step) - value(-step)) * Q / (2 * step * b.U)
            assert -pulse[j][k] / (1 << 28) == pytest.approx(slope, abs=5e-6)
    assert pulse[0][0] and pulse[1][0] and pulse[2][0] and pulse[3][1]


def test_distinct_sites_and_inactive_channels() -> None:
    # A folded triangle cannot count the spectator again as the donor.
    x = ((Q, 0, 0), b.ZERO, (9 * Q // 4, 0, 0))
    assert extra(x, (1, 3, 1)) == (0, (b.ZERO,) * 3)
    assert extra(line(), (1, 3, 1, 0)) == (0, (b.ZERO,) * 4)
    x2 = (*line(), (9 * Q, 9 * Q, 9 * Q))
    assert extra(x2, (*SP, 2))[0] == extra(line())[0]
    for i, name in enumerate(run.CELLS):
        seed = 910031 + i
        f, b1, e1 = run.launch(name, seed)
        g, b2, e2 = run.launch(name, seed, so.ScreenedFrame)
        assert (b1, e1, f.x, f.p) == (b2, e2, g.x, g.p)
        assert f.momentum() == b.ZERO and f.forces() == g.forces()
        assert run.reference(name) > 0 and run.coefficient(name) > run.reference(name)


def test_screened_receipt_and_type_boundary() -> None:
    f = so.ScreenedFrame(SIDE, SP, line(17 * Q // 8), (b.ZERO,) * 4, seed=472, temperature=2500)
    assert f.identity == (b"st-chem-v23", 0x434D0017, 24)
    original = mixed.Frame(f.box, f.species, f.x, f.p, seed=472, temperature=2500)
    assert len({f.root(), original.root(), replace(f, seed=473).root(), replace(f, temperature=2000).root()}) == 4
    assert f.step().undo() == f
    parent = LAW.genesis(f, Fraction(1, 10))
    receipt = LAW.audit_block(parent)
    assert LAW.verify(parent, receipt) == LAW.apply_block(parent)
    assert LAW.undo(receipt) == parent
    assert receipt.ruleset == 0x434D0017 and receipt.domain == LAW.DOMAIN
    started = LAW.start(f, Fraction(1, 10)).frame
    assert isinstance(started, so.ScreenedFrame) and started.seed == 472 and started.temperature == 2500
    with pytest.raises(ValueError):
        md.MIXED_CHEMISTRY.start(f, Fraction(1, 10))
    with pytest.raises(ValueError):
        LAW.start(original, Fraction(1, 10))
    with pytest.raises(ValueError):
        LAW.verify(parent, replace(receipt, energies=(0,) * 9))


def test_prereg_and_paired_initial_state() -> None:
    assert (
        sha256((run.ROOT / "runs/2026-12-31_rm36b_REGISTRATION.md").read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        == run.FRESH
    )
    assert (
        sha256(
            (run.ROOT / "runs/2026-12-31_rm36b_qct_REGISTRATION.md").read_bytes().replace(b"\r\n", b"\n")
        ).hexdigest()
        == run.QCT_PIN
    )
    old = run.prepare(fresh=True)
    new = run.prepare(fresh=True, screened=True)
    assert old.x == new.x != run.prepare().x and old.forces() == new.forces()
    assert old.seed == new.seed == 362233 and old.root() != new.root()
    assert run.NEW_BATH.seed == 362232
    a = run.contact(old, old.forces(), run.NEW_BATH)[0]
    z = run.contact(new, new.forces(), run.NEW_BATH)[0]
    assert a.p == z.p and a.momentum() == z.momentum()
    assert tuple(z.species.count(i) for i in range(4)) == (67, 103, 32, 24)
