"""ZC-1. Locality guards, recomputed claims, sampling boundaries and frozen gates."""

from dataclasses import replace
from fractions import Fraction
from math import comb

import pytest

from experiments import coupled_audit_trials as trials
from experiments import coupled_cone2_bench as bench
from simtheory import coupled_audit as A
from simtheory import coupled_cone as C
from simtheory import coupled_ledger as CL
from simtheory import coupled_publication as pub
from simtheory import ledger as L
from simtheory.contracts.backreaction import BackreactingBlock
from simtheory.contracts.closed_system import ClosedBlock
from simtheory.contracts.lattice_em import EMState
from simtheory.contracts.quantum_walk_gauge import GaugeWalk

BEACON = bytes(range(32))


def pair(name="random"):
    first, headers = pub.load(name)
    last = CL.validate(first, headers[0], headers[1])
    return first, last, headers[:2]


def recommit(headers, claim):
    return headers[0], replace(headers[1], state_root=claim.state_root())


def forbidden(*args, **kwargs):
    pytest.fail("unexpected full step, property copy or global replay")


@pytest.mark.parametrize("name,depth", [("charged", 1), ("charged", 3), ("random", 1)])
def test_guarded_reads(monkeypatch, name, depth):
    first, headers = pub.load(name)
    last = CL.replay(first, headers[:depth + 1])
    w, h = first.em.width, first.em.height
    targets = {(0, 0), (w - 1, 0)}
    expected = {p: C.read_owner(last, p) for p in targets}
    allowed = {(x, y) for x in range(w) for y in range(h)
               if min(x, w - 1 - x) + min(y, h - y) <= 2 * depth}
    seen = set()
    real = C.read_owner

    def guard(state, p):
        assert state is first and p in allowed and p not in seen
        seen.add(p)
        return real(state, p)

    for cls in (ClosedBlock, BackreactingBlock, EMState, GaugeWalk):
        monkeypatch.setattr(cls, "step", forbidden)
    monkeypatch.setattr(type(first), "em", property(forbidden))
    monkeypatch.setattr(CL, "_snapshot", forbidden)
    monkeypatch.setattr(C, "read_owner", guard)
    cone = C.ReactiveCone(first)
    assert cone.render(iter([(-1, 0), (w, h), (0, 0)]), depth) == expected
    assert seen == allowed
    assert cone.stats.layer_sizes == bench.footprint(w, h, targets, depth)[0]
    assert cone.stats.checkpoint_cells == len(seen)
    assert cone.render([], depth) == {}
    assert cone.stats.layer_sizes == ()


def test_nonzero_checkpoint_and_sector_end():
    states, headers = pub.prepare("charged")
    pin = headers[-1].hash()
    points = [(4, 11), (4, 10), (10, 6), (0, 0)]
    answers = {p: C.read_owner(states[-1], p) for p in points}
    for t in range(7):
        actual, stats = C.replay_region(states[t], states[-1], headers[t:], pin, points, start=t)
        assert actual == answers and len(stats.layer_sizes) == 7 - t
    with pytest.raises(L.InvalidBlock, match="start"):
        C.replay_region(states[6], states[6], headers[6:], pin, points)
    for site in ((-1, 0), (15, 0), (False, 1)):
        with pytest.raises(ValueError, match="in-range"):
            C.read_owner(states[0], site)
    assert answers[4, 11].em[0] == -1
    cone = C.ReactiveCone(states[-1])
    with pytest.raises(ValueError, match="divisible"):
        cone.render(points, 7)
    assert cone.stats.layer_sizes == ()
    assert cone.render(points, 6) == answers
    for t in (5, True, 2**64):
        with pytest.raises(ValueError):
            cone.render(points, t)
    with pytest.raises(TypeError):
        cone.render([(False, 1)], 6)


