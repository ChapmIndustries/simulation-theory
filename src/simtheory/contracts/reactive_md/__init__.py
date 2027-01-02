"""ReactiveMD laws. BOND_ORDER uses the original integer array API.

SYNCHRONIZED, ADAPTIVE, PEROXIDE, ATCT, TRANSFER, TRANSFER_SADDLE, COUPLED and HO2OH_SADDLE share the same committed
boundary and integer accounting. They do not require NumPy. See blocks for
receipts, coordination for the wells and transfer for the barrier correction.
SPIN_WEIGHTED and SINGLET_CAPTURE add an isolated encounter record.

ReactiveMD v0.1.1. See docs/contracts/CONTRACT_ReactiveMD_v0.1.1.md.

Integer positions and staggered momenta. One switched Morse interaction per
edge. Extra coordination weakens attraction continuously. Kick and drift
are exactly invertible on accepted transitions. Energy is audited separately.
"""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass
from decimal import (
    ROUND_HALF_EVEN,
    Context,
    Decimal,
    DivisionByZero,
    InvalidOperation,
    Overflow,
    localcontext,
)
from fractions import Fraction
from functools import cache, lru_cache
from itertools import product
from typing import TYPE_CHECKING

from simtheory.contracts.reactive_md.blocks import (
    ADAPTIVE as ADAPTIVE,
    ATCT as ATCT,
    COUPLED as COUPLED,
    HO2OH_SADDLE as HO2OH_SADDLE,
    PEROXIDE as PEROXIDE,
    SYNCHRONIZED as SYNCHRONIZED,
    TRANSFER as TRANSFER,
    TRANSFER_SADDLE as TRANSFER_SADDLE,
)
from simtheory.contracts.reactive_md.carbon import CARBON as CARBON
from simtheory.contracts.reactive_md.hoco_path import HOCO_PATH as HOCO_PATH
from simtheory.contracts.reactive_md.hoco_escape import HOCO_ESCAPE as HOCO_ESCAPE
from simtheory.contracts.reactive_md.hoco_saddle import HOCO_SADDLE as HOCO_SADDLE
from simtheory.contracts.reactive_md.activated_oxidation import ACTIVATED_OXIDATION as ACTIVATED_OXIDATION
from simtheory.contracts.reactive_md.mixed import MIXED_CHEMISTRY as MIXED_CHEMISTRY
from simtheory.contracts.reactive_md.nitrogen_competition import NITROGEN_COMPETITION as NITROGEN_COMPETITION
from simtheory.contracts.reactive_md.screened_oxidation import SCREENED_OXIDATION as SCREENED_OXIDATION
from simtheory.contracts.reactive_md.valence import VALENCE_CHEMISTRY as VALENCE_CHEMISTRY
from simtheory.contracts.reactive_md.bond_order import BOND_ORDER_VALENCE as BOND_ORDER_VALENCE
from simtheory.contracts.reactive_md.abstraction import ABSTRACTION as ABSTRACTION
from simtheory.contracts.reactive_md.co_entry import CO_ENTRY as CO_ENTRY
from simtheory.contracts.reactive_md.valence_screen import VALENCE_SCREEN as VALENCE_SCREEN
from simtheory.contracts.reactive_md.nitrogen import ZELDOVICH as ZELDOVICH
from simtheory.contracts.reactive_md.nitrogen import ZELDOVICH_ENTRY as ZELDOVICH_ENTRY
from simtheory.contracts.reactive_md.spin import SINGLET_CAPTURE as SINGLET_CAPTURE
from simtheory.contracts.reactive_md.spin import SPIN_WEIGHTED as SPIN_WEIGHTED
from simtheory.contracts.reactive_md.zeldovich_saddle import ZELDOVICH_SADDLE as ZELDOVICH_SADDLE
from simtheory.contracts.reactive_md.zeldovich_surfaces import ZELDOVICH_SURFACES as ZELDOVICH_SURFACES

if TYPE_CHECKING:
    import numpy as np

