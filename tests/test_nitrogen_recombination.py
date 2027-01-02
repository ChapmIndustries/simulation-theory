"""Native-free worked limits, gradients and receipts for law 33."""

from __future__ import annotations

import math
from dataclasses import replace
from fractions import Fraction

import pytest

from simtheory.contracts import reactive_bend as b, reactive_subcycle as sub
from simtheory.contracts.reactive_md import (
    nitrogen as air,
    nitrogen_competition as nc,
    nitrogen_recombination as nr,
)

Q, H, N, AR = b.Q, b.H, air.N, nr.AR
LAW = nr.NITROGEN_RECOMBINATION
Point = tuple[float, float, float]
ZERO: Point = (0, 0, 0)


def _frame(sp: tuple[int, ...], *points: Point) -> nr.Frame:
    x = tuple(sub.vector(*(13 * Q + round(q * Q) for q in a)) for a in points)
    return nr.Frame(26 * Q, sp, x, (b.ZERO,) * len(x), seed=413)


def _original(f: nr.Frame) -> nc.Frame:
    return nc.Frame(f.box, f.species, f.x, f.p, f.tick, seed=f.seed, temperature=f.temperature)


def _arm() -> nr.Frame:
    return _frame((N, H, H), (-1.12, 0, 0), ZERO, (1.024, 0.717, 0))


def _argon(r: float) -> nr.Frame:
    return _frame((N, N, AR), ZERO, (-6, 0, 0), (r, 0, 0))


def test_recombination_constants_and_limits() -> None:
    assert (LAW.ID, LAW.RULESET, AR, nr.MASS[AR]) == (33, 0x434D0020, 4, 40907)
    assert nr.DOMAIN == LAW.DOMAIN != nc.DOMAIN
    assert nr.SHIFT == b.nearest(air.F, 5)
    assert nr.EXCHANGE == b.nearest(41 * air.F, 20)
    for f, shift in (
        (_frame((N, H), ZERO, (1.05, 0, 0)), nr.SHIFT),
        (_frame((N, N, N), (-1.23, 0, 0), ZERO, (1.23, 0, 0)), nr.EXCHANGE),
    ):
        ev, old = f.forces(), _original(f).forces()
        assert ev.potential - old.potential == shift << 19
        assert ev.kick == old.kick and ev.bonds == old.bonds
    for f in (
        _frame((N, N), ZERO, (1.097685, 0, 0)),
        _frame((N, H, H), (-4, 0, 0), ZERO, (0.74, 0, 0)),
        _frame((N, H), ZERO, (1.86, 0, 0)),
        _frame((N, N, N), (-1.1, 0, 0), ZERO, (1.8, 0, 0)),
        _frame((N, b.O, H), (-1.5, 0, 0), ZERO, (0.97, 0, 0)),
    ):
        assert f.forces() == _original(f).forces()
        assert f.root() != _original(f).root()
    assert _arm().forces().potential != _original(_arm()).forces().potential


def test_inert_argon() -> None:
    ev = _argon(3.18).forces()
    assert math.isclose(ev.potential / b.U, -0.01723466652429, abs_tol=1e-9)
    assert ev.bonds == () and ev.kick[1] == b.ZERO
    assert _argon(4.51).forces() == b.Evaluation(0, (b.ZERO,) * 3, ())
    assert _argon(2.4).forces().potential > 0


def _translate_one(f: nr.Frame, i: int, k: int, dx: int) -> int:
    x = list(f.x)
    x[i] = sub.vector(*(a + (dx if t == k else 0) for t, a in enumerate(x[i])))
    return replace(f, x=tuple(x)).forces().potential


def test_integer_forces_against_energy_gradients() -> None:
    step = round(Q / 100000)
    for f in (
        _arm(),
        _frame((N, H, H), (-1.27, 0, 0), ZERO, (1.14, 0.36, -0.29)),
        _frame((N, H), ZERO, (1.541, 0.12, 0)),
        _frame((N, N, N), (-1.526, 0.031, 0), ZERO, (1.712, 0.183, 0.035)),
        _frame((N, N, N), (-1.243, 0, 0), ZERO, (1.541, 0, 0)),
        _argon(2.572),
        _argon(3.816),
    ):
        ev = f.forces()
        assert all(sum(v[k] for v in ev.kick) == 0 for k in range(3))
        for i, kick in enumerate(ev.kick):
            for k, component in enumerate(kick):
                diff = _translate_one(f, i, k, step) - _translate_one(f, i, k, -step)
                force = -diff * Q / (2 * step * b.U)
                assert math.isclose(component / (1 << 28), force, abs_tol=5e-4, rel_tol=2e-5), (
                    f.species,
                    i,
                    k,
                    component / (1 << 28),
                    force,
                )


