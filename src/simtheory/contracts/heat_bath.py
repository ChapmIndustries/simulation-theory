"""Local integer heat bath with a shared ledger and two collision laws.

RM5 uses the fixed-temperature QB01 stream. RM7 and paired RM9 use the
scheduled RA02 stream. The law selects both the draw and the exact wire
encoding, including the ledger personalization and parameter order.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from functools import lru_cache
from hashlib import blake2b, sha256, shake_256
from itertools import product
from math import isqrt, lcm
from pathlib import Path
from random import Random
from struct import pack, unpack
from typing import ClassVar

from simtheory.contracts import reactive_bend as b
from simtheory.reactive_fast import forces

BASE = lcm(*b.MASS)
DEN = 4 * BASE * b.U
KB_NUM = 8617333262
KB_DEN = 10**14
FACTOR = tuple(BASE // m for m in b.MASS)
LIMIT = 1 << 64
WORD = 1 << 128


@dataclass(frozen=True)
class ConstantLaw:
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


@dataclass(frozen=True)
class ScheduledLaw:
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


# Preserve the unversioned constructor used by the original RM-5 API.
Law = ConstantLaw
RM5 = ConstantLaw()
RM7 = ScheduledLaw()


def _signed(n: int) -> bytes:
    """Length-delimited minimal unsigned magnitude after a sign byte."""
    size = (abs(n).bit_length() + 7) // 8
    return pack("<BQ", int(n < 0), size) + abs(n).to_bytes(size, "little")


@dataclass(frozen=True)
class Ledger:
    gas: b.State
    law: ConstantLaw | ScheduledLaw
    heat: int = 0
    defect: int = 0
    recoil: b.Vector = b.ZERO
    hits: int = 0

    def __post_init__(self) -> None:
        if type(self.gas) is not b.State or type(self.law) not in (ConstantLaw, ScheduledLaw):
            raise TypeError("wrong gas or bath type")
        if type(self.recoil) is not tuple or len(self.recoil) != 3:
            raise TypeError("invalid recoil vector")
        if any(type(v) is not int for v in (self.heat, self.defect, self.hits, *self.recoil)):
            raise TypeError("integer accounts required")
        if self.hits < 0:
            raise ValueError("negative hit counter")

    def root(self) -> bytes:
        a = self.law
        if isinstance(a, ConstantLaw):
            person = b"st-heat-bath-01"
            params = pack("<QQQQ", a.kelvin, a.seed, a.delay, a.period)
        else:
            person = b"st-heat-bath-02"
            params = pack("<6Q", a.seed, a.delay, a.period, a.hot, a.cold, a.ramp)
        h = blake2b(digest_size=32, person=person)
        h.update(self.gas.root())
        h.update(params)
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


def _constant_draw(law: ConstantLaw, t: int, i: int, e: int, kick: b.Vector) -> b.Vector | None:
    words = unpack("<37H", shake_256(b"QB01" + pack("<QQQ", law.seed, t, i)).digest(74))
    if words[0] % law.period:
        return None
    scale = _scale(e, law.kelvin)

    def component(a: int) -> int:
        z = sum(words[1 + 12 * a : 13 + 12 * a]) - 393210
        q = b.nearest(z * scale, 1 << 32)
        return b.nearest(2 * q - kick[a], 2)

    return component(0), component(1), component(2)


@lru_cache(maxsize=32)
def _parameters(e: int, kelvin: int) -> tuple[int, int]:
    return _mass_parameters(b.MASS[e], kelvin)


@lru_cache(maxsize=32)
def _mass_parameters(mass: int, kelvin: int) -> tuple[int, int]:
    scale = mass * b.U * KB_NUM * kelvin
    return isqrt(200 * scale // KB_DEN), 16 * scale


def _probability(x: int) -> int:
    """RA02's integer threshold, with x already scaled by 2**144."""
    w = (1 << 224) - x
    for _ in range(80):
        w = (w * w) >> 224
    return w >> 96


@lru_cache(maxsize=32768)
def _grid(k: int) -> int:
    return _probability(k << 135)


def _accepted(x: int, u: int) -> bool:
    # Integer squaring and truncation preserve order for nonnegative w.
    # Bracket the exact threshold on a 1/512 grid. Never interpolate.
    k = x >> 135
    if 0 <= k < (1 << 89):
        if u >= _grid(k):
            return False
        if u < _grid(k + 1):
            return True
    return u < _probability(x)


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
        x = ((d * d * KB_DEN) << 144) // denominator
        if _accepted(x, int.from_bytes(raw[16:], "little")):
            return (d - k) // 2
    raise ArithmeticError("collision rejection limit")


