"""Reference replay against the slow chemistry kernel, including balanced forgeries."""

from __future__ import annotations

from dataclasses import replace
from decimal import Context, Decimal, localcontext
from fractions import Fraction
from hashlib import blake2b, shake_256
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
    assert isinstance(law, h.ConstantLaw)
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
    assert isinstance(c.law, h.ConstantLaw)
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


# Scheduled lattice-Gaussian law
DEN = 4 * lcm(*b.MASS) * b.U
KB = Fraction(8617333262, 10**14)


def _gas(tick: int = 3) -> b.State:
    # H-O-O-H crossing a periodic seam, with two receiving cells.
    q = b.Q
    x = ((56*q - 4*q//5, 4*q, 3*q), (0, 4*q + 3*q//5, 3*q),
         (5*q//4, 4*q + 3*q//5, 3*q), (2*q, 4*q + 6*q//5, 3*q))
    p = ((-2051000, 270000, -5), (89000, -810000, 5),
         (720000, 970000, 4), (1100000, -20000, -1))
    return b.State(56*q, (b.H, b.O, b.O, b.H), x, p, tick)


def _energy(gas: b.State) -> int:
    exact = gas.energy(gas.forces()) * DEN
    assert exact.denominator == 1
    return exact.numerator


def _normal(key: bytes, axis: int, species: int, temp: int, j: int, fault: str) -> int:
    """Independent acceptance oracle using high precision exp on well-separated draws."""
    thermal = b.MASS[0 if fault == "H mass" else species] * b.U * KB * temp
    bound = isqrt(200 * thermal // 1)
    odd = 0 if fault == "ignore parity" else j % 2
    size = 2 * bound + 1 - odd
    if fault == "rotate lanes":
        axis = (axis + 1) % 3
    for attempt in range(4096):
        msg = key + axis.to_bytes(4, "little") + attempt.to_bytes(4, "little")
        data = blake2b(msg, digest_size=32, person=b"RA02-normal").digest()
        u, v = (int.from_bytes(part, "little") for part in (data[:16], data[16:]))
        block, offset = divmod(u, size)
        if block >= 2**128 // size:
            continue
        d = 2 * (offset - bound) + odd
        ratio = d**2 / ((8 if fault == "half variance" else 16) * thermal)
        with localcontext(Context(prec=80)):
            gap = (-Decimal(ratio.numerator) / ratio.denominator).exp() - Decimal(v) / 2**128
            # The integer kernel's probability error here is below 2e-21.
            assert abs(gap) > Decimal("1e-20")
        if gap > 0 or fault == "no rejection":
            return (d - j) // 2
    raise AssertionError("reference stream exhausted")


def _scheduled_oracle(s: h.Ledger, fault: str = "") -> h.Ledger:
    """Rebook both accounts from three Fraction energies, even on a faulty branch."""
    a, t = s.law, s.gas.tick
    assert isinstance(a, h.ScheduledLaw)
    raw: b.State = s.gas.step()
    kick = (s.gas if fault == "stale kick" else raw).forces().kick
    rows, hits = list(raw.p), s.hits
    clock = t + int(fault == "child schedule")
    remain = Fraction(max(0, a.ramp - (clock - a.delay)), a.ramp)
    drop = (a.hot - a.cold) * remain
    temp = a.cold + (drop // 1 if fault == "floor target" else round(drop))
    if fault == "hot forever":
        temp = a.hot
    if fault == "instant quench":
        temp = a.cold
    for i, el in enumerate(raw.species):
        if t < a.delay or fault == "bath off":
            continue
        idx = 0 if fault == "repeat ID" else i + int(fault == "one based")
        fields = (a.seed, t + int(fault == "child counter"), idx)
        key = b"".join(v.to_bytes(8, "big" if fault == "big endian" else "little") for v in fields)
        decision = blake2b(key, person=b"RA02-hit", digest_size=8).digest()
        if int.from_bytes(decision, "little") % a.period and fault != "hit all":
            continue
        hits += 1
        mult = {"omit kick": 0, "reverse kick": -1, "double kick": 2}.get(fault, 1)
        p = [_normal(key, k, el, temp, j * mult, fault) for k, j in enumerate(kick[i])]
        rows[i] = (p[0], p[1], p[2])
    child = replace(raw, p=tuple(rows))
    dp = [s.recoil[k] + s.gas.momentum()[k] - child.momentum()[k] for k in range(3)]
    bare = _energy(raw)
    return h.Ledger(gas=child, law=a, heat=s.heat + bare - _energy(child),
                    defect=s.defect + _energy(s.gas) - bare, recoil=(dp[0], dp[1], dp[2]), hits=hits)


def test_worked_seam_blocks() -> None:
    assert h.DEN == DEN
    gas = b.State(8*b.Q, (b.H,), (b.ZERO,), ((-1032, 0, 0),), 2)
    before = h.Ledger(gas, h.ScheduledLaw(seed=17, delay=3, period=1, hot=7500, cold=1500, ramp=4))
    during = replace(before, law=replace(before.law, delay=1))
    off, on = h.advance(before), h.advance(during)
    assert off == _scheduled_oracle(before) == h.Ledger(gas.step(), before.law)
    assert on == _scheduled_oracle(during)
    assert on.gas.tick == 3 and on.gas.x == off.gas.x == ((8*b.Q-1, 0, 0),)
    assert on.gas.p == ((9945150232, -27630925288, 18383420548),)
    assert on.recoil == (-9945151264, 27630925288, -18383420548)
    assert on.hits == 1 and on.defect == 0 and on.heat == -152441172949494816690096
    assert h.joint(off) == h.joint(on) == 135258048
    assert h.momentum(off) == h.momentum(on) == (-1032, 0, 0)
    assert off.root().hex() == "dfac4abe7b2acf62101bf723024c5ca53dbbdc23157a5e543e5750e58f160b15"
    assert on.root().hex() == "5ee8e421c69b739794b53c586077aa3a727868c96ab0ae062b19507e8ab44622"


class _Bytes:
    def __init__(self, data: bytes):
        self.data = data

    def digest(self) -> bytes:
        return self.data


def test_exact_rejection_threshold_parity_and_exhaustion(monkeypatch: pytest.MonkeyPatch) -> None:
    # At 6000 K, H, q=floor(sigma), the integer threshold differs from
    # 2^128 exp(-x). Pin both sides of the specified integer comparison.
    r, q = 248028615034, 24802861503
    cutoff = 206391688501202462686058007347947165542
    limit = 2**128-1
    proposals = (((limit, 0), (r+q, cutoff), (r+q, cutoff-1)), ((r, 0),), ((r-1, 0),))
    used: list[tuple[int, int]] = []
    exhaust = False

    def stream(data: bytes, *, person: bytes, digest_size: int) -> _Bytes:
        if person == b"RA02-hit":
            return _Bytes(bytes(8))
        assert person == b"RA02-normal" and digest_size == 32
        a, trial = (int.from_bytes(chunk, "little") for chunk in (data[24:28], data[28:]))
        used.append((a, trial))
        u, v = (0, limit) if exhaust else proposals[a][trial]
        return _Bytes(u.to_bytes(16, "little") + v.to_bytes(16, "little"))

    monkeypatch.setattr(h, "blake2b", stream)
    law = h.ScheduledLaw(seed=17, period=1, delay=1, hot=7500, cold=1500, ramp=4)
    assert h._draw(law, 0, 0, b.H, b.ZERO) is None and not used
    assert h._draw(law, 2, 0, b.H, (0, 3, -3)) == (q, -1, 1)
    assert used == [(0, 0), (0, 1), (0, 2), (1, 0), (2, 0)]
    used.clear()
    exhaust = True
    with pytest.raises(ArithmeticError):
        h._draw(law, 2, 0, b.H, b.ZERO)
    assert used == [(0, i) for i in range(4096)]


def test_schedule_endpoints_and_ties() -> None:
    law = h.ScheduledLaw(delay=1, hot=1507, cold=1501, ramp=4)
    assert [law.target(t) for t in range(7)] == [0, 1507, 1505, 1504, 1503, 1501, 1501]
    assert law.target(2**64-1) == 1501
    flat = h.ScheduledLaw(delay=0, ramp=1, hot=1, cold=1, period=65536)
    assert flat.target(0) == flat.target(1) == 1
    for invalid in (-1, 2**64, True, 0.0):
        with pytest.raises((TypeError, ValueError)):
            law.target(invalid)  # type: ignore[arg-type]


def test_replay_across_both_schedule_boundaries_and_restart() -> None:
    a = h.ScheduledLaw(seed=2**64-1, period=4, delay=2, ramp=7)
    start = h.Ledger(_gas(0), a, heat=2**500, defect=-17, recoil=(3, 5, -7), hits=9)
    path = list(h.trajectory(start, 16))
    assert len(path) == 17 and path[0][0] == start
    assert path[5:] == list(h.trajectory(path[5][0], 11))
    for t, (s, f, value) in enumerate(path):
        assert s.gas.tick == t and s.gas.species == start.gas.species
        assert f == s.gas.forces() and value == _energy(s.gas)
        assert value + s.heat + s.defect == h.joint(start)
        assert h.momentum(s) == h.momentum(start)
        if t:
            parent = path[t-1][0]
            assert s == _scheduled_oracle(parent)
            h.verify(parent, s)
            if t <= a.delay:
                assert s.gas == parent.gas.step() and s.heat == start.heat and s.hits == start.hits
    assert start.hits < s.hits < start.hits + 4 * (16 - a.delay)
    assert any(s.defect != start.defect for s, _, _ in path)


def test_no_remote_or_reservoir_feedback() -> None:
    gas = _gas()
    far = replace(gas, species=(*gas.species, b.O), x=(*gas.x, (28*b.Q,)*3),
                  p=(*gas.p, (2**43, -2**40, 0)))
    law = h.ScheduledLaw(seed=23, period=2, delay=0, ramp=8)
    near = h.Ledger(gas, law)
    extra = h.Ledger(far, law, heat=-(2**400), defect=2**380, recoil=(1, 2, 3), hits=30)
    for _ in range(10):
        near, extra = h.advance(near), h.advance(extra)
        assert (near.gas.x, near.gas.p) == (extra.gas.x[:4], extra.gas.p[:4])
    assert near.hits > 0 and extra.hits > near.hits + 30


@pytest.mark.parametrize("fault", [
    "bath off", "child schedule", "floor target", "hot forever", "instant quench", "hit all",
    "big endian", "child counter", "one based", "repeat ID", "rotate lanes", "no rejection",
    "H mass", "half variance", "stale kick", "omit kick", "reverse kick", "double kick", "ignore parity",
])
def test_wrong_transition_with_balanced_books(fault: str) -> None:
    law = h.ScheduledLaw(seed=0xFABCD012345, delay=1, ramp=7, period=4 if fault == "hit all" else 1)
    parent = h.Ledger(_gas(), law)
    good = _scheduled_oracle(parent)
    h.verify(parent, good)
    mutant = _scheduled_oracle(parent, fault)
    assert mutant.gas.p != good.gas.p and mutant.root() != good.root()
    assert h.joint(mutant) == h.joint(parent) and h.momentum(mutant) == h.momentum(parent)
    assert mutant.gas.species == good.gas.species and mutant.gas.x == good.gas.x
    with pytest.raises(ValueError):
        h.verify(parent, mutant)


def test_bind_accounts_domain_and_schedule_even_before_the_first_hit() -> None:
    parent = h.Ledger(_gas(), h.ScheduledLaw(seed=91, delay=11, ramp=100))
    c = h.advance(parent)
    h.verify(parent, c)
    assert c.hits == 0 and c.defect != 0
    assert isinstance(c.law, h.ScheduledLaw)
    forged = [replace(c, law=replace(c.law, **{field: value}))
              for field, value in (("seed", 92), ("delay", 12), ("ramp", 99),
                                   ("period", 1), ("hot", 7501), ("cold", 1499))]
    forged.extend([replace(c, heat=c.heat + 1), replace(c, defect=c.defect - 1),
                   replace(c, heat=c.heat + 1, defect=c.defect - 1),
                   replace(c, hits=1), replace(c, recoil=(0, -1, 0)),
                   replace(c, gas=replace(c.gas, species=(b.O, b.H, b.O, b.H))),
                   replace(c, gas=replace(c.gas, tick=5)), replace(c, gas=replace(c.gas, box=c.gas.box+2))])
    assert len({s.root() for s in [c, *forged]}) == len(forged)+1
    for bad in forged:
        with pytest.raises(ValueError):
            h.verify(parent, bad)


@pytest.mark.parametrize("fault", ["move", "tokens", "law", "reclassify", "hits", "heat", "recoil"])
def test_block_audit_rejects_internal_mutations(monkeypatch: pytest.MonkeyPatch, fault: str) -> None:
    parent = h.Ledger(_gas(), h.ScheduledLaw(seed=27, delay=1, period=1))
    before = parent.root()
    refresh = h._refresh
    assert h.advance(parent).hits == 4

    def broken(s: h.Ledger, raw: b.State, g: b.Evaluation, defect: int) -> h.Ledger:
        c = refresh(s, raw, g, defect)
        if fault == "move":
            moved = tuple(((x+1) % raw.box, y, z) for x, y, z in raw.x)
            return replace(c, gas=replace(c.gas, x=moved))
        if fault == "tokens":
            return replace(c, gas=replace(c.gas, species=(b.O, b.H, b.O, b.H)))
        if fault == "law":
            assert isinstance(c.law, h.ScheduledLaw)
            return replace(c, law=replace(c.law, ramp=c.law.ramp + 1))
        if fault == "reclassify":
            return replace(c, heat=c.heat+1, defect=c.defect-1)
        if fault == "hits":
            return replace(c, hits=c.hits+1)
        if fault == "heat":
            return replace(c, heat=c.heat-1)
        x, y, z = c.recoil
        return replace(c, recoil=(x, y+1, z))

    monkeypatch.setattr(h, "_refresh", broken)
    with pytest.raises(ArithmeticError):
        h.advance(parent)
    assert parent.root() == before


@pytest.mark.parametrize(("field", "value"), [
    ("cold", 0), ("cold", 7501), ("hot", 10**6 + 1), ("hot", 1499), ("hot", 7500.0),
    ("seed", -1), ("seed", 2**64), ("seed", False), ("delay", -1), ("delay", 2**64 - 24576),
    ("ramp", 0), ("ramp", True), ("period", 0), ("period", 7), ("period", 131072),
])
def test_law_range(field: str, value: Any) -> None:
    with pytest.raises((ValueError, TypeError)):
        replace(h.ScheduledLaw(), **{field: value})


@pytest.mark.parametrize(("field", "value"), [
    ("gas", None), ("law", None), ("defect", 0.0), ("heat", True), ("hits", -1),
    ("hits", False), ("recoil", [0, 0, 0]), ("recoil", (1, 0)), ("recoil", (1, 0, 0.0)),
])
def test_account_domain(field: str, value: Any) -> None:
    with pytest.raises((ValueError, TypeError)):
        replace(h.Ledger(_gas(), h.ScheduledLaw()), **{field: value})


def test_terminal_tick_and_invalid_drift() -> None:
    end = h.Ledger(b.State(8*b.Q, (), (), (), 2**64-2), h.ScheduledLaw(period=1))
    child = h.advance(end)
    assert child == replace(end, gas=replace(end.gas, tick=2**64-1))
    for count in (-1, 2, True):
        with pytest.raises((TypeError, ValueError)):
            list(h.trajectory(end, count))
    fast = b.State(8*b.Q, (b.H,), (b.ZERO,), ((2**62, 0, 0),))
    with pytest.raises(ValueError):
        h.advance(replace(end, gas=fast))


def test_closed_parent_still_binds_law_and_domain() -> None:
    # Same counters and no collision on either side. The roots must already differ.
    fixed = h.Ledger(_triad(), h.RM5)
    scheduled = replace(fixed, law=replace(h.RM7, seed=h.RM5.seed, period=h.RM5.period))
    assert h.RM9.law is h.RM7
    assert h.advance(fixed).gas == h.advance(scheduled).gas
    assert fixed.root() != scheduled.root()
    with pytest.raises(ValueError):
        h.verify(fixed, h.advance(scheduled))
    with pytest.raises(ValueError):
        h.verify(scheduled, h.advance(fixed))


def test_upper_grid_equality_rejects_without_exact_work(monkeypatch: pytest.MonkeyPatch) -> None:
    """An unambiguous rejection needs no extra 80-square calculation."""
    x = 3 << 134  # Halfway between grid points 1 and 2.
    probability = h._probability
    upper, lower = h._grid(1), h._grid(2)
    exact = probability(x)
    assert lower < exact < upper < h.WORD
    calls: list[int] = []

    def counted(value: int) -> int:
        calls.append(value)
        return probability(value)

    monkeypatch.setattr(h, "_probability", counted)
    assert not h._accepted(x, upper)
    assert x not in calls
    # The same off-grid point does require exact work inside the bracket.
    calls.clear()
    assert h._accepted(x, exact - 1)
    assert calls == [x]
