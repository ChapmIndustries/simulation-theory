"""ZELDOVICH. Local, saturating Morse bonds in an H/O/N frame at Nsub = 8."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from decimal import ROUND_HALF_EVEN, Context, Decimal, localcontext
from fractions import Fraction
from functools import cache
from hashlib import blake2b
from itertools import product
from math import isqrt, lcm
from typing import ClassVar, Self

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import blocks as blk

LAW = 15
RULESET = 0x434D000E
DOMAIN = b"st-chem-v14"
N = 2
MASS = (*b.MASS, 14339)
KINDS = ((0, 1, 3), (1, 2, 4), (3, 4, 5))
PARAM = (
    *b.PARAM,
    ("3.598039", "1.03621", "3282.27", 135, 185),
    ("6.624661", "1.15077", "1904.204", 150, 200),
    ("9.905180", "1.097685", "2358.57", 145, 200),
)

F = 1 << 40
Q = b.Q
KindRow = tuple[int, int, int, int]
Species = tuple[int, ...]


@cache
def table(kind: int) -> tuple[KindRow, ...]:
    """Immutable Q40 knots (energy and derivative per knot) outside the state."""
    if type(kind) is not int or not 0 <= kind < len(PARAM):
        raise ValueError("pair kind")
    i, j = next((i, j) for i in range(3) for j in range(i, 3) if KINDS[i][j] == kind)
    return _knots(PARAM[kind], i, j)


def _knots(params: tuple[str, str, str, int, int], i: int, j: int) -> tuple[KindRow, ...]:
    """Common law 15 and 18 fixed-point Morse construction."""
    d, r, nu, low, high = params
    with localcontext(
        Context(prec=70, rounding=ROUND_HALF_EVEN, Emin=-999999, Emax=999999, clamp=0, capitals=1, flags=[], traps=[])
    ):
        de, re = Decimal(d), Decimal(r)
        mass = tuple(Decimal(v) for v in ("1.00794", "15.9994", "14.003074", "12"))
        mu = mass[i] * mass[j] / (mass[i] + mass[j])
        a = (
            2
            * Decimal("3.14159265358979323846264338327950288")
            * Decimal("2.99792458")
            * Decimal(nu)
            * (mu * Decimal("1.66053906660e-27") / (2 * de * Decimal("1.602176634e-19"))).sqrt()
        )
        rows: list[KindRow] = []
        for k in range(2 * high + 1):
            g = (-a * (Decimal(k) / 200 - re)).exp()
            t = max(Decimal(0), Decimal(k - 2 * low) / (2 * (high - low)))
            w = 1 - t**3 * (10 - 15 * t + 6 * t * t)
            dw = -30 * t * t * (1 - t) ** 2 / (2 * (high - low))
            rep, att = de * g * g, 2 * de * g
            v, dv, u, du = (
                int((x * F).to_integral_value())
                for x in (w * rep, (dw - a * w / 100) * rep, w * att, (dw - a * w / 200) * att)
            )
            rows.append((v, dv, u, du))
        return tuple(rows)


def _cubic(x: int, u: int, y: int, v: int, t: int) -> tuple[int, int]:
    c = 2 * (x - y) + u + v
    d = 3 * (y - x) - 2 * u - v
    value = x + ((u + ((d + c * t // Q) * t // Q)) * t // Q)
    slope = u + ((2 * d + 3 * c * t // Q) * t // Q)
    return max(0, value), 200 * slope


def radial(kind: int, r: int) -> KindRow:
    """r in Q32 Å. Return repulsion, attraction, dR/dr and dA/dr in Q40."""
    k, t = divmod(200 * r, Q)
    if r < 0:
        raise ValueError("distance")
    if k >= 2 * PARAM[kind][4]:
        return 0, 0, 0, 0
    v, dv, a, da = table(kind)[k]
    z, dz, h, dh = table(kind)[k + 1]
    rep, dr = _cubic(v, dv, z, dz, t)
    att, df = _cubic(a, da, h, dh, t)
    return rep, att, dr, df


def _evaluate(sp: Species, edges: dict[b.Edge, b.Vector], owners: set[int]) -> b.Evaluation:
    # One site can participate in several edges. Normalize each attraction
    # over the union of BOTH endpoint stars. Differentiate every affected share.
    rows: dict[b.Edge, KindRow] = {}
    stars: list[set[b.Edge]] = [set() for _ in sp]
    for e, d in edges.items():
        i, j = e
        rows[e] = radial(KINDS[sp[i]][sp[j]], isqrt(b.dot(d, d)))
        stars[i].add(e)
        stars[j].add(e)
    adj = {e: stars[e[0]] | stars[e[1]] for e in rows}
    norm2 = {e: sum(rows[h][1] ** 2 for h in adj[e]) for e in rows}
    norms = {e: isqrt(z) for e, z in norm2.items()}
    kicks = [[0, 0, 0] for _ in sp]
    links: list[b.Edge] = []
    energy = 0
    for e, (rep, a, dr, da) in rows.items():
        i, j = e
        if i not in owners and j not in owners:
            continue
        d = edges[e]
        sq = b.dot(d, d)
        r = isqrt(sq)
        s = norms[e]
        if i in owners:
            energy += rep - (b.nearest(a * a, s) if s else 0)
            lo = PARAM[KINDS[sp[i]][sp[j]]][3]
            if 2 * a > s and 10000 * sq < (lo * Q) ** 2:
                links.append(e)
        if not r:
            continue
        factor = 0
        if a:
            factor = b.nearest(a * F, s)
            if any(norm2[h] != norm2[e] for h in adj[e]):
                # d/dA_e sum_h A_h^2 / S_h. For equal norms the second
                # part reduces to A_e/S_e exactly before quantization.
                factor = 2 * factor - sum(b.nearest(F * a * rows[h][1] ** 2, norms[h] * norm2[h]) for h in adj[e])
        slope = dr - b.nearest(da * factor, F)
        for k, component in enumerate(d):
            z = b.nearest(-slope * component, r << 12)
            kicks[i][k] += z
            kicks[j][k] -= z
    return b.Evaluation(energy << 19, tuple(sub.vector(*v) for v in kicks), tuple(sorted(links)))


def _local(
    sp: Species, x: sub.Vecs, box: int,
    evaluate: Callable[[Species, dict[b.Edge, b.Vector], set[int]], b.Evaluation] | None = None,
    cutoff: int = 2 * Q + 1,
) -> b.Evaluation:
    if evaluate is None:
        evaluate = _evaluate
    # Three edges of support from a kick owner. At width >= 7 Å all
    # contributions are local even across periodic seams.
    n = box // (7 * Q)
    if n <= 3:
        return evaluate(sp, b.neighbours(box, x, cutoff), set(range(len(sp))))
    cells: dict[b.Vector, list[int]] = {}
    for i, xyz in enumerate(x):
        key = sub.vector(*(a * n // box for a in xyz))
        cells.setdefault(key, []).append(i)
    energy = 0
    kicks = [b.ZERO] * len(sp)
    links: list[b.Edge] = []
    for cell, home in cells.items():
        keys = product(*[[(a + k) % n for k in (-1, 0, 1)] for a in cell])
        ids = sorted(i for key in keys for i in cells.get(sub.vector(*key), []))
        own = set(home)
        owners = {i for i, site in enumerate(ids) if site in own}
        edges = b.neighbours(box, tuple(x[i] for i in ids), cutoff)
        f = evaluate(tuple(sp[i] for i in ids), edges, owners)
        energy += f.potential
        for i in owners:
            kicks[ids[i]] = f.kick[i]
        links.extend((ids[i], ids[j]) for i, j in f.bonds)
    return b.Evaluation(energy, tuple(kicks), tuple(sorted(links)))


def _drift(p: sub.Vecs, sp: Species, MASS: tuple[int, ...] = MASS) -> sub.Vecs:
    delta = tuple(sub.vector(*(b.nearest(v, 128 * MASS[e]) for v in row)) for row, e in zip(p, sp, strict=True))
    if any(b.dot(d, d) > Q * Q for d in delta):
        raise ValueError("excess drift")
    return delta


@dataclass(frozen=True, slots=True)
class Frame:
    """Ordered atom identities, Q32 coordinates and staggered R at one fine tick."""

    box: int
    species: Species
    x: sub.Vecs
    p: sub.Vecs
    tick: int = 0
    masses: ClassVar[tuple[int, ...]] = MASS
    identity: ClassVar[tuple[bytes, int, int]] = (DOMAIN, RULESET, LAW)

    def __post_init__(self) -> None:
        if type(self.box) is not int or not 7 * Q <= self.box < 2**63 or self.box % 2:
            raise ValueError("box")
        if type(self.tick) is not int or not 0 <= self.tick < 2**64:
            raise ValueError("tick")
        if type(self.species) is not tuple or any(type(e) is not int or not 0 <= e < len(self.masses) for e in self.species):
            raise ValueError("element")
        for rows, lo, hi in ((self.x, 0, self.box), (self.p, -(2**63), 2**63)):
            if type(rows) is not tuple or len(rows) != len(self.species):
                raise ValueError("shape")
            for row in rows:
                if type(row) is not tuple or len(row) != 3 or any(type(v) is not int or not lo <= v < hi for v in row):
                    raise ValueError("coordinate")

    def root(self) -> str:
        domain, ruleset, law = self.identity
        h = blake2b(digest_size=32, person=domain)
        for v in (ruleset, law, self.box, self.tick, len(self.species)):
            h.update(v.to_bytes(8, "little"))
        h.update(bytes(self.species))
        for rows in (self.x, self.p):
            for row in rows:
                for v in row:
                    h.update(v.to_bytes(8, "little", signed=True))
        return h.hexdigest()

    def momentum(self) -> b.Vector:
        return sub.vector(*(sum(row[k] for row in self.p) for k in range(3)))

    def forces(self) -> b.Evaluation:
        return _local(self.species, self.x, self.box)

    def energy(self) -> Fraction:
        f = self.forces()
        after = b.plus(self.p, sub.scale(f.kick, 2))
        return Fraction(f.potential, b.U) + sum(
            Fraction(b.dot(u, v), 1024 * b.U * self.masses[e]) for e, u, v in zip(self.species, self.p, after, strict=True)
        )

    def step(self) -> Self:
        p = b.plus(self.p, sub.scale(self.forces().kick, 2))
        x = sub.wrap(self.x, _drift(p, self.species, self.masses), self.box, 1)
        return type(self)(self.box, self.species, x, p, self.tick + 1)

    def undo(self) -> Self:
        x = sub.wrap(self.x, _drift(self.p, self.species, self.masses), self.box, -1)
        kick = type(self)(self.box, self.species, x, self.p, self.tick - 1).forces().kick
        return type(self)(self.box, self.species, x, b.plus(self.p, sub.scale(kick, 2), -1), self.tick - 1)


def forces(frame: Frame) -> b.Evaluation:
    if type(frame) is not Frame:
        raise ValueError("law 15 frame")
    return frame.forces()


def apply_block(frame: Frame, ticks: int, reference: Fraction | int, band: Fraction | int) -> Frame:
    """All-or-nothing replay. Audit both endpoints and every internal fine step."""
    if type(frame) is not Frame or type(ticks) is not int or not 0 <= ticks < 2**64 - frame.tick:
        raise ValueError("frame or block length")
    if type(reference) not in (int, Fraction) or type(band) not in (int, Fraction) or band < 0:
        raise ValueError("energy policy")
    p = frame.momentum()
    for t in range(ticks + 1):
        if frame.momentum() != p or abs(frame.energy() - reference) > band:
            raise ValueError("conservation")
        if t < ticks:
            frame = frame.step()
    return frame


DEN = 1024 * b.U * lcm(*MASS)


def _numerator(frame: Frame) -> int:
    e = frame.energy() * DEN
    if e.denominator != 1:
        raise ArithmeticError("law 15 denominator")
    return e.numerator


@dataclass(frozen=True, slots=True)
class Boundary:
    frame: Frame
    reference: int
    band: Fraction

    def __post_init__(self) -> None:
        if type(self.frame) is not Frame or self.frame.tick % blk.N or type(self.reference) is not int:
            raise ValueError("law 15 boundary")
        if type(self.band) is not Fraction:
            raise ValueError("exact band")
        blk._band(self.band)

    @property
    def height(self) -> int:
        return self.frame.tick // blk.N

    def root(self) -> str:
        h = blake2b(b"state" + bytes.fromhex(self.frame.root()), person=DOMAIN, digest_size=32)
        for v in (self.reference, self.band.numerator, self.band.denominator):
            h.update(blk._integer(v))
        return h.hexdigest()


@dataclass(frozen=True, slots=True)
class NitrogenReceipt:
    state: Boundary
    parent: str
    energies: tuple[int, ...]
    domain: ClassVar[bytes] = DOMAIN
    ruleset: ClassVar[int] = RULESET

    @property
    def counts(self) -> tuple[int, ...]:
        return (blk.N,) * len(self.state.frame.x)

    def root(self) -> str:
        if type(self.state) is not Boundary or type(self.parent) is not str or len(self.parent) != 64:
            raise ValueError("law 15 receipt")
        if any(c not in "0123456789abcdef" for c in self.parent):
            raise ValueError("parent")
        if (
            type(self.energies) is not tuple
            or len(self.energies) != blk.N + 1
            or any(type(v) is not int for v in self.energies)
        ):
            raise ValueError("energy vector")
        h = blake2b(
            b"receipt" + bytes.fromhex(self.parent) + bytes.fromhex(self.state.root()), person=DOMAIN, digest_size=32
        )
        h.update(bytes(self.counts))
        for v in self.energies:
            h.update(blk._integer(v))
        return h.hexdigest()


@dataclass(frozen=True, slots=True)
class ZeldovichLaw:
    ID = LAW
    RULESET = RULESET
    DOMAIN = DOMAIN
    State = Boundary
    Receipt = NitrogenReceipt
    N = blk.N
    DEN = DEN
    forces = staticmethod(forces)

    @staticmethod
    def potential(species: Species, edges: dict[b.Edge, b.Vector]) -> int:
        return _evaluate(species, edges, set(range(len(species)))).potential

    def genesis(self, frame: Frame, band: int | Fraction) -> Boundary:
        """Input is already staggered on the fine clock, as in sample_air."""
        if type(frame) is not Frame or frame.tick:
            raise ValueError("fine genesis")
        return Boundary(frame, _numerator(frame), blk._band(band))

    def start(self, original: Frame, band: int | Fraction) -> Boundary:
        """Input P is in original coarse half-step units, following blocks.start."""
        if type(original) is not Frame or original.tick:
            raise ValueError("coarse genesis")
        p = b.plus(sub.scale(original.p, 2 * self.N), sub.scale(original.forces().kick, self.N - 1))
        return self.genesis(Frame(original.box, original.species, original.x, p), band)

    def audit_block(self, state: Boundary) -> NitrogenReceipt:
        if type(state) is not Boundary:
            raise ValueError("law 15 state")
        frame = state.frame
        values: list[int] = []
        for i in range(self.N + 1):
            if i:
                frame = frame.step()
            value = _numerator(frame)
            if not i and not frame.tick and value != state.reference:
                raise ValueError("genesis energy")
            if (
                abs(value - state.reference) * state.band.denominator > self.DEN * state.band.numerator
                or frame.momentum() != state.frame.momentum()
            ):
                raise ValueError("law 15 conservation")
            values.append(value)
        child = Boundary(frame, state.reference, state.band)
        return NitrogenReceipt(child, state.root(), tuple(values))

    def apply_block(self, state: Boundary) -> Boundary:
        return self.audit_block(state).state

    def verify(self, state: Boundary, receipt: NitrogenReceipt) -> Boundary:
        if type(receipt) is not NitrogenReceipt or type(state) is not Boundary:
            raise ValueError("law 15 receipt")
        receipt.root()
        if state.root() != receipt.parent or receipt != self.audit_block(state):
            raise ValueError("replay mismatch")
        return receipt.state

    def undo(self, receipt: NitrogenReceipt) -> Boundary:
        if type(receipt) is not NitrogenReceipt:
            raise ValueError("law 15 receipt")
        receipt.root()
        child = receipt.state
        frame = child.frame
        for _ in range(self.N):
            frame = frame.undo()
        parent = Boundary(frame, child.reference, child.band)
        self.verify(parent, receipt)
        return parent


ZELDOVICH = ZeldovichLaw()


# RM-24b. An entrance rule for the isolated launch, not a PES refit.
ENTRY_DOMAIN = b"st-chem-v15"
ENTRY_RULESET = 0x434D000F
ENTRY_ID = 16
# San Vicente Veliz et al. 10.1039/C9CP06085E, Table 1, TS1.
# N-to-O2-center squared distances in A^2 and relative barriers in eV.
_KCAL_MOL = Fraction(4184) / (Fraction("6.02214076e23") * Fraction("1.602176634e-19"))
DOUBLE = Fraction("4.581790183"), Fraction("8.07") * _KCAL_MOL
QUARTET = Fraction("4.050136504"), Fraction("15.01") * _KCAL_MOL
NOO = (N, b.O, b.O)
ONN = (b.O, N, N)


def _entrance(frame: Frame) -> tuple[Fraction, Fraction]:
    """Launch E and b squared. Ordered, isolated, inward triad with zero total momentum."""
    if type(frame) is not Frame or frame.tick or frame.box < 14 * Q or frame.species not in (NOO, ONN):
        raise ValueError("entry preparation")
    # Require the whole prepared encounter in the incoming site's 27-cell halo.
    cells = frame.box // (7 * Q)
    origin = frame.x[0]

    def displacement(point: b.Vector) -> b.Vector:
        diff: list[int] = []
        for u, v in zip(origin, point, strict=True):
            offset = (u * cells // frame.box - v * cells // frame.box) % cells
            if offset not in (0, 1, cells - 1):
                raise ValueError("nonlocal launch")
            diff.append((u - v + frame.box // 2) % frame.box - frame.box // 2)
        return sub.vector(*diff)

    x, y = displacement(frame.x[1]), displacement(frame.x[2])
    d = sub.vector(*(u + v for u, v in zip(x, y, strict=True)))
    r = sub.vector(*(u - v for u, v in zip(x, y, strict=True)))
    p = frame.p[0]
    size, psq, dot = b.dot(d, d), b.dot(p, p), b.dot(d, p)
    a, z, _ = frame.species
    inner = PARAM[KINDS[z][z]][3]
    if (
        not (6 * Q - 4) ** 2 <= size <= (6 * Q + 4) ** 2
        or not 0 < 10000 * b.dot(r, r) < (inner * Q) ** 2
        or min(b.dot(x, x), b.dot(y, y)) <= (2 * Q) ** 2
        or frame.momentum() != b.ZERO
        or dot >= 0
    ):
        raise ValueError("entry geometry or momentum")
    m, n = MASS[a], MASS[z]
    energy = Fraction(psq * (m + 2 * n), 1024 * b.U * m * 2 * n)
    impact_sq = Fraction(size * psq - dot * dot, 4 * Q * Q * psq)
    return energy, impact_sq


def _opens(energy: Fraction, impact_sq: Fraction, saddle: tuple[Fraction, Fraction]) -> bool:
    radius_sq, barrier = saddle
    return energy * (radius_sq - impact_sq) >= barrier * radius_sq


def channels(frame: Frame) -> tuple[int, ...]:
    """Admitted multiplicities. Two labels may share one physical path."""
    e, b2 = _entrance(frame)
    if frame.species == ONN:
        return (3,)
    return tuple(s for s, ts in ((2, DOUBLE), (4, QUARTET)) if _opens(e, b2, ts))


# RM-26. The launch validator above remains specific to isolated preparations.
# A box crossing has finite overshoot, a moving COM and permanent site IDs.
_TRIPLETS = {2500: 8616258095683, 3000: 8677483978624}


def surface_bins(species: Species, temperature: int) -> tuple[int, int, int]:
    """Denominator, end of first bin, end of reactive bins."""
    if type(temperature) is not int or temperature not in _TRIPLETS:
        raise ValueError("air temperature")
    if species == ONN:
        return _TRIPLETS[temperature], 3 * 10**12, 3 * 10**12
    if species == NOO:
        return 12, 2, 6
    raise ValueError("air channel")


def surface_label(species: Species, temperature: int, word: int) -> int | None:
    """Zero is an inactive surface. None requires another uniform u128 word."""
    if type(word) is not int or not 0 <= word < 1 << 128:
        raise ValueError("surface word")
    n, first, stop = surface_bins(species, temperature)
    if word >= (1 << 128) - (1 << 128) % n:
        return None
    r = word % n
    if r < first:
        return 3 if species == ONN else 2
    return 4 if r < stop else 0


def crossing_draw(
    seed: int, tick: int, ids: tuple[int, int, int], species: Species, temperature: int
) -> tuple[int, int]:
    """One mark per crossing. The block records this mark and its retry counter."""
    if type(ids) is not tuple or len(ids) != 3 or len(set(ids)) != 3 or ids[1] >= ids[2]:
        raise ValueError("ordered triad")
    fields = (seed, tick, *ids, temperature)
    if any(type(x) is not int or not 0 <= x < 2**64 for x in fields):
        raise ValueError("crossing address")
    msg = b"".join(x.to_bytes(8, "little") for x in fields[1:]) + bytes(species)
    for attempt in range(1 << 64):
        h = blake2b(
            msg + attempt.to_bytes(8, "little"), key=seed.to_bytes(8, "little"), person=b"st-rm26-sheet", digest_size=16
        )
        label = surface_label(species, temperature, int.from_bytes(h.digest(), "little"))
        if label is not None:
            return label, attempt
    raise ArithmeticError("surface counter exhausted")


def moving_entry(species: Species, d: b.Vector, p: sub.Vecs) -> tuple[Fraction, Fraction, tuple[int, ...]]:
    """Twice displacement to midpoint and three lab R vectors at the first inward crossing."""
    if (
        species not in (ONN, NOO)
        or len(p) != 3
        or any(len(row) != 3 or any(type(x) is not int for x in row) for row in (d, *p))
    ):
        raise ValueError("moving triad")
    m, n = MASS[species[0]], MASS[species[1]]
    total = m + 2 * n
    # total times the COM-frame incident momentum. No floating boost or rounding.
    rel = sub.vector(*(2 * n * x - m * (y + z) for x, y, z in zip(*p, strict=True)))
    psq, dot, size = b.dot(rel, rel), b.dot(d, rel), b.dot(d, d)
    if not psq or not 0 < size <= (6 * Q + 4) ** 2:
        raise ValueError("crossing geometry")
    energy = Fraction(psq, 1024 * b.U * m * 2 * n * total)
    impact = Fraction(size * psq - dot * dot, 4 * Q * Q * psq)
    opened = (3,) if species == ONN else tuple(s for s, ts in ((2, DOUBLE), (4, QUARTET)) if _opens(energy, impact, ts))
    return energy, impact, opened


@dataclass(frozen=True, slots=True)
class EntryState:
    boundary: Boundary
    sheet: int
    admitted: bool

    def __post_init__(self) -> None:
        if type(self.boundary) is not Boundary or type(self.sheet) is not int or type(self.admitted) is not bool:
            raise ValueError("entry fields")
        f = self.boundary.frame
        if (f.species, self.sheet) not in ((ONN, 3), (NOO, 2), (NOO, 4)):
            raise ValueError("entry sheet")
        if not f.tick:
            if self.admitted != (self.sheet in channels(f)) or self.boundary.reference != _numerator(f):
                raise ValueError("entry decision")
        elif not self.admitted:
            raise ValueError("closed branch")

    @property
    def height(self) -> int:
        return self.boundary.height

    def root(self) -> str:
        h = blake2b(b"state", person=ENTRY_DOMAIN, digest_size=32)
        h.update(ENTRY_RULESET.to_bytes(8, "little") + bytes([ENTRY_ID, self.sheet, self.admitted]))
        h.update(bytes.fromhex(self.boundary.root()))
        return h.hexdigest()


@dataclass(frozen=True, slots=True)
class EntryReceipt:
    inner: NitrogenReceipt
    sheet: int
    parent: str
    ruleset: ClassVar[int] = ENTRY_RULESET
    domain: ClassVar[bytes] = ENTRY_DOMAIN

    @property
    def state(self) -> EntryState:
        return EntryState(self.inner.state, self.sheet, True)

    def root(self) -> str:
        if type(self.inner) is not NitrogenReceipt or type(self.parent) is not str or len(self.parent) != 64:
            raise ValueError("entry receipt")
        if any(c not in "0123456789abcdef" for c in self.parent):
            raise ValueError("entry parent")
        h = blake2b(b"receipt" + bytes.fromhex(self.parent), person=self.domain, digest_size=32)
        h.update(bytes.fromhex(self.state.root()) + bytes.fromhex(self.inner.root()))
        return h.hexdigest()


@dataclass(frozen=True, slots=True)
class ZeldovichEntryLaw:
    """Closed branches end at admission. All admitted dynamics delegate to law 15."""

    ID = ENTRY_ID
    RULESET = ENTRY_RULESET
    DOMAIN = ENTRY_DOMAIN
    State = EntryState
    Receipt = EntryReceipt
    N = blk.N
    DEN = DEN
    channels = staticmethod(channels)
    forces = staticmethod(forces)
    potential = staticmethod(ZELDOVICH.potential)

    def genesis(self, frame: Frame, band: int | Fraction, sheet: int) -> EntryState:
        opened = channels(frame)
        return EntryState(ZELDOVICH.genesis(frame, band), sheet, sheet in opened)

    def audit_block(self, state: EntryState) -> EntryReceipt:
        if type(state) is not EntryState or not state.admitted:
            raise ValueError("closed or invalid entrance")
        return EntryReceipt(ZELDOVICH.audit_block(state.boundary), state.sheet, state.root())

    def apply_block(self, state: EntryState) -> EntryState:
        return self.audit_block(state).state

    def verify(self, state: EntryState, receipt: EntryReceipt) -> EntryState:
        if type(receipt) is not EntryReceipt or type(state) is not EntryState:
            raise ValueError("entry types")
        receipt.root()
        if receipt.parent != state.root() or receipt != self.audit_block(state):
            raise ValueError("entry mismatch")
        return receipt.state

    def undo(self, receipt: EntryReceipt) -> EntryState:
        if type(receipt) is not EntryReceipt:
            raise ValueError("entry receipt")
        receipt.root()
        parent = EntryState(ZELDOVICH.undo(receipt.inner), receipt.sheet, True)
        if parent.root() != receipt.parent:
            raise ValueError("entry parent")
        return parent


ZELDOVICH_ENTRY = ZeldovichEntryLaw()
