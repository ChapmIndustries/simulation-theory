"""HeatBath v0.1. A local integer collision map and two signed energy accounts."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from functools import lru_cache
from hashlib import blake2b, shake_256
from math import isqrt, lcm
from struct import pack, unpack

from simtheory.contracts import reactive_bend as b
from simtheory.reactive_fast import forces

BASE = lcm(*b.MASS)
DEN = 4 * BASE * b.U
KB_NUM = 8617333262
KB_DEN = 10**14
FACTOR = tuple(BASE // m for m in b.MASS)


@dataclass(frozen=True)
class Law:
    kelvin: int = 1800
    seed: int = 291229
    delay: int = 4096
    period: int = 128

    def __post_init__(self) -> None:
        if any(type(n) is not int for n in (self.kelvin, self.seed, self.delay, self.period)):
            raise TypeError("integer bath parameters required")
        if not 1 <= self.kelvin <= 10**6 or not 0 <= self.seed < 2**64 or not 0 <= self.delay < 2**64:
            raise ValueError("bath parameter outside domain")
        if not 1 <= self.period <= 65536 or self.period & (self.period - 1):
            raise ValueError("invalid collision period")


def _signed(n: int) -> bytes:
    """Length-delimited minimal unsigned magnitude after a sign byte."""
    size = (abs(n).bit_length() + 7) // 8
    return pack("<BQ", int(n < 0), size) + abs(n).to_bytes(size, "little")


@dataclass(frozen=True)
class Ledger:
    gas: b.State
    law: Law
    heat: int = 0
    defect: int = 0
    recoil: b.Vector = b.ZERO
    hits: int = 0

    def __post_init__(self) -> None:
        if type(self.gas) is not b.State or type(self.law) is not Law:
            raise TypeError("wrong gas or bath type")
        if type(self.recoil) is not tuple or len(self.recoil) != 3:
            raise TypeError("invalid recoil vector")
        if any(type(v) is not int for v in (self.heat, self.defect, self.hits, *self.recoil)):
            raise TypeError("integer accounts required")
        if self.hits < 0:
            raise ValueError("negative hit counter")

    def root(self) -> bytes:
        h = blake2b(digest_size=32, person=b"st-heat-bath-01")
        h.update(self.gas.root())
        a = self.law
        h.update(pack("<QQQQ", a.kelvin, a.seed, a.delay, a.period))
        for v in (self.heat, self.defect, *self.recoil, self.hits):
            h.update(_signed(v))
        return h.digest()


def energy(gas: b.State, f: b.Evaluation) -> int:
    """Numerator of v0.2 cross energy for a co-located evaluation."""
    return 4 * BASE * f.potential + sum(
        FACTOR[e] * (b.dot(p, p) + b.dot(p, j))
        for e, p, j in zip(gas.species, gas.p, f.kick, strict=True)
    )


def joint(s: Ledger) -> int:
    return energy(s.gas, forces(s.gas)) + s.heat + s.defect


def momentum(s: Ledger) -> b.Vector:
    x, y, z = s.gas.momentum()
    a, c, d = s.recoil
    return x + a, y + c, z + d


@lru_cache(maxsize=32)
def _scale(e: int, kelvin: int) -> int:
    return isqrt(((2 * b.MASS[e] * b.U * KB_NUM * kelvin) << 64) // (KB_DEN * (2**32 - 1)))


def _draw(law: Law, t: int, i: int, e: int, kick: b.Vector) -> b.Vector | None:
    words = unpack("<37H", shake_256(b"QB01" + pack("<QQQ", law.seed, t, i)).digest(74))
    if words[0] % law.period:
        return None
    scale = _scale(e, law.kelvin)

    def component(a: int) -> int:
        z = sum(words[1 + 12 * a : 13 + 12 * a]) - 393210
        q = b.nearest(z * scale, 1 << 32)
        return b.nearest(2 * q - kick[a], 2)

    return component(0), component(1), component(2)


def _refresh(s: Ledger, raw: b.State, g: b.Evaluation, defect: int) -> Ledger:
    # No balance, energy total or census is an input to any atom's decision.
    heat, hits = s.heat, s.hits
    recoil = list(s.recoil)
    t = s.gas.tick
    if t >= s.law.delay:
        rows = list(raw.p)
        for i, (e, p, j) in enumerate(zip(raw.species, raw.p, g.kick, strict=True)):
            q = _draw(s.law, t, i, e, j)
            if q is None:
                continue
            hits += 1
            rows[i] = q
            for a in range(3):
                diff = p[a] - q[a]
                recoil[a] += diff
                heat += FACTOR[e] * diff * (p[a] + q[a] + j[a])
        if hits != s.hits:
            raw = b.State(raw.box, raw.species, raw.x, tuple(rows), raw.tick)
    return Ledger(raw, s.law, heat, s.defect + defect, (recoil[0], recoil[1], recoil[2]), hits)


def _step(s: Ledger, f: b.Evaluation, old: int) -> tuple[Ledger, b.Evaluation, int]:
    raw = s.gas._advance(f)
    g = forces(raw)
    # Reduce per-owner potential changes and per-atom trapezoid work.
    work = sum(
        FACTOR[e] * (b.dot(p, j) + b.dot(p, k))
        for e, p, j, k in zip(raw.species, raw.p, f.kick, g.kick, strict=True)
    )
    defect = 4 * BASE * (f.potential - g.potential) - work
    if old - energy(raw, g) != defect or abs(defect) > DEN * b.error_bound(raw.species, raw.p, f, g):
        raise ArithmeticError("bare step failed the work audit")
    child = _refresh(s, raw, g, defect)
    new = energy(child.gas, g)
    if old + s.heat + s.defect != new + child.heat + child.defect:
        raise ArithmeticError("joint energy mismatch")
    if child.gas.species != s.gas.species or momentum(child) != momentum(s):
        raise ArithmeticError("token or joint momentum mismatch")
    if child.gas.tick != s.gas.tick + 1 or child.gas.box != s.gas.box or child.law != s.law:
        raise ArithmeticError("wrong successor domain")
    return child, g, new


def trajectory(start: Ledger, steps: int) -> Iterator[tuple[Ledger, b.Evaluation, int]]:
    """Genesis then audited successors with cached evaluation and gas numerator."""
    if type(start) is not Ledger or type(steps) is not int or not 0 <= steps < 2**64 - start.gas.tick:
        raise ValueError("invalid segment")
    f = forces(start.gas)
    value = energy(start.gas, f)
    yield start, f, value
    for _ in range(steps):
        start, f, value = _step(start, f, value)
        yield start, f, value


def advance(parent: Ledger) -> Ledger:
    path = trajectory(parent, 1)
    next(path)
    return next(path)[0]


def verify(parent: Ledger, child: Ledger) -> None:
    """Replay from a trusted parent. Equal totals alone do not validate a block."""
    if type(child) is not Ledger or advance(parent) != child:
        raise ValueError("invalid heat-bath transition")
