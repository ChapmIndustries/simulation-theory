"""Behavioural tests for v0.4 admission, sparse locality and the RM-4 reducer."""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from hashlib import blake2b
from pathlib import Path
from typing import Any

import pytest

from experiments import reactive_md_rm4 as run
from simtheory import reactive_fast
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import SYNCHRONIZED as law
from simtheory.contracts.reactive_md.blocks import Boundary

Q = b.Q
M = b.MASS[b.H]
CAP = Fraction(1, 10)


def single(p: b.Vector = b.ZERO) -> b.State:
    return b.State(16 * Q, (b.H,), ((16 * Q - 1, 0, 0),), (p,))


def pair(r: int) -> b.State:
    return b.State(16 * Q, (0, 0), (b.ZERO, (b.nearest(r * Q, 100), 0, 0)), (b.ZERO, b.ZERO))


def oracle(source: b.State) -> tuple[list[Fraction], sub.Subcycle]:
    s = sub.Subcycle.start(source, 8)
    values = [s.energy()]
    for _ in range(8):
        s = s.step()
        values.append(s.energy())
    return values, s


def test_worked_wrap_ties_and_zero_band() -> None:
    initial = law.State.start(single((12 * M, -20 * M, 4 * M)), 0)
    answer = law.audit_block(initial)
    assert answer.state.height == 1
    assert answer.state.cycle.frame.tick == 8
    assert answer.state.cycle.frame.x == ((15, 16 * Q - 16, 0),)
    assert answer.state.cycle.frame.p == ((192 * M, -320 * M, 64 * M),)
    assert answer.energies == (140 * M * law.FACTOR,) * 9
    assert answer.bounds == (0,) * 8
    assert law.apply_block(initial, fast=False) == answer.state


def test_commitment_independent_encoding() -> None:
    s = run.initial("water")
    assert s.reference < 0
    data = bytearray(bytes.fromhex("04004d4300000000 0800000000000000"))
    data.extend(s.cycle.frame.root())
    for n in (s.reference, 1, 100000):
        raw = abs(n).to_bytes(64, "little").rstrip(b"\x00")
        data.append(int(n < 0))
        data.extend(len(raw).to_bytes(8, "little"))
        data.extend(raw)
    expected = blake2b(data, digest_size=32, person=b"st-chem-v04").hexdigest()
    assert s.root() == expected
    assert (
        len(
            {
                s.root(),
                s.cycle.root(),
                s.cycle.frame.root().hex(),
                replace(s, reference=s.reference + 1).root(),
                replace(s, band=CAP).root(),
            }
        )
        == 5
    )
    assert law.State.genesis(s.cycle, Fraction(2, 200000)).root() == expected
    quiet = law.State.start(single(), 0)
    assert quiet.root() != law.apply_block(quiet).root()


def test_reject_bad_clock_and_genesis() -> None:
    s = law.State.start(single(), 0)
    with pytest.raises(ValueError, match="clock"):
        replace(s, cycle=replace(s.cycle, n=4))
    with pytest.raises(ValueError, match="clock"):
        replace(s, cycle=s.cycle.step())
    with pytest.raises(ValueError, match="genesis"):
        law.State.genesis(law.apply_block(s).cycle, CAP)
    with pytest.raises(ValueError, match="genesis reference"):
        law.apply_block(replace(s, reference=1, band=CAP))
    with pytest.raises(ValueError, match="policy"):
        replace(s, reference=True)


def test_reject_inexact_inputs() -> None:
    bad: list[Any] = [True, False, 0.0, 0.1, -1, Fraction(-1, 1000), Fraction(100001, 1000000)]
    for value in bad:
        with pytest.raises(ValueError, match="band"):
            law.State.start(single(), value)
    truthy: Any = 1
    with pytest.raises(ValueError, match="argument"):
        law.apply_block(law.State.start(single(), 0), fast=truthy)


def test_interior_breach_returns_inside_atomic() -> None:
    pos = pair(65)
    e, _ = oracle(pos)
    cap = Fraction(1, 10**9)
    assert abs(e[-1] - e[0]) < cap < max(abs(x - e[0]) for x in e)
    start = law.State.start(pos, cap)
    snapshot = start.root()
    for fast in (True, False):
        with pytest.raises(ValueError, match="endpoint energy band"):
            law.audit_block(start, fast=fast)
        assert start.root() == snapshot and start.height == 0


def test_eighth_endpoint_and_exact_edge() -> None:
    pos = pair(72)
    e, end = oracle(pos)
    cap = abs(e[-1] - e[0])
    assert max(abs(t - e[0]) for t in e[:-1]) < cap
    assert law.apply_block(law.State.start(pos, cap)).cycle == end
    with pytest.raises(ValueError, match="endpoint energy band"):
        law.apply_block(law.State.start(pos, cap - Fraction(1, law.DEN)))


