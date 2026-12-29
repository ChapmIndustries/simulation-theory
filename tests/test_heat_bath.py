"""Reference replay against the slow chemistry kernel, including balanced forgeries."""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from hashlib import shake_256
from math import isqrt, lcm
from typing import Any

import pytest

from simtheory.contracts import heat_bath as h
from simtheory.contracts import reactive_bend as b


def _triad() -> b.State:
    q = b.Q
    x = ((12*q, 12*q, 12*q), (13*q, 12*q, 12*q), (12*q-q//4, 13*q, 12*q))
    p = ((2000000, -700000, 1), (-5000000, 700000, -1), (3000000, 0, 0))
    return b.State(56*q, (b.O, b.H, b.H), x, p)


def _numerator(s: b.State) -> int:
    f = s.forces()
    exact = s.energy(f) * h.DEN
    assert exact.denominator == 1 and h.energy(s, f) == exact.numerator
    return exact.numerator


def _oracle(parent: h.Ledger, fault: str = "") -> h.Ledger:
    """Use State.step, Fraction rounding and explicit counter bytes, with optional mutations."""
    start, law = parent.gas, parent.law
    raw: b.State = start.step()
    f = start.forces() if fault == "stale-kick" else raw.forces()
    p = list(raw.p)
    hits = parent.hits
    for i, el in enumerate(start.species):
        tick = start.tick + int(fault == "next-stream")
        index = i + int(fault == "one-based")
        key = b"QB01" + b"".join(v.to_bytes(8, "little") for v in (law.seed, tick, index))
        data = shake_256(key).digest(74)
        u = [int.from_bytes(data[k:k+2], "little") for k in range(0, 74, 2)]
        if start.tick < law.delay + int(fault == "late-onset") or u[0] % law.period:
            continue
        hits += 1
        mass = b.MASS[b.H if fault == "hydrogen-mass" else el]
        variance = 2 * mass * b.U * Fraction(8617333262, 10**14) * law.kelvin
        scaled = variance * 2**64 / (65536**2 - 1)
        scale = isqrt(scaled.numerator // scaled.denominator)
        components: list[int] = []
        for a in range(3):
            k = 1 + 12 * ((a + int(fault == "rotate-streams")) % 3)
            z = sum(u[k:k+12]) - 6 * 65535
            q = round(Fraction(z * scale, 2**32))
            j = f.kick[i][a]
            if fault == "omit-kick":
                j = 0
            if fault == "wrong-sign":
                j = -j
            if fault == "full-kick":
                j *= 2
            components.append(round(q - Fraction(j, 2)))
        p[i] = (components[0], components[1], components[2])
    gas = replace(raw, p=tuple(p))
    if fault == "translated":
        gas = replace(gas, x=tuple(((x+1) % gas.box, y, z) for x, y, z in gas.x))
    if fault == "swap-hydrogen-ids":
        gas = replace(gas, x=(gas.x[0], gas.x[2], gas.x[1]), p=(gas.p[0], gas.p[2], gas.p[1]))
    # Recompute both physical postings even for an altered child. Testing
    # the scalar invariants alone would accept every one of these forgeries.
    dp = [parent.recoil[k] + raw.momentum()[k] - gas.momentum()[k] for k in range(3)]
    middle = _numerator(raw)
    return h.Ledger(
        gas=gas, law=law, recoil=(dp[0], dp[1], dp[2]), hits=hits,
        heat=parent.heat + middle - _numerator(gas),
        defect=parent.defect + _numerator(start) - middle,
    )


def test_wrapped_singleton_worked_examples() -> None:
    assert h.DEN == 4 * lcm(*b.MASS) * b.U
    s = b.State(8*b.Q, (b.H,), (b.ZERO,), ((-1032, 0, 0),))
    off = h.Ledger(s, h.Law(delay=1, period=1))
    cold = h.advance(off)
    assert cold == h.Ledger(s.step(), off.law) == _oracle(off)
    assert cold.gas.x == ((s.box-1, 0, 0),)
    assert cold.root().hex() == "afdff84718d527bd76f269e1f0599b58de7a95b3245f60d7f25915cd3497aa5f"
    on = h.Ledger(s, h.Law(delay=0, period=1))
    child = h.advance(on)
    assert child == _oracle(on) and child.gas.x == cold.gas.x
    assert child.hits == 1 and child.defect == 0
    assert child.gas.p == ((5709442810, 11684633930, 7799567773),)
    assert child.heat == -29205131419997156049135
    assert h.joint(child) == 135258048
    assert child.root().hex() == "57e7170efc567fe10610a3fea4542e5fc7fa0ad37c192b33b64bf486ef4fae6b"
    x, y, z = child.gas.p[0]
    assert child.recoil == (-1032-x, -y, -z)
    assert child.heat == (1032**2 - x*x - y*y - z*z) * (lcm(*b.MASS)//1032)
    assert h.joint(child) == h.joint(on) and h.momentum(child) == (-1032, 0, 0)


def test_mixed_replay_force_refresh_and_boundary() -> None:
    s = _triad()
    assert s.forces().kick != s.step().forces().kick
    start = ledger = h.Ledger(s, h.Law(seed=2**64-1, delay=2, period=4))
    for t in range(32):
        child = h.advance(ledger)
        assert child == _oracle(ledger) == h.advance(ledger)
        h.verify(ledger, child)
        assert child.gas.tick == t+1 and child.gas.species == s.species
        assert h.joint(child) == h.joint(start) == _numerator(s)
        assert h.momentum(child) == b.ZERO
        if t < 2:
            assert child.gas == ledger.gas.step() and child.hits == child.heat == 0
        ledger = child
    assert 0 < ledger.hits < 90
    assert start.gas == _triad() and start.root() == h.Ledger(s, start.law).root()


def test_distant_spectator_cannot_condition_local_update() -> None:
    s = _triad()
    far = replace(s, x=(*s.x, (40*b.Q,)*3), species=(*s.species, b.O), p=(*s.p, (123456789, 0, 0)))
    law = h.Law(delay=0, period=1)
    plain, extra = h.Ledger(s, law), h.Ledger(far, law)
    for _ in range(5):
        plain, extra = h.advance(plain), h.advance(extra)
        assert extra.gas.x[:3] == plain.gas.x and extra.gas.p[:3] == plain.gas.p
        assert extra.hits > plain.hits


def test_empty_box() -> None:
    empty = h.Ledger(b.State(8*b.Q, (), (), ()), h.Law(delay=0, period=1))
    assert h.advance(empty) == replace(empty, gas=replace(empty.gas, tick=1))


@pytest.mark.parametrize("fault", [
    "late-onset", "next-stream", "one-based", "hydrogen-mass", "rotate-streams",
    "stale-kick", "omit-kick", "wrong-sign", "full-kick", "translated", "swap-hydrogen-ids",
])
def test_conserving_mutations(fault: str) -> None:
    parent = h.Ledger(_triad(), h.Law(delay=0, period=1))
    clean = _oracle(parent)
    h.verify(parent, clean)
    bad = _oracle(parent, fault)
    assert bad != clean and bad.root() != clean.root()
    assert h.joint(bad) == h.joint(parent) and h.momentum(bad) == h.momentum(parent)
    with pytest.raises(ValueError):
        h.verify(parent, bad)


@pytest.mark.parametrize("fault", [
    "heat", "defect", "launder", "recoil", "hits", "seed", "temperature", "tick", "species", "box",
])
def test_receipt_mutations(fault: str) -> None:
    parent = h.Ledger(_triad(), h.Law(delay=0, period=1))
    c = h.advance(parent)
    h.verify(parent, c)
    x, y, z = c.recoil
    bad = {
        "heat": replace(c, heat=c.heat + 1),
        "defect": replace(c, defect=c.defect - 1),
        "launder": replace(c, heat=c.heat + 1, defect=c.defect - 1),
        "recoil": replace(c, recoil=(x, y, z + 1)),
        "hits": replace(c, hits=c.hits - 1),
        "seed": replace(c, law=replace(c.law, seed=c.law.seed + 1)),
        "temperature": replace(c, law=replace(c.law, kelvin=c.law.kelvin + 1)),
        "tick": replace(c, gas=replace(c.gas, tick=c.gas.tick + 1)),
        "species": replace(c, gas=replace(c.gas, species=(b.H, b.H, b.H))),
        "box": replace(c, gas=replace(c.gas, box=c.gas.box + 2)),
    }[fault]
    assert bad != c and bad.root() != c.root()
    if fault == "launder":
        assert h.joint(bad) == h.joint(c) and h.momentum(bad) == h.momentum(c)
    with pytest.raises(ValueError):
        h.verify(parent, bad)


@pytest.mark.parametrize(("field", "value"), [
    ("kelvin", True), ("kelvin", 0), ("kelvin", 1000001), ("kelvin", 1800.0),
    ("seed", -1), ("seed", 2**64), ("delay", 2**64), ("delay", -1),
    ("period", 0), ("period", 3), ("period", 131072), ("period", True),
])
def test_bad_law(field: str, value: Any) -> None:
    with pytest.raises((ValueError, TypeError)):
        replace(h.Law(), **{field: value})


@pytest.mark.parametrize(("field", "value"), [
    ("heat", True), ("defect", 0.0), ("hits", -1), ("hits", False),
    ("recoil", (0, 0, 0.0)), ("recoil", (0, 0)), ("recoil", [0, 0, 0]),
    ("gas", None), ("law", None),
])
def test_bad_accounts(field: str, value: Any) -> None:
    original = h.Ledger(_triad(), h.Law())
    with pytest.raises((ValueError, TypeError)):
        replace(original, **{field: value})


def test_segment_cache_and_restart() -> None:
    start = h.Ledger(_triad(), h.Law(period=2, delay=0))
    path = list(h.trajectory(start, 20))
    assert len(path) == 21 and path[0][0] == start
    assert path[8:] == list(h.trajectory(path[8][0], 12))
    for s, f, value in path:
        assert f == s.gas.forces()
        assert value == _numerator(s.gas)
        assert value + s.defect + s.heat == h.joint(start)
    assert any(s.defect for s, _, _ in path)
    # An arbitrary offset in the environmental reservoir cannot affect gas dynamics.
    offset = replace(start, heat=1 << 400, defect=-(1 << 400))
    assert offset.root() != start.root()
    assert h.advance(offset).gas == path[1][0].gas


@pytest.mark.parametrize("fault", ["heat", "defect", "recoil", "species", "law"])
def test_internal_fault_rejects_block(monkeypatch: pytest.MonkeyPatch, fault: str) -> None:
    start = h.Ledger(_triad(), h.Law(delay=0, period=1))
    before = start.root()
    refresh = h._refresh

    def wrong(s: h.Ledger, raw: b.State, g: b.Evaluation, defect: int) -> h.Ledger:
        child = refresh(s, raw, g, defect)
        if fault == "species":
            return replace(child, gas=replace(child.gas, species=(0, 1, 0)))
        if fault == "law":
            return replace(child, law=replace(s.law, period=2))
        if fault == "recoil":
            a, c, d = child.recoil
            return replace(child, recoil=(a, c+1, d))
        if fault == "heat":
            return replace(child, heat=child.heat+1)
        return replace(child, defect=child.defect-1)

    monkeypatch.setattr(h, "_refresh", wrong)
    with pytest.raises(ArithmeticError, match="mismatch|wrong successor"):
        h.advance(start)
    assert start.root() == before


def test_illegal_segments_and_drift() -> None:
    parent = h.Ledger(_triad(), h.Law())
    for steps in [-1, 2**64]:
        with pytest.raises(ValueError):
            list(h.trajectory(parent, steps))
    for gas in (replace(parent.gas, tick=2**64-1),
                replace(parent.gas, p=((2**62, 0, 0), b.ZERO, b.ZERO))):
        with pytest.raises(ValueError):
            h.advance(replace(parent, gas=gas))
