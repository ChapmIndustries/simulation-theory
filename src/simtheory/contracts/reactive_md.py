"""ReactiveMD v0.1: atoms that bond into molecules, as an exact-integer smart contract.

Spec: docs/contracts/CONTRACT_ReactiveMD_v0.1.md (ruleset 0x434D0001, proposed).

What the law is
---------------
Atoms of real elements (H, O) move in a 3D periodic box under Newton's laws.
Each pair of atoms interacts through a Morse bond with the measured bond
energy, bond length and vibration frequency of the real molecule (H2, OH, O2).
The attractive half of every bond is multiplied by a *bond order* that drops
to zero once an atom already has as many close partners as its valence
(H = 1, O = 2).  That is the Abell-Tersoff-Brenner way of writing chemistry
classically: an H atom bound in H2 repels a third H instead of attracting it,
so H3 does not form and water stops at H2O.

    E = sum over pairs ij of  V_R(r_ij) - b_ij * b_ji * V_A(r_ij)
    V_R = D exp(-2a(r - re)) fc(r),   V_A = 2 D exp(-a(r - re)) fc(r)
    b_ij = h(z_ij - (valence_i - 1)),  z_ij = sum over k != j of W(r_ik)

fc and W are smooth cut-off switches (W is short, about one bond length, and
counts partners; fc is longer and tapers the Morse tail).  h is 1 below 0 and
0 above 1.  With b = 1 a pair feels exactly the Morse curve of the real
molecule.

Exactness
---------
Every value in a step is an integer: positions in 2^-20 angstrom, momenta in
the unit below, energies in 2^-24 eV.  The pair functions are read from
tables built with Python's correctly rounded ``decimal`` arithmetic, so any
implementation in any language gets the same integers.  Each pair's impulse is
computed once and applied with opposite signs, so

* the number of atoms of each element is conserved exactly,
* total momentum is conserved exactly (to the last bit, every tick),
* every step can be undone exactly (``unstep``): the law is bit-reversible.

Energy is the one quantity a finite time step cannot conserve exactly; it
oscillates around a fixed value with no drift (shadow Hamiltonian).  The audit
reports the spread and rejects a block whose energy leaves the stated band.

Units: dt is chosen so that dt^2 / (amu A^2 fs^-2 per eV) = 2^-14, which gives
dt = 0.0795 fs.  A momentum integer P moves an atom of integer mass M by
round_half_even(P / M) position units per tick, with M = mass in amu * 1024.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from decimal import Decimal, getcontext, ROUND_HALF_EVEN
from functools import cache

import numpy as np

RULESET_REACTIVE_MD_V01 = 0x434D0001

POS_BITS = 20                 # X = x[A] * 2^20
ONE_BITS = 24                 # energies in 2^-24 eV, dimensionless in 2^-24
ONE = 1 << ONE_BITS
S_SHIFT = 20                  # sigma = |dX|^2 >> 20, units 2^-20 A^2
TSHIFT = 10                   # table step 2^-10 A^2
IMPULSE_SHIFT = 27            # J = floor(dX * D / 2^27), derivation in the spec
MASS_BITS = 10
INT64_GUARD = 1 << 62

# amu * A^2 / fs^2 expressed in eV (CODATA 2018 amu and exact eV)
AMU_A2_FS2_IN_EV = Decimal("1.66053906660e-17") / Decimal("1.602176634e-19")
DT_FS = float((AMU_A2_FS2_IN_EV / Decimal(1 << 14)).sqrt())
KE_SHIFT = 36                 # KE[eV] = sum P_old.P_new / (2M) / 2^36

ELEMENTS = ("H", "O")
H, O = 0, 1
VALENCE = (1, 2)
MASS_AMU = (Decimal("1.00794"), Decimal("15.9994"))
MASS_INT = tuple(int((m * (1 << MASS_BITS)).to_integral_value(ROUND_HALF_EVEN)) for m in MASS_AMU)


@dataclass(frozen=True)
class PairParams:
    """Real diatomic constants (NIST / Huber-Herzberg) and the two cut-off windows."""
    name: str
    De: Decimal          # well depth, eV
    re: Decimal          # bond length, A
    we: Decimal          # harmonic wavenumber, cm^-1
    mu: Decimal          # reduced mass, amu (of the real molecule)
    w_on: Decimal        # switch W = fc: 1 below w_on, 0 above w_off (A)
    w_off: Decimal
    weight: int          # valence units one bond of this type uses (O=O is a double bond)

    @property
    def f_on(self) -> Decimal:
        return self.w_on

    @property
    def f_off(self) -> Decimal:
        return self.w_off

    @property
    def a(self) -> Decimal:
        """Morse width a = 2 pi c we sqrt(mu / 2De), in 1/A."""
        getcontext().prec = 50
        c = Decimal("2.99792458e10")                   # cm/s
        pi = Decimal("3.14159265358979323846264338327950288")
        omega = 2 * pi * c * self.we                   # rad/s
        mu_kg = self.mu * Decimal("1.66053906660e-27")
        de_j = self.De * Decimal("1.602176634e-19")
        return omega * (mu_kg / (2 * de_j)).sqrt() * Decimal("1e-10")


def _mu(m1: Decimal, m2: Decimal) -> Decimal:
    return m1 * m2 / (m1 + m2)


# Pair type index = species_i + species_j  (0 HH, 1 OH, 2 OO)
PAIRS = (
    PairParams("H-H", Decimal("4.7446"), Decimal("0.74144"), Decimal("4401.21"),
               _mu(MASS_AMU[H], MASS_AMU[H]),
               Decimal("1.10"), Decimal("1.70"), 1),
    PairParams("O-H", Decimal("4.621"), Decimal("0.96966"), Decimal("3737.76"),
               _mu(MASS_AMU[O], MASS_AMU[H]),
               Decimal("1.30"), Decimal("1.80"), 1),
    PairParams("O-O", Decimal("5.213"), Decimal("1.20752"), Decimal("1580.19"),
               _mu(MASS_AMU[O], MASS_AMU[O]),
               Decimal("1.60"), Decimal("2.00"), 2),
)
R_CUT_MAX = max(float(p.f_off) for p in PAIRS)


def _smootherstep(t: Decimal) -> tuple[Decimal, Decimal]:
    """S(t) = 6t^5 - 15t^4 + 10t^3 and dS/dt, clamped to [0, 1]."""
    if t <= 0:
        return Decimal(0), Decimal(0)
    if t >= 1:
        return Decimal(1), Decimal(0)
    return t ** 3 * (10 - 15 * t + 6 * t * t), 30 * t * t * (1 - t) ** 2


def _q(x: Decimal) -> int:
    return int((x * ONE).to_integral_value(ROUND_HALF_EVEN))


@cache
def pair_tables(ptype: int) -> dict[str, np.ndarray]:
    """Integer tables on s = r^2 with step 2^-TSHIFT A^2, from s = 0 to f_off^2 (+2 rows).

    VR, VA in 2^-24 eV; dVR, dVA in 2^-24 eV/A^2 (d/ds); W in 2^-24; dW in 2^-24 /A^2.
    Derivatives use r >= 0.1 A (atoms never get that close: the core is > 40 eV high).
    """
    p = PAIRS[ptype]
    getcontext().prec = 40
    a, De, re = p.a, p.De, p.re
    n = int((p.f_off ** 2) * (1 << TSHIFT)) + 2
    out = {k: np.zeros(n, dtype=np.int64) for k in ("VR", "VA", "dVR", "dVA", "W", "dW")}
    step = Decimal(1) / Decimal(1 << TSHIFT)
    rmin = Decimal("0.1")
    for i in range(n):
        s = step * i
        r = s.sqrt() if s > 0 else Decimal(0)
        rd = max(r, rmin)
        tf = (r - p.f_on) / (p.f_off - p.f_on)
        S, dS = _smootherstep(tf)
        fc, dfc_dr = 1 - S, -dS / (p.f_off - p.f_on)
        if fc == 0:
            continue                      # beyond f_off everything is 0 (W is shorter)
        er = (-a * (r - re)).exp()
        vr, va = De * er * er, 2 * De * er
        tfd = (rd - p.f_on) / (p.f_off - p.f_on)
        Sd, dSd = _smootherstep(tfd)
        fcd, dfcd = 1 - Sd, -dSd / (p.f_off - p.f_on)
        erd = (-a * (rd - re)).exp()
        dvr_dr = De * erd * erd * (-2 * a * fcd + dfcd)
        dva_dr = 2 * De * erd * (-a * fcd + dfcd)
        tw = (r - p.w_on) / (p.w_off - p.w_on)
        Sw, _ = _smootherstep(tw)
        tw_d = (rd - p.w_on) / (p.w_off - p.w_on)
        _, dSw = _smootherstep(tw_d)
        dw_dr = -dSw / (p.w_off - p.w_on)
        out["VR"][i] = _q(vr * fc)
        out["VA"][i] = _q(va * fc)
        out["dVR"][i] = _q(dvr_dr / (2 * rd))
        out["dVA"][i] = _q(dva_dr / (2 * rd))
        out["W"][i] = _q(1 - Sw)
        out["dW"][i] = _q(dw_dr / (2 * rd))
    del dfc_dr
    return out


def _all_tables():
    return [pair_tables(t) for t in range(len(PAIRS))]


SIGMA_CUT = tuple(int(p.f_off ** 2 * (1 << S_SHIFT)) for p in PAIRS)


def _lookup(tab: np.ndarray, sigma: np.ndarray) -> np.ndarray:
    """Linear interpolation, all integer: T[i] + floor((T[i+1]-T[i]) * frac / 2^shift)."""
    shift = S_SHIFT - TSHIFT
    idx = sigma >> shift
    frac = sigma & ((1 << shift) - 1)
    t0 = tab[idx]
    return t0 + (((tab[idx + 1] - t0) * frac) >> shift)


SMOOTH = ONE // 4             # delta of the C1 ramp below
BOND_STRENGTH = 22859298      # c = 1.36252 (2^-24 units) in b = (1 + c xe)^(-1/2): fitted so collinear H + H2 has the real 0.416 eV barrier


def _isqrt(v: np.ndarray) -> np.ndarray:
    """Exact floor(sqrt(v)) for int64 v >= 0 (float guess, then integer correction)."""
    r = np.sqrt(v.astype(np.float64)).astype(np.int64)
    r -= (r * r > v)
    r += ((r + 1) * (r + 1) <= v)
    return r


def _h(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Bond order b = (1 + xe)^(-1/2) and db/dx, all integer in units of 2^-24.

    x is the atom's excess coordination z - (valence - 1).  xe is x passed through a C1
    ramp: 0 for x <= 0, x^2 / (2 delta) up to delta, x - delta/2 above (delta = 1/4), so an
    atom with free valence has b = 1 and each extra partner weakens all its bonds as in
    the Brenner (REBO) hydrogen bond order.
    """
    xc = np.maximum(x, 0)
    ramp = xc < SMOOTH
    xe = np.where(ramp, (xc * xc) // (2 * SMOOTH), xc - SMOOTH // 2)
    dxe = np.where(ramp, (xc << ONE_BITS) // SMOOTH, ONE)
    xe = (xe * BOND_STRENGTH) >> ONE_BITS
    dxe = (dxe * BOND_STRENGTH) >> ONE_BITS
    y = (ONE << ONE_BITS) // (ONE + xe)          # 1 / (1 + c xe)
    b = _isqrt(y << ONE_BITS)
    b3 = (((b * b) >> ONE_BITS) * b) >> ONE_BITS
    hp = -((b3 * dxe) >> (ONE_BITS + 1))
    return b, hp


def _guard(*arrays: np.ndarray, bound: int = INT64_GUARD) -> None:
    for a in arrays:
        if a.size and int(np.abs(a).max()) >= bound:
            raise OverflowError("value left the int64 guard band; block rejected")


@dataclass
class Forces:
    impulse: np.ndarray        # (N, 3) int64, sums to exactly zero
    potential: int             # 2^-24 eV
    pairs_i: np.ndarray
    pairs_j: np.ndarray
    sigma: np.ndarray
    bond_order: np.ndarray     # B_ij in 2^-24


@dataclass
class ChemState:
    """Atoms in a cubic periodic box.  X in [0, L) position units, P half-step momenta."""
    box: int                                   # L in 2^-20 A, even
    species: np.ndarray                        # (N,) int8 element index
    X: np.ndarray                              # (N, 3) int64
    P: np.ndarray                              # (N, 3) int64, momentum at t - 1/2
    tick: int = 0
    ruleset: int = RULESET_REACTIVE_MD_V01
    _mass: np.ndarray = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self.species = np.asarray(self.species, dtype=np.int8)
        self.X = np.asarray(self.X, dtype=np.int64)
        self.P = np.asarray(self.P, dtype=np.int64)
        self._mass = np.array([MASS_INT[s] for s in self.species], dtype=np.int64)[:, None]
        self.validate()

    def validate(self) -> None:
        n = len(self.species)
        if self.box <= 0 or self.box % 2:
            raise ValueError("box must be a positive even integer")
        if self.box < 2 * int(R_CUT_MAX * (1 << POS_BITS)) + 2:
            raise ValueError("box must be larger than twice the cut-off (minimum image)")
        if self.X.shape != (n, 3) or self.P.shape != (n, 3):
            raise ValueError("X and P must be (N, 3)")
        if n and (self.X.min() < 0 or self.X.max() >= self.box):
            raise ValueError("positions must lie in [0, L)")
        if n and not set(np.unique(self.species)).issubset(range(len(ELEMENTS))):
            raise ValueError("unknown element")

    def copy(self) -> ChemState:
        return ChemState(self.box, self.species.copy(), self.X.copy(), self.P.copy(),
                         self.tick, self.ruleset)

    # --- canonical encoding -------------------------------------------------------------
    def state_root(self) -> bytes:
        h = hashlib.blake2b(digest_size=32, person=b"st-chem-root")
        for v in (self.ruleset, self.box, self.tick, len(self.species)):
            h.update(int(v).to_bytes(8, "little", signed=False))
        h.update(self.species.astype("<i1").tobytes())
        h.update(self.X.astype("<i8").tobytes())
        h.update(self.P.astype("<i8").tobytes())
        return h.digest()

    # --- the contract -------------------------------------------------------------------
    def pairs(self) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """All pairs i < j within their pair type's cut-off: (i, j, dX = X_i - X_j wrapped, sigma)."""
        n = len(self.species)
        iu, ju = np.triu_indices(n, k=1)
        d = self.X[iu] - self.X[ju]
        half = self.box // 2
        d = ((d + half) % self.box) - half
        sigma = (d * d).sum(axis=1) >> S_SHIFT
        ptype = self.species[iu].astype(np.int64) + self.species[ju]
        cut = np.array(SIGMA_CUT, dtype=np.int64)[ptype]
        keep = sigma < cut
        return iu[keep], ju[keep], d[keep], sigma[keep]

    def forces(self) -> Forces:
        n = len(self.species)
        i, j, d, sigma = self.pairs()
        ptype = self.species[i].astype(np.int64) + self.species[j]
        tabs = _all_tables()
        vals = {k: np.zeros(len(i), dtype=np.int64) for k in ("VR", "VA", "dVR", "dVA", "W", "dW")}
        for t in range(len(PAIRS)):
            m = ptype == t
            if m.any():
                for k in vals:
                    vals[k][m] = _lookup(tabs[t][k], sigma[m])
        VR, VA, dVR, dVA, W, dW = (vals[k] for k in ("VR", "VA", "dVR", "dVA", "W", "dW"))
        z = np.zeros(n, dtype=np.int64)
        Wz = W * np.array([p.weight for p in PAIRS], dtype=np.int64)[ptype]
        np.add.at(z, i, Wz)
        np.add.at(z, j, Wz)
        val = np.array(VALENCE, dtype=np.int64)
        x_ij = z[i] - Wz - (val[self.species[i]] - 1) * ONE
        x_ji = z[j] - Wz - (val[self.species[j]] - 1) * ONE
        b_ij, hp_ij = _h(x_ij)
        b_ji, hp_ji = _h(x_ji)
        B = (b_ij * b_ji) >> ONE_BITS
        _guard(VA, dVA)
        energy = int(VR.sum()) - int(((B * VA) >> ONE_BITS).sum())
        # Lambda_i = sum_j V_A(ij) b_ji h'(x_ij): how much atom i's coordination costs
        lam_ij = (((VA * b_ji) >> ONE_BITS) * hp_ij) >> ONE_BITS
        lam_ji = (((VA * b_ij) >> ONE_BITS) * hp_ji) >> ONE_BITS
        Lam = np.zeros(n, dtype=np.int64)
        np.add.at(Lam, i, lam_ij)
        np.add.at(Lam, j, lam_ji)
        cross = (Lam[i] - lam_ij) + (Lam[j] - lam_ji)
        dWz = dW * np.array([p.weight for p in PAIRS], dtype=np.int64)[ptype]
        _guard(cross, dWz)
        D = dVR - ((B * dVA) >> ONE_BITS) - ((dWz * cross) >> ONE_BITS)
        _guard(D, bound=1 << 40)
        J = (d * D[:, None]) >> IMPULSE_SHIFT
        imp = np.zeros((n, 3), dtype=np.int64)
        np.add.at(imp, i, -J)
        np.add.at(imp, j, J)
        return Forces(imp, energy, i, j, sigma, B)

    def _drift(self, P: np.ndarray) -> np.ndarray:
        """round_half_even(P / M), exact integers; odd in P, so time reversal is exact."""
        M = self._mass
        q, r = np.divmod(P, M)
        twice = 2 * r
        up = (twice > M) | ((twice == M) & (q % 2 == 1))
        return q + up

    def step(self) -> Forces:
        """Kick then drift: P += J(X); X += round(P / M) mod L.  Returns the forces at old X."""
        f = self.forces()
        P_new = self.P + f.impulse
        _guard(P_new)
        self.P = P_new
        self.X = (self.X + self._drift(self.P)) % self.box
        self.tick += 1
        return f

    def unstep(self) -> None:
        """Exact inverse of step()."""
        self.X = (self.X - self._drift(self.P)) % self.box
        self.P = self.P - self.forces().impulse
        self.tick -= 1

    # --- observables (not part of the root) ---------------------------------------------
    def total_momentum(self) -> tuple[int, int, int]:
        px, py, pz = (int(v) for v in self.P.sum(axis=0))
        return px, py, pz

    def counts(self) -> tuple[int, ...]:
        return tuple(int((self.species == e).sum()) for e in range(len(ELEMENTS)))

    def kinetic_ev(self, P_old: np.ndarray, P_new: np.ndarray) -> float:
        """Kinetic energy at the integer time between two half-step momenta, in eV."""
        num = (P_old.astype(object) * P_new.astype(object)).sum(axis=1)
        m = self._mass[:, 0].astype(object)
        from fractions import Fraction
        tot = sum(Fraction(int(a), 2 * int(b)) for a, b in zip(num, m))
        return float(tot / (1 << KE_SHIFT))


class EnergyBandError(ValueError):
    """A block whose KE + PE leaves the audited band; the state is left unchanged."""


def apply_block(state: ChemState, ticks: int, e_ref_ev: float, band_ev: float) -> ChemState:
    """Block audit: run `ticks` steps on a copy and accept only if every tick stays in band.

    Checks at every tick: element counts and total momentum identical (exact), and
    |KE + PE - e_ref| <= band (KE between the half-step momenta around each X).  Returns
    the new state; on any failure raises and the caller's state is not modified.
    """
    s = state.copy()
    counts, mom = s.counts(), s.total_momentum()
    for _ in range(ticks):
        p_old = s.P.copy()
        f = s.step()
        if s.counts() != counts or s.total_momentum() != mom:
            raise ValueError("exact identity broken; block rejected")
        e = s.kinetic_ev(p_old, s.P) + potential_ev(f)
        if abs(e - e_ref_ev) > band_ev:
            raise EnergyBandError(f"KE + PE = {e:.6f} eV left the band {e_ref_ev} +- {band_ev}")
    return s


def potential_ev(f: Forces) -> float:
    return f.potential / ONE


def bonds(state: ChemState, f: Forces | None = None) -> list[tuple[int, int]]:
    """Chemical bonds: bond order > 1/2 and inside the coordination window (W = 1 region)."""
    f = f or state.forces()
    ptype = state.species[f.pairs_i].astype(np.int64) + state.species[f.pairs_j]
    w_on = np.array([int(p.w_on ** 2 * (1 << S_SHIFT)) for p in PAIRS], dtype=np.int64)[ptype]
    keep = (f.bond_order > ONE // 2) & (f.sigma < w_on)
    return list(zip(f.pairs_i[keep].tolist(), f.pairs_j[keep].tolist()))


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
