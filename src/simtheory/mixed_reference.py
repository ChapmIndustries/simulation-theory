"""RM-36, RM-36c and RM-36e off-ledger mass action at 2000 K.

The reference consumes initial molecule counts, volume and elapsed time only.
No encounter draws, observed occupancies or force-law implementations enter
the rates. Use from a source checkout containing the pinned runs/ tables.
"""

from __future__ import annotations

import csv
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from simtheory.contracts.reactive_md import DT_FS

_RUNS = Path(__file__).resolve().parents[2] / "runs"
_PINS = {
    "2026-12-29_rm15_rates.tsv": "10e13f1313bf77e3e9d4a54e14601543f092c8263ffdb80987290e447064ce5b",
    "2026-12-31_rm27e_outcomes.tsv": "e2d1ccb49b6b352b3c1fbe0e948fe165a45649bbbb54f9f66b81f27c6f70c990",
    "2026-12-31_rm31_rates.tsv": "6d853407d5ef9d3e88f4d8996a492fc933ec9805ca8463094a79d3b2bae81f16",
    "2026-12-31_rm34_rates.tsv": "a6bae05f9bb043a5fae0d69ea232a6da04a20ea21d6e69085684566a108db5dd",
}
SPECIES = ("H2", "O2", "CO", "N2", "H", "O", "N", "H2O", "OH", "HO2", "CO2", "NO")


@dataclass(frozen=True)
class Rate:
    source: str
    channel: str
    reactants: tuple[str, str]
    products: tuple[str, ...]
    k: float  # cm^3 molecule^-1 s^-1, including electronic weights where used


def _rows(source: str) -> list[dict[str, str]]:
    data = (_RUNS / source).read_bytes().replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != _PINS[source]:
        raise ValueError(f"changed rate table: {source}")
    return [r for r in csv.DictReader(data.decode().splitlines(), delimiter="\t") if r["T"] == "2000"]


def _k(rows: list[dict[str, str]], **criteria: str) -> float:
    matches = [r["k"] for r in rows if all(r[key] == value for key, value in criteria.items())]
    if len(matches) != 1:
        raise ValueError(f"expected exactly one rate for {criteria}")
    k = float(matches[0])
    if not math.isfinite(k) or k < 0:
        raise ValueError("invalid rate")
    return k


def rates(
    *, air: int = 34, retain: bool = True, oxidation: Mapping[str, float] | None = None
) -> tuple[Rate, ...]:
    """Use forward k at 2000 K. No extrapolation of the hotter reverse rows.

    The main closure treats 200 fs HO2* retention as entry to the HO2 pool.
    retain=False suppresses only that proxy. air=31 replaces both nitrogen
    channels by their law-21 counterparts, never adding the two estimates.

    For RM-36c supply all three measured CO channels in cm³ molecule⁻¹ s⁻¹.
    The O rate includes spin and falloff at the initial bath density. Hold
    it fixed during integration. M is a spectator and cancels from the net
    reaction. Omit oxidation to reproduce the original ten channels.
    """
    if type(air) is not int or air not in (31, 34) or type(retain) is not bool:
        raise ValueError("air or retention option")
    h, c, n = "2026-12-29_rm15_rates.tsv", "2026-12-31_rm27e_outcomes.tsv", f"2026-12-31_rm{air}_rates.tsv"
    hydrogen, carbon, nitrogen = _rows(h), _rows(c), _rows(n)
    channels = (
        (("H2", "OH"), ("H2O", "H")),
        (("O", "H2"), ("OH", "H")),
        (("H", "O2"), ("OH", "O")),
        (("H", "HO2"), ("OH", "OH")),
        (("H", "HO2"), ("H2", "O2")),
        (("OH", "HO2"), ("H2O", "O2")),
        (("H", "O2"), ("HO2",)),
    )
    result: list[Rate] = []
    for i, (reactants, products) in enumerate(channels, 1):
        k = _k(hydrogen, law="9", ch=str(i))
        result.append(Rate(h, str(i), reactants, products, 0.0 if i == 7 and not retain else k))
    result.append(Rate(c, "CO+OH", ("CO", "OH"), ("CO2", "H"), _k(carbon)))
    result.append(Rate(n, "6", ("O", "N2"), ("NO", "N"), _k(nitrogen, case="6")))
    result.append(Rate(n, "7", ("N", "O2"), ("NO", "O"), _k(nitrogen, case="7")))
    if oxidation is not None:
        products_by_partner = {"O2": ("CO2", "O"), "HO2": ("CO2", "OH"), "O": ("CO2",)}
        if oxidation.keys() != products_by_partner.keys():
            raise ValueError("expected exactly O2, HO2 and O as CO partners")
        for partner, emitted in products_by_partner.items():
            k = oxidation[partner]
            if type(k) not in (int, float) or not math.isfinite(k) or k < 0:
                raise ValueError("invalid oxidation rate")
            result.append(Rate("2027-01-01_rm36c_qct.tsv", "CO+" + partner, ("CO", partner), emitted, k))
    return tuple(result)


