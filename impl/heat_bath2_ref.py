"""SC reference for the scheduled bath, including its inherited v0.2 gas.

The shared gas evaluator differentiates individual oriented edges, using
only their affected stars. No inputs from a production force calculator.
"""

from collections.abc import Iterator
from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Context, Decimal, localcontext
from functools import lru_cache
from hashlib import blake2b
from itertools import combinations, product
from math import isqrt, lcm
from struct import pack

Q, U, S = 1 << 32, 1 << 59, 1 << 96
M = (1032, 16383)
B = lcm(*M)
V = tuple[int, int, int]
Rows = tuple[V, ...]
Species = tuple[int, ...]
ZERO: V = (0, 0, 0)


def check(ok: bool, why: str) -> None:
    if not ok:
        raise ValueError(why)


def uint(x: int) -> bool:
    return type(x) is int and 0 <= x < 1 << 64


def vector(v: V) -> bool:
    return type(v) is tuple and len(v) == 3 and all(type(x) is int for x in v)


def rn(a: int, b: int) -> int:
    q, r = divmod(a, b)
    return q + int(2 * r > b or (2 * r == b and q % 2 == 1))


def signed(a: int) -> bytes:
    size = (a.bit_length() + 7) // 8
    return pack("<BQ", int(a < 0), size) + abs(a).to_bytes(size, "little")


def dot(a: V, b: V) -> int:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def add(a: V, b: V) -> V:
    return a[0] + b[0], a[1] + b[1], a[2] + b[2]


def sub(a: V, b: V) -> V:
    return a[0] - b[0], a[1] - b[1], a[2] - b[2]


def scale(c: int, a: V) -> V:
    return c * a[0], c * a[1], c * a[2]


def wrap(a: V, L: int) -> V:
    return a[0] % L, a[1] % L, a[2] % L


def total(a: Rows) -> V:
    x = y = z = 0
    for i, j, k in a:
        x += i
        y += j
        z += k
    return x, y, z


@dataclass(frozen=True, slots=True)
class Frame:
    box: int
    tick: int
    species: Species
    x: Rows
    p: Rows

    def __post_init__(self) -> None:
        check(type(self.box) is int and 7 * Q <= self.box < 1 << 63 and self.box % 2 == 0, "box")
        check(uint(self.tick), "tick")
        check(type(self.species) is tuple and bool(self.species), "atom list")
        check(all(type(s) is int and s in M_IDS for s in self.species), "element")
        for rows, lo, hi in ((self.x, 0, self.box), (self.p, -(1 << 63), 1 << 63)):
            check(type(rows) is tuple and len(rows) == len(self.species), "row count")
            for v in rows:
                check(vector(v) and all(lo <= a < hi for a in v), "coordinates or momentum")

    def root(self) -> str:
        h = blake2b(digest_size=32, person=b"st-chem-bend")
        h.update(pack("<4Q", 0x434D0002, self.box, self.tick, len(self.species)))
        h.update(bytes(self.species))
        for row in self.x + self.p:
            h.update(pack("<3q", *row))
        return h.hexdigest()


M_IDS = (0, 1)
_NEAR: tuple[V, ...] = tuple((a, b, c) for a, b, c in product((-1, 0, 1), repeat=3))


