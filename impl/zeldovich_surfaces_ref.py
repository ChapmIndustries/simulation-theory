"""Standalone integer reference for CONTRACT_ZeldovichSurfaces v0.1."""

from collections.abc import Mapping
from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Context, Decimal, localcontext
from fractions import Fraction
from functools import lru_cache
from hashlib import blake2b
from itertools import combinations, product
from math import gcd, isqrt, lcm
from struct import pack
from typing import NamedTuple

Q = 1 << 32
F = 1 << 40
U = 1 << 59
_MASS = (1032, 16383, 14339)
_L = lcm(*_MASS, 12288)
DEN = 1024 * U * _L
_RULESET = 0x434D0015
_DOMAIN = b"st-chem-v21"
_ID = 22
_N = 8
_SIDE = 7 * Q
_CUTOFF2 = (2 * Q + 1) ** 2
_SIGNED = 1 << 63
_LIMIT = 1 << 64
_WORDS = 1 << 128

Vec = tuple[int, int, int]
Matrix = tuple[Vec, ...]
Species = tuple[int, ...]
Pair = tuple[int, int]
_ALL = (0, 1, 2)
_NOO = (2, 1, 1)
_OON = (1, 1, 2)
_ONN = (1, 2, 2)
_NNO = (2, 2, 1)
_TAGS = {
    0: (9000000000000, 4000000000000),
    2000: (8526377907704, 3830514693449),
    2500: (8616258095683, 3863221875907),
    3000: (8677483978624, 3885350692244),
}