def test_bound_output_and_rehashed_mismatch():
    a, b, headers = pair("charged")
    fake, _ = trials.tamper(b, "cell", (0, 0))
    bad = recommit(headers, fake)
    with pytest.raises(L.InvalidBlock, match="tip"):
        C.replay_region(a, fake, bad, headers[1].hash(), [(0, 0)])
    with pytest.raises(L.InvalidBlock, match="root"):
        C.replay_region(a, fake, headers, headers[1].hash(), [(1, 1)])
    with pytest.raises(L.InvalidBlock, match="region"):
        C.replay_region(a, fake, bad, bad[1].hash(), [(0, 0)])
    # An unrequested output is outside the statement even inside the input halo.
    ans, _ = C.replay_region(a, fake, bad, bad[1].hash(), [(1, 0)])
    assert ans[1, 0] == C.read_owner(b, (1, 0))


def test_each_step_without_full_transition(monkeypatch):
    states, headers = pub.prepare("charged")
    tip = headers[-1].hash()
    monkeypatch.setattr(CL, "_transition", forbidden)
    monkeypatch.setattr(BackreactingBlock, "step", forbidden)
    reports = A.audit(states, headers, tip, BEACON, 1)
    assert [r.height for r in reports] == list(range(1, 7))
    assert all(r.input_cells == 13 for r in reports)
    for h, r in enumerate(reports, 1):
        assert r.centers == trials.reference_draw(headers[h], tip, BEACON, 15, 15, 1)
    assert A.audit(states[2:], headers[2:], tip, BEACON, 1, start=2) == reports[2:]
    for s, hs in [(states[1:], headers[1:]), (states[:-1], headers), (states, headers[:-1]),
                  (states[:1], headers[:1]), (states[:2] + states[3:] + states[-1:], headers)]:
        with pytest.raises(L.InvalidBlock):
            A.audit(s, hs, hs[-1].hash(), BEACON, 1)


def test_unsteppable_parent_is_rejected_globally():
    states, headers = pub.prepare("charged")
    a = states[-1]
    assert isinstance(a, BackreactingBlock)
    em = a.em
    em.tick += 1
    b = BackreactingBlock(em, replace(a.walk, t=em.tick), a.units, a.background)
    child = replace(headers[-1], height=em.tick, parent_hash=headers[-1].hash(), state_root=b.state_root())
    with pytest.raises(L.InvalidBlock, match="divisible"):
        A.audit((a, b), (headers[-1], child), child.hash(), BEACON, 1, start=6)


def test_sampler_coverage_and_binding():
    _, _, hs = pair()
    pin = hs[1].hash()
    full = A.draw(pin, hs[1], BEACON, 7, 5, 35)
    assert len(set(full)) == 35 and full == trials.reference_draw(hs[1], pin, BEACON, 7, 5, 35)
    assert A.draw(pin, hs[1], BEACON, 7, 5, 7) == full[:7]
    assert full != A.draw(pin, hs[1], bytes(32), 7, 5, 35)
    assert full != A.draw(bytes(32), hs[1], BEACON, 7, 5, 35)
    assert full != A.draw(pin, hs[0], BEACON, 7, 5, 35)
    for k in (-1, 0, 36, True):
        with pytest.raises(ValueError):
            A.draw(pin, hs[1], BEACON, 7, 5, k)
    for beacon in (bytes(31), bytes(33), bytearray(32)):
        with pytest.raises(ValueError):
            A.draw(pin, hs[1], beacon, 7, 5, 1)  # type: ignore[arg-type]


def test_rejection_sampling(monkeypatch):
    _, _, hs = pair()
    draws = iter([2**256 - 1, 17])

    class Hash:
        def digest(self):
            return next(draws).to_bytes(32, "big")

    monkeypatch.setattr(A, "sha256", lambda _: Hash())
    assert A.draw(hs[1].hash(), hs[1], BEACON, 7, 5, 1) == ((3, 2),)


