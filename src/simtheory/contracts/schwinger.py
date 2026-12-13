"""Exact rational lattice Schwinger model (draft CONTRACT_Schwinger_v0.1, docs/contracts/).

The Schwinger model is quantum electrodynamics in one space dimension: charged matter hopping on a
line, tied together by an electric field. It is the standard first target for simulating a gauge
theory on a quantum computer (Roadmap Phase 5). This module is its exact classical reference.

Model. N staggered sites (N even), open ends, the gauge field removed with Gauss's law, no
background field. Site n holds one qubit; Z = +1 is bit 0, Z = -1 is bit 1. With s_n = (-1)^n:

    particle at site n      p_n = (1 + s_n z_n) / 2        (the empty "vacuum" is 1 0 1 0 ... from site 0)
    charge at site n        q_n = (z_n + s_n) / 2          (+1 on even sites, -1 on odd sites)
    field on link n, n+1    L_n = q_0 + ... + q_n          (an integer; Gauss's law)
    P = sum of p_n,   E = sum over the N - 1 links of L_n^2

    H = w * sum over bonds of (X X + Y Y) / 2  +  m * P  +  J * E

The contract is not H but a discrete automaton, exactly as the lattice gas is not the Navier-Stokes
equations: one tick applies the hop gate exp(-i * theta * (XX + YY) / 2) on the even bonds, then
on the odd bonds, then the diagonal phase exp(-i * (mu * P + kappa * E)). How close that is to the
continuous-time H at time theta * ticks / w is a fidelity question, measured in
experiments/schwinger_plan.py, not assumed.

Exactness. Every angle is an integer multiple of one angle alpha whose cosine and sine are both
rational (a Pythagorean triple: cos = 40/41, sin = 9/41 by default). Then every gate has entries
in Q(i), so every amplitude is a Gaussian integer over one common integer denominator. Nothing is
rounded, on any machine, at any tick. Unitarity is the integer identity

    sum over basis states of |stored|^2 == denominator^2

and charge conservation is the statement that no amplitude ever leaves the sector with the
starting value of sum z. The default multiples (hop 2, mass 1, field 2) give m / w = 1/2 and
J / w = 1 exactly, the parameters of the first trapped-ion experiment (Martinez et al., Nature
534, 516 (2016)), with time step w * dt = 2 * alpha = 0.4426.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from math import gcd

GInt = tuple[int, int]  # Gaussian integer re + i*im


def _mul(a: GInt, b: GInt) -> GInt:
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])


def _gpow(a: GInt, k: int) -> GInt:
    out: GInt = (1, 0)
    for _ in range(k):
        out = _mul(out, a)
    return out


@dataclass(frozen=True)
class Params:
    """Angles as integer multiples of alpha, where cos(alpha) = a / c and sin(alpha) = b / c exactly."""

    sites: int = 4
    triple: tuple[int, int, int] = (40, 9, 41)
    hop: int = 2      # theta = hop * alpha     = w * dt
    mass: int = 1     # mu    = mass * alpha    = m * dt
    field: int = 2    # kappa = field * alpha   = J * dt

    def __post_init__(self) -> None:
        a, b, c = self.triple
        for v in (self.sites, a, b, c, self.hop, self.mass, self.field):
            if type(v) is not int:
                raise TypeError("sites, triple and angle multiples must be plain integers (no bool, no float)")
        if c <= 0:
            raise ValueError("triple must be a Pythagorean triple (a, b, c) with a, b, c > 0")
        if self.sites < 2 or self.sites % 2:
            raise ValueError("the staggered lattice needs an even number of sites, at least 2")
        if a <= 0 or b <= 0 or a * a + b * b != c * c:
            raise ValueError("triple must be a Pythagorean triple (a, b, c) with a^2 + b^2 = c^2")
        if min(self.hop, self.mass, self.field) < 0:
            raise ValueError("angle multiples must not be negative")

    def free(self) -> Params:
        """The same model with the electric field switched off (free staggered fermions)."""
        return Params(self.sites, self.triple, self.hop, self.mass, 0)


def vacuum(sites: int) -> int:
    """Basis index of the empty state: bit 1 on even sites, bit 0 on odd sites."""
    return sum(1 << n for n in range(0, sites, 2))


def particles(z: int, sites: int) -> int:
    """P: number of occupied sites (even site with bit 0, odd site with bit 1)."""
    return sum(1 for n in range(sites) if ((z >> n) & 1) == (n & 1))


def links(z: int, sites: int) -> list[int]:
    """Electric field on each of the sites - 1 links, from Gauss's law."""
    out, run = [], 0
    for n in range(sites - 1):
        bit = (z >> n) & 1
        run += ((1 - 2 * bit) + (1 if n % 2 == 0 else -1)) // 2
        out.append(run)
    return out


