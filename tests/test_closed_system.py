"""XA. Worked checks, fault isolation and a post-run stdout fixture."""

import hashlib
import os
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import pytest

from simtheory.contracts import closed_system as law
from simtheory.contracts.backreaction import shadow
from simtheory.contracts.closed_system import Accounts, ClosedBlock
from simtheory.contracts.lattice_em import MASS, RULESET_PLASMA, EMState
from simtheory.contracts.quantum_walk import ZERO
from simtheory.contracts.quantum_walk_gauge import EMPTY, Layer, Links

ONE, TWO = (1, 0), (2, 0)
EAST, NORTH, WEST, SOUTH = (
    (ONE, ZERO, ZERO, ZERO),
    (ZERO, ONE, ZERO, ZERO),
    (ZERO, ZERO, ONE, ZERO),
    (ZERO, ZERO, ZERO, ONE),
)
STREAM, MIX = Layer(), Layer(True)
TURN = Layer(routes={(3, 3): (2, 1, 0, 3)})


def box(n=7, density=0):
    em = EMState.vacuum(n, n, RULESET_PLASMA)
    em.pos = [[density] * n for _ in range(n)]
    em.neg = [[density] * n for _ in range(n)]
    return em


def pair(units=16, density=0):
    packet = {(3, 3): EAST}
    return ClosedBlock.start(box(density=density), packet, packet, units=units)


def test_pair_and_reversal():
    s = pair()
    z = s.step(STREAM, STREAM)
    assert z.plus.cells == z.minus.cells == {(4, 3): EAST}
    assert z.accounts == Accounts() and z.em.energy2() == 0
    a = s.step(TURN, STREAM)
    assert a.plus.cells == {(2, 3): WEST} and a.minus.cells == {(4, 3): EAST}
    assert a.em.ex[3] == [0, 0, 16, 16, 0, 0, 0]
    assert a.em.gauss_residuals()[3] == [0, 0, 16, 0, -16, 0, 0]
    assert a.gauss_residuals() == [[0] * 7] * 7
    assert a.accounts == Accounts(-256 * MASS, -256 * MASS, 0, 64, 0)
    assert a.totals() == s.origin == (0, 64, 0)


def test_first_faces_and_terminal_sector():
    a = pair().step(TURN, STREAM)
    b = a.step(STREAM, STREAM)
    c = b.step(STREAM, STREAM)
    for x in (2, 3):
        assert (b.em.bz[3][x], b.em.bz[2][x]) == (-4, 4)
        assert (b.em.bz[4][x], c.em.bz[4][x], c.em.bz[1][x]) == (0, -1, 1)
        assert c.em.ex[5][x] == 1
    rejected(c, STREAM, STREAM, ValueError, "divisible")


def test_mobile_charges_and_plasma_together():
    b = pair(density=MASS).step(TURN, STREAM).step(STREAM, STREAM)
    em = b.em
    assert em.px[3][2:4] == [-16, -16]
    assert em.ex[3] == [0, 16, -8, -8, 16, 0, 0]
    assert em.neg[3] == [MASS, MASS, MASS + 16, MASS, MASS - 16, MASS, MASS]
    assert b.accounts.plasma == 0
    assert b.accounts.w_plus == b.accounts.w_minus == -512 * MASS
    assert shadow(em) == 1024 * MASS


def test_limited_grant_and_separate_work():
    em = box(3, 1)
    em.px, em.ex = [[2 * MASS + 4] * 3 for _ in range(3)], [[4] * 3 for _ in range(3)]
    packet = {(0, 0): EAST}
    a = ClosedBlock.start(em, packet, packet, units=4).step(STREAM, STREAM)
    assert a.em.ex == [[5] * 3] * 3
    assert a.accounts == Accounts(36 * MASS, -36 * MASS, 81 * MASS, 72, 0)
    assert a.plus.cells[1, 0][0] == (0, -1) and a.minus.cells[1, 0][0] == (0, 1)


def test_circulating_y_current():
    plus = {(x, y): NORTH for y in range(3) for x in range(3)}
    minus = dict.fromkeys(plus, SOUTH)
    s = ClosedBlock.start(box(3), plus, minus, units=4)
    a = s.step(STREAM, STREAM)
    assert a.plus.cells == plus and a.minus.cells == minus
    assert a.em.ey == [[-8] * 3] * 3 and a.em.ex == [[0] * 3] * 3
    assert a.accounts == Accounts(-288 * MASS, -288 * MASS, 0, 0, 0)