def test_local_relabeling_and_periodic_seams() -> None:
    arm = _arm()
    extended = replace(arm, x=arm.x + ((20 * Q, 20 * Q, 20 * Q),), p=arm.p + (b.ZERO,), species=arm.species + (N,))
    ev = arm.forces()
    assert extended.forces() == b.Evaluation(ev.potential, ev.kick + (b.ZERO,), ev.bonds)
    for f in (
        arm,
        _argon(3.83),
        _frame((N, H, H, b.O), (-1.12, 0, 0), ZERO, (1.024, 0.717, 0), (-1.2, -1.32, 0)),
        _frame((N, N, N), (-1.23, 0, 0), ZERO, (1.45, 0.42, 0)),
    ):
        ev = f.forces()
        moved = tuple(((x + 13 * Q - Q // 2) % f.box, y, z) for x, y, z in f.x)
        assert replace(f, x=moved).forces() == ev
        ids = tuple(reversed(range(len(f.x))))
        sp = tuple(f.species[i] for i in ids)
        edges = nr.neighbours(f.box, tuple(f.x[i] for i in ids))
        other = nr.evaluate(sp, edges, seed=f.seed, temperature=f.temperature, ids=ids)
        assert other.potential == ev.potential and other.kick == tuple(ev.kick[i] for i in ids)
        assert sorted(tuple(sorted((ids[a], ids[z]))) for a, z in other.bonds) == list(ev.bonds)


def test_recombination_receipt() -> None:
    for f in (_arm(), _argon(3.73)):
        f = replace(f, p=b.plus(f.p, f.forces().kick, -1))
        assert f.step().undo() == f
        assert f.momentum() == b.ZERO
        state = LAW.genesis(f, Fraction(1, 10))
        receipt = LAW.audit_block(state)
        assert type(state) is nr.Boundary and type(receipt) is nr.Receipt
        assert receipt.parent == state.root() and receipt.root() != state.root()
        assert receipt.counts == (8,) * len(f.x)
        assert len(receipt.energies) == 9 and receipt.energies[0] == state.reference
        child = LAW.verify(state, receipt)
        assert child == LAW.apply_block(state) and child.height == 1
        assert child.frame.momentum() == b.ZERO
        assert abs(child.frame.energy() - f.energy()) <= Fraction(1, 10)
        assert LAW.undo(receipt) == state
        corrupt = replace(receipt, energies=(receipt.energies[0] + 1, *receipt.energies[1:]))
        with pytest.raises(ValueError):
            LAW.verify(state, corrupt)
    with pytest.raises(ValueError):
        LAW.genesis(_original(_arm()), 1)


def test_recombination_validation() -> None:
    f = _arm()
    with pytest.raises(ValueError):
        replace(f, species=(N, H, AR))
    with pytest.raises(ValueError):
        replace(f, species=(N, AR, AR))
    with pytest.raises(ValueError):
        replace(f, box=28 * Q)
    with pytest.raises(ValueError):
        replace(_argon(3.18), box=9 * Q, x=((Q, Q, Q), (3 * Q, Q, Q), (6 * Q, Q, Q)))
    with pytest.raises(ValueError):
        replace(f, seed=-1)
    with pytest.raises(ValueError):
        replace(f, temperature=1999)
    with pytest.raises(ValueError):
        replace(f, species=(N, H, AR + 1))


def test_budget_band_and_domain() -> None:
    f = _arm()
    with pytest.raises(ValueError):
        LAW.audit_block(nr.Boundary(f, 0, Fraction(1)))
    with pytest.raises(ValueError):
        LAW.audit_block(nc.NITROGEN_COMPETITION.genesis(_original(f), 1))
    assert LAW.potential(f.species, nr.neighbours(f.box, f.x), seed=f.seed) == f.forces().potential
    assert nr.evaluate((N, AR), {(0, 1): (b.Q * 9 // 2, 0, 0)}).potential == 0


def test_native_energy_wire() -> None:
    from experiments import rm52 as rm

    if not rm.NATIVE.exists():
        pytest.skip("optional accelerator")
    for index in range(32):
        x = (106 + 7 * index % 55) / 100
        for f, j in (
            (_frame((N, H, H), (-x, 0.01, 0), ZERO, (1.04 + 0.018 * index, 0.24, 0.12)), 1),
            (_frame((N, N, N), (-x, 0, 0), ZERO, (1.16 + 0.015 * index, 0.02, 0.03)), 0),
            (_argon(2.5 + index * 0.06), 7),
        ):
            f = replace(f, p=b.plus(f.p, f.forces().kick, -1))
            rec = LAW.audit_block(LAW.genesis(f, Fraction(1, 10)))
            child, ev, raw, _ = rm.box.advance(rm.NATIVE, f, 8, vacuum=True)
            assert child == rec.state.frame and ev == child.forces()
            nums = [int.from_bytes(raw[k : k + 16], "little", signed=True) for k in range(0, len(raw), 32)]
            assert [v * nr.DEN for v in nums] == [v * rm.denominator(j) for v in rec.energies]
            assert rm.box.audit(raw, nums[0], 0, 0, nums[0]) == rm.box.vacuum_audit(rm.NATIVE, raw, nums[0], 0)
