"""RM-27b composite decision. All floating-point reporting is off the ledger."""

from __future__ import annotations

import math
from fractions import Fraction

TEMPERATURES = (1000, 1500, 2000)
Row = tuple[int, int, int, int, int, float, float]
HEADER = (
    "T N hits below_ZPE kept ever_HOCO residents resident_fraction below_fraction "
    "raw_MC_rel_sigma k_raw k_filtered k_ref raw_ratio filtered_ratio "
    "raw_rate_ok filtered_rate_ok residence_ok ZPE_ok MC_ok "
    "next_T raw_slope_K filtered_slope_K ref_slope_K raw_slope_ok verdict"
)


def _rates(row: Row) -> tuple[Fraction, Fraction, Fraction]:
    n, hits, below, ever, running, flux, ref = row
    if (any(type(x) is not int for x in row[:5])
            or not (n > 0 and 0 <= below <= hits <= n and 0 <= running <= ever <= n)
            or running + hits > n):
        raise ValueError("invalid RM-27b counts")
    if any(type(x) not in (int, float) or not math.isfinite(x) or x <= 0 for x in (flux, ref)):
        raise ValueError("invalid rate scale or reference")
    # Preserve the supplied binary values. Only products are removed by the cut.
    unit = Fraction(flux) / n
    return hits * unit, (hits - below) * unit, Fraction(ref)


def _slope(a: Fraction, b: Fraction, dx: float) -> float | None:
    if not a or not b:
        return None
    ratio = b / a
    if Fraction(1, 2) < ratio < 2:
        return math.log1p(float(ratio - 1)) / dx
    return (math.log(ratio.numerator) - math.log(ratio.denominator)) / dx


def _slope_ok(a: Fraction, b: Fraction, ref_a: Fraction, ref_b: Fraction) -> bool:
    # The common inverse-temperature interval cancels. Compare log ratios
    # inclusively without rounding at 0.75 and 1.25, for either slope sign.
    if not a or not b or ref_a == ref_b:
        return False
    q = ref_b / ref_a
    lo, hi = sorted((q**3, q**5))
    return lo <= (b / a)**4 <= hi


def score(rows: dict[int, Row]) -> list[tuple[object, ...]]:
    """Return TSV rows for the frozen three-temperature decision.

    Each input has N, products, products below endpoint ZPE, launches ever in
    HOCO, launches still in HOCO at timeout, electronically weighted disk flux
    and reference rate. Both rate scales use cm³ molecule⁻¹ s⁻¹. The interval
    on each row ends at next_T. None denotes an undefined or absent quantity.
    """
    if set(rows) != set(TEMPERATURES) or any(type(t) is not int for t in rows):
        raise ValueError("expected exactly 1000, 1500, 2000 K")
    rates = {t: _rates(row) for t, row in rows.items()}
    table: list[tuple[object, ...]] = []
    passed = True
    for i, t in enumerate(TEMPERATURES):
        n, hits, below, ever, running, _, _ = rows[t]
        raw, filtered, ref = rates[t]
        raw_ok = ref <= 3 * raw and raw <= 3 * ref
        filtered_ok = ref <= 3 * filtered and filtered <= 3 * ref
        residence_ok = 50 * running < ever
        zpe_ok = 20 * below < 3 * hits
        mc_ok = 400 * (n - hits) < 9 * n * hits
        gates = (raw_ok, filtered_ok, residence_ok, zpe_ok, mc_ok)
        passed = passed and all(gates)
        interval: tuple[object, ...] = (None,) * 5
        if i + 1 < len(TEMPERATURES):
            u = TEMPERATURES[i + 1]
            dx = 1 / u - 1 / t
            raw_u, filtered_u, ref_u = rates[u]
            good = _slope_ok(raw, raw_u, ref, ref_u)
            passed = passed and good
            interval = (u, _slope(raw, raw_u, dx), _slope(filtered, filtered_u, dx),
                        _slope(ref, ref_u, dx), int(good))
        table.append((
            t, n, hits, below, hits - below, ever, running,
            running / ever if ever else None, below / hits if hits else None,
            math.sqrt((n - hits) / (n * hits)) if hits else None,
            float(raw), float(filtered), float(ref), float(raw / ref), float(filtered / ref),
            *map(int, gates), *interval,
        ))
    return [(*row, "PASS" if passed else "FAIL") for row in table]