def edges(f: Frame, width: int) -> Iterator[tuple[int, int, V]]:
    """Bin before reading coordinates of peers. Each candidate is visited once."""
    L = f.box
    count = L // width
    check(count >= 3, "bin width")
    bins: dict[V, list[int]] = {}
    for i, (x, y, z) in enumerate(f.x):
        location = x * count // L, y * count // L, z * count // L
        bins.setdefault(location, []).append(i)
    shift = (L // 2, L // 2, L // 2)
    for home, ids in bins.items():
        for delta in _NEAR:
            nearby = bins.get(wrap(add(home, delta), count))
            if nearby is None:
                continue
            for i in ids:
                for j in nearby:
                    if i < j:
                        d = sub(wrap(add(sub(f.x[i], f.x[j]), shift), L), shift)
                        if dot(d, d) <= width * width:
                            yield i, j, d


# Knot values and derivatives in the two Hermite channels.
Knot = tuple[int, int, int, int]
_TABLE = (
    ("4.7446", "0.74144", "4401.21", 110, 170),
    ("4.621", "0.96966", "3737.76", 130, 180),
    ("5.213", "1.20752", "1580.19", 160, 200),
)


def _compile(kind: int) -> tuple[Knot, ...]:
    with localcontext(Context(prec=70, rounding=ROUND_HALF_EVEN)):
        masses = Decimal("1.00794"), Decimal("15.9994")
        x, y = masses[kind // 2], masses[(kind + 1) // 2]
        mu = x * y / (x + y)
        depth, eq, omega, _, stop = _TABLE[kind]
        de = Decimal(depth)
        pi = Decimal("3.14159265358979323846264338327950288")
        a = 2 * pi * Decimal("2.99792458e10") * Decimal(omega) * Decimal("1e-10")
        a *= (mu * Decimal("1.66053906660e-27") / (2 * de * Decimal("1.602176634e-19"))).sqrt()
        result: list[Knot] = []
        for k in range(2 * stop + 1):
            g = (-a * (Decimal(k) / 200 - Decimal(eq))).exp()
            rep, att = de * g**2, 2 * de * g
            result.append((round(rep * S), round(-a * rep * S / 100), round(att * S), round(-a * att * S / 200)))
        return tuple(result)


_KNOTS = tuple(_compile(k) for k in range(3))


def _spline(y: int, dy: int, z: int, dz: int, t: int) -> int:
    p = 2 * (y - z) + dy + dz
    q = 3 * (z - y) - 2 * dy - dz
    return y + t * (dy + t * (q + t * p // S) // S) // S


def _cut(r: int, lo: int, hi: int) -> int:
    if 100 * r <= lo * S:
        return S
    if 100 * r >= hi * S:
        return 0
    t = (100 * r - lo * S) // (hi - lo)
    return S - (t**3 * (10 * S * S - 15 * t * S + 6 * t * t)) // (S**4)


# (coordination weight, repulsion, attraction, HH onset)
Radial = tuple[int, int, int, int]


@lru_cache(maxsize=32768)
def _radial(kind: int, squared: int) -> Radial:
    r = isqrt(squared << 128)
    w = _cut(r, _TABLE[kind][3], _TABLE[kind][4])
    if not w:
        return 0, 0, 0, 0
    k, t = divmod(200 * r, S)
    left, right = _KNOTS[kind][k : k + 2]
    rep = _spline(left[0], left[1], right[0], right[1], t) * w // S
    att = _spline(left[2], left[3], right[2], right[3], t) * w // S
    return w * (1 + (kind == 2)), rep, att, (S - _cut(r, 100, 135) if not kind else 0)


@lru_cache(maxsize=16384)
def _b(x: int) -> int:
    if x <= 0:
        return S
    y = 2 * x * x // S if 4 * x < S else x - S // 8
    return isqrt(S**3 // (S + (22859298 * y >> 24)))


def _pair(record: Radial, zi: int, zj: int) -> int:
    w, rep, att, _ = record
    factor = _b(zi - w) * _b(zj - w) // S
    return rn((rep - att * factor // S) * U, S)


_R2 = (96966 * Q) ** 2 // 100000**2


def _angle(a: V, b: V, wa: int, wb: int) -> int:
    c = 4 * _R2 * dot(a, b) * S // ((dot(a, a) + _R2) * (dot(b, b) + _R2))
    e = c + 25038 * S // 100000
    return rn(437 * wa * wb * e * e * U, 200 * S**4)


Edge = tuple[int, int]


def _key(i: int, j: int) -> Edge:
    return (i, j) if i < j else (j, i)


class _Field:
    """Stores local stars by global ID. Edges, even inactive ones, keep their slots."""

    def __init__(self, f: Frame):
        self.s = f.species
        self.d: dict[Edge, V] = {}
        self.raw: dict[Edge, Radial] = {}
        self.stars: list[set[int]] = [set() for _ in self.s]
        for i, j, d in edges(f, 2 * Q + 1):
            self.d[i, j] = d
            self.raw[i, j] = _radial(self.s[i] + self.s[j], dot(d, d))
            self.stars[i].add(j)
            self.stars[j].add(i)
        self.weights = {e: self.mask(e) for e in self.raw}
        self.z = [-s * S for s in self.s]
        for (i, j), record in self.weights.items():
            self.z[i] += record[0]
            self.z[j] += record[0]

    def mask(self, e: Edge) -> Radial:
        i, j = e
        w, rep, att, onset = self.raw[e]
        if not onset:
            return self.raw[e]
        prod = S
        for o in sorted(self.stars[i] & self.stars[j]):
            if self.s[o]:
                block = self.raw[_key(i, o)][0] * self.raw[_key(j, o)][0] // S
                prod = prod * (S - block) // S
        m = S - onset * (S - prod) // S
        return w * m // S, rep * m // S, att * m // S, onset

    def angle(self, o: int, i: int, j: int) -> int:
        one, two = _key(i, o), _key(j, o)
        a, b = self.d[one], self.d[two]
        if i > o:
            a = scale(-1, a)
        if j > o:
            b = scale(-1, b)
        return _angle(a, b, self.raw[one][0], self.raw[two][0])

    def energy(self) -> int:
        # Each lower endpoint owns its pair. Each oxygen owns its angles.
        value = sum(_pair(v, self.z[i], self.z[j]) for (i, j), v in self.weights.items())
        for o, s in enumerate(self.s):
            if s:
                hs = sorted(i for i in self.stars[o] if not self.s[i])
                value += sum(self.angle(o, i, j) for i, j in combinations(hs, 2))
        return value

    def impulse(self, edge: Edge) -> V:
        i, j = edge
        kind = self.s[i] + self.s[j]
        d = self.d[edge]
        if 10000 * dot(d, d) > (_TABLE[kind][4] * Q + 100) ** 2:
            return ZERO
        # Only one OH arm can change. All affected HH pairs share its H.
        changed = [edge]
        angles: list[V] = []
        if kind == 1:
            o, h = (i, j) if self.s[i] else (j, i)
            for b in self.stars[o]:
                if b != h and not self.s[b]:
                    angles.append((o, h, b))
                    if b in self.stars[h]:
                        changed.append(_key(h, b))
        endpoints = {v for e in changed for v in e}
        pairs = {_key(v, w) for v in endpoints for w in self.stars[v]}
        original = self.raw[edge]

        def sample(delta: V) -> int:
            # Temporary changes stay in this private evaluator. Read the complete
            # star of the other endpoint for bond order (at most three links).
            vec = add(d, delta)
            self.d[edge] = vec
            self.raw[edge] = _radial(kind, dot(vec, vec))
            local = {e: self.mask(e) for e in changed}
            dz: dict[int, int] = {}
            for (a, b), data in local.items():
                diff = data[0] - self.weights[a, b][0]
                dz[a] = dz.get(a, 0) + diff
                dz[b] = dz.get(b, 0) + diff
            energy = sum(self.angle(*triple) for triple in angles)
            self.d[edge], self.raw[edge] = d, original
            for a, b in pairs:
                energy += _pair(
                    local.get((a, b), self.weights[a, b]), self.z[a] + dz.get(a, 0), self.z[b] + dz.get(b, 0)
                )
            return energy

        return (
            sample((-1, 0, 0)) - sample((1, 0, 0)),
            sample((0, -1, 0)) - sample((0, 1, 0)),
            sample((0, 0, -1)) - sample((0, 0, 1)),
        )


def forces(f: Frame) -> tuple[int, Rows]:
    field = _Field(f)
    kicks = [ZERO] * len(f.x)
    for i, j in field.d:
        impulse = field.impulse((i, j))
        kicks[i] = add(kicks[i], impulse)
        kicks[j] = sub(kicks[j], impulse)
    return field.energy(), tuple(kicks)


# HeatBath v0.2. The reservoir accounts are unbounded, unlike the gas frame.
@dataclass(frozen=True, slots=True)
class Law:
    seed: int = 291207
    delay: int = 4096
    period: int = 256
    hot: int = 7500
    cold: int = 1500
    ramp: int = 24576

    def words(self) -> tuple[int, ...]:
        return self.seed, self.delay, self.period, self.hot, self.cold, self.ramp

    def __post_init__(self) -> None:
        check(all(uint(k) for k in self.words()), "law word")
        check(1 <= self.period <= 65536 and self.period.bit_count() == 1, "hit period")
        check(1 <= self.cold <= self.hot <= 1_000_000, "temperature")
        check(self.ramp > 0 and uint(self.delay + self.ramp), "ramp")

    def target(self, t: int) -> int:
        check(uint(t), "parent tick")
        if t < self.delay:
            return 0
        remaining = max(0, self.delay + self.ramp - t)
        return self.cold + rn((self.hot - self.cold) * remaining, self.ramp)


@dataclass(frozen=True, slots=True)
class Ledger:
    gas: Frame
    law: Law
    heat: int = 0
    defect: int = 0
    recoil: V = ZERO
    hits: int = 0

    def __post_init__(self) -> None:
        check(type(self.gas) is Frame and type(self.law) is Law, "ledger inputs")
        check(type(self.heat) is int and type(self.defect) is int and vector(self.recoil), "accounts")
        check(type(self.hits) is int and self.hits >= 0, "hit counter")

    def root(self) -> str:
        h = blake2b(digest_size=32, person=b"st-heat-bath-02")
        h.update(bytes.fromhex(self.gas.root()))
        h.update(pack("<6Q", *self.law.words()))
        for n in (self.heat, self.defect, *self.recoil, self.hits):
            h.update(signed(n))
        return h.hexdigest()


def sample(prefix: bytes, axis: int, kick: int, mass: int, kelvin: int) -> tuple[int, int]:
    """One stored component and its zero-based accepted attempt."""
    check(type(prefix) is bytes and len(prefix) == 24, "counter")
    check(type(axis) is int and 0 <= axis < 3 and type(kick) is int, "component")
    check(type(mass) is int and mass in M and type(kelvin) is int and 1 <= kelvin <= 1_000_000, "thermal scale")
    a_num = mass * U * 8617333262 * kelvin
    a_den = 10**14
    radius = isqrt(200 * a_num // a_den)
    parity = kick % 2
    width = 2 * radius + 1 - parity
    ceiling = ((1 << 128) // width) * width
    for attempt in range(4096):
        data = prefix + pack("<II", axis, attempt)
        raw = blake2b(data, digest_size=32, person=b"RA02-normal").digest()
        proposal = int.from_bytes(raw[:16], "little")
        if proposal >= ceiling:
            continue
        d = 2 * (proposal % width - radius) + parity
        # floor(2**144 x) for x = d**2 / (16 A), with only one division.
        w = (1 << 224) - ((d * d * a_den << 140) // a_num)
        for _ in range(80):
            w = w * w >> 224
        if int.from_bytes(raw[16:], "little") < (w >> 96):
            return (d - kick) // 2, attempt
    raise ValueError("collision sampler exhausted")


def cross(frame: Frame, field: tuple[int, Rows]) -> int:
    f, j = field
    return 4 * B * f + sum((B // M[s]) * dot(p, add(p, k)) for s, p, k in zip(frame.species, frame.p, j, strict=True))


def _advance(parent: Ledger, field: tuple[int, Rows]) -> tuple[Ledger, tuple[int, Rows]]:
    gas, law = parent.gas, parent.law
    f, kicks = field
    u = tuple(add(p, k) for p, k in zip(gas.p, kicks, strict=True))
    drift: list[V] = []
    for s, (px, py, pz) in zip(gas.species, u, strict=True):
        m = M[s]
        d = rn(px, m), rn(py, m), rn(pz, m)
        check(dot(d, d) <= Q * Q, "drift exceeds one angstrom")
        drift.append(d)
    y = tuple(wrap(add(x, d), gas.box) for x, d in zip(gas.x, drift, strict=True))
    bare = Frame(gas.box, gas.tick + 1, gas.species, y, u)
    check(total(u) == total(gas.p), "unbalanced gas kick")
    endpoint = forces(bare)
    g, after = endpoint
    before_energy = cross(gas, field)
    bare_energy = cross(bare, endpoint)
    correction = 4 * B * (f - g)
    residual = 4 * (g - f)
    l1 = 0
    for i, s in enumerate(gas.species):
        pair = add(kicks[i], after[i])
        correction -= (B // M[s]) * dot(u[i], pair)
        residual += dot(drift[i], pair)
        l1 += sum(abs(c) for c in pair)
    check(correction == before_energy - bare_energy, "bare work")
    check(2 * abs(correction) <= B * (2 * abs(residual) + l1), "bare rounding bound")

    t = law.target(gas.tick)
    v = list(u)
    recoil, heat, hits = parent.recoil, parent.heat, parent.hits
    if t:
        for i, s in enumerate(gas.species):
            prefix = pack("<QQQ", law.seed, gas.tick, i)
            raw = blake2b(prefix, digest_size=8, person=b"RA02-hit").digest()
            if int.from_bytes(raw, "little") % law.period:
                continue
            k, m = after[i], M[s]
            v[i] = (
                sample(prefix, 0, k[0], m, t)[0],
                sample(prefix, 1, k[1], m, t)[0],
                sample(prefix, 2, k[2], m, t)[0],
            )
            loss = sub(u[i], v[i])
            recoil = add(recoil, loss)
            heat += (B // m) * dot(loss, add(add(u[i], v[i]), k))
            hits += 1
    out = Frame(gas.box, gas.tick + 1, gas.species, y, tuple(v))
    child = Ledger(out, law, heat, parent.defect + correction, recoil, hits)
    energy = cross(out, endpoint)
    check(bare_energy - energy == heat - parent.heat, "heat receipt")
    check(energy + heat + child.defect == before_energy + parent.heat + parent.defect, "joint energy")
    check(add(total(out.p), recoil) == add(total(gas.p), parent.recoil), "joint momentum")
    return child, endpoint


def step(parent: Ledger) -> Ledger:
    check(type(parent) is Ledger, "trusted parent")
    return _advance(parent, forces(parent.gas))[0]


def verify(parent: Ledger, child: Ledger) -> bool:
    """A rejected transition cannot authenticate a posting."""
    try:
        return type(child) is Ledger and child == step(parent)
    except ValueError:
        return False


def trajectory(parent: Ledger, steps: int) -> Iterator[Ledger]:
    """Yield accepted children only. Collisions leave the endpoint field unchanged."""
    check(type(parent) is Ledger and type(steps) is int and steps >= 0, "trajectory arguments")
    if steps:
        field = forces(parent.gas)
        for _ in range(steps):
            parent, field = _advance(parent, field)
            yield parent
