"""Frozen gas-phase references for off-ledger diagnostics only (XB, 2026-12-30).

Primary coefficients are in number-density units. T is in kelvin, E/R in
kelvin, and A carries the displayed k units times K**(-n). Limiting rates
do not model falloff. Never compare a residence fraction directly to k_inf.
Source locators refer to printed page numbers and the reaction on that row.

B05 = Baulch et al., JPCRD 34 (2005), https://srd.nist.gov/jpcrdreprint/1.1748524.pdf
TH86 = Tsang & Hampson, JPCRD 15 (1986), https://srd.nist.gov/jpcrdreprint/1.555759.pdf
B05 error limits are +/- delta log10 k. Use 10**delta as a factor. When
limits rise, report both endpoint factors without inventing an interpolation.
These are evaluation uncertainties, not standard deviations or extrapolation bounds.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from types import MappingProxyType
from typing import Final, Literal, NamedTuple

B05: Final = "10.1063/1.1748524"
TH86: Final = "10.1063/1.555759"
BI: Final = "cm^3 molecule^-1 s^-1"
TER: Final = "cm^6 molecule^-2 s^-1"
UNI: Final = "s^-1"


class Term(NamedTuple):
    A: float
    n: float
    E_over_R: float


def _temperature(t: float) -> None:
    if isinstance(t, bool) or not math.isfinite(t) or t <= 0:
        raise ValueError("expected positive finite kelvin")


@dataclass(frozen=True, slots=True)
class Rate:
    reaction: str
    terms: tuple[Term, ...]
    valid_K: tuple[int, int]
    # Factors at lower and upper validity limits, respectively.
    factors: tuple[float, float]
    row: str
    doi: str = B05
    units: str = BI
    limit: str = "bimolecular"
    scale: float = 1.0  # common printed multiplier outside the sum (B05 p.797)

    def in_range(self, t: float) -> bool:
        return self.valid_K[0] <= t <= self.valid_K[1]

    def k(self, t: float, *, extrapolate: bool = False) -> float:
        _temperature(t)
        if not extrapolate and not self.in_range(t):
            raise ValueError(f"{self.reaction} outside {self.valid_K} K")
        return self.scale * sum(a * t**n * math.exp(-e / t) for a, n, e in self.terms)


def _errors(lo: float, hi: float | None = None) -> tuple[float, float]:
    return 10**lo, 10**(lo if hi is None else hi)


# IDs 1..7 preserve the exact RM-15 registration, including the *high* T
# branch alone for #6. Multiple Term entries within a Rate are additive.
RATES: Final = MappingProxyType({
    1: Rate("OH+H2 -> H2O+H", (Term(3.6e-16, 1.52, 1740),), (250, 2500),
            _errors(0.1, 0.3), "4.1 p.782 OH radical reactions"),
    2: Rate("O+H2 -> OH+H", (Term(6.34e-12, 0, 4000), Term(1.46e-9, 0, 9650)),
            (298, 3300), _errors(0.2), "4.1 p.777 O atom reactions, bracketed pair"),
    3: Rate("H+O2 -> OH+O", (Term(3.43e-10, -0.097, 7560),), (800, 3500),
            _errors(0.1, 0.2), "4.1 p.780 H atom reactions, first row"),
    4: Rate("H+HO2 -> 2OH", (Term(7.4e-10, 0, 700),), (250, 1000),
            _errors(0.15), "4.1 p.780 H+HO2 second product row"),
    5: Rate("H+HO2 -> H2+O2", (Term(1.75e-10, 0, 1030),), (250, 1000),
            _errors(0.3), "4.1 p.780 H+HO2 first product row"),
    6: Rate("OH+HO2 -> H2O+O2", (Term(1.54e-8, 0, 8810),), (1300, 2000),
            _errors(0.5), "4.1 p.783 OH+HO2 second (high-T) line"),
    7: Rate("H+O2 (+M) -> HO2 (+M)", (Term(0.32, 0.56, 0), Term(2.9e4, -1.7, 0)),
            (298, 1500), _errors(0.5), "4.2 p.797 H+O2 k_inf, bracket times 1e-11",
            limit="k_inf", scale=1e-11),
    8: Rate("H+H+Ar -> H2+Ar", (Term(1.8e-30, -1, 0),), (200, 2500),
            _errors(0.5), "4.2 p.797 H+H k0(Ar)", units=TER, limit="k0(Ar)"),
    9: Rate("O+O+Ar -> O2+Ar", (Term(5.2e-35, 0, -900),), (200, 4000),
            (1.3, 1.3), "section 2 p.1091 row 5,5 (M=Ar), see p.1112", TH86, TER, "k0(Ar)"),
    10: Rate("H+OH+Ar -> H2O+Ar", (Term(2.3e-26, -2, 0),), (300, 3000),
             _errors(0.3), "4.2 p.797 H+OH k0(Ar)", units=TER, limit="k0(Ar)"),
    11: Rate("H2O2 (+M) -> 2OH (+M)", (Term(3e14, 0, 24400),), (1000, 1500),
             _errors(0.5), "4.3 p.800 H2O2 k_inf", units=UNI, limit="k_inf"),
})

# Distinct fits. The first two are alternatives to, never summands of, #6 and #11.
OH_HO2_COLD: Final = Rate("OH+HO2 -> H2O+O2", (Term(4.8e-11, 0, -250),), (250, 400),
                           _errors(0.2), "4.1 p.783 OH+HO2 first (low-T) line")
H2O2_LOW: Final = Rate("H2O2+Ar -> 2OH+Ar", (Term(3.8e-8, 0, 21960),), (1000, 1500),
                       _errors(0.2), "4.3 p.800 H2O2 k0(Ar)", limit="k0(Ar)")
H_HO2_OTHER: Final = Rate("H+HO2 -> H2O+O", (Term(2.4e-12, 0, 0),), (298, 298),
                          _errors(0.5), "4.1 p.780 H+HO2 third product, single point only")


def k(channel: int, t: float, *, extrapolate: bool = False) -> float:
    """Evaluate one numbered reference, with explicit opt-in to extrapolation."""
    return RATES[channel].k(t, extrapolate=extrapolate)


# Independent source audit of the disputed rows, in *native* ChemKin units.
# Smith, Tao & Wang (2016). The site gives no model DOI. DOIs below identify
# background references named on the trial page, not the optimized parameters.
# Trial and release T-validity unverified. f describes only a trial prior.
TRIAL: Final = "https://web.stanford.edu/group/haiwanglab/FFCM1/pages/trialrates.html"
RELEASE: Final = "https://web.stanford.edu/group/haiwanglab/FFCM1/download/mech-FFCM1"
# Exact SI definitions (2019 SI, BIPM SI Brochure 9, Table 1), thermochemical cal.
NA: Final = 6.02214076e23
R_CAL: Final = NA * 1.380649e-23 / 4.184
Model = Literal["trial", "release"]


class Chemkin(NamedTuple):
    trial_A: float
    release_A: float
    n: float
    E_cal_mol: int
    trial_f: float
    source: str
    background_doi: str


# Trial row number -> same reaction in release v1.0c (2016-05-31), lines
# 58,59,60,62,64 respectively, counting the initial '!' as line 1.
FFCM: Final = MappingProxyType({
    16: Chemkin(3.68e6, 2.945e6, 2.087, -1455, 2, "HO2+H=H2+O2 MSH00", "10.1016/S0082-0784(00)80543-3"),
    17: Chemkin(7.08e13, 5.888e13, 0, 300, 2, "HO2+H=2OH MKY99",
                "10.1002/(SICI)1097-4601(1999)31:2<113::AID-KIN5>3.0.CO;2-0"),
    18: Chemkin(1.45e12, 1.632e12, 0, 0, 3, "HO2+H=O+H2O BBC05", B05),
    20: Chemkin(7e12, 7.347e12, 0, -1093, 1.6, "HO2+OH=H2O+O2 HLS13 low", "10.1016/j.proci.2012.06.108"),
    21: Chemkin(4.5e14, 4.534e14, 0, 10930, 1.35, "HO2+OH=H2O+O2 HLS13 high", "10.1016/j.proci.2012.06.108"),
})


def ffcm_k(channel: int, t: float, model: Model) -> float:
    """Sensitivity only, unverified T range. Channel 18 denotes the third H+HO2 product."""
    _temperature(t)
    if model not in ("trial", "release"):
        raise ValueError("unknown FFCM-1 source")
    total = 0.0
    for idx in {4: (17,), 5: (16,), 6: (20, 21), 18: (18,)}[channel]:
        row = FFCM[idx]
        a = row.trial_A if model == "trial" else row.release_A
        total += a * t**row.n * math.exp(-row.E_cal_mol / (R_CAL * t))
    return total / NA


def branching(t: float, *, extrapolate: bool = False) -> tuple[float, float]:
    """B05 conditional event fractions (2OH, H2+O2) among RM-15 channels 4 and 5."""
    a, b = (k(c, t, extrapolate=extrapolate) for c in (4, 5))
    return a / (a + b), b / (a + b)


def ffcm_branching(t: float, model: Model, *, include_other: bool = False) -> tuple[float, ...]:
    """Model event fractions (2OH, H2+O2[, O+H2O]), T validity unverified."""
    rates = [ffcm_k(c, t, model) for c in ((4, 5, 18) if include_other else (4, 5))]
    return tuple(x / sum(rates) for x in rates)
