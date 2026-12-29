"""HeatBath v0.2. Counter-addressed local lattice-Gaussian collisions on ReactiveMD v0.2."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from functools import lru_cache
from hashlib import blake2b
from math import isqrt
from struct import pack

from simtheory.contracts import reactive_bend as b
from simtheory.contracts.heat_bath import BASE, DEN, FACTOR, KB_DEN, KB_NUM, _signed, energy
from simtheory.reactive_fast import forces

LIMIT = 1 << 64
WORD = 1 << 128


@dataclass(frozen=True)
class Law:
    seed: int = 291207
    delay: int = 4096
    period: int = 256
    hot: int = 7500
    cold: int = 1500
    ramp: int = 24576

    def __post_init__(self) -> None:
        if any(type(v) is not int for v in (self.seed, self.delay, self.period, self.hot, self.cold, self.ramp)):
            raise TypeError("integer parameters required")
        if not 0 <= self.seed < LIMIT or not 0 <= self.delay < self.delay + self.ramp < LIMIT:
            raise ValueError("bad key or time domain")
        if not 1 <= self.cold <= self.hot <= 10**6:
            raise ValueError("bad temperatures")
        if not 1 <= self.period <= 65536 or self.period & (self.period - 1):
            raise ValueError("period must be a power of two in [1,65536]")

    def target(self, t: int) -> int:
        """Parent tick. Zero denotes a closed step."""
        if type(t) is not int or not 0 <= t < LIMIT:
            raise ValueError("invalid tick")
        if t < self.delay:
            return 0
        return self.cold + b.nearest((self.hot - self.cold) * max(0, self.delay + self.ramp - t), self.ramp)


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
            raise TypeError("invalid recoil")
        if any(type(v) is not int for v in (self.heat, self.defect, self.hits, *self.recoil)):
            raise TypeError("integer accounts required")
        if self.hits < 0:
            raise ValueError("negative hit count")

    def root(self) -> bytes:
        h = blake2b(digest_size=32, person=b"st-heat-bath-02")
        h.update(self.gas.root())
        a = self.law
        h.update(pack("<6Q", a.seed, a.delay, a.period, a.hot, a.cold, a.ramp))
        for value in (self.heat, self.defect, *self.recoil, self.hits):
            h.update(_signed(value))
        return h.digest()


def joint(s: Ledger) -> int:
    return energy(s.gas, forces(s.gas)) + s.heat + s.defect


def momentum(s: Ledger) -> b.Vector:
    x, y, z = s.gas.momentum()
    a, c, d = s.recoil
    return x + a, y + c, z + d


@lru_cache(maxsize=32)
def _parameters(e: int, kelvin: int) -> tuple[int, int]:
    scale = b.MASS[e] * b.U * KB_NUM * kelvin
    return isqrt(200 * scale // KB_DEN), 16 * scale


def _axis(prefix: bytes, axis: int, k: int, radius: int, denominator: int) -> int:
    """Sample twice the synchronized momentum on the appropriate parity lattice."""
    odd = k % 2
    n = 2 * radius + 1 - odd
    limit = WORD - WORD % n
    for attempt in range(4096):
        data = prefix + pack("<II", axis, attempt)
        raw = blake2b(data, person=b"RA02-normal", digest_size=32).digest()
        u = int.from_bytes(raw[:16], "little")
        if u >= limit:
            continue
        d = 2 * (u % n - radius) + odd
        # Fixed-point (1 - x / 2**80)**(2**80) in Q224.
        w = (1 << 224) - ((d * d * KB_DEN) << 144) // denominator
        for _ in range(80):
            w = (w * w) >> 224
        if int.from_bytes(raw[16:], "little") < w >> 96:
            return (d - k) // 2
    raise ArithmeticError("collision rejection limit")


def _draw(law: Law, t: int, i: int, e: int, kick: b.Vector) -> b.Vector | None:
    if t < law.delay:
        return None
    prefix = pack("<QQQ", law.seed, t, i)
    gate = blake2b(prefix, person=b"RA02-hit", digest_size=8).digest()
    if int.from_bytes(gate, "little") % law.period:
        return None
    radius, den = _parameters(e, law.target(t))
    return (
        _axis(prefix, 0, kick[0], radius, den),
        _axis(prefix, 1, kick[1], radius, den),
        _axis(prefix, 2, kick[2], radius, den),
    )


def _refresh(s: Ledger, raw: b.State, g: b.Evaluation, defect: int) -> Ledger:
    heat, hits = 0, 0
    recoil = [0, 0, 0]
    if s.gas.tick >= s.law.delay:
        rows = list(raw.p)
        for i, (e, u, j) in enumerate(zip(raw.species, raw.p, g.kick, strict=True)):
            v = _draw(s.law, s.gas.tick, i, e, j)
            if v is None:
                continue
            rows[i] = v
            hits += 1
            for a in range(3):
                diff = u[a] - v[a]
                heat += FACTOR[e] * diff * (u[a] + v[a] + j[a])
                recoil[a] += diff
        if hits:
            raw = b.State(raw.box, raw.species, raw.x, tuple(rows), raw.tick)
    x, y, z = s.recoil
    total = x + recoil[0], y + recoil[1], z + recoil[2]
    return Ledger(raw, s.law, s.heat + heat, s.defect + defect, total, s.hits + hits)


def _step(s: Ledger, f: b.Evaluation, old: int) -> tuple[Ledger, b.Evaluation, int]:
    raw = s.gas._advance(f)
    g = forces(raw)
    work = sum(
        FACTOR[e] * (b.dot(u, j) + b.dot(u, k))
        for e, u, j, k in zip(raw.species, raw.p, f.kick, g.kick, strict=True)
    )
    defect = 4 * BASE * (f.potential - g.potential) - work
    if old - energy(raw, g) != defect or abs(defect) > DEN * b.error_bound(raw.species, raw.p, f, g):
        raise ArithmeticError("bare work or bound")
    child = _refresh(s, raw, g, defect)
    if (child.gas.tick != s.gas.tick + 1 or child.gas.box != s.gas.box or child.gas.x != raw.x
            or child.gas.species != s.gas.species or child.law != s.law):
        raise ArithmeticError("wrong destination or tokens")
    if child.defect != s.defect + defect or not 0 <= child.hits - s.hits <= len(raw.species):
        raise ArithmeticError("wrong correction or hit count")
    new = energy(child.gas, g)
    if old + s.heat + s.defect != new + child.heat + child.defect or momentum(child) != momentum(s):
        raise ArithmeticError("joint energy or momentum discrepancy")
    return child, g, new


def trajectory(start: Ledger, steps: int) -> Iterator[tuple[Ledger, b.Evaluation, int]]:
    """Initial state and each audited child. The last two fields are position evaluation and gas numerator."""
    if type(start) is not Ledger or type(steps) is not int or not 0 <= steps < LIMIT - start.gas.tick:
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
    if type(child) is not Ledger or advance(parent) != child:
        raise ValueError("invalid scheduled bath transition")