def rm36e_rates(
    oxidation: Mapping[str, float], initial: Mapping[str, int], side: int, *, all_air: bool = False
) -> tuple[Rate, ...]:
    """Build the RM-36e hybrid from the supplied genesis census and side in Å.

    Freeze densities for the solve as registered. Li et al. Table I, R20
    specifies four nonunit efficiencies among SPECIES. Taylor p. 70, R3
    lists four equal air partners and a separate coefficient for NO.
    Only the all_air sensitivity treats unlisted partners as air.
    """
    if type(side) is not int or side <= 0:
        raise ValueError("positive integer side required")
    if any(s not in SPECIES or type(n) is not int or n < 0 for s, n in initial.items()):
        raise ValueError("species or initial count")
    base = rates(oxidation=oxidation)
    t, density = 2000.0, 1e24 / side**3
    na, gas = 6.02214076e23, 8.31446261815324 / 4.184
    high = 1.80e10 * math.exp(-2380 / (gas * t)) / na
    low = 1.55e24 * t**-2.79 * math.exp(-4190 / (gas * t)) / na**2
    total = sum(initial.values())
    effective = (total + 1.5 * initial.get("H2", 0) + 0.9 * initial.get("CO", 0)
                 + 11 * initial.get("H2O", 0) + 2.8 * initial.get("CO2", 0))
    limit = low * effective * density
    baulch = "10.1063/1.1748524"
    branching = 3.43e-10 * t**-0.097 * math.exp(-7560 / t)
    updates = {
        (("H", "O2"), ("OH", "O")): (baulch, "H+O2", branching),
        (("CO", "O"), ("CO2",)): ("10.1002/kin.20218", "CO+O(+M)", high * limit / (high + limit)),
    }
    net: list[Rate] = []
    for term in base:
        key = term.reactants, term.products
        if key in updates:
            source, channel, k = updates.pop(key)
            term = Rate(source, channel, term.reactants, term.products, k)
        net.append(term)
    if updates:
        raise ValueError("missing RM-36c channel")
    no = initial.get("NO", 0)
    air = sum(initial.get(s, 0) for s in ("N2", "O2", "N", "O"))
    capture = 2.8e-28 * t**-1.5 * (air * density)
    if all_air:
        # Preserve the registered multiply-then-divide rounding for nonempty air.
        capture = capture * (total - no) / air if air else 2.8e-28 * t**-1.5 * ((total - no) * density)
    capture += 5.5e-27 * t**-1.5 * (no * density)
    return (
        *net,
        Rate(baulch, "O+OH", ("O", "OH"), ("O2", "H"), 2e-10 * t**-0.352 * math.exp(113 / t)),
        Rate(baulch, "N+OH", ("N", "OH"), ("NO", "H"), 1.8e-10 * t**-0.2),
        Rate(baulch, "N+NO", ("N", "NO"), ("N2", "O"), 3.5e-11),
        Rate("10.6028/NBS.IR.73-203", "N+O+M", ("N", "O"), ("NO",), capture),
    )


def band(mu: float) -> tuple[float, float]:
    """Inclusive factor-two or central 95% discrete Poisson quantiles."""
    if not math.isfinite(mu) or mu < 0:
        raise ValueError("expected finite nonnegative mean")
    if mu >= 10:
        return mu / 2, 2 * mu
    # Find the smallest n with P(X <= n) >= q by summing the actual PMF.
    n = 0
    mass = cdf = math.exp(-mu)
    bounds: list[int] = []
    for q in (0.025, 0.975):
        while cdf < q:
            n += 1
            mass *= mu / n
            cdf += mass
        bounds.append(n)
    return bounds[0], bounds[1]