def test_non_genesis_input_checked_before_advancing() -> None:
    previous = law.apply_block(law.State.start(single(), 0))
    with pytest.raises(ValueError, match="initial energy band"):
        law.apply_block(replace(previous, reference=1))


def test_reference_does_not_slide() -> None:
    s = law.State.start(pair(103), CAP)
    first = s.reference
    for _ in range(3):
        receipt = law.audit_block(s)
        s = receipt.state
        assert receipt.energies[-1] != first
        assert s.reference == first and s.band == CAP
        assert receipt == law.audit_block(replace(s, cycle=_back(s.cycle)), fast=False)


def _back(cycle: sub.Subcycle) -> sub.Subcycle:
    for _ in range(8):
        cycle = cycle.unstep()
    return cycle


def test_overflow_and_large_drift_are_atomic() -> None:
    s = law.State.start(single((8 * M * (Q + 1), 0, 0)), CAP)
    with pytest.raises(ValueError, match="drift"):
        law.apply_block(s)
    assert s.height == 0
    cycle = replace(s.cycle, frame=replace(single(), tick=2**64 - 8))
    prior = law.State(cycle, 0, CAP)
    with pytest.raises(ValueError, match="tick"):
        law.apply_block(prior)
    assert prior.cycle.frame.tick == 2**64 - 8


def test_reference_stencil_every_substep() -> None:
    first = run.initial("H5")
    a = law.audit_block(first)
    s = first.cycle
    for i in range(8):
        f = s.frame.forces()
        assert f == law.fast_forces(s.frame)
        assert a.energies[i] == s.energy() * law.DEN
        assert s.numerator(f, sync=True) != a.energies[i]
        previous = s
        s = s.step()
        g = s.frame.forces()
        d = sub.drift(s.frame.p, s.frame.species, 8)
        assert a.bounds[i] == sub.bound8(g.potential - f.potential, d, f.kick, g.kick)
        assert s.unstep() == previous
    assert a.energies[-1] == s.energy() * law.DEN
    assert a.state.cycle == s


def test_bad_cross_identity_cannot_hide_in_wide_band(monkeypatch: pytest.MonkeyPatch) -> None:
    start = run.initial("H11")
    original = sub.Subcycle.numerator

    def wrong(s: sub.Subcycle, f: b.Evaluation, sync: bool = False) -> int:
        return original(s, f, sync) + int(s.frame.tick == 3)

    monkeypatch.setattr(sub.Subcycle, "numerator", wrong)
    with pytest.raises(ValueError, match="cross-energy identity"):
        law.apply_block(start)


def test_invalid_increment_bound_is_fatal(monkeypatch: pytest.MonkeyPatch) -> None:
    start = law.State.start(pair(90), CAP)
    monkeypatch.setattr(sub, "bound8", lambda *args: 0)
    with pytest.raises(ValueError, match="increment bound"):
        law.apply_block(start)


def test_increment_bound_tie_and_three_quarter_fault(monkeypatch: pytest.MonkeyPatch) -> None:
    """Exercise both sides of the real guard with nonzero H and exact work."""
    source = pair(65)
    field = source.forces()
    j = field.kick[0][0]
    assert j and field.kick == ((j, 0, 0), (-j, 0, 0))

    def start(units: int) -> Boundary:
        # The first kick makes the two outgoing momenta exactly +/- units*M.
        p = units * M - 2 * j
        return law.State.genesis(sub.Subcycle(8, replace(source, p=((p, 0, 0), (-p, 0, 0)))), CAP)

    # At the half-unit tie the rounded drift vanishes, so K = 2J, H = 4|j|.
    tie = law.audit_block(start(64))
    h = 4 * abs(j)
    assert tie.bounds[0] == h
    assert 8 * abs(tie.energies[1] - tie.energies[0]) == law.FACTOR * h

    # A zero drift at 3/4 leaves F and H unchanged but multiplies |delta A|
    # by 3/2. Corrupt only that drift. Keep forces, work, bound and policy live.
    parent = start(96)
    before = parent.root()
    true_drift = sub.drift

    def fault(r: sub.Vecs, species: tuple[int, ...], n: int) -> sub.Vecs:
        if r == ((96 * M, 0, 0), (-96 * M, 0, 0)):
            assert true_drift(r, species, n) == ((1, 0, 0), (-1, 0, 0))
            return b.ZERO, b.ZERO
        return true_drift(r, species, n)

    monkeypatch.setattr(sub, "drift", fault)
    child = parent.cycle.step()
    change = child.numerator(field) - parent.reference
    assert child.frame.x == source.x and 16 * abs(change) == 3 * law.FACTOR * h
    with pytest.raises(ValueError, match="^increment bound$"):
        law.audit_block(parent)
    assert parent.root() == before