def _check(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _round(a: int, b: int) -> int:
    q, rem = divmod(a, b)
    twice = rem + rem
    return q + 1 if twice > b or (twice == b and q & 1) else q


def _mul(a: int, b: int) -> int:
    return _round(a * b, F)


def _address(species: Species, temperature: int) -> None:
    _check(
        type(species) is tuple
        and len(species) == 3
        and all(type(z) is int for z in species)
        and species in (_NOO, _OON, _ONN, _NNO),
        "invalid ordered encounter",
    )
    _check(type(temperature) is int and temperature in _TAGS, "invalid tag")


def probabilities(species: Species, temperature: int) -> dict[int, Fraction]:
    _address(species, temperature)
    o, no = (Fraction(n, 10**12) for n in _TAGS[temperature])
    if species == _NOO:
        return {2: Fraction(2, 12), 4: Fraction(4, 12), 6: Fraction(6, 12)}
    if species == _OON:
        scale = o * no
        return {2: 2 / scale, 4: 4 / scale, 0: 1 - 6 / scale}
    weight = 3 / (o if species == _ONN else 4 * no)
    return {3: weight, 0: 1 - weight}


@lru_cache(maxsize=16)
def _bins(species: Species, temperature: int) -> tuple[int, tuple[Pair, ...]]:
    weights = probabilities(species, temperature)
    span = lcm(*(w.denominator for w in weights.values()))
    bins = tuple((s, w.numerator * (span // w.denominator)) for s, w in weights.items())
    return span, bins


def label(species: Species, temperature: int, word: int) -> int | None:
    _address(species, temperature)
    _check(type(word) is int and 0 <= word < _WORDS, "invalid word")
    span, bins = _bins(species, temperature)
    if word >= _WORDS - _WORDS % span:
        return None
    offset = word % span
    for sheet, width in bins:
        if offset < width:
            return sheet
        offset -= width
    raise ArithmeticError("incomplete electronic distribution")


@lru_cache(maxsize=2048)
def _draw(species: Species, temperature: int, nonce: int) -> int:
    prefix = bytes(species) + pack("<HQ", temperature, nonce)
    for counter in range(_LIMIT):
        h = blake2b(prefix + pack("<Q", counter), digest_size=16, person=b"st-rm34-sheet")
        sheet = label(species, temperature, int.from_bytes(h.digest(), "little"))
        if sheet is not None:
            return sheet
    raise ArithmeticError("sheet counters exhausted")


def draw(species: Species, temperature: int, nonce: int) -> int:
    _address(species, temperature)
    _check(type(nonce) is int and 0 <= nonce < _LIMIT, "invalid nonce")
    return _draw(species, temperature, nonce)


# Each interval stores both cubics in increasing order of power.
_Cubic = tuple[int, int, int, int]
_Table = tuple[tuple[_Cubic, _Cubic], ...]
_PAIR_DATA = {
    2: (1, 1, "5.213", "1.20752", "1580.19", 160),
    4: (1, 2, "6.624661", "1.15077", "1904.204", 150),
    5: (2, 2, "9.905180", "1.097685", "2358.57", 145),
}
_KIND = {(1, 1): 2, (1, 2): 4, (2, 1): 4, (2, 2): 5}
_BOND_LIMIT = {k: (data[-1] * Q) ** 2 for k, data in _PAIR_DATA.items()}


def _cubic(x: int, u: int, y: int, v: int) -> _Cubic:
    return x, u, 3 * (y - x) - 2 * u - v, 2 * (x - y) + u + v


def _make_table(kind: int) -> _Table:
    i, j, well, equilibrium, frequency, low = _PAIR_DATA[kind]
    context = Context(
        prec=70, rounding=ROUND_HALF_EVEN, Emin=-999999, Emax=999999,
        capitals=1, clamp=0, flags=[], traps=[],
    )
    with localcontext(context):
        masses = tuple(map(Decimal, ("1.00794", "15.9994", "14.003074")))
        mu = masses[i] * masses[j] / (masses[i] + masses[j])
        de, re, nu = map(Decimal, (well, equilibrium, frequency))
        pi = Decimal("3.14159265358979323846264338327950288")
        factor = mu * Decimal("1.66053906660e-27") / (2 * de * Decimal("1.602176634e-19"))
        a = 2 * pi * Decimal("2.99792458") * nu * factor.sqrt()
        span = 2 * (200 - low)
        knots: list[tuple[int, ...]] = []
        for k in range(401):
            g = (-a * (Decimal(k) / 200 - re)).exp()
            t = max(Decimal(0), Decimal(k - 2 * low) / span)
            w = 1 - t**3 * (10 - 15 * t + 6 * t * t)
            dw = -30 * t * t * (1 - t) ** 2 / span
            rep = de * g * g
            att = 2 * de * g
            values = (w * rep, (dw - a * w / 100) * rep,
                      w * att, (dw - a * w / 200) * att)
            knots.append(tuple(int((v * F).to_integral_value()) for v in values))
    return tuple(
        (_cubic(p[0], p[1], q[0], q[1]), _cubic(p[2], p[3], q[2], q[3]))
        for p, q in zip(knots, knots[1:])
    )


_TABLES = {kind: _make_table(kind) for kind in _PAIR_DATA}


def _interpolate(poly: _Cubic, t: int) -> Pair:
    x, u, d, c = poly
    value = x + (u + (d + c * t // Q) * t // Q) * t // Q
    slope = 200 * (u + (2 * d + 3 * c * t // Q) * t // Q)
    return max(0, value), slope


def _radial(kind: int, r: int) -> tuple[int, int, int, int]:
    k, t = divmod(200 * r, Q)
    if k >= 400:
        return 0, 0, 0, 0
    rep, att = _TABLES[kind][k]
    p, dp = _interpolate(rep, t)
    a, da = _interpolate(att, t)
    return p, a, dp, da


def _pair_energy(p: int, a: int, norm: int) -> int:
    return p - _round(a * a, norm) if norm else p


@lru_cache(maxsize=2)
def _anchor(sheet: int) -> int:
    """Compute the TS1 correction in Q40, cancelling the common Q59 scale."""
    s0 = 2 * _round(120752 * Q, 200000)
    p, a, _, _ = _radial(2, s0)
    q, b, _, _ = _radial(4, 7 * Q // 4)
    norm = isqrt(a * a + b * b)
    base = _pair_energy(p, a, a)
    raised = _pair_energy(p, a, norm) + _pair_energy(q, b, norm)
    ts = Fraction(807 if sheet == 2 else 1501, 100)
    target = ts * 4184 / (Fraction("6.02214076e23") * Fraction("1.602176634e-19"))
    amplitude = F * target - (raised - base)
    return _round(amplitude.numerator, amplitude.denominator)


def height(sheet: int) -> int:
    _check(type(sheet) is int and sheet in (2, 3, 4), "expected a connected sheet")
    return 0 if sheet == 3 else _anchor(sheet)


def barrier(r: int, s: int, height: int) -> Vec:
    _check(type(r) is int and type(s) is int and type(height) is int, "integer path inputs required")
    if not (3 * Q // 2 < r < 2 * Q and s < 2 * Q):
        return 0, 0, 0
    u = (4 * r - 7 * Q) * 256
    a = F - _mul(u, u)
    b = _mul(a, a)
    v = _mul(height, _mul(b, a))
    g = _mul(height, -24 * _mul(u, b))
    if s <= 3 * Q // 2:
        return v, g, 0
    t = (2 * s - 3 * Q) * 256
    x = min(t, F - t)
    y = _mul(x, x)
    tail = _mul(_mul(y, x), 10 * F - 15 * x + 6 * y)
    w = F - tail if t <= F // 2 else tail
    dw = -60 * _mul(y, _mul(F - x, F - x))
    return _mul(v, w), _mul(g, w), _mul(v, dw)


def _image(x: Vec, y: Vec, box: int) -> Vec:
    h = box // 2
    return (
        (x[0] - y[0] + h) % box - h,
        (x[1] - y[1] + h) % box - h,
        (x[2] - y[2] + h) % box - h,
    )


def _squared(v: Vec) -> int:
    a, b, c = v
    return a * a + b * b + c * c


class _Edge(NamedTuple):
    i: int
    j: int
    d: Vec
    distance2: int
    r: int
    kind: int
    p: int
    a: int
    dp: int
    da: int


def _edge(species: Species, i: int, j: int, d: Vec, distance2: int) -> _Edge:
    kind = _KIND[species[i], species[j]]
    r = isqrt(distance2)
    return _Edge(i, j, d, distance2, r, kind, *_radial(kind, r))


@dataclass(frozen=True, slots=True)
class Evaluation:
    potential: int
    kick: Matrix
    bonds: tuple[Pair, ...]


def _project(e: _Edge, slope: int, owners: Species, kick: list[list[int]]) -> None:
    if slope == 0 or e.r == 0:
        return
    scale = e.r * 4096
    x, y, z = e.d
    dx = _round(-slope * x, scale)
    dy = _round(-slope * y, scale)
    dz = _round(-slope * z, scale)
    if e.i in owners:
        row = kick[e.i]
        row[0] += dx
        row[1] += dy
        row[2] += dz
    if e.j in owners:
        row = kick[e.j]
        row[0] -= dx
        row[1] -= dy
        row[2] -= dz


def _accumulate(
    edges: list[_Edge], sheet: int, owners: Species,
    kick: list[list[int]], bonds: list[Pair],
) -> int:
    """Charge energy to its owner and project each term separately on home atoms."""
    connected = sheet in (2, 3, 4)
    norm = isqrt(sum(e.a * e.a for e in edges if connected or (e.i, e.j) == (1, 2)))
    energy = 0
    for edge in edges:
        i, j, _, distance2, _, kind, p, a, dp, da = edge
        if connected or (i, j) == (1, 2):
            if i in owners:
                energy += _pair_energy(p, a, norm)
                if 2 * a > norm and 10000 * distance2 < _BOND_LIMIT[kind]:
                    bonds.append((i, j))
            fraction = _round(a * F, norm) if a else 0
            slope = dp - _mul(da, fraction)
        else:
            if i in owners:
                energy += p
            slope = dp
        _project(edge, slope, owners, kick)

    if sheet in (2, 4) and len(edges) >= 2:
        for oo in edges:
            if oo.kind != 2:
                continue
            for no in edges:
                if no.kind != 4:
                    continue
                # In a triple these two distinct edges share exactly one O.
                center = oo.i if oo.i in (no.i, no.j) else oo.j
                v, g, h = barrier(no.r, oo.r, _anchor(sheet))
                if center in owners:
                    energy += v
                _project(no, g, owners, kick)
                _project(oo, h, owners, kick)
    return energy


def potential(species: Species, edges: Mapping[Pair, Vec], *, sheet: int | None = None) -> int:
    _check(type(sheet) is int and sheet in probabilities(species, 0), "invalid probe sheet")
    if sheet is None:
        raise ValueError("missing probe sheet")
    rows = [_edge(species, i, j, d, _squared(d)) for (i, j), d in edges.items()]
    return _accumulate(rows, sheet, _ALL, [[0, 0, 0] for _ in _ALL], []) << 19


@lru_cache(maxsize=1024)
def _shell(n: int, cell: Vec) -> Matrix:
    # Called only at n > 3, so all 27 entries are distinct.
    x, y, z = cell
    return tuple(
        ((x + i) % n, (y + j) % n, (z + k) % n)
        for i, j, k in product((-1, 0, 1), repeat=3)
    )


def _halos(box: int, x: Matrix) -> dict[Species, Species]:
    n = box // _SIDE
    if n <= 3:
        return {_ALL: _ALL}
    homes: dict[Vec, list[int]] = {}
    for i, (a, b, c) in enumerate(x):
        cell = n * a // box, n * b // box, n * c // box
        homes.setdefault(cell, []).append(i)
    if len(homes) == 1:
        return {_ALL: _ALL}
    # Coalesce equal halos. All IDs remain global, including when site 0 is absent.
    groups: dict[Species, Species] = {}
    for cell, occupants in homes.items():
        visible = tuple(sorted(i for key in _shell(n, cell) for i in homes.get(key, ())))
        groups[visible] = groups.get(visible, ()) + tuple(occupants)
    return groups


@lru_cache(maxsize=4096)
def _evaluate(box: int, species: Species, x: Matrix, sheet: int) -> Evaluation:
    energy = 0
    kick = [[0, 0, 0] for _ in _ALL]
    bonds: list[Pair] = []
    for visible, owners in _halos(box, x).items():
        edges: list[_Edge] = []
        for i, j in combinations(visible, 2):
            d = _image(x[i], x[j], box)
            distance2 = _squared(d)
            if distance2 <= _CUTOFF2:
                edges.append(_edge(species, i, j, d, distance2))
        energy += _accumulate(edges, sheet, owners, kick, bonds)
    impulses = tuple((a, b, c) for a, b, c in kick)
    return Evaluation(energy << 19, impulses, tuple(sorted(bonds)))


def _validate_matrix(array: Matrix, count: int, low: int, high: int) -> None:
    _check(type(array) is tuple and len(array) == count, "invalid matrix")
    for row in array:
        _check(type(row) is tuple and len(row) == 3, "invalid row")
        for val in row:
            if type(val) is not int or not low <= val < high:
                raise ValueError("invalid vector component")


@dataclass(frozen=True, slots=True)
class Launch:
    box: int
    species: Species
    x: Matrix
    p: Matrix
    tick: int = 0

    def __post_init__(self) -> None:
        _check(
            type(self.box) is int and _SIDE <= self.box < _SIGNED and self.box % 2 == 0,
            "invalid box",
        )
        _check(type(self.tick) is int and 0 <= self.tick < _LIMIT, "invalid tick")
        _check(
            type(self.species) is tuple and all(type(z) is int and 0 <= z <= 2 for z in self.species),
            "invalid species",
        )
        _validate_matrix(self.x, len(self.species), 0, self.box)
        _validate_matrix(self.p, len(self.species), -_SIGNED, _SIGNED)


def _drift(box: int, species: Species, x: Matrix, p: Matrix, direction: int) -> Matrix:
    result: list[Vec] = []
    for z, (a, b, c), (u, v, w) in zip(species, x, p):
        scale = 128 * _MASS[z]
        dx, dy, dz = _round(u, scale), _round(v, scale), _round(w, scale)
        if dx * dx + dy * dy + dz * dz > Q * Q:
            raise ValueError("drift exceeds one angstrom")
        result.append(((a + direction * dx) % box, (b + direction * dy) % box,
                       (c + direction * dz) % box))
    return tuple(result)


def _combine(p: Matrix, kick: Matrix, a: int, b: int) -> Matrix:
    return tuple(
        (a * u + b * x, a * v + b * y, a * w + b * z)
        for (u, v, w), (x, y, z) in zip(p, kick)
    )


def _hash(data: bytes) -> bytes:
    return blake2b(data, digest_size=32, person=_DOMAIN).digest()


def _integer(n: int) -> bytes:
    k = (n.bit_length() + 7) // 8
    return pack("<BQ", int(n < 0), k) + abs(n).to_bytes(k, "little")


@dataclass(frozen=True, slots=True, kw_only=True)
class Frame(Launch):
    nonce: int
    temperature: int
    sheet: int

    def __post_init__(self) -> None:
        Launch.__post_init__(self)
        _check(
            type(self.sheet) is int and self.sheet == draw(self.species, self.temperature, self.nonce),
            "invalid electronic mark",
        )

    def forces(self) -> Evaluation:
        _check(type(self) is Frame, "expected law 22 frame")
        return _evaluate(self.box, self.species, self.x, self.sheet)

    def energy(self) -> Fraction:
        return Fraction(_numerator(self, self.forces()), DEN)

    def momentum(self) -> Vec:
        _check(type(self) is Frame, "expected law 22 frame")
        a, b, c = self.p
        return a[0] + b[0] + c[0], a[1] + b[1] + c[1], a[2] + b[2] + c[2]

    def _at(self, x: Matrix, p: Matrix, tick: int) -> "Frame":
        return Frame(self.box, self.species, x, p, tick, nonce=self.nonce,
                     temperature=self.temperature, sheet=self.sheet)

    def _advance(self, kick: Matrix) -> "Frame":
        p = _combine(self.p, kick, 1, 2)
        x = _drift(self.box, self.species, self.x, p, 1)
        return self._at(x, p, self.tick + 1)

    def step(self) -> "Frame":
        return self._advance(self.forces().kick)

    def undo(self) -> "Frame":
        _check(type(self) is Frame and self.tick > 0, "invalid inverse frame")
        x = _drift(self.box, self.species, self.x, self.p, -1)
        kick = _evaluate(self.box, self.species, x, self.sheet).kick
        return self._at(x, _combine(self.p, kick, 1, -2), self.tick - 1)

    def flip(self) -> "Frame":
        p = _combine(self.p, self.forces().kick, -1, -2)
        return self._at(self.x, p, self.tick)

    def root(self) -> str:
        _check(type(self) is Frame, "expected law 22 frame")
        payload = pack(
            "<5Q3B18q", _RULESET, _ID, self.box, self.tick, 3, *self.species,
            *self.x[0], *self.x[1], *self.x[2], *self.p[0], *self.p[1], *self.p[2],
        )
        mark = pack("<QHB", self.nonce, self.temperature, self.sheet)
        return _hash(b"encounter" + _hash(payload) + mark).hex()


def prepare(launch: Launch, temperature: int, nonce: int) -> Frame:
    _check(type(launch) is Launch and launch.tick == 0, "expected an unmarked launch at tick zero")
    sheet = draw(launch.species, temperature, nonce)
    for target in launch.x[1:]:
        _check(_squared(_image(launch.x[0], target, launch.box)) <= _SIDE**2,
               "target outside launch radius")
    return Frame(launch.box, launch.species, launch.x, launch.p, nonce=nonce,
                 temperature=temperature, sheet=sheet)


def forces(frame: Frame) -> Evaluation:
    _check(type(frame) is Frame, "expected law 22 frame")
    return frame.forces()


def _numerator(frame: Frame, evaluation: Evaluation) -> int:
    total = 1024 * _L * evaluation.potential
    for z, (a, b, c), (u, v, w) in zip(frame.species, frame.p, evaluation.kick):
        cross = a * (a + 2 * u) + b * (b + 2 * v) + c * (c + 2 * w)
        total += (_L // _MASS[z]) * cross
    return total


@dataclass(frozen=True, slots=True)
class Boundary:
    frame: Frame
    reference: int
    band: Fraction

    def __post_init__(self) -> None:
        _check(type(self.frame) is Frame and self.frame.tick % _N == 0, "invalid boundary frame")
        _check(type(self.reference) is int, "invalid energy reference")
        _check(type(self.band) is Fraction, "band must be a Fraction")
        a, d = self.band.numerator, self.band.denominator
        _check(
            type(a) is int and type(d) is int and d > 0 and 0 <= 10 * a <= d and gcd(a, d) == 1,
            "invalid energy band",
        )

    @property
    def height(self) -> int:
        return self.frame.tick // _N

    def root(self) -> str:
        _check(type(self) is Boundary, "expected law 22 boundary")
        policy = _integer(self.reference) + _integer(self.band.numerator) + _integer(self.band.denominator)
        return _hash(b"state" + bytes.fromhex(self.frame.root()) + policy).hex()


@dataclass(frozen=True, slots=True)
class Receipt:
    state: Boundary
    parent: str
    energies: tuple[int, ...]

    @property
    def counts(self) -> Vec:
        return _N, _N, _N

    def root(self) -> str:
        _check(type(self) is Receipt and type(self.state) is Boundary, "invalid law 22 receipt")
        _check(
            type(self.parent) is str and len(self.parent) == 64
            and all(c in "0123456789abcdef" for c in self.parent),
            "invalid parent digest",
        )
        _check(
            type(self.energies) is tuple and len(self.energies) == _N + 1
            and all(type(a) is int for a in self.energies),
            "invalid energy samples",
        )
        payload = b"receipt" + bytes.fromhex(self.parent) + bytes.fromhex(self.state.root())
        return _hash(payload + bytes(self.counts) + b"".join(map(_integer, self.energies))).hex()


def genesis(frame: Frame, band: Fraction | int) -> Boundary:
    _check(type(frame) is Frame and frame.tick == 0, "expected fine frame at tick zero")
    if type(band) is int:
        band = Fraction(band)
    if type(band) is not Fraction:
        raise ValueError("expected integer or Fraction band")
    return Boundary(frame, _numerator(frame, frame.forces()), band)


def start(frame: Frame, band: Fraction | int) -> Boundary:
    _check(type(frame) is Frame and frame.tick == 0, "expected coarse frame at tick zero")
    fine = _combine(frame.p, frame.forces().kick, 16, 7)
    return genesis(frame._at(frame.x, fine, 0), band)


def audit_block(state: Boundary) -> Receipt:
    _check(type(state) is Boundary, "expected law 22 boundary")
    frame = state.frame
    momentum = frame.momentum()
    bound = DEN * state.band.numerator
    scale = state.band.denominator
    energies: list[int] = []
    for index in range(_N + 1):
        evaluation = frame.forces()
        sample = _numerator(frame, evaluation)
        error = abs(sample - state.reference)
        _check(frame.momentum() == momentum, "momentum changed")
        _check(error * scale <= bound and (frame.tick != 0 or error == 0), "energy outside policy")
        energies.append(sample)
        if index < _N:
            frame = frame._advance(evaluation.kick)
    child = Boundary(frame, state.reference, state.band)
    return Receipt(child, state.root(), tuple(energies))


def apply_block(state: Boundary) -> Boundary:
    return audit_block(state).state


def verify(state: Boundary, receipt: Receipt) -> Boundary:
    _check(type(state) is Boundary and type(receipt) is Receipt, "expected law 22 state and receipt")
    receipt.root()
    _check(receipt.parent == state.root(), "incorrect parent")
    _check(receipt == audit_block(state), "receipt differs from replay")
    return receipt.state


def undo(receipt: Receipt) -> Boundary:
    _check(type(receipt) is Receipt, "expected law 22 receipt")
    receipt.root()
    child = receipt.state
    frame = child.frame
    for _ in range(_N):
        frame = frame.undo()
    parent = Boundary(frame, child.reference, child.band)
    verify(parent, receipt)
    return parent


class _Law:
    __slots__ = ()
    ID = _ID
    RULESET = _RULESET
    DOMAIN = _DOMAIN
    N = _N
    DEN = DEN
    FrameType = Frame
    State = Boundary
    Receipt = Receipt
    forces = staticmethod(forces)
    potential = staticmethod(potential)
    genesis = staticmethod(genesis)
    start = staticmethod(start)
    audit_block = staticmethod(audit_block)
    apply_block = staticmethod(apply_block)
    verify = staticmethod(verify)
    undo = staticmethod(undo)


ZELDOVICH_SURFACES = _Law()