def pooled_gate(mu: float, counts: Sequence[int]) -> dict[str, object]:
    """Pool independent boxes of one law, one species and one checkpoint.

    Apply the threshold to the total expected count, before rounding. Each
    draw is a separate, identical volume, so scale the integrated mean
    rather than integrating multiplied reactant counts in the same box.
    """
    if len(counts) < 4 or any(type(n) is not int or n < 0 for n in counts):
        raise ValueError("at least four nonnegative integer counts required")
    observed = sum(counts)
    expected = mu * len(counts)
    lo, hi = band(expected)
    return {
        "draws": len(counts),
        "observed": observed,
        "expected": expected,
        "band": "Poisson95" if expected < 10 else "factor2",
        "lo": lo,
        "hi": hi,
        "status": "PASS" if lo <= observed <= hi else "FAIL",
    }


def integrate(
    initial: dict[str, int],
    side: int,
    ticks: list[int],
    *,
    air: int = 34,
    retain: bool = True,
    subdivisions: int = 1,
    oxidation: Mapping[str, float] | None = None,
) -> dict[int, dict[str, float]]:
    """Original measured reference, including the RM-36c option."""
    network = rates(air=air, retain=retain, oxidation=oxidation)
    return solve(initial, side, ticks, network, subdivisions=subdivisions)[0]


def solve(
    initial: dict[str, int],
    side: int,
    ticks: list[int],
    network: tuple[Rate, ...],
    *,
    subdivisions: int = 1,
) -> tuple[dict[int, dict[str, float]], dict[int, tuple[float, ...]]]:
    """Return expected counts and passive forward extents in reaction order.

    Side is in Å, time in fine ticks. Each term needs distinct reactants.

    RK4 divides each panel of at most 32 fine ticks into equal substeps.
    No clipping or renormalization. Reject nonphysical intermediate stages.
    """
    if any(type(i) is not int or i <= 0 for i in (side, subdivisions)):
        raise ValueError("positive integer side and subdivisions required")
    if not ticks or ticks[0] != 0 or any(type(t) is not int for t in ticks) or ticks != sorted(set(ticks)):
        raise ValueError("ticks must strictly increase from zero")
    if any(s not in SPECIES or type(n) is not int or n < 0 for s, n in initial.items()):
        raise ValueError("species or initial count")
    for r in network:
        if (not math.isfinite(r.k) or r.k < 0 or r.reactants[0] == r.reactants[1]
                or any(s not in SPECIES for s in (*r.reactants, *r.products))):
            raise ValueError("invalid elementary reaction")
    # 1 cm^3 = 10^24 Å^3, 1 s = 10^15 fs. Each reaction has distinct reactants.
    scale = 1e9 / side**3

    def slope(y: dict[str, float]) -> tuple[dict[str, float], list[float]]:
        fluxes: list[float] = []
        change = dict.fromkeys(SPECIES, 0.0)
        for r in network:
            a, b = r.reactants
            flux = scale * r.k * y[a] * y[b]
            fluxes.append(flux)
            change[a] -= flux
            change[b] -= flux
            for product in r.products:  # Preserve multiplicity, e.g. 2 OH.
                change[product] += flux
        return change, fluxes

    def advance(y: dict[str, float], dy: dict[str, float], dt: float) -> dict[str, float]:
        out = {s: y[s] + dt * dy[s] for s in SPECIES}
        if any(value < 0 or not math.isfinite(value) for value in out.values()):
            raise ArithmeticError("nonphysical RK4 stage")
        return out

    now = 0
    y = {s: float(initial.get(s, 0)) for s in SPECIES}
    result = {now: y}
    extent = [0.0] * len(network)
    flows = {now: tuple(extent)}
    for stop in ticks[1:]:
        while now < stop:
            width = min(32, stop - now)
            step = width * DT_FS / (8 * subdivisions)
            for _ in range(subdivisions):
                k1, f1 = slope(y)
                k2, f2 = slope(advance(y, k1, step / 2))
                k3, f3 = slope(advance(y, k2, step / 2))
                k4, f4 = slope(advance(y, k3, step))
                total = {s: k1[s] + 2 * (k2[s] + k3[s]) + k4[s] for s in SPECIES}
                y = advance(y, total, step / 6)
                for j, (a, b, c, d) in enumerate(zip(f1, f2, f3, f4, strict=True)):
                    extent[j] += (a + 2 * b + 2 * c + d) * (step / 6)
            now += width
        result[stop] = y
        flows[stop] = tuple(extent)
    return result, flows