RULESET_REACTIVE_MD_V01 = 0x434D0001
POS_BITS, ONE_BITS, TSHIFT = 20, 24, 10
S_SHIFT, IMPULSE_SHIFT, MASS_BITS, KE_SHIFT = 20, 27, 10, 36
ONE = 1 << ONE_BITS
UNIT = 1 << POS_BITS
INT64_GUARD = 1 << 62
TICK_MAX = (1 << 64) - 1
ELEMENTS = ("H", "O")
H, O = 0, 1
VALENCE = (1, 2)
SMOOTH = ONE // 4
BOND_STRENGTH = 22859298
COLUMNS = ("VR", "VA", "dVR", "dVA", "W", "dW")


def _context() -> Context:
    # Specify even the fields otherwise inherited from mutable DefaultContext.
    return Context(prec=40, rounding=ROUND_HALF_EVEN, Emin=-999999, Emax=999999,
                   clamp=0, capitals=1, flags=[], traps=[InvalidOperation, DivisionByZero, Overflow])


with localcontext(_context()):
    AMU_A2_FS2_IN_EV = Decimal("1.66053906660e-17") / Decimal("1.602176634e-19")
    DT_FS = float((AMU_A2_FS2_IN_EV / Decimal(1 << 14)).sqrt())
    MASS_AMU = (Decimal("1.00794"), Decimal("15.9994"))
    MASS_INT = tuple(int((m * (1 << MASS_BITS)).to_integral_value()) for m in MASS_AMU)


@dataclass(frozen=True)
class PairParams:
    """The final field is the authoritative derived width in inverse angstroms."""

    name: str
    De: Decimal
    re: Decimal
    we: Decimal
    mu: Decimal
    w_on: Decimal
    w_off: Decimal
    weight: int
    a: Decimal

    @property
    def f_on(self) -> Decimal:
        return self.w_on

    @property
    def f_off(self) -> Decimal:
        return self.w_off


with localcontext(_context()):
    _h_mass, _o_mass = MASS_AMU
    PAIRS = (
        PairParams("H-H", Decimal("4.7446"), Decimal("0.74144"), Decimal("4401.21"),
                   _h_mass / 2, Decimal("1.10"), Decimal("1.70"), 1,
                   Decimal("1.945044565699802395710257106106355133714")),
        PairParams("O-H", Decimal("4.621"), Decimal("0.96966"), Decimal("3737.76"),
                   _h_mass * _o_mass / (_h_mass + _o_mass), Decimal("1.30"), Decimal("1.80"), 1,
                   Decimal("2.295880844459319842215033256532971025106")),
        PairParams("O-O", Decimal("5.213"), Decimal("1.20752"), Decimal("1580.19"),
                   _o_mass / 2, Decimal("1.60"), Decimal("2.00"), 2,
                   Decimal("2.654344097940933611293905187126781041203")),
    )
    SIGMA_CUT = tuple(int(p.f_off**2 * UNIT) for p in PAIRS)
    SIGMA_ON = tuple(int(p.w_on**2 * UNIT) for p in PAIRS)
    R_CUT_MAX = max(float(p.f_off) for p in PAIRS)


def _checked(v: int, bound: int = INT64_GUARD) -> int:
    if not -bound < v < bound:
        raise OverflowError(f"{v} outside open guard ±{bound}")
    return v


def _guard(*arrays: np.ndarray, bound: int = INT64_GUARD) -> None:
    for a in arrays:
        if a.size and (int(a.min()) <= -bound or int(a.max()) >= bound):
            raise OverflowError("array outside open guard")


def _pieces(p: PairParams, r: Decimal) -> tuple[Decimal, Decimal, Decimal, Decimal]:
    span = p.w_off - p.w_on
    t = min(Decimal(1), max(Decimal(0), (r - p.w_on) / span))
    w = 1 - t**3 * (10 - 15*t + 6*t*t)
    wr = -30 * t*t * (1-t)**2 / span
    g = (-p.a * (r - p.re)).exp()
    return p.De*g*g, 2*p.De*g, w, wr


