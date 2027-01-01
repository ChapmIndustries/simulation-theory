"""Block, coupling, energy and import tests for CHEMISTRY_EM. No NumPy or extension."""

from dataclasses import replace
from fractions import Fraction

import pytest

from simtheory.contracts import chemistry_em as ce
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.lattice_em import RULESET_PLASMA, EMState

A, R = ce.A, ce.R
BAND = Fraction(1, 10)


def _pair(band: Fraction = BAND, *, bond: bool = False) -> ce.State:
    """Flux between CIC images one cell apart, with optional neutral H on O−."""
    points = ((A // 2, A // 2, 0), (3 * A // 2, A // 2, 0), (3 * A // 2 + b.Q, A // 2, 0))
    count = 3 if bond else 2
    frame = b.State(4 * A, (b.H, b.O, b.H)[:count], points[:count], (b.ZERO,) * count)
    em = EMState.vacuum(4, 4)
    for j in (0, 1):
        for i in (0, 1):
            em.pos[j][i] = em.neg[j][i + 1] = em.ex[j][i] = R // 4
    return ce.CHEMISTRY_EM.State(frame, (1, -1, 0)[:count], em, band)


def test_worked_pair() -> None:
    s = _pair()
    em = s.em
    assert ce.CHEMISTRY_EM.RULESET == 0x454D0006
    assert (ce.D, R) == (7 << 24, 98 << 48)
    assert s.energy.total == s.energy.field == Fraction(49, 8)
    assert s.energy.potential == s.energy.bath == s.energy.kinetic == 0
    impulse = 7 << 26
    assert s.electric == ((impulse, 0, 0), (-impulse, 0, 0))
    nxt, work = s.step()
    dx, du = round(Fraction(impulse, 1032)), round(Fraction(-impulse, 16383))
    assert nxt.frame.x == ((A // 2 + dx, A // 2, 0), (3 * A // 2 + du, A // 2, 0))
    assert nxt.frame.p == s.electric
    after = nxt.em
    assert after.bz[1][0] == -R // 16 and after.bz[3][0] == R // 16
    assert after.ex[0][0] == 3 * R // 16 - (dx // 256) * ce.D
    assert after.ex[0][1] == 3 * R // 16 + (du // 256) * ce.D
    assert after.ey[1][2] == -R // 16
    assert not any(map(any, after.gauss_residuals()))
    assert after.token_totals() == em.token_totals() == (R, R)
    assert work.delivered > 0 and work.chemical == work.rounding == 0
    assert nxt.energy.total - s.energy.total == work.mismatch
    assert nxt.root() == _pair().step()[0].root() != s.root()


def test_synchronous_rule_is_bound_and_checked() -> None:
    base = _pair()
    s = ce.State(base.frame, base.labels, base.em, BAND, ruleset=ce.CHEMISTRY_EM.SUBCYCLE32)
    assert s.ruleset == 0x454D0007 and s.root() != base.root()
    assert s.energy == base.energy
    successor, w = s.step()
    assert successor.ruleset == ce.SUBCYCLE32
    assert w.chemical == 0 and w.electric == successor.energy.kinetic > 0
    k = sum((Fraction(b.dot(v, v), 4096*4*b.U*b.MASS[e])
             for e, v in zip(s.frame.species, successor.frame.p, strict=True)), Fraction())
    assert successor.energy.kinetic == k
    restored = ce.State(successor.frame, successor.labels, successor.em, BAND, ruleset=ce.SUBCYCLE32,
                        reference=successor.reference, support=successor.support)
    assert restored.root() == successor.root()
    assert restored.step() == successor.step()
    for bad in (0, True, Fraction(ce.SUBCYCLE32)):
        with pytest.raises(ValueError, match="ruleset"):
            ce.State(base.frame, base.labels, base.em, BAND, ruleset=bad)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="substeps"):
        ce._subcycle(base.frame, base.electric, 33)
    p = (2*b.Q*b.MASS[0]*64, 0, 0)
    fast = ce.State(replace(s.frame, p=(p, b.ZERO)), s.labels, s.em, BAND, ruleset=ce.SUBCYCLE32)
    with pytest.raises(ValueError, match="microdrift"):
        fast.step()
    with pytest.raises(ValueError, match="energy band"):
        ce.State(base.frame, base.labels, base.em, Fraction(), ruleset=ce.SUBCYCLE32).step()


def test_constant_field_subcycle_reverses_a_chemical_encounter() -> None:
    pair = _pair(bond=True)
    start = replace(pair.frame, p=((0, 0, 0), (0, 0, 0), (-123456789012, 0, 0)))
    end, we, wm = ce._subcycle(start, pair.electric)
    assert we and wm and end.x != start.x

    def reverse(f: b.State) -> b.State:
        return replace(f, p=tuple((-x, -y, -z) for x, y, z in f.p))

    back, undo_e, undo_m = ce._subcycle(reverse(end), pair.electric)
    assert replace(reverse(back), tick=0) == start
    assert (undo_e, undo_m) == (-we, -wm)
    assert end.momentum() == start.momentum()


def test_real_bond_and_exchange() -> None:
    s = _pair(bond=True)
    f = s.frame.forces()
    assert f.bonds == ((1, 2),) and f.potential < 0
    assert s.energy.potential == Fraction(f.potential, b.U)
    assert s.electric[2] == b.ZERO and f.kick[2] != b.ZERO
    after, work = s.step()
    assert after.frame.p == b.plus(f.kick, s.electric)
    assert after.frame.p[2] == f.kick[2]
    assert after.energy.potential != s.energy.potential
    assert work.chemical != 0 and work.electric != 0
    for _ in range(12):
        before = after
        after, work = before.step()
        assert after.labels == (1, -1, 0) and after.frame.species == s.frame.species
        assert after.energy.field - before.energy.field == work.rounding - work.delivered
        assert after.energy.kinetic - before.energy.kinetic == work.electric + work.chemical
        assert abs(after.energy.total - s.reference) <= BAND
    assert after.support != (0, 0)


def test_no_charge_is_the_original_md_and_vacuum_solver() -> None:
    em = EMState.vacuum(4, 4)
    em.bz[1][0] = 1001
    em.bz[3][3] = -3003
    frame = _pair(bond=True).frame
    s = ce.State(frame, (0, 0, 0), em, BAND)
    rounded = False
    for _ in range(9):
        f = frame.forces()
        assert s.energy.kinetic + s.energy.potential == frame.energy(f)
        assert s.energy.field == Fraction(49 * (em.energy2() - sum(
            em.bz[y][x] * em.curl_e(x, y) for x in range(4) for y in range(4)
        )), 2 * R**2)
        s, work = s.step()
        rounded |= bool(work.rounding)
        frame, em = frame.step(), em.step()
        assert s.frame == frame and s.em == em
        assert work.delivered == work.electric == 0
    assert rounded


def test_asymmetric_gather_and_faraday_rounding() -> None:
    s = _pair()
    a, c = s.frame.x
    points = ((a[0] // 2, a[1] // 2, 0), (c[0] - A // 4, c[1] // 2, 0))
    frame = replace(s.frame, x=points)
    em = EMState.vacuum(4, 4)
    em.pos, em.neg = ce.deposit(frame, s.labels)
    em.ex[0][:2] = [9 * R // 16, 3 * R // 16]
    em.ex[1][:2] = [3 * R // 16, R // 16]
    # Add a divergence-free circulation of non-divisible amplitude.
    d = R // 32 + 3
    em.ex[0][0] += d
    em.ey[0][1] += d
    em.ex[1][0] -= d
    em.ey[0][0] -= d
    cloud = ce.State(frame, s.labels, em, BAND)
    assert cloud.electric[0] == (round(Fraction((7 << 28) * (15 * R // 32 + d // 2), R)),
                                 -(7 << 22), 0)
    assert cloud.electric[1] == (-(35 << 23), -(21 << 21), 0)
    after, work = cloud.step()
    assert work.rounding == after.energy.field - cloud.energy.field + work.delivered
    assert work.rounding != 0 and after.support != (0, 0)
    assert after.em.bz[0][1] == -round(Fraction(em.curl_e(1, 0), 4))


def test_root_ownership_and_immutable_copy() -> None:
    # Coincident charge clouds with distinct atom labels, within the same subdivision.
    a = (A // 2, A // 2, 0)
    frame = b.State(4 * A, (0, 1), (a, (a[0] + 1, a[1], 0)), (b.ZERO,) * 2)
    em = EMState.vacuum(4, 4)
    em.pos, em.neg = ce.deposit(frame, (1, -1))
    s = ce.State(frame, (1, -1), em, BAND)
    root = s.root()
    assert root != ce.State(frame, (-1, 1), em, BAND).root()
    assert root != ce.State(frame, (1, -1), em, Fraction(0)).root()
    em.ex[1][0] += 1
    s.em.pos[0][0] = 0
    assert root == s.root()


def test_band_and_atomicity() -> None:
    s = _pair(Fraction())
    original = s.root()
    with pytest.raises(ValueError, match="energy band"):
        s.step()
    assert s.root() == original
    nxt, _ = _pair().step()
    edge = abs(nxt.energy.total - s.energy.total)
    assert edge > 0 and _pair(edge).step()[0].energy == nxt.energy
    with pytest.raises(ValueError, match="energy band"):
        ce.State(nxt.frame, nxt.labels, nxt.em, BAND)
    with pytest.raises(ValueError, match="genesis"):
        ce.State(s.frame, s.labels, s.em, BAND, support=(0, 1))
    with pytest.raises(TypeError, match="support"):
        ce.State(s.frame, s.labels, s.em, BAND, support=(False, 0))
    with pytest.raises(ValueError, match="exact"):
        ce.State(s.frame, s.labels, s.em, Fraction(11, 100))
    fast = replace(s.frame, p=((2*b.Q*b.MASS[0], 0, 0), b.ZERO))
    with pytest.raises(ValueError, match="drift"):
        ce.State(fast, s.labels, s.em, BAND).step()


def test_invalid_genesis() -> None:
    s = _pair()
    frame = s.frame
    for labels in ((True, -1), (1,), (2, -2), (1, 0)):
        with pytest.raises(ValueError, match="labels"):
            ce.State(frame, labels, s.em, BAND)
    with pytest.raises(TypeError, match="five-grid"):
        ce.State(frame, s.labels, EMState.vacuum(4, 4, RULESET_PLASMA), BAND)
    with pytest.raises(ValueError, match="geometry"):
        ce.State(replace(frame, tick=1), s.labels, s.em, BAND)
    with pytest.raises(ValueError, match="z=pz"):
        ce.State(replace(frame, p=((0, 0, 1), b.ZERO)), s.labels, s.em, BAND)
    em = s.em
    em.ex[0][0] -= 1
    with pytest.raises(ValueError, match="Gauss"):
        ce.State(frame, s.labels, em, BAND)
    em = s.em
    em.pos[0][0] += 1
    em.neg[0][0] += 1
    with pytest.raises(ValueError, match="binding"):
        ce.State(frame, s.labels, em, BAND)
    em = s.em
    em.ex[0][0] = 1 << 63
    with pytest.raises(OverflowError):
        ce.State(frame, s.labels, em, BAND)


def test_moving_pair_across_both_seams() -> None:
    em = EMState.vacuum(5, 5)
    v = -b.MASS[b.H] * (1 << 14)
    frame = b.State(5 * A, (b.H, b.O), (b.ZERO, (0, A, 0)), ((v, v - ce.IMPULSE, 0), b.ZERO))
    em.ey[0][0] = em.pos[0][0] = em.neg[1][0] = R
    s = ce.State(frame, (1, -1), em, BAND)
    after, _ = s.step()
    assert after.frame.x[0] == (5 * A - (1 << 14), 5 * A - (1 << 14), 0)
    assert after.em.pos[-1][-1] == 2 * 64**2
    assert after.em.token_totals() == (R, R) and not any(map(any, after.em.gauss_residuals()))


def test_planted_ledger_errors_fail_closed() -> None:
    from unittest.mock import patch

    s = _pair()
    raw = s.em
    raw.pos[1] = ListSubclass(raw.pos[1])
    with pytest.raises(TypeError, match="plain list"):
        ce.State(s.frame, s.labels, raw, BAND)
    good, _ = s.step()
    before = s.root()
    grids = good.em.pos, good.em.neg
    grids[0][0][0] += 1
    with patch.object(ce, "deposit", return_value=grids), pytest.raises(ValueError, match="continuity"):
        s.step()
    grids[1][0][0] += 1
    with patch.object(ce, "deposit", return_value=grids), pytest.raises(ValueError, match="lost tokens"):
        s.step()
    with patch.object(ce, "_exchange", return_value=(good.support, 0, 0)), pytest.raises(ValueError, match="work"):
        s.step()
    wrong = (good.support[0] + 1, good.support[1])
    with patch.object(ce, "_exchange", return_value=(wrong, 0, 0)), pytest.raises(ValueError, match="momentum"):
        s.step()
    assert s.root() == before


class ListSubclass(list[int]):
    pass


def test_approach_replay() -> None:
    """Post-run fixture. Equal occupancy alone misses two differences in switch timing."""
    seed = _pair(bond=True)
    x, y, _ = seed.frame.x
    start = replace(seed.frame, x=(x, y, (y[0] + 3 * b.Q // 2, y[1], 0)))
    for labels, field, switches, tip in (
        (seed.labels, seed.em, [24, 100, 149, 224], "bd7fbb902d35b2992239a37f5968db95e1f32b451265dd6434e06bc880d60433"),
        ((0, 0, 0), EMState.vacuum(4, 4), [24, 100, 148, 223],
         "1295b3fbc6fac5839d80aef69b26613979d7656ea91ed3a755ef3bc90add8f94"),
    ):
        s = ce.State(start, labels, field, BAND)
        assert not s.chemical.bonds and s.energy.potential < 0
        times: list[int] = []
        for i in range(1, 257):
            was = (1, 2) in s.chemical.bonds
            s, _ = s.step()
            if was != ((1, 2) in s.chemical.bonds):
                times.append(i)
        assert times == switches
        assert s.root() == tip