def _draw(law: ConstantLaw | ScheduledLaw, t: int, i: int, e: int, kick: b.Vector) -> b.Vector | None:
    if t < law.delay:
        return None
    if isinstance(law, ConstantLaw):
        return _constant_draw(law, t, i, e, kick)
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
        raise ArithmeticError("wrong successor domain or tokens")
    if child.defect != s.defect + defect or not 0 <= child.hits - s.hits <= len(raw.species):
        raise ArithmeticError("correction or hit count mismatch")
    new = energy(child.gas, g)
    if old + s.heat + s.defect != new + child.heat + child.defect or momentum(child) != momentum(s):
        raise ArithmeticError("joint energy or momentum mismatch")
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
    """Replay from a trusted parent. Equal totals alone do not validate a block."""
    if type(child) is not Ledger or advance(parent) != child:
        raise ValueError("invalid heat-bath transition")


# Off-ledger preparation for paired trajectories. These helpers are never
# inputs to the local collision law. Keep the optional mixture import lazy.
_RM9_IDS = tuple(pack("<Q", i) for i in range(384))


@dataclass(frozen=True)
class PairedBath:
    """RM-9 uses the primary RM-7 law, shared gates and two initial states."""

    plan: Path = Path("runs/2026-12-29_rm9_REGISTRATION.md")
    plan_sha: ClassVar[str] = "7d60484b6c0fbd00f7c7ddc96718f37e3ff03f46cc6a63c7942a62d81bf21c81"
    law: ClassVar[ScheduledLaw] = RM7
    block: ClassVar[int] = 4096

    def seal(self) -> None:
        if sha256(self.plan.read_bytes()).hexdigest() != self.plan_sha:
            raise ValueError("RM-9 registration mismatch")

    def initial(self, side: str) -> Ledger:
        from simtheory import mixture_shell as mix

        self.seal()
        s = mix.genesis()
        if side == "R":
            return Ledger(s, self.law)
        if side != "P":
            raise ValueError("side")
        rng = Random(mix.SEED)
        sites = list(product(range(2, 24, 4), repeat=3))
        rng.shuffle(sites)
        oxygen = [i for i, el in enumerate(s.species) if el == b.O]
        hydrogen = iter(i for i, el in enumerate(s.species) if el == b.H)
        pos = list(s.x)
        for i, (x, y, z) in zip(oxygen, sites[:128], strict=True):
            pos[i] = x * b.Q, y * b.Q, z * b.Q
            axes = [0, 1, 2]
            rng.shuffle(axes)
            a, c, _ = axes
            first = rng.choice((-1, 1)) * 2549675538
            second = rng.choice((-1, 1)) * 3292951572
            for offset in (second, -second):
                v = list(pos[i])
                v[a] += first
                v[c] += offset
                pos[next(hydrogen)] = v[0], v[1], v[2]
        return Ledger(b.State(s.box, s.species, tuple(pos), s.p), self.law)

    def mask(self, t: int) -> tuple[int, ...]:
        """Only the period-256 gate is preselected. Each hit is rechecked."""
        if t < self.law.delay:
            return ()
        prefix = pack("<QQ", self.law.seed, t)
        return tuple(i for i, suffix in enumerate(_RM9_IDS)
                     if blake2b(prefix + suffix, person=b"RA02-hit", digest_size=8).digest()[0] == 0)

    def draw(self, t: int, i: int, el: int, kick: b.Vector) -> b.Vector:
        v = _draw(self.law, t, i, el, kick)
        if v is None:
            raise ArithmeticError("spurious gate")
        return v


RM9 = PairedBath()


@dataclass(frozen=True)
class SpeciesExchange:
    """RM-22 receipt, in eight-phase cross numerator and staggered R units."""

    frame: b.State
    heat: tuple[int, int]
    recoil: tuple[b.Vector, b.Vector]
    digest: bytes


