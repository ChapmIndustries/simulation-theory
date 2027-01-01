"""Law 22. One local atom–diatom encounter with a persistent electronic mark.

The three site identities are ordered at preparation. The mark is shared
by these sites for the entire encounter, including after partner exchange.
See runs/2026-12-31_rm34_REGISTRATION.md §Law 22 for the surface convention.
Section references below point to docs/contracts/CONTRACT_ZeldovichSurfaces_v0.1.md.
§Commitment bytes specifies the identifiers, field widths and byte order.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from fractions import Fraction
from functools import cache, lru_cache, partial
from hashlib import blake2b
from math import isqrt, lcm
from typing import ClassVar, Self

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import carbon, nitrogen as air, zeldovich_saddle as saddle

LAW, RULESET, DOMAIN = 22, 0x434D0015, b"st-chem-v21"
OON, NNO = air.NOO[::-1], air.ONN[::-1]
# §Local preparation and electronic mark, first table. These are the frozen
# RM-30 O and NO partitions separately rounded at 10^-12. The tag 0 leaves
# spin-orbit components unresolved. Keep integer entries for exact bin widths.
_PARTITIONS = {
    0: (9 * 10**12, 4 * 10**12),
    2000: (8526377907704, 3830514693449),
    2500: (8616258095683, 3863221875907),
    3000: (8677483978624, 3885350692244),
}


def _channel(sp: air.Species) -> None:
    if type(sp) is not tuple or any(type(s) is not int for s in sp) or sp not in (air.NOO, OON, air.ONN, NNO):
        raise ValueError("ordered air channel")


def probabilities(species: air.Species, temperature: int) -> dict[int, Fraction]:
    """Connected multiplicities over the incident partition, plus the closed mass."""
    # Same section, second table. Keys 2, 3, 4 and 6 are spin multiplicities.
    # 0 is spectator mass. Table order also fixes rejection-sampling bins.
    _channel(species)
    if type(temperature) is not int or temperature not in _PARTITIONS:
        raise ValueError("preparation tag")
    o, no = (Fraction(x, 10**12) for x in _PARTITIONS[temperature])
    if species in (air.ONN, NNO):
        p = 3 / (o if species == air.ONN else 4 * no)
        return {3: p, 0: 1 - p}
    if species == air.NOO:
        return {2: Fraction(2, 12), 4: Fraction(4, 12), 6: Fraction(6, 12)}
    # Only one of the six orbital pairings connects. The other projections
    # are spectators (0), not a sextet on the NO + O asymptote.
    return {2: 2 / (o * no), 4: 4 / (o * no), 0: 1 - 6 / (o * no)}


@lru_cache(maxsize=16, typed=True)
def _bins(species: air.Species, temperature: int) -> tuple[int, tuple[tuple[int, int], ...]]:
    weights = probabilities(species, temperature)
    n = lcm(*(p.denominator for p in weights.values()))
    return n, tuple((sheet, int(p * n)) for sheet, p in weights.items())


def label(species: air.Species, temperature: int, word: int) -> int | None:
    """Exact bin widths for uniform u128 words. None requests a fresh word."""
    _channel(species)
    if type(word) is not int or not 0 <= word < 1 << 128:
        raise ValueError("u128")
    n, bins = _bins(species, temperature)
    if word >= (1 << 128) - (1 << 128) % n:
        return None
    r = word % n
    for sheet, width in bins:
        if r < width:
            return sheet
        r -= width
    raise ArithmeticError("empty electronic bin")


@lru_cache(maxsize=256, typed=True)
def _draw(species: air.Species, temperature: int, nonce: int) -> int:
    # §Local preparation and electronic mark specifies the u64 counter,
    # domain, 16-byte digest and unbiased u128 rejection rule in label().
    data = bytes(species) + temperature.to_bytes(2, "little") + nonce.to_bytes(8, "little")
    for attempt in range(1 << 64):
        h = blake2b(data + attempt.to_bytes(8, "little"), person=b"st-rm34-sheet", digest_size=16)
        sheet = label(species, temperature, int.from_bytes(h.digest(), "little"))
        if sheet is not None:
            return sheet
    raise ArithmeticError("surface counter exhausted")


def draw(species: air.Species, temperature: int, nonce: int) -> int:
    """Use the local encounter address, independent of velocities and direction of time."""
    _channel(species)
    if type(temperature) is not int or temperature not in _PARTITIONS:
        raise ValueError("preparation tag")
    if type(nonce) is not int or not 0 <= nonce < 1 << 64:
        raise ValueError("encounter nonce")
    return _draw(species, temperature, nonce)


@cache
def height(sheet: int) -> int:
    """Q40 amplitude, anchored to Table 1 TS1, DOI 10.1039/C9CP06085E."""
    # §Anchored doublet and quartet. Triplet uses bare law 15. For 2/4,
    # anchor at NO = 7Q/4 with OO rounded to an even number of Q32 units.
    if sheet == 3:
        return 0
    target = {2: air.DOUBLE[1], 4: air.QUARTET[1]}[sheet]
    s = 2 * round(Fraction(air.PARAM[2][1]) * b.Q / 2)
    oo = {(1, 2): (-s, 0, 0)}
    linear = {(0, 1): (-7 * b.Q // 4, 0, 0), **oo}
    bare = air.ZELDOVICH.potential(air.NOO, linear) - air.ZELDOVICH.potential(air.NOO, oo)
    return round(air.F * (target - Fraction(bare, b.U)))


def _closed(sp: air.Species, edges: dict[b.Edge, b.Vector], owners: set[int]) -> b.Evaluation:
    # §Saturation and impulses. Closed 0 and 6 retain the target pair.
    # Q40 to Q28 kicks divides by 2^12, Q40 to Q59 energy shifts by 19.
    # A local species tag on site 0 survives halo reindexing. Only the
    # original diatom has an attractive term. Its norm ignores cross edges.
    keep = {e: d for e, d in edges.items() if sp[e[0]] < 3 and sp[e[1]] < 3}
    base = air._evaluate(tuple(s % 3 for s in sp), keep, owners)
    kicks = [list(row) for row in base.kick]
    v = 0
    for (i, j), d in edges.items():
        if (i, j) in keep:
            continue
        r = isqrt(b.dot(d, d))
        rep, _, dr, _ = air.radial(air.KINDS[sp[i] % 3][sp[j] % 3], r)
        if i in owners:
            v += rep
        if r:
            for k, x in enumerate(d):
                z = b.nearest(-dr * x, r << 12)
                kicks[i][k] += z
                kicks[j][k] -= z
    return b.Evaluation(base.potential + (v << 19), tuple(sub.vector(*p) for p in kicks), base.bonds)


def _tag(sp: air.Species) -> air.Species:
    # Three species codes (H, O, N). Offset the projectile by the alphabet
    # size so _closed can recover it after reindexing. This is not a sheet.
    return (sp[0] + 3, *sp[1:])


@dataclass(frozen=True, slots=True, kw_only=True)
class Frame(carbon.Frame):
    nonce: int
    temperature: int
    sheet: int
    masses: ClassVar[tuple[int, ...]] = air.MASS
    identity: ClassVar[tuple[bytes, int, int]] = (DOMAIN, RULESET, LAW)

    def __post_init__(self) -> None:
        air.Frame.__post_init__(self)
        if type(self.sheet) is not int or self.sheet != draw(self.species, self.temperature, self.nonce):
            raise ValueError("electronic mark")

    def root(self) -> str:
        h = blake2b(b"encounter" + bytes.fromhex(air.Frame.root(self)), person=DOMAIN, digest_size=32)
        h.update(self.nonce.to_bytes(8, "little"))
        h.update(self.temperature.to_bytes(2, "little"))
        h.update(bytes([self.sheet]))
        return h.hexdigest()

    def forces(self) -> b.Evaluation:
        if self.sheet in (0, 6):
            return air._local(_tag(self.species), self.x, self.box, _closed)
        if self.sheet == 3:
            return air._local(self.species, self.x, self.box)
        return air._local(self.species, self.x, self.box, partial(saddle._evaluate, height=height(self.sheet)))

    def step(self) -> Self:
        p = b.plus(self.p, sub.scale(self.forces().kick, 2))
        x = sub.wrap(self.x, air._drift(p, self.species), self.box, 1)
        return replace(self, x=x, p=p, tick=self.tick + 1)

    def undo(self) -> Self:
        x = sub.wrap(self.x, air._drift(self.p, self.species), self.box, -1)
        before = replace(self, x=x, tick=self.tick - 1)
        return replace(before, p=b.plus(self.p, sub.scale(before.forces().kick, 2), -1))

    def flip(self) -> Self:
        return replace(self, p=sub.scale(b.plus(self.p, sub.scale(self.forces().kick, 2)), -1))


def prepare(f: air.Frame, temperature: int, nonce: int) -> Frame:
    """Attach once at a local launch. The caller supplies staggered momentum."""
    if type(f) is not air.Frame or f.tick:
        raise ValueError("unmarked launch")
    sheet = draw(f.species, temperature, nonce)
    # §Local preparation and electronic mark. Inclusive launch sphere only.
    # §Local graph and ownership specifies the separate 7Q cell-width bound.
    for point in f.x[1:]:
        d = sub.vector(*(min(abs(a - c), f.box - abs(a - c)) for a, c in zip(point, f.x[0], strict=True)))
        if b.dot(d, d) > (7 * b.Q)**2:
            raise ValueError("nonlocal preparation")
    return Frame(f.box, f.species, f.x, f.p, nonce=nonce, temperature=temperature, sheet=sheet)


@dataclass(frozen=True, slots=True)
class Boundary(carbon.Boundary):
    frame_type: ClassVar[type[carbon.Frame]] = Frame


@dataclass(frozen=True, slots=True)
class Receipt(carbon.CarbonReceipt):
    domain: ClassVar[bytes] = DOMAIN
    ruleset: ClassVar[int] = RULESET
    boundary_type: ClassVar[type[carbon.Boundary]] = Boundary


@dataclass(frozen=True, slots=True)
class SurfaceLaw(carbon.CarbonLaw):
    ID = LAW
    RULESET = RULESET
    DOMAIN = DOMAIN
    State: ClassVar[type[carbon.Boundary]] = Boundary
    Receipt: ClassVar[type[carbon.CarbonReceipt]] = Receipt
    FrameType: ClassVar[type[carbon.Frame]] = Frame

    @staticmethod
    def potential(species: air.Species, edges: dict[b.Edge, b.Vector], *, sheet: int | None = None) -> int:
        if type(sheet) is not int or sheet not in probabilities(species, 0):
            raise ValueError("specify an allowed sheet")
        owners = {0, 1, 2}
        if sheet in (0, 6):
            return _closed(_tag(species), edges, owners).potential
        return saddle._evaluate(species, edges, owners, height(sheet)).potential

    def start(self, original: carbon.Frame, band: int | Fraction) -> carbon.Boundary:
        if type(original) is not Frame or original.tick:
            raise ValueError("coarse genesis")
        p = b.plus(sub.scale(original.p, 2 * self.N), sub.scale(original.forces().kick, self.N - 1))
        return self.genesis(replace(original, p=p), band)


ZELDOVICH_SURFACES = SurfaceLaw()