@pytest.mark.parametrize("row", list(trials.CHANGED))
def test_all_and_partial_coverage(row):
    a, b, hs = pair("charged" if row in trials.SHEET else "random")
    w, h = a.em.width, a.em.height
    fake, changed = trials.tamper(b, row, (0, 0))
    assert changed == {(x, y) for y in range(h) for x in range(w)
                       if C.read_owner(fake, (x, y)) != C.read_owner(b, (x, y))}
    headers = recommit(hs, fake)
    pin = headers[1].hash()
    with pytest.raises(A.SampleMismatch) as err:
        A.audit((a, fake), headers, pin, BEACON, w*h)
    assert set(err.value.wrong) == changed
    sample = err.value.sample.centers
    # All prefixes of the same challenge pool, including the empty intersection.
    first = min(sample.index(p) for p in changed)
    if first:
        report, = A.audit((a, fake), headers, pin, BEACON, first)
        assert report.centers == sample[:first]
    with pytest.raises(A.SampleMismatch) as err:
        A.audit((a, fake), headers, pin, BEACON, first + 1)
    assert err.value.wrong == (sample[first],)


@pytest.mark.parametrize("row", ["link", *trials.SINGLES, "transfer", "residual"])
def test_global_checks(row):
    a, b, hs = pair("charged" if row == "link" else "random")
    fake, _ = trials.tamper(b, row, (0, 0))
    headers = recommit(hs, fake)
    if row in ("transfer", "residual"):
        CL.validate_checkpoint(fake, headers[1])
        with pytest.raises(A.AccountMismatch):
            A.audit((a, fake), headers, headers[1].hash(), BEACON, 1)
    else:
        with pytest.raises(L.InvalidBlock, match="link curl|energy or momentum"):
            A.audit((a, fake), headers, headers[1].hash(), BEACON, 1)


def test_shifted_origin_and_phase_charge():
    a, b, hs = pair()
    assert isinstance(b, ClosedBlock)
    h, x, y = b.origin
    altered = ClosedBlock(b.em, b.plus, b.minus, b.units, replace(b.accounts, w_plus=b.accounts.w_plus+1),
                          (h+1, x, y))
    headers = recommit(hs, altered)
    with pytest.raises(L.InvalidBlock, match="origin"):
        A.audit((a, altered), headers, headers[-1].hash(), BEACON, 1)
    a, b, hs = pair("charged")
    assert isinstance(b, BackreactingBlock)
    other = BackreactingBlock(b.em, replace(b.walk, charge=2), b.units, b.background)
    headers = recommit(hs, other)
    with pytest.raises(L.InvalidBlock, match="metadata"):
        A.audit((a, other), headers, headers[-1].hash(), BEACON, 1)


def test_stale_snapshot_root_outside_sample():
    a, b, hs = pair("charged")
    sel, = A.draw(hs[1].hash(), hs[1], BEACON, 15, 15, 1)
    p = (sel[0] + 6) % 15, sel[1]
    fake, _ = trials.tamper(b, "cell", p)
    with pytest.raises(L.InvalidBlock, match="root"):
        A.audit((a, fake), hs, hs[1].hash(), BEACON, 1)


@pytest.mark.parametrize("a,b", [(0, 1), (1, 15), (1, 2), (128, 225), (1, 1)])
def test_exact_tail_gate(a, b):
    n = 64
    masses = [comb(n, j) * a**j * (b-a)**(n-j) for j in range(n+1)]
    allowed = [j for j in range(n+1) if 2600 * min(sum(masses[:j+1]), sum(masses[j:])) >= b**n]
    assert trials.bounds(Fraction(a, b), n) == (min(allowed), max(allowed))


@pytest.mark.parametrize("runner", [bench, trials])
def test_freeze_guard(runner, monkeypatch, capsys):
    monkeypatch.setattr(runner, "DIGEST", "0" * 64)
    monkeypatch.setattr(runner, "prepare", forbidden)
    with pytest.raises(RuntimeError, match="registration digest"):
        runner.main()
    assert not capsys.readouterr().out
