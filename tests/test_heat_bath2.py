"""HeatBath v0.2. Slow replay, local witnesses and deliberately balanced wrong transitions."""

from __future__ import annotations

from dataclasses import replace
from decimal import Context, Decimal, localcontext
from fractions import Fraction
from hashlib import blake2b
from math import isqrt, lcm
from typing import Any

import pytest

from simtheory.contracts import heat_bath2 as h
from simtheory.contracts import reactive_bend as b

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


def _oracle(s: h.Ledger, fault: str = "") -> h.Ledger:
    """Rebook both accounts from three Fraction energies, even on a faulty branch."""
    a, t = s.law, s.gas.tick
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
    before = h.Ledger(gas, h.Law(seed=17, delay=3, period=1, hot=7500, cold=1500, ramp=4))
    during = replace(before, law=replace(before.law, delay=1))
    off, on = h.advance(before), h.advance(during)
    assert off == _oracle(before) == h.Ledger(gas.step(), before.law)
    assert on == _oracle(during)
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
    law = h.Law(seed=17, period=1, delay=1, hot=7500, cold=1500, ramp=4)
    assert h._draw(law, 0, 0, b.H, b.ZERO) is None and not used
    assert h._draw(law, 2, 0, b.H, (0, 3, -3)) == (q, -1, 1)
    assert used == [(0, 0), (0, 1), (0, 2), (1, 0), (2, 0)]
    used.clear()
    exhaust = True
    with pytest.raises(ArithmeticError):
        h._draw(law, 2, 0, b.H, b.ZERO)
    assert used == [(0, i) for i in range(4096)]


def test_schedule_endpoints_and_ties() -> None:
    law = h.Law(delay=1, hot=1507, cold=1501, ramp=4)
    assert [law.target(t) for t in range(7)] == [0, 1507, 1505, 1504, 1503, 1501, 1501]
    assert law.target(2**64-1) == 1501
    flat = h.Law(delay=0, ramp=1, hot=1, cold=1, period=65536)
    assert flat.target(0) == flat.target(1) == 1
    for invalid in (-1, 2**64, True, 0.0):
        with pytest.raises((TypeError, ValueError)):
            law.target(invalid)  # type: ignore[arg-type]


def test_replay_across_both_schedule_boundaries_and_restart() -> None:
    a = h.Law(seed=2**64-1, period=4, delay=2, ramp=7)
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
            assert s == _oracle(parent)
            h.verify(parent, s)
            if t <= a.delay:
                assert s.gas == parent.gas.step() and s.heat == start.heat and s.hits == start.hits
    assert start.hits < s.hits < start.hits + 4 * (16 - a.delay)
    assert any(s.defect != start.defect for s, _, _ in path)


def test_no_remote_or_reservoir_feedback() -> None:
    gas = _gas()
    far = replace(gas, species=(*gas.species, b.O), x=(*gas.x, (28*b.Q,)*3),
                  p=(*gas.p, (2**43, -2**40, 0)))
    law = h.Law(seed=23, period=2, delay=0, ramp=8)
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
    law = h.Law(seed=0xFABCD012345, delay=1, ramp=7, period=4 if fault == "hit all" else 1)
    parent = h.Ledger(_gas(), law)
    good = _oracle(parent)
    h.verify(parent, good)
    mutant = _oracle(parent, fault)
    assert mutant.gas.p != good.gas.p and mutant.root() != good.root()
    assert h.joint(mutant) == h.joint(parent) and h.momentum(mutant) == h.momentum(parent)
    assert mutant.gas.species == good.gas.species and mutant.gas.x == good.gas.x
    with pytest.raises(ValueError):
        h.verify(parent, mutant)


def test_bind_accounts_domain_and_schedule_even_before_the_first_hit() -> None:
    parent = h.Ledger(_gas(), h.Law(seed=91, delay=11, ramp=100))
    c = h.advance(parent)
    h.verify(parent, c)
    assert c.hits == 0 and c.defect != 0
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
    parent = h.Ledger(_gas(), h.Law(seed=27, delay=1, period=1))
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
        replace(h.Law(), **{field: value})


@pytest.mark.parametrize(("field", "value"), [
    ("gas", None), ("law", None), ("defect", 0.0), ("heat", True), ("hits", -1),
    ("hits", False), ("recoil", [0, 0, 0]), ("recoil", (1, 0)), ("recoil", (1, 0, 0.0)),
])
def test_account_domain(field: str, value: Any) -> None:
    with pytest.raises((ValueError, TypeError)):
        replace(h.Ledger(_gas(), h.Law()), **{field: value})


def test_terminal_tick_and_invalid_drift() -> None:
    end = h.Ledger(b.State(8*b.Q, (), (), (), 2**64-2), h.Law(period=1))
    child = h.advance(end)
    assert child == replace(end, gas=replace(end.gas, tick=2**64-1))
    for count in (-1, 2, True):
        with pytest.raises((TypeError, ValueError)):
            list(h.trajectory(end, count))
    fast = b.State(8*b.Q, (b.H,), (b.ZERO,), ((2**62, 0, 0),))
    with pytest.raises(ValueError):
        h.advance(replace(end, gas=fast))