@cache
def _rows(ptype: int) -> tuple[tuple[int, ...], ...]:
    """Immutable, independently quantized columns including the guard row."""
    p = PAIRS[ptype]
    rows: list[tuple[int, ...]] = []
    with localcontext(_context()):
        for k in range(int(p.f_off**2 * (1 << TSHIFT)) + 2):
            r = (Decimal(k) / (1 << TSHIFT)).sqrt()
            rd = max(r, Decimal("0.1"))
            v, a, w, wr = _pieces(p, r)
            vd, ad, wd, slope = _pieces(p, rd) if rd != r else (v, a, w, wr)
            fields = (v*w, a*w, vd*(slope - 2*p.a*wd)/(2*rd),
                      ad*(slope - p.a*wd)/(2*rd), w, wr/(2*rd))
            row = tuple(_checked(int((v * ONE).to_integral_value())) for v in fields)
            # This bound proves every interpolation product fits, even before shifting.
            if any(abs(v) >= 1 << 50 for v in row):
                raise OverflowError("unsafe table interpolation")
            rows.append(row)
    return tuple(rows)


def pair_tables(ptype: int) -> dict[str, np.ndarray]:
    """Return independent column arrays so a caller cannot poison the force cache."""
    import numpy as np

    return dict(zip(COLUMNS, np.array(_rows(ptype), dtype=np.int64).T, strict=True))


def _lookup(kind: int, sigma: int) -> tuple[int, ...]:
    k, f = divmod(sigma, 1024)
    rows = _rows(kind)
    return tuple(a + (((b - a)*f) >> 10) for a, b in zip(rows[k], rows[k+1], strict=True))


def _order(x: int) -> tuple[int, int]:
    _checked(x)
    if x <= 0:
        return ONE, 0
    if x < SMOOTH:
        height, slope = x*x // (2*SMOOTH), x*ONE // SMOOTH
    else:
        height, slope = x - SMOOTH//2, ONE
    height = _checked(height * BOND_STRENGTH) >> ONE_BITS
    slope = slope * BOND_STRENGTH >> ONE_BITS
    y = ONE*ONE // (ONE + height)
    b = math.isqrt(y * ONE)
    cube = ((b*b >> ONE_BITS)*b) >> ONE_BITS
    return b, -((cube * slope) >> (ONE_BITS + 1))