@pytest.mark.parametrize("fault", ["species", "momentum", "clock", "box"])
def test_interior_corruption_is_fatal(monkeypatch: pytest.MonkeyPatch, fault: str) -> None:
    start = law.State.start(single(), CAP)
    original = sub.Subcycle._advance

    def corrupt(s: sub.Subcycle, f: b.Evaluation) -> tuple[sub.Subcycle, sub.Vecs]:
        t, d = original(s, f)
        frame = t.frame
        if frame.tick == 4:
            if fault == "momentum":
                frame = replace(frame, p=((1, 0, 0),))
            elif fault == "species":
                frame = replace(frame, species=(1,))
            elif fault == "clock":
                frame = replace(frame, tick=5)
            else:
                frame = replace(frame, box=18 * Q)
        return replace(t, frame=frame), d

    monkeypatch.setattr(sub.Subcycle, "_advance", corrupt)
    with pytest.raises(ValueError, match=fault):
        law.apply_block(start)
    assert start.height == 0


def test_sparse_halo_ownership_and_remote_spectator(monkeypatch: pytest.MonkeyPatch) -> None:
    frame = run.mixed(1).cycle.frame
    left = replace(frame, x=frame.x + ((26 * Q, 26 * Q, 26 * Q),), p=frame.p + (b.ZERO,), species=frame.species + (0,))
    right = replace(left, x=left.x[:-1] + ((37 * Q, 37 * Q, 37 * Q),))
    seen: list[int] = []

    class Probe(reactive_fast._Stencil):
        def __init__(self, local: b.State) -> None:
            seen.append(len(local.x))
            super().__init__(local)

    monkeypatch.setattr(reactive_fast, "_Stencil", Probe)
    f = law.fast_forces(left)
    assert f == left.forces() == right.forces() == law.fast_forces(right)
    assert f.potential != 0 and f.bonds and f.kick[-1] == b.ZERO
    assert 1 in seen and max(seen) < len(left.x)
    a = law.apply_block(law.State.genesis(sub.Subcycle(8, left), CAP))
    c = law.apply_block(law.State.genesis(sub.Subcycle(8, right), CAP))
    assert a.cycle.frame.x[:-1] == c.cycle.frame.x[:-1]
    assert a.cycle.frame.p == c.cycle.frame.p and a.root() != c.root()


def test_fast_dispatch_and_mixed_roots(monkeypatch: pytest.MonkeyPatch) -> None:
    sparse = reactive_fast.forces
    visits: list[int] = []

    def record(s: b.State) -> b.Evaluation:
        visits.append(s.tick)
        return sparse(s)

    monkeypatch.setattr(reactive_fast, "forces", record)
    for index in (2, 3):
        s = run.mixed(index)
        slow = law.audit_block(s, fast=False)
        quick = law.audit_block(s)
        assert slow == quick and slow.state.root() == quick.state.root()
    assert visits == list(range(9))


def test_pinned_plan(tmp_path: Path) -> None:
    run.check()
    changed = tmp_path / "copy"
    changed.write_bytes(run.PLAN.read_bytes() + b" ")
    with pytest.raises(ValueError, match="registration"):
        run.check(changed)


def test_grid_windows_and_inclusive_cuts() -> None:
    for water, k in ((False, 100), (True, 1000000)):
        # Synthetic denominator-scaled extremes do not enter either mean.
        unit = law.DEN // k
        data = [0, 2, 10, 1, 2, 3, 5, 4, 6, 7, 3, 2, 1, 9, 2, 2]
        g = run.Grid(16)
        for x in data:
            g.push(x * unit)
        row = g.finish(water)
        assert row["diff_num"] == 2 * unit and row["window"] == 2
        assert row["G3"] and row["max_num"] == 10 * unit
        assert run.rm3.within(10, 2, 2, k, water)
        assert not run.rm3.within(11, 2, 2, k, water)
        assert not run.rm3.within(10, -3, 2, k, water)
        g.push(0)
        with pytest.raises(ValueError, match="grid"):
            g.finish(water)


def test_no_missing_or_failed_rows() -> None:
    parity = dict(starts=36, blocks=384)
    assert not run.verdict([], parity)
    rows: list[run.Report] = []
    for case in run.CASES:
        rows.append(
            dict(
                case=case,
                blocks=65536,
                transitions=524288,
                denominator=law.DEN,
                band="1/100000" if case == "water" else "1/10",
                undo=[256, 2048],
                max_departure_num=0,
                sync0="0",
                tick=dict(count=65536, window=8192, max_num=0, min_num=0, diff_num=0, G3=True),
                micro=dict(count=524288, window=65536, max_num=0, min_num=0, diff_num=0, G3=True),
            )
        )
    assert run.verdict(rows, parity)
    assert not run.verdict(rows, dict(starts=35, blocks=384))
    assert not run.verdict(rows[::-1], parity)
    rows[-1]["tick"]["diff_num"] = (law.DEN * 8192 // 1000000) + 1
    assert not run.verdict(rows, parity)
    rows[-1]["tick"]["diff_num"] = 0
    rows[1]["micro"]["G3"] = False
    assert not run.verdict(rows, parity)
