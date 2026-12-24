"""Quantum records for the Schwinger automaton: the pass rule and how anyone re-checks a run.

Same idea as simtheory.quantum.record (the quantum walk's blocks): the verdict is statistical, but
it is recomputed byte for byte on any machine, because the targets are exact fractions from the
integer contract (simtheory.contracts.schwinger) and the bootstrap draws from a counter-based
SplitMix64 stream. No qiskit, no numpy.

STATUS: DRAFT, SUPERSEDED. PREREG_DRAFT below was a proposal built from snapshot dry runs
(runs/2026-12-12_schwinger_plan.md). The contract owner's review (2026-12-13) withheld the freeze: the
bootstrap bound described below is not a coverage guarantee, and five more findings. The rule for any
hardware run is simtheory.quantum.schwinger_v1. This module stays so that the draft's dry-run records
still verify, and because v1 reuses its exact targets. No hardware data is valid under it.

Two tests per circuit, on the shots whose total charge is 0 (charge is conserved by every gate, so
any other shot is a detected error; the discarded fraction is recorded, and a circuit that discards
more than `max_discard` fails outright):

  A, agreement.     |density(hardware) - density(exact)| has a bootstrap upper bound below `margin`.
                    The margin (1/20) is smaller than the smallest gap between the model and the
                    same model with the electric field switched off at any registered tick (0.076),
                    so passing A at a tick also rules out the field-free model at that tick.
  B, the field.     S = TV(p_hw, q) - ratio * TV(p_hw, f) has a bootstrap upper bound below 0, where q
                    is the exact distribution and f the exact field-free one: the device output is
                    clearly closer to quantum electrodynamics than to free fermions. Registered
                    only at ticks where q and f are far apart.

Both bounds are the largest value among `bootstrap` resamples of the raw shots (discarded shots
included, so the kept count varies between resamples). Why the largest: the k-th smallest of B
resamples is exceeded with probability (B + 1 - k) / (B + 1), so the 999th of 1000, the usual reading
of "99.9%", really is a 99.8% bound (0.21% false passes were measured with it); the largest of 1000 is
the honest 99.9% bound (expected 1/1001). Grok's review of PR 34 asked for this to be tightened.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Any

from simtheory.contracts import schwinger as sw
from simtheory.quantum import record as R
from simtheory.quantum import record_engine as E

SCHEMA = "simtheory.schwinger_record/0-draft"
CONTRACT = "CONTRACT_Schwinger_v0.1 (draft)"

PREREG_DRAFT: dict[str, Any] = {
    "id": "schwinger-n4-draft1",
    "status": "DRAFT, not frozen: hardware submission is refused until a frozen version replaces this",
    "sites": 4,
    "triple": [40, 9, 41],
    "hop": 2,
    "mass": 1,
    "field": 2,
    "ticks": [2, 3, 4, 5, 6, 7],
    "field_ticks": [3, 4, 5, 6, 7],
    "shots": 8192,
    "postselect": "total charge 0",
    "max_discard": "1/2",
    "margin": "1/20",
    "ratio": "1/2",
    "bootstrap": 1000,
    "quantile": "1/1",
    "seed": 20261213,
    "family": ("the run passes only if all 11 tests pass (A at 6 ticks, B at 5), so a false run-level pass needs "
               "every test to pass, including whichever one is false; each test's bound is the largest of 1000 "
               "bootstrap resamples (expected false-pass rate 1/1001 if the bootstrap were exact; the measured "
               "rate at the boundary is in runs/2026-12-12_schwinger_plan.md); a statement about one tick alone "
               "carries that per-test rate, not a simultaneous one"),
    "device": "IBM Heron r2 or newer",
    "policy": ("one job holding all circuits on the least busy eligible device at submission; a failed or cancelled "
               "job is logged and resubmitted unchanged; the first completed job is the result and is published "
               "whatever it shows; no mitigation other than the registered charge postselection"),
    "run_rule": "every registered test passes",
}


def params_of(prereg: dict[str, Any]) -> sw.Params:
    a, b, c = prereg["triple"]
    return sw.Params(prereg["sites"], (a, b, c), prereg["hop"], prereg["mass"], prereg["field"])


def targets(tick: int, prereg: dict[str, Any]) -> tuple[dict[int, Fraction], dict[int, Fraction], Fraction]:
    """Exact (model distribution, field-free distribution, model density) at a tick, final diagonal dropped."""
    p = params_of(prereg)
    q = sw.run(tick, p, final_diagonal=False)
    f = sw.run(tick, p.free(), final_diagonal=False)
    return q.distribution(), f.distribution(), q.density()


def basis_counts(raw: dict[str, int]) -> dict[int, int]:
    """Bitstrings as qiskit prints them (highest qubit first) -> counts by basis index (qubit 0 = bit 0)."""
    out: dict[int, int] = {}
    for bits, n in raw.items():
        z = int(bits.replace(" ", ""), 2)
        out[z] = out.get(z, 0) + n
    return out


def _stats(counts: dict[int, int], sites: int, q: dict[int, Fraction], f: dict[int, Fraction], nu: Fraction,
           ratio: Fraction) -> tuple[Fraction, Fraction]:
    """(|density - exact|, S) on the charge-0 shots; (1, 1) if none were kept."""
    kept = {z: c for z, c in counts.items() if sw.charge(z, sites) == 0}
    if not kept:
        return Fraction(1), Fraction(1)
    return abs(sw.density_of_counts(kept, sites) - nu), R.tv(kept, q) - ratio * R.tv(kept, f)


def bootstrap_uppers(counts: dict[int, int], sites: int, q: dict[int, Fraction], f: dict[int, Fraction],
                     nu: Fraction, ratio: Fraction, n_boot: int, quantile: Fraction,
                     seed: int) -> tuple[Fraction, Fraction]:
    """Upper bounds of both statistics from the same resamples; stream as in record.bootstrap_upper."""
    devs, ss = [], []
    for boot in E.resamples(counts, n_boot, seed):
        d, s = _stats(boot, sites, q, f, nu, ratio)
        devs.append(d)
        ss.append(s)
    devs.sort()
    ss.sort()
    idx = -(-quantile.numerator * n_boot // quantile.denominator) - 1
    return devs[idx], ss[idx]


def evaluate(counts: dict[int, int], tick: int, prereg: dict[str, Any]) -> dict[str, Any]:
    sites = prereg["sites"]
    q, f, nu = targets(tick, prereg)
    ratio, quant = Fraction(prereg["ratio"]), Fraction(prereg["quantile"])
    total = sum(counts.values())
    kept = {z: c for z, c in counts.items() if sw.charge(z, sites) == 0}
    discard = 1 - Fraction(sum(kept.values()), total)
    dev, s = _stats(counts, sites, q, f, nu, ratio)
    dev_up, s_up = bootstrap_uppers(counts, sites, q, f, nu, ratio, prereg["bootstrap"], quant,
                                    prereg["seed"] + tick)
    usable = discard <= Fraction(prereg["max_discard"])
    pass_a = usable and dev_up < Fraction(prereg["margin"])
    field_tick = tick in prereg["field_ticks"]
    pass_b = usable and s_up < 0
    return {
        "discard": R.frac(discard),
        "density_raw": R.frac(sw.density_of_counts(counts, sites)),
        "density_kept": R.frac(sw.density_of_counts(kept, sites)) if kept else None,
        "density_exact": R.frac(nu),
        "density_free": R.frac(sum((p * sw.particles(z, sites) for z, p in f.items()), Fraction(0)) / sites),
        "deviation": R.frac(dev),
        "deviation_upper": R.frac(dev_up),
        "tv_model_vs_free": R.frac(R.tv_exact(q, f)),
        "stat": R.frac(s),
        "stat_upper": R.frac(s_up),
        "pass_agreement": pass_a,
        "pass_field": pass_b if field_tick else None,
        "pass": pass_a and (pass_b or not field_tick),
    }


_ENGINE = E.Engine(SCHEMA, CONTRACT, "all",
                   lambda raw, t, p: evaluate(basis_counts(raw), t, p),
                   lambda t, p: p["sites"])


def build(tick: int, raw_counts: dict[str, int], backend: dict[str, Any], circuit: dict[str, Any],
          readout: dict[str, Any], parent: str | None, prereg: dict[str, Any] | None = None,
          software: dict[str, str] | None = None) -> dict[str, Any]:
    return _ENGINE.build(tick, raw_counts, backend, circuit, readout, parent,
                         PREREG_DRAFT if prereg is None else prereg, software)


def run_verdict(records: list[dict[str, Any]], prereg: dict[str, Any] | None = None) -> bool:
    """Every registered tick is present and passes, and the records verify under `prereg` (by default the
    registration the records carry, which verify() checks against their stored hash).

    Never True for records that fail verify(): stored pass flags are not trusted (review finding P1-SCHW-07).
    This draft rule carries no hardware verdict; schwinger_v1.accept() is the one verdict for hardware runs.
    """
    if not records or verify(records, records[0].get("prereg") if prereg is None else prereg):
        return False
    passed = {r["ticks"]: r["result"]["pass"] for r in records}
    return all(passed.get(t) is True for t in records[0]["prereg"]["ticks"])


def verify(records: list[dict[str, Any]], prereg: dict[str, Any] | None = None, recompute: bool = True,
           calibration: bytes | None = None) -> list[str]:
    """Return consistency errors. Counts alone cannot prove hardware origin."""
    return _ENGINE.verify(records, PREREG_DRAFT if prereg is None else prereg, recompute, calibration)