def _h(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Vector interface for the scalar bond-order law."""
    import numpy as np

    if x.dtype.kind not in "iu":
        raise ValueError("integer coordination required")
    y = np.array([_order(int(v)) for v in x.flat], dtype=np.int64).reshape((*x.shape, 2))
    return y[..., 0], y[..., 1]


def _integer(v: object) -> int:
    import numpy as np

    if isinstance(v, (bool, np.bool_)) or not isinstance(v, (int, np.integer)):
        raise ValueError("integer required")
    return int(v)


def _input(values: np.ndarray, elements: bool = False) -> np.ndarray:
    import numpy as np

    # Mixed Python scalars must not first coerce to float or silently promote bools.
    a = np.asarray(values) if isinstance(values, np.ndarray) else np.asarray(values, dtype=object)
    if a.dtype.kind == "O":
        for v in a.flat:
            _integer(v)
    elif a.dtype.kind not in "iu":
        raise ValueError("integer array required")
    if elements:
        if a.ndim != 1 or (a.size and (int(a.min()) < H or int(a.max()) > O)):
            raise ValueError("invalid species")
    else:
        _guard(a)
    return a.astype(np.int8 if elements else np.int64, copy=True)


@dataclass
class Forces:
    impulse: np.ndarray
    potential: int
    pairs_i: np.ndarray
    pairs_j: np.ndarray
    sigma: np.ndarray
    bond_order: np.ndarray


@lru_cache(maxsize=32768)
def _near(x: int, y: int, z: int, n: int) -> tuple[int, ...]:
    """Deduplicate periodic aliases, including n=2. Visit each bin pair once."""
    here = (x*n + y)*n + z
    axes = [{(v+d) % n for d in (-1, 0, 1)} for v in (x, y, z)]
    return tuple(k for a, b, c in product(*axes) if (k := (a*n + b)*n + c) >= here)


Edge = tuple[int, int, int, int, int, int]


def _edges(box: int, species: list[int], xyz: list[list[int]]) -> list[Edge]:
    """Index geometry only. Each bin has edge at least 2 angstroms."""
    bins: dict[int, list[int]] = {}
    n = box // (2 * UNIT)
    for i, (x, y, z) in enumerate(xyz):
        key = (x*n//box*n + y*n//box)*n + z*n//box
        bins.setdefault(key, []).append(i)
    edges: list[Edge] = []
    half = box // 2
    limit = 2 * UNIT
    for key, home in bins.items():
        xy, cz = divmod(key, n)
        cx, cy = divmod(xy, n)
        for other in _near(cx, cy, cz, n):
            away = bins.get(other)
            if away is None:
                continue
            for a in home:
                for b in away:
                    if other == key and a >= b:
                        continue
                    i, j = (a, b) if a < b else (b, a)
                    x, y, z = xyz[i]
                    u, v, w = xyz[j]
                    # Avoid d+half even for very large uint64 boxes.
                    x, y, z = x-u, y-v, z-w
                    x = x-box if x >= half else x+box if x < -half else x
                    y = y-box if y >= half else y+box if y < -half else y
                    z = z-box if z >= half else z+box if z < -half else z
                    if abs(x) >= limit or abs(y) >= limit or abs(z) >= limit:
                        continue
                    sigma = (x*x + y*y + z*z) >> S_SHIFT
                    if sigma < SIGMA_CUT[species[i] + species[j]]:
                        edges.append((i, j, x, y, z, sigma))
    edges.sort()
    return edges


def _interactions(species: list[int], edges: list[Edge]) -> Forces:
    """Guard exact Python integers before reductions, shifts and conversion to arrays."""
    import numpy as np

    n = len(species)
    z = [0] * n
    data: list[tuple[int, ...]] = []
    for i, j, _, _, _, sigma in edges:
        kind = species[i] + species[j]
        v, a, dv, da, w, dw = _lookup(kind, sigma)
        units = PAIRS[kind].weight
        u = _checked(units*w)
        z[i] = _checked(z[i]+u)
        z[j] = _checked(z[j]+u)
        data.append((v, a, dv, da, u, _checked(units*dw)))

    lam = [0] * n
    energy = 0
    orders: list[int] = []
    partial: list[tuple[int, int, int, int]] = []
    for edge, (v, a, dv, da, u, dwz) in zip(edges, data, strict=True):
        i, j = edge[:2]
        bi, hi = _order(z[i]-u-species[i]*ONE)
        bj, hj = _order(z[j]-u-species[j]*ONE)
        order = (bi*bj) >> ONE_BITS
        orders.append(order)
        energy = _checked(energy + _checked(v - (_checked(order*a) >> ONE_BITS)))
        li = _checked((_checked(a*bj) >> ONE_BITS)*hi) >> ONE_BITS
        lj = _checked((_checked(a*bi) >> ONE_BITS)*hj) >> ONE_BITS
        lam[i] = _checked(lam[i]+li)
        lam[j] = _checked(lam[j]+lj)
        partial.append((li, lj, _checked(dv - (_checked(order*da) >> ONE_BITS)), dwz))

    impulses = [[0, 0, 0] for _ in range(n)]
    for edge, (li, lj, base, dwz) in zip(edges, partial, strict=True):
        i, j, x, y, zc, _ = edge
        cross = _checked(_checked(lam[i]-li) + _checked(lam[j]-lj))
        derivative = _checked(base - (_checked(dwz*cross) >> ONE_BITS), 1 << 40)
        # |component| < 2^21 and |derivative| < 2^40 prove |product| < 2^61.
        for axis, component in enumerate((x, y, zc)):
            kick = (component * derivative) >> IMPULSE_SHIFT
            impulses[i][axis] = _checked(impulses[i][axis] - kick)
            impulses[j][axis] = _checked(impulses[j][axis] + kick)

    ii, jj, sig = (np.array([e[k] for e in edges], dtype=np.int64) for k in (0, 1, 5))
    return Forces(np.array(impulses, dtype=np.int64).reshape(n, 3), energy,
                  ii, jj, sig, np.array(orders, dtype=np.int64))


@dataclass
class ChemState:
    """X(t) and P(t-1/2) in permanent atom order."""

    box: int
    species: np.ndarray
    X: np.ndarray
    P: np.ndarray
    tick: int = 0
    ruleset: int = RULESET_REACTIVE_MD_V01

    def __post_init__(self) -> None:
        self.box, self.tick, self.ruleset = map(_integer, (self.box, self.tick, self.ruleset))
        self.species = _input(self.species, elements=True)
        self.X, self.P = _input(self.X), _input(self.P)
        self.validate()

    @property
    def _mass(self) -> np.ndarray:
        import numpy as np

        # No writable hidden state affecting transitions or serialization.
        return np.array(MASS_INT, dtype=np.int64)[self.species, None]

    def validate(self) -> None:
        import numpy as np

        if type(self.ruleset) is not int or self.ruleset != RULESET_REACTIVE_MD_V01:
            raise ValueError("unknown ruleset")
        if type(self.box) is not int or self.box < 4*UNIT+2 or self.box % 2:
            raise ValueError("even box larger than twice the cut-off required")
        if type(self.tick) is not int or not 0 <= self.tick <= TICK_MAX or self.box > TICK_MAX:
            raise OverflowError("header outside uint64")
        if not all(type(a) is np.ndarray for a in (self.species, self.X, self.P)):
            raise ValueError("expected arrays")
        if self.species.ndim != 1 or self.species.dtype != np.int8:
            raise ValueError("species must be an int8 vector")
        n = len(self.species)
        if n and (self.species.min() < H or self.species.max() > O):
            raise ValueError("unknown element")
        if any(a.shape != (n, 3) or a.dtype != np.int64 for a in (self.X, self.P)):
            raise ValueError("X and P must be int64 triples")
        _guard(self.X, self.P)
        if n and (self.X.min() < 0 or int(self.X.max()) >= self.box):
            raise ValueError("position outside box")

    def copy(self) -> ChemState:
        self.validate()
        return ChemState(self.box, self.species, self.X, self.P, self.tick, self.ruleset)

    def state_root(self) -> bytes:
        self.validate()
        h = hashlib.blake2b(digest_size=32, person=b"st-chem-root")
        for v in (self.ruleset, self.box, self.tick, len(self.species)):
            h.update(v.to_bytes(8, "little"))
        h.update(self.species.tobytes())
        h.update(self.X.astype("<i8", copy=False).tobytes())
        h.update(self.P.astype("<i8", copy=False).tobytes())
        return h.digest()

    def pairs(self) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        import numpy as np

        self.validate()
        data = _edges(self.box, self.species.tolist(), self.X.tolist())
        rows = np.array(data, dtype=np.int64).reshape(-1, 6)
        return rows[:, 0], rows[:, 1], rows[:, 2:5], rows[:, 5]

    def _at(self, x: np.ndarray) -> Forces:
        species = self.species.tolist()
        return _interactions(species, _edges(self.box, species, x.tolist()))

    def forces(self) -> Forces:
        self.validate()
        return self._at(self.X)

    def _drift(self, P: np.ndarray) -> np.ndarray:
        import numpy as np

        mass = self._mass
        q, r = np.divmod(P, mass)
        twice = 2*r
        return q + ((twice > mass) | ((twice == mass) & ((q & 1) == 1)))

    def _move(self, P: np.ndarray, sign: int) -> np.ndarray:
        import numpy as np

        delta = sign*self._drift(P)
        # Both inputs strictly below 2^62, so int64 addition itself cannot wrap.
        raw = self.X + delta
        _guard(raw)
        if self.box < INT64_GUARD:
            moved = raw % self.box
        else:
            wide = raw.astype(object) % self.box
            _guard(wide)
            moved = wide.astype(np.int64)
        # Symmetric domain: a seam crossing must be admissible in reverse too.
        _guard(moved - delta)
        return moved

    def step(self) -> Forces:
        """Commit all fields together. Returned forces belong to the starting X."""
        self.validate()
        if self.tick == TICK_MAX:
            raise OverflowError("tick overflow")
        f = self._at(self.X)
        # Sum of two guarded operands is representable, then check the open guard.
        p = self.P + f.impulse
        _guard(p)
        x = self._move(p, 1)
        self.X, self.P, self.tick = x, p, self.tick + 1
        return f

    def unstep(self) -> None:
        self.validate()
        if self.tick == 0:
            raise OverflowError("tick underflow")
        x = self._move(self.P, -1)
        p = self.P - self._at(x).impulse
        _guard(p)
        self.X, self.P, self.tick = x, p, self.tick - 1

    def total_momentum(self) -> tuple[int, int, int]:
        px, py, pz = self.P.astype(object).sum(axis=0)
        return int(px), int(py), int(pz)

    def counts(self) -> tuple[int, ...]:
        return tuple(int((self.species == e).sum()) for e in range(len(ELEMENTS)))

    def _kinetic(self, old: np.ndarray, new: np.ndarray) -> Fraction:
        dots = (old.astype(object) * new.astype(object)).sum(axis=1)
        total = Fraction()
        for e, mass in enumerate(MASS_INT):
            total += Fraction(int(dots[self.species == e].sum()), 2*mass*(1 << KE_SHIFT))
        return total

    def kinetic_ev(self, P_old: np.ndarray, P_new: np.ndarray) -> float:
        """Display only. The block audit keeps the exact ratio."""
        return float(self._kinetic(P_old, P_new))


class EnergyBandError(ValueError):
    """Energy outside the inclusive band."""


def _ratio(value: int | float | Fraction) -> Fraction:
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("nonfinite audit parameter")
        return Fraction.from_float(value)
    if isinstance(value, Fraction):
        return value
    return Fraction(_integer(value))


def apply_block(state: ChemState, ticks: int, e_ref_ev: int | float | Fraction,
                band_ev: int | float | Fraction) -> ChemState:
    """Check each pre-drift energy on a private copy, using exact rationals."""
    ticks = _integer(ticks)
    ref, band = _ratio(e_ref_ev), _ratio(band_ev)
    if ticks < 0 or band < 0:
        raise ValueError("negative length or band")
    s = state.copy()
    if ticks > TICK_MAX - s.tick:
        raise OverflowError("block tick overflow")
    counts, mom = s.counts(), s.total_momentum()
    for _ in range(ticks):
        old = s.P
        f = s.step()
        if s.counts() != counts or s.total_momentum() != mom:
            raise ValueError("identity failure")
        energy = s._kinetic(old, s.P) + Fraction(f.potential, ONE)
        if abs(energy - ref) > band:
            raise EnergyBandError(f"{energy} eV outside {ref} ± {band}")
    return s


def potential_ev(f: Forces) -> float:
    return f.potential / ONE


def bonds(state: ChemState, f: Forces | None = None) -> list[tuple[int, int]]:
    """Use the supplied force snapshot's time, or evaluate the current positions."""
    import numpy as np

    f = f or state.forces()
    ptype = state.species[f.pairs_i].astype(np.int64) + state.species[f.pairs_j]
    keep = (f.bond_order > ONE // 2) & (f.sigma < np.array(SIGMA_ON, dtype=np.int64)[ptype])
    return list(zip(f.pairs_i[keep].tolist(), f.pairs_j[keep].tolist(), strict=True))


def formula(symbols: list[str]) -> str:
    order = ["H", "O"]
    out = ""
    for el in order:
        c = symbols.count(el)
        if c:
            out += el + (str(c) if c > 1 else "")
    return {"HO": "OH"}.get(out, out)       # the radical is conventionally written OH


def census(state: ChemState, f: Forces | None = None) -> dict[str, int]:
    """Count molecules by formula (connected components of the bond graph)."""
    n = len(state.species)
    parent = list(range(n))

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for a, b in bonds(state, f):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
    groups: dict[int, list[str]] = {}
    for k in range(n):
        groups.setdefault(find(k), []).append(ELEMENTS[state.species[k]])
    out: dict[str, int] = {}
    for g in groups.values():
        key = formula(g)
        out[key] = out.get(key, 0) + 1
    return dict(sorted(out.items(), key=lambda kv: (-len(kv[0]), kv[0])))


def x_int(x_angstrom: float) -> int:
    return int(round(x_angstrom * (1 << POS_BITS)))


def momentum_for_velocity(species: int, v_a_per_fs: float) -> int:
    """Integer momentum giving velocity v (A/fs): P = M * v * dt * 2^20."""
    return int(round(MASS_INT[species] * v_a_per_fs * DT_FS * (1 << POS_BITS)))


def velocity_of(state: ChemState) -> np.ndarray:
    """Velocities in A/fs (float, for analysis only)."""
    return state.P / state._mass / (DT_FS * (1 << POS_BITS))


@dataclass(frozen=True)
class BondOrderLaw:
    """Switched Morse interactions with coordination-dependent attraction."""

    RULESET = RULESET_REACTIVE_MD_V01
    State = ChemState
    apply_block = staticmethod(apply_block)
    pair_tables = staticmethod(pair_tables)
    census = staticmethod(census)
    bonds = staticmethod(bonds)


BOND_ORDER = BondOrderLaw()
