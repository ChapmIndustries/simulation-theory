"""Worked contract vectors and edge probes for the frozen SC interpreters."""

from dataclasses import replace
from fractions import Fraction
from struct import pack

import pytest

from experiments.sc_clean_room import at_limit, frame
from impl import heat_bath2_ref as hb
from impl import reactive_md_v06_ref as md
from simtheory.contracts import heat_bath as prod
from simtheory.contracts import reactive_bend as gas
from simtheory.contracts.reactive_md import SYNCHRONIZED as old
from simtheory.contracts.reactive_md import ADAPTIVE as live
from simtheory.contracts import reactive_subcycle as sub

Q, Z = hb.Q, hb.ZERO


def test_water_and_switch_seam() -> None:
    h = 8 * Q
    x = ((h, h, h), (h + 2549675538, h + 3292951572, h), (h + 2549675538, h - 3292951572, h))
    gas0 = hb.Frame(16 * Q, 0, (1, 0, 0), x, (Z,) * 3)
    assert hb.forces(gas0) == (-5327650273006865502, ((2, 0, 0), (-1, -2, 0), (-1, 2, 0)))
    parent = hb.Ledger(hb.Frame(8 * Q, 2, (0,), (Z,), ((-1032, 0, 0),)), hb.Law(seed=17, delay=3, period=1, ramp=4))
    off = hb.step(parent)
    on = hb.step(replace(parent, law=replace(parent.law, delay=1)))
    assert on.gas.x == off.gas.x == ((8 * Q - 1, 0, 0),)
    assert on.gas.tick == off.gas.tick == 3
    assert off.root() == "dfac4abe7b2acf62101bf723024c5ca53dbbdc23157a5e543e5750e58f160b15"
    assert on.root() == "5ee8e421c69b739794b53c586077aa3a727868c96ab0ae062b19507e8ab44622"
    assert on.law.target(2) == 6000
    assert [hb.sample(pack("<QQQ", 17, 2, 0), a, 0, 1032, 6000)[1] for a in range(3)] == [4, 3, 1]
    assert on.gas.p == ((9945150232, -27630925288, 18383420548),)
    assert on.heat == -152441172949494816690096 and on.hits == 1 and on.defect == 0
    assert on.recoil == (-9945151264, 27630925288, -18383420548)
    for row in (parent, off, on):
        assert hb.cross(row.gas, hb.forces(row.gas)) + row.heat + row.defect == 135258048


def test_ramp_cold_and_restart_with_signed_opening() -> None:
    start = gas.State(16 * Q, (0, 1, 0), ((Q, 0, 0), Z, (0, 15 * Q, 0)), (Z,) * 3)
    law = hb.Law(0, 1, 1, 1507, 1501, 4)
    assert [law.target(t) for t in range(7)] == [0, 1507, 1505, 1504, 1503, 1501, 1501]
    # A trusted, nonzero opening is independent of experimental accuracy.
    r = (1 << 99, -11, 54)
    a = hb.Ledger(frame(start), law, -(1 << 90), 1 << 91, r, 5)
    b = prod.Ledger(start, prod.ScheduledLaw(*law.words()), a.heat, a.defect, r, 5)
    reference = list(hb.trajectory(a, 9))
    assert reference[4:] == list(hb.trajectory(reference[3], 5))
    for t, child in enumerate(reference, 1):
        b = prod.advance(b)
        assert b.root().hex() == child.root()
        assert hb.verify(a, child) and child.hits == 5 + 3 * (t - 1)
        assert not hb.verify(a, replace(child, heat=child.heat + 1, defect=child.defect - 1))
        a = child
    limit = 96 * (4 * hb.B * hb.U) // 100
    assert at_limit(limit) and not at_limit(limit + 1)


def test_coast_with_ties_and_altered_posting() -> None:
    m = hb.M[0]
    p = (12 * m, -20 * m, 4 * m)
    start = md.State.start(hb.Frame(16 * Q, 0, (0,), ((16 * Q - 1, 0, 0),), (p,)), 0)
    row = md.audit_block(start)
    # Pre-fold production receipt (914ea88) binds both the Q-scaled box and the posting domain.
    assert row.root() == "5cc4a12686618f6356e38e74253fe799a591d2cafcc8578f4a5aaff6777b7244"
    assert row.counts == (1,) and row.child.frame.x == ((15, 16 * Q - 16, 0),)
    assert row.energies == (140 * m * md.C,) * 9 and row.bounds == (0,) * 8
    assert md.undo(row) == start
    forced = md.forced_fine(start)
    assert forced.child == row.child and forced.root() != row.root()
    for wrong in (forced, replace(row, bounds=(1,) + (0,) * 7), replace(row, parent_root="f" * 64)):
        with pytest.raises(ValueError):
            md.verify(start, wrong)
    with pytest.raises(ValueError):
        replace(row, counts=(True,))


