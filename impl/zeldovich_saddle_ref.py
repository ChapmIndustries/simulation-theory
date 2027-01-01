"""Independent integer implementation of CONTRACT_ZeldovichSaddle_v0.1."""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Context, Decimal, localcontext
from fractions import Fraction
from functools import lru_cache
from hashlib import blake2b
from itertools import combinations, product
from math import gcd, isqrt, lcm
from struct import pack

Q = 1 << 32
F = 1 << 40
U = 1 << 59
_MASS = (1032, 16383, 14339)
_L = lcm(*_MASS, 12288)
DEN = 1024 * U * _L
_LIMIT = 1 << 63
_CUTOFF2 = (2 * Q + 1) ** 2

_Vec = tuple[int, int, int]
_Array = tuple[_Vec, ...]
_Species = tuple[int, ...]
_Pair = tuple[int, int]
_Edge = tuple[_Pair, _Vec]
_Four = tuple[int, int, int, int]


def _round(a: int, b: int) -> int:
    if a == 0:
        return 0
    q, r = divmod(a, b)
    if r + r > b or (r + r == b and q & 1):
        return q + 1
    return q


def _mul(a: int, b: int) -> int:
    return _round(a * b, F)


HEIGHT = _round(11 * F, 20)


def barrier(r: int, s: int) -> _Vec:
    """Q40 energy and slopes, ordered by NO and OO distance."""
    if type(r) is not int or type(s) is not int:
        raise ValueError("expected integer path distances")
    if not (3 * Q // 2 < r < 2 * Q and s < 2 * Q):
        return (0, 0, 0)
    u = (4 * r - 7 * Q) * 256
    a = F - _mul(u, u)
    b = _mul(a, a)
    v = _mul(HEIGHT, _mul(b, a))
    g = _mul(HEIGHT, -24 * _mul(u, b))
    if s <= 3 * Q // 2:
        return v, g, 0
    t = (2 * s - 3 * Q) * 256
    x = min(t, F - t)
    y = _mul(x, x)
    tail = _mul(_mul(y, x), 10 * F - 15 * x + 6 * y)
    w = F - tail if t <= F // 2 else tail
    dw = -60 * _mul(y, _mul(F - x, F - x))
    return _mul(v, w), _mul(g, w), _mul(v, dw)


# Species indices, binding energy, equilibrium distance, wavenumber, cutoffs.
_PARAMS = (
    (0, 0, "4.7446", "0.74144", "4401.21", 110, 170),
    (0, 1, "4.621", "0.96966", "3737.76", 130, 180),
    (1, 1, "5.213", "1.20752", "1580.19", 160, 200),
    (0, 2, "3.598039", "1.03621", "3282.27", 135, 185),
    (1, 2, "6.624661", "1.15077", "1904.204", 150, 200),
    (2, 2, "9.905180", "1.097685", "2358.57", 145, 200),
)
_KIND = ((0, 1, 3), (1, 2, 4), (3, 4, 5))
_BOND_LIMIT = tuple((row[5] * Q) ** 2 for row in _PARAMS)


def _coeff(x: int, u: int, y: int, v: int) -> _Four:
    return x, u, 2 * (x - y) + u + v, 3 * (y - x) - 2 * u - v


def _curve(kind: int) -> tuple[tuple[_Four, _Four], ...]:
    """Build integer Hermite segments without using the caller's context."""
    context = Context(
        prec=70,
        rounding=ROUND_HALF_EVEN,
        Emin=-999999,
        Emax=999999,
        clamp=0,
        capitals=1,
        flags=[],
        traps=[],
    )
    with localcontext(context):
        i, j, de, re, nu, low, high = _PARAMS[kind]
        h = (Decimal("1.00794"), Decimal("15.9994"), Decimal("14.003074"))
        mu = h[i] * h[j] / (h[i] + h[j])
        pi = Decimal("3.14159265358979323846264338327950288")
        depth = Decimal(de)
        scale = mu * Decimal("1.66053906660e-27") / (2 * depth * Decimal("1.602176634e-19"))
        a = 2 * pi * Decimal("2.99792458") * Decimal(nu) * scale.sqrt()
        width = 2 * (high - low)
        knots: list[_Four] = []
        for k in range(2 * high + 1):
            g = (-a * (Decimal(k) / 200 - Decimal(re))).exp()
            t = max(Decimal(0), Decimal(k - 2 * low) / width)
            w = 1 - t**3 * (10 - 15 * t + 6 * t * t)
            dw = -30 * t * t * (1 - t) ** 2 / width
            rep, att = depth * g * g, 2 * depth * g
            knots.append(
                (
                    round(w * rep * F),
                    round((dw - a * w / 100) * rep * F),
                    round(w * att * F),
                    round((dw - a * w / 200) * att * F),
                )
            )
    return tuple(
        (_coeff(x, u, y, v), _coeff(h0, j0, h1, j1)) for (x, u, h0, j0), (y, v, h1, j1) in zip(knots, knots[1:])
    )


_CURVES = tuple(_curve(k) for k in range(6))


def _sample(segment: _Four, t: int) -> _Pair:
    x, u, c, d = segment
    value = x + (u + (d + c * t // Q) * t // Q) * t // Q
    slope = 200 * (u + (2 * d + 3 * c * t // Q) * t // Q)
    return max(0, value), slope


def radial(kind: int, r: int) -> _Four:
    """Return P, A, P', A' at an integer Q32 distance."""
    if type(kind) is not int or not 0 <= kind < len(_CURVES) or type(r) is not int or r < 0:
        raise ValueError("invalid kind or radial distance")
    k, t = divmod(200 * r, Q)
    curve = _CURVES[kind]
    if k >= len(curve):
        return (0, 0, 0, 0)
    rep, att = curve[k]
    p, dp = _sample(rep, t)
    a, da = _sample(att, t)
    return p, a, dp, da


@dataclass(frozen=True, slots=True)
class Evaluation:
    potential: int
    kick: _Array
    bonds: tuple[_Pair, ...]


@lru_cache(maxsize=256)
def _neighbours(cell: _Vec, n: int) -> tuple[_Vec, ...]:
    # Only called for n > 3, where the 27 cell addresses are distinct.
    a, b, c = cell
    return tuple(((a + i) % n, (b + j) % n, (c + k) % n) for i, j, k in product((-1, 0, 1), repeat=3))


def _domains(box: int, x: _Array) -> Iterator[tuple[Iterable[int], set[int] | None]]:
    n = box // (7 * Q)
    if n <= 3:
        yield range(len(x)), None
        return
    cells: dict[_Vec, list[int]] = {}
    for index, (a, b, c) in enumerate(x):
        key = n * a // box, n * b // box, n * c // box
        cells.setdefault(key, []).append(index)
    if len(cells) <= 1:
        yield range(len(x)), None
        return
    # Equal occupied halos give identical rows. Compute them once for the
    # union of their homes. All indices stay in the frame's numbering.
    domains: dict[tuple[int, ...], set[int]] = {}
    for key, home in cells.items():
        atoms = [atom for cell in _neighbours(key, n) if cell in cells for atom in cells[cell]]
        domains.setdefault(tuple(sorted(atoms)), set()).update(home)
    yield from domains.items()


def _edges(box: int, x: _Array, atoms: Iterable[int]) -> Iterator[_Edge]:
    half = box // 2
    for i, j in combinations(atoms, 2):
        a, b, c = x[i]
        h, m, n = x[j]
        dx = (a - h + half) % box - half
        dy = (b - m + half) % box - half
        dz = (c - n + half) % box - half
        if dx * dx + dy * dy + dz * dz <= _CUTOFF2:
            yield (i, j), (dx, dy, dz)


@dataclass(slots=True)
class _Row:
    d: _Vec
    square: int
    radius: int
    kind: int
    rep: int
    att: int
    dp: int
    da: int
    norm2: int = 0
    norm: int = 0


def _factor(edge: _Row, group: set[_Pair], rows: dict[_Pair, _Row]) -> int:
    if not edge.att:
        return 0
    z = _round(edge.att * F, edge.norm)
    if all(rows[h].norm2 == edge.norm2 for h in group):
        return z
    total = 0
    for key in group:
        other = rows[key]
        total += _round(F * edge.att * other.att**2, other.norm * other.norm2)
    return 2 * z - total


def _project(
    kick: list[list[int]],
    home: set[int] | None,
    pair: _Pair,
    edge: _Row,
    slope: int,
) -> None:
    if slope == 0 or edge.radius == 0:
        return
    i, j = pair
    left = home is None or i in home
    right = home is None or j in home
    if left or right:
        divisor = edge.radius * 4096
        for k, component in enumerate(edge.d):
            if component:
                impulse = _round(-slope * component, divisor)
                if left:
                    kick[i][k] += impulse
                if right:
                    kick[j][k] -= impulse


def _evaluate(
    species: _Species,
    edges: Iterable[_Edge],
    home: set[int] | None,
    kick: list[list[int]] | None,
    bonds: list[_Pair] | None,
) -> int:
    """Sum owned Q40 terms. Write only to home atoms in the global kick."""
    rows: dict[_Pair, _Row] = {}
    incident: dict[int, set[_Pair]] = {}
    for pair, d in edges:
        i, j = pair
        kind = _KIND[species[i]][species[j]]
        x, y, z = d
        square = x * x + y * y + z * z
        r = isqrt(square)
        rows[pair] = _Row(d, square, r, kind, *radial(kind, r))
        incident.setdefault(i, set()).add(pair)
        incident.setdefault(j, set()).add(pair)

    # Every edge, including one with zero amplitude, participates in
    # neighborhood membership and in the test for a common norm.
    totals = {i: sum(rows[h].att ** 2 for h in group) for i, group in incident.items()}
    for (i, j), edge in rows.items():
        edge.norm2 = totals[i] + totals[j] - edge.att**2
        edge.norm = isqrt(edge.norm2)

    energy = 0
    for pair, edge in rows.items():
        i, j = pair
        if home is None or i in home:
            energy += edge.rep
            if edge.norm:
                energy -= _round(edge.att**2, edge.norm)
            if bonds is not None and 2 * edge.att > edge.norm and 10000 * edge.square < _BOND_LIMIT[edge.kind]:
                bonds.append(pair)
        if kick is not None and (home is None or i in home or j in home):
            f = _factor(edge, incident[i] | incident[j], rows)
            _project(kick, home, pair, edge, edge.dp - _mul(edge.da, f))
        if edge.kind == 2:
            for center in pair:
                for other in incident[center]:
                    no = rows[other]
                    if no.kind == 4:
                        value, dn, do = barrier(no.radius, edge.radius)
                        if home is None or center in home:
                            energy += value
                        if kick is not None:
                            _project(kick, home, other, no, dn)
                            _project(kick, home, pair, edge, do)
    return energy


def _require_species(species: _Species) -> None:
    if type(species) is not tuple:
        raise ValueError("species must be a tuple")
    for code in species:
        if type(code) is not int or code not in (0, 1, 2):
            raise ValueError("unknown species")


def potential(species: _Species, edges: Mapping[_Pair, _Vec]) -> int:
    """Return V from an already assembled graph with every atom home."""
    _require_species(species)
    return _evaluate(species, edges.items(), None, None, None) << 19


def forces(frame: Frame) -> Evaluation:
    _require_frame(frame)
    kick = [[0, 0, 0] for _ in frame.species]
    bonds: list[_Pair] = []
    energy = 0
    for halo, home in _domains(frame.box, frame.x):
        edges = _edges(frame.box, frame.x, halo)
        energy += _evaluate(frame.species, edges, home, kick, bonds)
    return Evaluation(energy << 19, tuple((a, b, c) for a, b, c in kick), tuple(sorted(bonds)))


def _digest(data: bytes) -> str:
    return blake2b(data, digest_size=32, person=b"st-chem-v20").hexdigest()


def _integer(value: int) -> bytes:
    size = (value.bit_length() + 7) // 8
    return pack("<BQ", int(value < 0), size) + abs(value).to_bytes(size, "little")


def _require_frame(frame: Frame) -> None:
    if type(frame) is not Frame:
        raise ValueError("expected a law-21 Frame")


def _validate_vectors(rows: _Array, n: int, low: int, high: int) -> None:
    if type(rows) is not tuple or len(rows) != n:
        raise ValueError("expected one vector per atom")
    for row in rows:
        if type(row) is not tuple or len(row) != 3:
            raise ValueError("expected a three-component vector")
        for item in row:
            if type(item) is not int or not low <= item < high:
                raise ValueError("invalid vector component")


@dataclass(frozen=True, slots=True)
class Frame:
    box: int
    species: _Species
    x: _Array
    p: _Array
    tick: int = 0

    def __post_init__(self) -> None:
        if type(self.box) is not int or not 7 * Q <= self.box < _LIMIT or self.box % 2:
            raise ValueError("invalid box")
        if type(self.tick) is not int or not 0 <= self.tick < 1 << 64:
            raise ValueError("invalid fine tick")
        _require_species(self.species)
        n = len(self.species)
        _validate_vectors(self.x, n, 0, self.box)
        _validate_vectors(self.p, n, -_LIMIT, _LIMIT)

    def root(self) -> str:
        _require_frame(self)
        head = pack("<5Q", 0x434D0014, 21, self.box, self.tick, len(self.species))
        vectors = b"".join(pack("<3q", *v) for array in (self.x, self.p) for v in array)
        return _digest(head + bytes(self.species) + vectors)

    def forces(self) -> Evaluation:
        return forces(self)

    def momentum(self) -> _Vec:
        _require_frame(self)
        px = py = pz = 0
        for a, b, c in self.p:
            px += a
            py += b
            pz += c
        return px, py, pz

    def energy(self) -> Fraction:
        return Fraction(_energy_units(self, forces(self)), DEN)

    def step(self) -> Frame:
        return _advance(self, forces(self).kick)

    def flip(self) -> Frame:
        p = _combine(self.p, forces(self).kick, -1, -2)
        return Frame(self.box, self.species, self.x, p, self.tick)

    def undo(self) -> Frame:
        _require_frame(self)
        old_x = _move(self, self.p, -1)
        at_old_x = Frame(self.box, self.species, old_x, self.p, self.tick - 1)
        p = _combine(self.p, at_old_x.forces().kick, 1, -2)
        return Frame(self.box, self.species, old_x, p, self.tick - 1)


def _combine(p: _Array, kick: _Array, k: int, j: int) -> _Array:
    return tuple((k * a + j * u, k * b + j * v, k * c + j * w) for (a, b, c), (u, v, w) in zip(p, kick))


def _move(frame: Frame, q: _Array, sign: int) -> _Array:
    result: list[_Vec] = []
    box = frame.box
    for (x, y, z), code, (a, b, c) in zip(frame.x, frame.species, q):
        denom = 128 * _MASS[code]
        dx, dy, dz = _round(a, denom), _round(b, denom), _round(c, denom)
        if dx * dx + dy * dy + dz * dz > Q * Q:
            raise ValueError("drift exceeds one angstrom")
        result.append(((x + sign * dx) % box, (y + sign * dy) % box, (z + sign * dz) % box))
    return tuple(result)


def _advance(frame: Frame, kick: _Array) -> Frame:
    q = _combine(frame.p, kick, 1, 2)
    return Frame(frame.box, frame.species, _move(frame, q, 1), q, frame.tick + 1)


def _energy_units(frame: Frame, result: Evaluation) -> int:
    total = 1024 * _L * result.potential
    for code, p, j in zip(frame.species, frame.p, result.kick):
        a, b, c = p
        u, v, w = j
        cross = a * (a + 2 * u) + b * (b + 2 * v) + c * (c + 2 * w)
        total += (_L // _MASS[code]) * cross
    return total


def _require_boundary(state: Boundary) -> None:
    if type(state) is not Boundary:
        raise ValueError("expected a law-21 Boundary")


@dataclass(frozen=True, slots=True)
class Boundary:
    frame: Frame
    reference: int
    band: Fraction

    def __post_init__(self) -> None:
        _require_frame(self.frame)
        if self.frame.tick % 8 or type(self.reference) is not int:
            raise ValueError("invalid boundary tick or reference")
        if type(self.band) is not Fraction:
            raise ValueError("expected an exact Fraction")
        a, d = self.band.numerator, self.band.denominator
        if type(a) is not int or type(d) is not int or d <= 0 or not 0 <= 10 * a <= d or gcd(a, d) != 1:
            raise ValueError("invalid energy band")

    @property
    def height(self) -> int:
        _require_boundary(self)
        return self.frame.tick // 8

    def root(self) -> str:
        _require_boundary(self)
        policy = _integer(self.reference) + _integer(self.band.numerator) + _integer(self.band.denominator)
        return _digest(b"state" + bytes.fromhex(self.frame.root()) + policy)


def _require_receipt(receipt: Receipt) -> None:
    if type(receipt) is not Receipt:
        raise ValueError("expected a law-21 Receipt")


@dataclass(frozen=True, slots=True)
class Receipt:
    state: Boundary
    parent: str
    energies: tuple[int, ...]

    @property
    def counts(self) -> tuple[int, ...]:
        _require_receipt(self)
        _require_boundary(self.state)
        return (8,) * len(self.state.frame.species)

    def root(self) -> str:
        _require_receipt(self)
        _require_boundary(self.state)
        if (
            type(self.parent) is not str
            or len(self.parent) != 64
            or any(c not in "0123456789abcdef" for c in self.parent)
        ):
            raise ValueError("invalid parent digest")
        if (
            type(self.energies) is not tuple
            or len(self.energies) != 9
            or any(type(a) is not int for a in self.energies)
        ):
            raise ValueError("expected nine energy samples")
        return _digest(
            b"receipt"
            + bytes.fromhex(self.parent)
            + bytes.fromhex(self.state.root())
            + bytes(self.counts)
            + b"".join(_integer(a) for a in self.energies)
        )


def genesis(frame: Frame, band: int | Fraction) -> Boundary:
    _require_frame(frame)
    if frame.tick != 0:
        raise ValueError("genesis requires tick zero")
    if type(band) is int:
        band = Fraction(band)
    if type(band) is not Fraction:
        raise ValueError("expected an integer or Fraction energy band")
    return Boundary(frame, _energy_units(frame, frame.forces()), band)


def start(frame: Frame, band: int | Fraction) -> Boundary:
    _require_frame(frame)
    if frame.tick != 0:
        raise ValueError("start requires tick zero")
    p = _combine(frame.p, frame.forces().kick, 16, 7)
    return genesis(Frame(frame.box, frame.species, frame.x, p), band)


def audit_block(state: Boundary) -> Receipt:
    _require_boundary(state)
    frame = state.frame
    momentum = frame.momentum()
    samples: list[int] = []
    tolerance = DEN * state.band.numerator
    for sample in range(9):
        result = frame.forces()
        energy = _energy_units(frame, result)
        difference = abs(energy - state.reference)
        if frame.momentum() != momentum:
            raise ValueError("total momentum changed")
        if difference * state.band.denominator > tolerance or (frame.tick == 0 and difference):
            raise ValueError("energy outside policy")
        samples.append(energy)
        if sample < 8:
            frame = _advance(frame, result.kick)
    child = Boundary(frame, state.reference, state.band)
    return Receipt(child, state.root(), tuple(samples))


def apply_block(state: Boundary) -> Boundary:
    return audit_block(state).state


def verify(state: Boundary, receipt: Receipt) -> Boundary:
    _require_boundary(state)
    _require_receipt(receipt)
    receipt.root()
    if state.root() != receipt.parent or audit_block(state) != receipt:
        raise ValueError("receipt does not match replay")
    return receipt.state


def undo(receipt: Receipt) -> Boundary:
    _require_receipt(receipt)
    receipt.root()
    child = receipt.state
    frame = child.frame
    if frame.tick < 8:
        raise ValueError("cannot rewind past genesis")
    for _ in range(8):
        frame = frame.undo()
    reconstructed = Boundary(frame, child.reference, child.band)
    verify(reconstructed, receipt)
    return reconstructed