def test_interference_from_counterpacket_routing():
    cells = {(0, y): (ZERO, ZERO, TWO, ZERO) for y in range(5)}
    cells.update({(x, 0): SOUTH for x in range(5)})
    cells[0, 0] = ZERO, ZERO, TWO, ONE
    s = ClosedBlock.start(box(5), cells, cells, units=8)
    reverse = Layer(routes={(x, y): (2, 3, 0, 1) for y in range(5) for x in range(5)})
    for partner, sign in ((STREAM, 1), (reverse, -1)):
        a = s.step(STREAM, partner).step(reverse, reverse)
        assert a.em.energy2() == 0
        assert a.plus.cells[0, 0][:2] == (TWO, (sign, 0))
        b = a.step(MIX, STREAM)
        assert (b.plus.mixes, b.minus.mixes) == (1, 0)
        assert [b.plus.site_weight(p) for p in ((1, 0), (0, 1))] == [(2 + sign) ** 2, (2 - sign) ** 2]
        assert b.totals() == s.origin


def test_time_dependent_gauge():
    def chi(t):
        return tuple(tuple((x * y + 2 * x + t * (y + 1)) % 4 for x in range(7)) for y in range(7))

    s = pair(256)
    g = ClosedBlock(s.em, s.plus.gauge(chi(0)), s.minus.gauge(chi(0)), s.units)
    for t, (p, m) in enumerate(((TURN, STREAM), (MIX, STREAM), (STREAM, MIX))):
        change = tuple(tuple((b - a) % 4 for a, b in zip(r0, r1)) for r0, r1 in zip(chi(t), chi(t + 1)))
        s, g = s.step(p, m), g.step(p, m, change)
        assert (g.plus, g.minus) == (s.plus.gauge(chi(t + 1)), s.minus.gauge(chi(t + 1)))
        assert (g.em, g.accounts, g.origin) == (s.em, s.accounts, s.origin)
        assert g.state_root() != s.state_root()


def test_reject_nonlocal_energy_cancellation():
    # Displacing an entire B spike preserves all global totals. Local work cannot account for it.
    old, new = box(3), box(3)
    old.bz[0][0] = new.bz[0][1] = 4
    new.tick = 1
    assert shadow(old) == shadow(new)
    z = old.ex
    with pytest.raises(ValueError, match="local energy"):
        law._book(old, new, z, (z, z), (z, z), (z, z), (z, z), Accounts(), 0, 0)


def test_joint_gauss_is_pointwise():
    s = pair()
    em = s.em
    em.ex[0][0] = 4
    assert sum(map(sum, em.gauss_residuals())) == 0
    with pytest.raises(ValueError, match="Gauss"):
        ClosedBlock(em, s.plus, s.minus, s.units)


def test_import_and_root_bind_each_account():
    a = pair().step(TURN, STREAM)
    assert ClosedBlock(a.em, a.plus, a.minus, a.units, a.accounts, a.origin) == a
    with pytest.raises(ValueError, match="origin"):
        ClosedBlock(a.em, a.plus, a.minus, a.units, a.accounts)
    for key in ("w_plus", "w_minus", "plasma", "support_x", "support_y"):
        bad = replace(a.accounts, **{key: getattr(a.accounts, key) + 1})
        with pytest.raises(ValueError, match="energy or momentum"):
            ClosedBlock(a.em, a.plus, a.minus, a.units, bad, a.origin)
    # Compensating changes require a trusted root or replay to detect.
    shift = 1 << 170
    moved = replace(a.accounts, w_plus=a.accounts.w_plus + shift, w_minus=a.accounts.w_minus - shift)
    b = ClosedBlock(a.em, a.plus, a.minus, a.units, moved, a.origin)
    assert a.totals() == b.totals() and a.state_root() != b.state_root()


def rejected(s, p, m, error, message, temporal=None):
    snapshot = s.em, s.accounts, s.state_root()
    with pytest.raises(error, match=message):
        s.step(p, m, temporal)
    assert snapshot == (s.em, s.accounts, s.state_root())


def test_wide_sum_and_overflow():
    hi = (1 << 63) - 4
    em = box(3)
    em.ex = [[hi] * 3 for _ in range(3)]
    em.bz[0][0] = 4
    with pytest.raises(OverflowError):
        em.step()
    s = ClosedBlock.start(em, {(0, 0): EAST}, {(0, 0): NORTH}, units=4)
    a = s.step(STREAM, STREAM)
    assert a.em.ex[0][0] == hi and a.em.ex[1][0] == hi - 4
    assert a.origin[0].bit_length() > 128
    em.bz[0][0] = 0
    em.ex = [[-(1 << 63)] * 3 for _ in range(3)]
    s = ClosedBlock.start(em, {(0, 0): EAST}, {(0, 0): NORTH}, units=4)
    rejected(s, STREAM, STREAM, OverflowError, "int64")
    s = pair()
    em = s.em
    em.tick = (1 << 64) - 1
    last = ClosedBlock(em, replace(s.plus, t=em.tick), replace(s.minus, t=em.tick), s.units, s.accounts, s.origin)
    rejected(last, STREAM, STREAM, OverflowError, "clock")