@pytest.mark.parametrize("box", [7 * Q, 9 * Q, 9 * Q + 2, 48 * Q])
def test_inclusive_candidate_and_strict_speed(box: int) -> None:
    cutoff = 2 * Q + 1 + 2 * md.S
    for delta, c in [(0, 8), (1, 1)]:
        f = hb.Frame(box, 0, (1, 1), (Z, (box - cutoff - delta, 0, 0)), (Z, Z))
        assert md.counts(f) == (c, c)
    for delta, c in [(0, 1), (1, 8)]:
        r = 128 * hb.M[0] * (md.S // 8 + delta)
        assert md.counts(hb.Frame(box, 0, (0,), (Z,), ((r, 0, 0),))) == (c,)


@pytest.mark.parametrize("phase", [4, 8])
@pytest.mark.parametrize(
    ("types", "inside", "outside"),
    [((1, 1), 2 * Q + 1, 2 * Q + 2), ((0, 1), 7730941133, 7730941134), ((0, 0), 7301444404, 7301444405)],
)
def test_mixed_tangent(phase: int, types: tuple[int, int], inside: int, outside: int) -> None:
    box = 16 * Q
    p = ((128 * hb.M[types[0]] * (Q // 2), 0, 0), Z)
    for y in (inside, outside):
        # For HH, one extra transverse lattice unit is still inside the true radius.
        x = ((box - phase * (Q // 2), y, int(types == (0, 0))), Z)
        b = gas.State(box, types, x, p)
        a = md.State.genesis(frame(b), Fraction(1, 10))
        c = old.State.genesis(sub.Subcycle(8, b), Fraction(1, 10))
        assert md.counts(a.frame) == (8, 1)
        if y == inside:
            with pytest.raises(ValueError, match="contact"):
                md.audit_block(a)
            with pytest.raises(ValueError, match="contact"):
                live.audit_block(c, fast=False)
        else:
            assert md.audit_block(a).root() == live.audit_block(c, fast=False).root()


def test_interior_only_rejection() -> None:
    x = (Z, (hb.rn(65 * Q, 100), 0, 0), (9 * Q, 0, 0))
    a = md.State.start(hb.Frame(16 * Q, 0, (0, 0, 1), x, (Z,) * 3), Fraction(1, 10))
    row = md.audit_block(a)
    assert row.counts == (8, 8, 1)
    assert abs(row.energies[-1] - a.reference) * 10**9 <= md.DEN
    assert max(abs(v - a.reference) for v in row.energies) * 10**9 > md.DEN
    with pytest.raises(ValueError, match="band"):
        md.audit_block(replace(a, band=Fraction(1, 10**9)))


def test_ordered_shields_and_remote_spectator() -> None:
    # Three oxygens touch both H across a periodic seam, all in their tapers.
    points = ((0, (-61, 0, 0)), (1, (0, -128, 23)), (0, (61, 0, 0)), (1, (4, 113, -77)), (1, (9, 14, 155)))
    L = 56 * Q
    for row in (points, points[::-1]):
        x = tuple(hb.wrap((i * Q // 100, j * Q // 100, k * Q // 100), L) for _, (i, j, k) in row)
        s = tuple(e for e, _ in row)
        state = gas.State(L, s, x, (Z,) * len(s))
        expected = state.forces()
        assert hb.forces(frame(state)) == (expected.potential, expected.kick)
        remote = gas.State(L, s + (0,), x + ((24 * Q, 24 * Q, 24 * Q),), state.p + (Z,))
        assert hb.forces(frame(remote)) == (expected.potential, expected.kick + (Z,))


def test_clock_exhaustion_and_invalid_domains() -> None:
    f = hb.Frame(7 * Q, (1 << 64) - 1, (0,), (Z,), (Z,))
    with pytest.raises(ValueError):
        hb.step(hb.Ledger(f, hb.Law()))
    with pytest.raises(ValueError):
        md.audit_block(md.State(replace(f, tick=(1 << 64) - 8), 0, Fraction(0)))
    with pytest.raises(ValueError):
        hb.Law(seed=True)
    with pytest.raises(ValueError):
        hb.Law(period=7)
    with pytest.raises(ValueError):
        hb.Frame(8 * Q, 0, (0,), (Z,), ((1 << 63, 0, 0),))