def field_energy(z: int, sites: int) -> int:
    """E: sum of squared link fields."""
    return sum(v * v for v in links(z, sites))


def charge(z: int, sites: int) -> int:
    """Total charge = (sum of z) / 2 = sites / 2 - (number of 1 bits). Conserved by every gate."""
    return sites // 2 - bin(z).count("1")


@dataclass(frozen=True)
class State:
    """State after `t` ticks: amplitude of basis state z is amps[z] / den (Gaussian integer over integer)."""

    params: Params
    t: int
    amps: dict[int, GInt]
    den: int

    @classmethod
    def start(cls, params: Params, basis: int | None = None) -> State:
        z = vacuum(params.sites) if basis is None else basis
        if not 0 <= z < 1 << params.sites:
            raise ValueError("basis state out of range")
        return cls(params, 0, {z: (1, 0)}, 1)

    # -- gates --------------------------------------------------------------------------------
    def _hop(self, amps: dict[int, GInt], n: int, inverse: bool) -> dict[int, GInt]:
        """exp(-/+ i theta (XX + YY) / 2) on sites n, n+1; multiplies the common denominator by c^hop."""
        a, b, c = self.params.triple
        cos, sin = _gpow((a, b), self.params.hop)        # c^hop * (cos theta, sin theta)
        scale = c ** self.params.hop
        mask = (1 << n) | (1 << (n + 1))
        sign = 1 if inverse else -1
        out: dict[int, GInt] = {}
        for z, amp in amps.items():
            if (z & mask) in (0, mask):
                out[z] = (out.get(z, (0, 0))[0] + scale * amp[0], out.get(z, (0, 0))[1] + scale * amp[1])
                continue
            stay = out.get(z, (0, 0))
            out[z] = (stay[0] + cos * amp[0], stay[1] + cos * amp[1])
            other = z ^ mask                              # -/+ i * sin * amp goes to the swapped state
            moved = out.get(other, (0, 0))
            out[other] = (moved[0] - sign * sin * amp[1], moved[1] + sign * sin * amp[0])
        return out

    def _bonds(self) -> list[int]:
        n = self.params.sites
        return list(range(0, n - 1, 2)) + list(range(1, n - 1, 2))

    def _phase_power(self, z: int) -> int:
        p = self.params
        return p.mass * particles(z, p.sites) + p.field * field_energy(z, p.sites)

    def _diagonal(self, amps: dict[int, GInt], inverse: bool) -> tuple[dict[int, GInt], int]:
        """exp(-/+ i alpha k(z)), k = mass * P + field * E; returns new amplitudes and the denominator factor."""
        a, b, c = self.params.triple
        top = max((self._phase_power(z) for z in amps), default=0)
        unit: GInt = (a, b if inverse else -b)
        out = {}
        for z, amp in amps.items():
            k = self._phase_power(z)
            ph = _gpow(unit, k)
            pad = c ** (top - k)
            v = _mul(amp, ph)
            out[z] = (v[0] * pad, v[1] * pad)
        return out, c ** top

    def _reduced(self, t: int, amps: dict[int, GInt], den: int) -> State:
        g = den
        for re, im in amps.values():
            g = gcd(g, re, im)
        return State(self.params, t, {z: (re // g, im // g) for z, (re, im) in sorted(amps.items()) if re or im},
                     den // g)

    def step(self, diagonal: bool = True) -> State:
        """One tick: hop on even bonds, hop on odd bonds, then the diagonal phase.

        diagonal=False leaves the phase out. On the last tick before a measurement in the Z basis the
        phase cannot change any outcome probability, so the hardware circuit drops it.
        """
        amps, den = dict(self.amps), self.den
        scale = self.params.triple[2] ** self.params.hop
        for n in self._bonds():
            amps = self._hop(amps, n, inverse=False)
            den *= scale
        if diagonal:
            amps, factor = self._diagonal(amps, inverse=False)
            den *= factor
        return self._reduced(self.t + 1, amps, den)

    def unstep(self) -> State:
        """Exact inverse of step(): every gate is unitary with rational entries, so nothing is lost.

        Inverts a FULL tick only. A state made with step(diagonal=False), the measurement-only last tick,
        is not returned to its predecessor by this method (review finding P2-SCHW-01).
        """
        if self.t == 0:
            raise ValueError("cannot reverse past the initial tick")
        amps, factor = self._diagonal(dict(self.amps), inverse=True)
        den = self.den * factor
        scale = self.params.triple[2] ** self.params.hop
        for n in reversed(self._bonds()):
            amps = self._hop(amps, n, inverse=True)
            den *= scale
        return self._reduced(self.t - 1, amps, den)

    # -- observables, all exact -----------------------------------------------------------------
    def weight(self) -> int:
        """sum |stored|^2; equals den^2 exactly (unitarity)."""
        return sum(re * re + im * im for re, im in self.amps.values())

    def distribution(self) -> dict[int, Fraction]:
        d2 = self.den * self.den
        return {z: Fraction(re * re + im * im, d2) for z, (re, im) in sorted(self.amps.items())}

    def density(self) -> Fraction:
        """Particle density: expected P divided by the number of sites (0 in the vacuum)."""
        n = self.params.sites
        return sum((p * particles(z, n) for z, p in self.distribution().items()), Fraction(0)) / n

    def mean_field_energy(self) -> Fraction:
        n = self.params.sites
        return sum((p * field_energy(z, n) for z, p in self.distribution().items()), Fraction(0))

    def charges(self) -> set[int]:
        return {charge(z, self.params.sites) for z in self.amps}


def run(ticks: int, params: Params | None = None, basis: int | None = None,
        final_diagonal: bool = True) -> State:
    s = State.start(params or Params(), basis)
    for k in range(ticks):
        s = s.step(diagonal=final_diagonal or k < ticks - 1)
    return s


def density_of_counts(counts: dict[int, int], sites: int) -> Fraction:
    """Particle density of a measured histogram {basis index: shots}, exactly."""
    total = sum(counts.values())
    return Fraction(sum(c * particles(z, sites) for z, c in counts.items()), total * sites)


def diagonal_coefficients(params: Params) -> tuple[dict[int, Fraction], dict[tuple[int, int], Fraction]]:
    """k(z) = mass * P + field * E as constant + sum c_n z_n + sum c_kl z_k z_l; returns (c_n, c_kl).

    For the gate circuit: the diagonal phase is RZ(2 alpha c_n) on each qubit and RZZ(2 alpha c_kl) on
    each pair. Derived by expanding L_n = (z_0 + ... + z_n + sigma_n) / 2 with sigma_n = s_0 + ... + s_n.
    """
    n_sites = params.sites
    one: dict[int, Fraction] = {n: Fraction(0) for n in range(n_sites)}
    two: dict[tuple[int, int], Fraction] = {}
    for n in range(n_sites):
        one[n] += Fraction(params.mass * (1 if n % 2 == 0 else -1), 2)
    for n in range(n_sites - 1):
        sigma = 1 if n % 2 == 0 else 0
        for k in range(n + 1):
            one[k] += Fraction(params.field * sigma, 2)
            for l in range(k + 1, n + 1):
                two[(k, l)] = two.get((k, l), Fraction(0)) + Fraction(params.field, 2)
    return {n: c for n, c in one.items() if c}, {kl: c for kl, c in two.items() if c}