@pytest.mark.parametrize("units", [0, -1, True, 1 << 63, 1.0])
def test_bad_units(units):
    with pytest.raises(ValueError, match="int64"):
        pair(units)


def test_snapshot_and_validation():
    s = pair()
    em = s.em
    a = ClosedBlock.start(em, {(3, 3): EAST, (1, 0): EMPTY}, s.minus.cells, units=s.units)
    em.neg[0][0] = a.em.neg[0][0] = 7
    assert a == s and a.state_root() == s.state_root()
    with pytest.raises(TypeError, match="integer"):
        Accounts(plasma=True)
    with pytest.raises(TypeError, match="integer"):
        ClosedBlock(s.em, s.plus, s.minus, s.units, s.accounts, (False, 64, 0))
    with pytest.raises(TypeError, match="Accounts"):
        ClosedBlock(s.em, s.plus, s.minus, s.units, ())  # type: ignore[arg-type]  # Exercise runtime rejection of a tuple.
    with pytest.raises(ValueError, match="injection"):
        ClosedBlock(s.em, s.plus, s.minus, s.units, Accounts(1, -1))
    with pytest.raises(ValueError, match="injection"):
        ClosedBlock.start(s.em, s.plus.cells, {(2, 2): EAST}, units=4)
    with pytest.raises(ValueError, match="opposite"):
        ClosedBlock(s.em, s.plus, s.plus, s.units)
    with pytest.raises(TypeError, match="gauge"):
        ClosedBlock(s.em, s.plus, None, s.units)  # type: ignore[arg-type]  # Exercise runtime rejection of a missing walk.
    with pytest.raises(ValueError, match="clocks"):
        ClosedBlock(s.em, s.plus, replace(s.minus, t=1), s.units)
    with pytest.raises(ValueError, match="norm"):
        ClosedBlock(s.em, s.plus, replace(s.minus, cells={(3, 3): (TWO, ZERO, ZERO, ZERO)}), s.units)
    shift = ((1,) * 7,) * 7
    links = Links(shift, s.minus.links.ay)
    with pytest.raises(ValueError, match="common"):
        ClosedBlock(s.em, s.plus, replace(s.minus, links=links), s.units)
    em = s.em
    em.ex[0] = tuple(em.ex[0])
    with pytest.raises(TypeError, match="list"):
        ClosedBlock(em, s.plus, s.minus, s.units)
    rejected(pair(3), STREAM, MIX, ValueError, "fractional")
    rejected(s, STREAM, Layer(routes={(7, 0): (1, 0, 2, 3)}), ValueError, "route")
    rejected(s, STREAM, STREAM, ValueError, "temporal", ((True,) * 7,) * 7)


def test_individual_continuity_and_kick_audits(monkeypatch):
    # Defects cancel between species and can evade joint Gauss.
    with monkeypatch.context() as m:
        m.setattr(law, "_current", lambda w, k: ([[0] * 7] * 7, [[0] * 7] * 7))
        rejected(pair(), STREAM, STREAM, ValueError, "continuity")
    original = EMState._plasma_current

    def fault(old, new):
        currents = original(old, new)
        new.px[0][0] += 1
        return currents

    with monkeypatch.context() as m:
        m.setattr(EMState, "_plasma_current", fault)
        rejected(pair(density=MASS), STREAM, STREAM, ValueError, "kick")

    def lost(old, new):
        currents = original(old, new)
        new.neg[0][0] -= 1
        return currents

    with monkeypatch.context() as m:
        m.setattr(EMState, "_plasma_current", lost)
        rejected(pair(density=MASS), STREAM, STREAM, ValueError, "totals")


def test_stdout_regression_and_registration_guard(tmp_path):
    # Post-run replay fixture. A separate byte-change test must fail before any output.
    root = Path(__file__).resolve().parents[1]
    script = Path("experiments/closed_system.py")
    plan = Path("runs/2026-12-25_closed_system_REGISTRATION.md")
    env = dict(os.environ, PYTHONPATH=str(root / "src"), PYTHONHASHSEED="67")
    cmd = [sys.executable, "-O", str(script)]
    out = subprocess.run(cmd, cwd=root, env=env, capture_output=True, timeout=90, check=True)
    assert hashlib.sha256(out.stdout.replace(b"\r\n", b"\n")).hexdigest() == (
        "56c66f2e43b9ab0eeb24fb28ba4a2e7c26f934f1bed7af8e984b5d6fea5e83e9"
    )
    for p in (script, plan):
        (tmp_path / p).parent.mkdir()
        (tmp_path / p).write_bytes((root / p).read_bytes() + (b" " if p == plan else b""))
    bad = subprocess.run(cmd, cwd=tmp_path, env=env, capture_output=True, timeout=30)
    assert bad.returncode == 1 and not bad.stdout and b"FAIL XA-1 registration digest" in bad.stderr