def _radial(u: b.Vector, d: b.Vector) -> b.Vector:
    """Retain direction, replace length, Q64 scale then ties to even."""
    norm = b.dot(u, u)
    if not norm:
        return d
    q = isqrt((b.dot(d, d) << 128) // norm)
    return b.nearest(q*u[0], LIMIT), b.nearest(q*u[1], LIMIT), b.nearest(q*u[2], LIMIT)


@dataclass(frozen=True)
class SpeciesRadialLaw:
    """RM-22. Full Andersen every P phases, speed only every 16 otherwise.

    This boundary operator takes the co-located PEROXIDE kick from the
    audited block. No call to a coarse-time Ledger or gas-wide feedback.
    Digest and sums certify exchanges, never determine local momenta.
    """

    seed: int
    period: int
    hydrogen: int = 1500
    oxygen: int = 1500
    stride: ClassVar[int] = 16

    def __post_init__(self) -> None:
        if any(type(v) is not int for v in (self.seed, self.period, self.hydrogen, self.oxygen)):
            raise TypeError("integer species parameters required")
        if not (0 <= self.seed < LIMIT and self.stride <= self.period < LIMIT and self.period % self.stride == 0):
            raise ValueError("invalid species schedule")
        if not (1 <= self.hydrogen <= 10**6 and 1 <= self.oxygen <= 10**6):
            raise ValueError("species target")

    def synced(self, tick: int, i: int, e: int, u: b.Vector) -> b.Vector:
        """Atom-local update of U = R + J, keyed by permanent ID."""
        if type(tick) is not int or not 0 <= tick < LIMIT or tick % self.stride:
            raise ValueError("off contact clock")
        if type(i) is not int or not 0 <= i < LIMIT or type(e) is not int or e not in (b.H, b.O):
            raise ValueError("species draw identity")
        radius, den = _parameters(e, (self.hydrogen, self.oxygen)[e])
        return self._sync_draw(tick, i, radius, den, u)

    def synced_mass(self, tick: int, i: int, mass: int, kelvin: int, u: b.Vector) -> b.Vector:
        """RM-22 contact for a caller supplying ledger mass and species target.

        The caller owns the species table, permanent ID and cross-energy accounts.
        The RA02 stream, staggering and direction schedule are unchanged.
        """
        if type(tick) is not int or not 0 <= tick < LIMIT or tick % self.stride:
            raise ValueError("off contact clock")
        if type(i) is not int or not 0 <= i < LIMIT:
            raise ValueError("species draw identity")
        if type(mass) is not int or not 0 < mass < LIMIT or type(kelvin) is not int or not 1 <= kelvin <= 10**6:
            raise ValueError("species mass or target")
        if type(u) is not tuple or len(u) != 3 or any(type(v) is not int for v in u):
            raise TypeError("integer synchronized momentum required")
        radius, den = _mass_parameters(mass, kelvin)
        return self._sync_draw(tick, i, radius, den, u)

    def _sync_draw(self, tick: int, i: int, radius: int, den: int, u: b.Vector) -> b.Vector:
        prefix = pack("<QQQ", self.seed, tick // 8, i)
        d = (16 * _axis(prefix, 0, 0, radius, den), 16 * _axis(prefix, 1, 0, radius, den),
             16 * _axis(prefix, 2, 0, radius, den))
        return d if tick % self.period == 0 else _radial(u, d)

    def contact(self, frame: b.State, kick: tuple[b.Vector, ...]) -> SpeciesExchange:
        """Book old minus new. Fixed J makes the cross and sync changes identical."""
        if type(frame) is not b.State or frame.tick % self.stride:
            raise ValueError("off contact clock")
        if type(kick) is not tuple or any(type(j) is not tuple or len(j) != 3 or
                                          any(type(a) is not int for a in j) for j in kick):
            raise TypeError("integer kick vectors required")
        rows: list[b.Vector] = []
        heat = [0, 0]
        recoil = [b.ZERO, b.ZERO]
        for i, (e, r, j) in enumerate(zip(frame.species, frame.p, kick, strict=True)):
            u = r[0]+j[0], r[1]+j[1], r[2]+j[2]
            v = self.synced(frame.tick, i, e, u)
            rows.append((v[0]-j[0], v[1]-j[1], v[2]-j[2]))
            heat[e] += FACTOR[e] * (b.dot(u, u) - b.dot(v, v))
            x, y, z = recoil[e]
            recoil[e] = x+u[0]-v[0], y+u[1]-v[1], z+u[2]-v[2]
        child = b.State(frame.box, frame.species, frame.x, tuple(rows), frame.tick)
        h = blake2b(digest_size=32, person=b"st-rm22-radial")
        h.update(pack("<5Q", self.seed, self.period, self.hydrogen, self.oxygen, self.stride))
        h.update(frame.root())
        h.update(child.root())
        for e in (b.H, b.O):
            for a in (heat[e], *recoil[e]):
                h.update(_signed(a))
        return SpeciesExchange(child, (heat[0], heat[1]), (recoil[0], recoil[1]), h.digest())
