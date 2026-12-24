"""Would a clean device running the WRONG model pass the Schwinger registration?

A pass rule is only worth hardware time if nearby wrong models fail it. This script takes the rule of
simtheory.quantum.schwinger_v1 (tests A, B and C at the registered ticks) and feeds it the noiseless output
of models that differ from the contract in one respect: a wrong coupling, a wrong sign, a wrong gate order,
the continuous-time Hamiltonian instead of the automaton, pure noise, and readout decay on one qubit.

For each case it prints the value every registered statistic converges to with unlimited shots:

  A   |density - exact density|                    passes in the limit if below the margin (1/20)
  B   S = TV(p, q) - ratio * TV(p, f)              passes in the limit if below 0
  C   TV(p, q)                                     passes in the limit if below the ceiling (1/10)

and, in the last column, an APPROXIMATE LOCAL SHOT-NOISE SEPARATION: for the test that rejects the case most
strongly, how far the limiting value lies on the failing side of the pass threshold at the registered shot
count, in units of a one-sigma shot noise from a first-order (delta-method) estimate. It is a sensitivity
diagnostic only. Total variation and absolute values are not differentiable everywhere, the distance is to
the finite-shot threshold and not to the null boundary, and the number must not be read as a Gaussian
significance or turned into a p-value. The formal false-pass guarantee is the finite-sample inequality in
schwinger_v1, nothing here.

The wrong models are simulated with a small dense NumPy simulator written here, independent of the exact
integer contract. As a check of that simulator, the unmodified model must reproduce the contract's exact
distribution to 1e-12 at every tick; the script stops if it does not.

Usage: python experiments/schwinger_wrong_models.py [--json out.json]
Needs numpy only (no qiskit, no account, no hardware).
"""

from __future__ import annotations

import argparse
import json
import math
from fractions import Fraction
from typing import Any

import numpy as np

from simtheory.contracts import schwinger as sw
from simtheory.quantum import schwinger_record as SR
from simtheory.quantum import schwinger_v1 as V


def hop_matrix(n: int, bond: int, theta: float) -> np.ndarray:
    """exp(-i theta (XX + YY) / 2) on sites bond, bond + 1."""
    dim = 1 << n
    u = np.zeros((dim, dim), dtype=complex)
    mask = (1 << bond) | (1 << (bond + 1))
    for z in range(dim):
        if (z & mask) in (0, mask):
            u[z, z] = 1
        else:
            u[z, z] = math.cos(theta)
            u[z ^ mask, z] = -1j * math.sin(theta)
    return u


def diagonal(n: int, mu: float, kappa: float) -> np.ndarray:
    return np.array([np.exp(-1j * (mu * sw.particles(z, n) + kappa * sw.field_energy(z, n)))
                     for z in range(1 << n)])


def automaton(n: int, ticks: int, theta: float, mu: float, kappa: float, order: str = "even-odd-diag",
              start: int | None = None) -> np.ndarray:
    """Outcome probabilities after `ticks` ticks. order names the sequence inside one tick."""
    even, odd = list(range(0, n - 1, 2)), list(range(1, n - 1, 2))
    psi = np.zeros(1 << n, dtype=complex)
    psi[sw.vacuum(n) if start is None else start] = 1
    d = diagonal(n, mu, kappa)
    for _ in range(ticks):
        for part in order.split("-"):
            if part == "diag":
                psi = d * psi
            else:
                for b in (even if part == "even" else odd):
                    psi = hop_matrix(n, b, theta) @ psi
    return np.abs(psi) ** 2


def continuous(n: int, ticks: int, theta: float, mu: float, kappa: float) -> np.ndarray:
    """The continuous-time Hamiltonian at the same total time (what the automaton approximates)."""
    dim = 1 << n
    h = np.zeros((dim, dim))
    for z in range(dim):
        h[z, z] = mu * sw.particles(z, n) + kappa * sw.field_energy(z, n)
        for b in range(n - 1):
            mask = (1 << b) | (1 << (b + 1))
            if (z & mask) not in (0, mask):
                h[z ^ mask, z] += theta
    val, vec = np.linalg.eigh(h)
    psi0 = np.zeros(dim)
    psi0[sw.vacuum(n)] = 1
    psi = vec @ (np.exp(-1j * val * ticks) * (vec.T @ psi0))
    return np.abs(psi) ** 2


def limit_stats(p: np.ndarray, tick: int, prereg: dict[str, Any]) -> dict[str, float]:
    """The registered statistics on the exact output distribution p (unlimited shots), after postselection."""
    n = prereg["sites"]
    q, f, nu = SR.targets(tick, prereg)
    keep = np.array([sw.charge(z, n) == 0 for z in range(1 << n)])
    kept = float(p[keep].sum())
    if kept <= 0:
        return {"discard": 1.0, "dev": 1.0, "S": 1.0, "TV": 1.0, "sd_dev": 0.0, "sd_S": 0.0, "sd_TV": 0.0, "K": 0.0}
    pk = np.where(keep, p, 0) / kept
    qv = np.array([float(q.get(z, 0)) for z in range(1 << n)])
    fv = np.array([float(f.get(z, 0)) for z in range(1 << n)])
    parts = np.array([sw.particles(z, n) for z in range(1 << n)]) / n
    ratio = float(Fraction(prereg["ratio"]))
    dens = float(pk @ parts)
    dev = abs(dens - float(nu))
    tv = 0.5 * float(np.abs(pk - qv).sum())
    s = tv - ratio * 0.5 * float(np.abs(pk - fv).sum())
    # One-sigma shot noise of each statistic at the registered shot count (delta method; kept shots only).
    shots = prereg["shots"] * kept
    gt = 0.5 * np.sign(pk - qv)
    gs = gt - ratio * 0.5 * np.sign(pk - fv)

    def sd(g: np.ndarray) -> float:
        return math.sqrt(max(float(pk @ g ** 2) - float(pk @ g) ** 2, 0.0) / shots)
    return {"discard": 1 - kept, "dev": dev, "S": s, "TV": tv, "sd_dev": sd(parts), "sd_S": sd(gs), "sd_TV": sd(gt),
            "K": shots}


def decay(p: np.ndarray, n: int, e: float, qubits: list[int] | None = None) -> np.ndarray:
    """Readout decay: each listed qubit (default all) that should read 1 reads 0 with probability e.

    On all qubits alike this cannot bias the kept distribution: every charge-0 outcome has the same number
    of 1s, so each survives with the same probability. On one qubit only it is state-dependent leakage: the
    outcomes with a 1 on that qubit are thinned and the others are not, which is the reviewer's worry.
    """
    out = p.copy()
    for b in (range(n) if qubits is None else qubits):
        nxt = out.copy()
        for z in range(1 << n):
            if z >> b & 1:
                nxt[z] -= e * out[z]
                nxt[z ^ (1 << b)] += e * out[z]
        out = nxt
    return out


def models(prereg: dict[str, Any]) -> list[tuple[str, Any]]:
    p = SR.params_of(prereg)
    a, b, _ = p.triple
    al = math.atan2(b, a)
    n, th, mu, ka = p.sites, p.hop * al, p.mass * al, p.field * al
    dim = 1 << n
    keep = np.array([sw.charge(z, n) == 0 for z in range(dim)], dtype=float)

    def auto(**kw: Any) -> Any:
        args = {"theta": th, "mu": mu, "kappa": ka, "order": "even-odd-diag", "start": None}
        args.update(kw)
        return lambda t: automaton(n, t, args["theta"], args["mu"], args["kappa"], args["order"], args["start"])

    return [
        ("the contract itself (control: must pass)", auto()),
        ("field switched off (free fermions)", auto(kappa=0.0)),
        ("field at half strength", auto(kappa=ka / 2)),
        ("field at 3/4 strength", auto(kappa=0.75 * ka)),
        ("field at 5/4 strength", auto(kappa=1.25 * ka)),
        ("field at double strength", auto(kappa=2 * ka)),
        ("field with the wrong sign", auto(kappa=-ka)),
        ("mass switched off", auto(mu=0.0)),
        ("mass at double strength", auto(mu=2 * mu)),
        ("mass with the wrong sign", auto(mu=-mu)),
        ("mass and field with the wrong sign", auto(mu=-mu, kappa=-ka)),
        ("hopping at half strength", auto(theta=th / 2)),
        ("hopping at 3/4 strength", auto(theta=0.75 * th)),
        ("hopping at 5/4 strength", auto(theta=1.25 * th)),
        ("odd bonds before even bonds", auto(order="odd-even-diag")),
        ("phase before the hops", auto(order="diag-even-odd")),
        ("continuous-time Hamiltonian, same total time", lambda t: continuous(n, t, th, mu, ka)),
        ("no evolution (device returns the start state)", lambda t: automaton(n, 0, th, mu, ka)),
        ("uniform noise on all 16 outcomes", lambda t: np.full(dim, 1 / dim)),
        ("uniform noise inside the charge-0 sector", lambda t: keep / keep.sum()),
        ("contract mixed half and half with uniform noise", lambda t: 0.5 * auto()(t) + 0.5 / dim),
        ("contract mixed 3 to 1 with uniform noise", lambda t: 0.75 * auto()(t) + 0.25 / dim),
        ("contract, 15% readout decay on every qubit", lambda t: decay(auto()(t), n, 0.15)),
        ("contract, 30% readout decay on qubit 0 only", lambda t: decay(auto()(t), n, 0.3, [0])),
        ("contract, 30% readout decay on qubit 1 only", lambda t: decay(auto()(t), n, 0.3, [1])),
        ("contract, 30% readout decay on qubit 2 only", lambda t: decay(auto()(t), n, 0.3, [2])),
        ("contract, 30% readout decay on qubit 3 only", lambda t: decay(auto()(t), n, 0.3, [3])),
        ("no field, worst single-qubit 30% decay", ("worst", [
            (lambda t, q=q: decay(auto(kappa=0.0)(t), n, 0.3, [q])) for q in range(n)])),
        ("half field, worst single-qubit 30% decay", ("worst", [
            (lambda t, q=q: decay(auto(kappa=ka / 2)(t), n, 0.3, [q])) for q in range(n)])),
        ("3/4 field, worst single-qubit 30% decay", ("worst", [
            (lambda t, q=q: decay(auto(kappa=0.75 * ka)(t), n, 0.3, [q])) for q in range(n)])),
        ("5/4 field, worst single-qubit 30% decay", ("worst", [
            (lambda t, q=q: decay(auto(kappa=1.25 * ka)(t), n, 0.3, [q])) for q in range(n)])),
    ]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=None)
    args = ap.parse_args()
    prereg = V.PREREG
    n, ticks, field_ticks = prereg["sites"], prereg["ticks"], prereg["field_ticks"]
    margin, ceiling = float(Fraction(prereg["margin"])), float(Fraction(prereg["ceiling"]))
    ratio, max_discard = float(Fraction(prereg["ratio"])), float(Fraction(prereg["max_discard"]))
    ln_a, ln_b = float(Fraction(prereg["ln_a"])), float(Fraction(prereg["ln_b"]))
    print(f"registration '{prereg['id']}': {n} sites, ticks {ticks}, test B at {field_ticks}, {prereg['shots']} shots; "
          f"A: density within {prereg['margin']}; B: S below 0 (ratio {prereg['ratio']}); C: distance below "
          f"{prereg['ceiling']}; discard limit {prereg['max_discard']}")

    all_models = models(prereg)
    worst = 0.0
    for t in ticks:                                   # the simulator against the exact contract
        q, _, _ = SR.targets(t, prereg)
        p = all_models[0][1](t)
        worst = max(worst, max(abs(p[z] - float(q.get(z, 0))) for z in range(1 << n)))
    print(f"simulator check: largest difference from the exact contract over all ticks and outcomes = {worst:.1e}")
    if worst > 1e-12:
        raise SystemExit("the NumPy simulator does not reproduce the contract; nothing below can be trusted")

    tests = [("A", t) for t in ticks] + [("B", t) for t in field_ticks] + [("C", t) for t in ticks]
    out: list[dict[str, Any]] = []
    print("\nValue each registered statistic converges to. * = that test fails even with unlimited shots.")
    print("model".ljust(46) + "".join(f"  {k}{t}    " for k, t in tests) + " failed   approx. shot-noise separation")
    def score(fn: Any) -> tuple[dict[int, dict[str, float]], list[str], list[str], list[float]]:
        stats = {t: limit_stats(fn(t), t, prereg) for t in ticks}
        cells, fails, sig = [], [], []
        for kind, t in tests:
            st = stats[t]
            usable = st["discard"] <= max_discard and st["K"] > 0
            if not usable:
                cells.append("  disc* ")
                fails.append(f"{kind}{t}")
                sig.append(math.inf)
                continue
            # value, the value it must stay below with unlimited shots, and with the registered shots
            if kind == "A":
                val, lim, rad, sd = st["dev"], margin, math.sqrt(ln_a / (2 * st["K"])), st["sd_dev"]
            elif kind == "B":
                val, lim, rad, sd = st["S"], 0.0, (1 + ratio) * math.sqrt(ln_b / (2 * st["K"])), st["sd_S"]
            else:
                val, lim, rad, sd = st["TV"], ceiling, math.sqrt(ln_b / (2 * st["K"])), st["sd_TV"]
            fail = not val < lim
            if fail:
                fails.append(f"{kind}{t}")
            # how far the expected statistic sits on the failing side of the registered-shots threshold, in sigma
            sig.append((val - (lim - rad)) / sd if sd > 0 else (math.inf if val >= lim - rad else -math.inf))
            cells.append(f"{val:+7.3f}{'*' if fail else ' '}")
        return stats, cells, fails, sig

    for name, fn in all_models:
        if isinstance(fn, tuple):                     # several variants: report the one rejected least strongly
            stats, cells, fails, sig = min((score(v) for v in fn[1]), key=lambda r: max(r[3]))
        else:
            stats, cells, fails, sig = score(fn)
        strongest = max(sig)
        entry = {"model": name, "ticks": stats, "failed": fails, "passes_in_limit": not fails,
                 "strongest_failure_sigma": strongest}
        out.append(entry)
        verdict = "PASSES" if not fails else f"{len(fails):2d}/{len(tests)}"
        if strongest == math.inf:
            tail = "discard limit"
        elif strongest >= 5:
            tail = f"{strongest:6.1f} sigma"
        elif strongest > 0:
            tail = f"{strongest:6.1f} sigma (borderline)"
        else:
            tail = "passes at the registered shots"
        print(name.ljust(46) + "".join(cells) + f" {verdict:>7s}   {tail}")
    print("\nApproximate local shot-noise separation: for the test that rejects the case most strongly, how far the "
          "value it converges\nto lies on the failing side of the pass threshold at the registered shot count, in "
          "one-sigma units of a first-order\nestimate. A sensitivity diagnostic, not a significance level; "
          "'borderline' (below 5) means shot noise decides.")
    passing = [e["model"] for e in out[1:] if e["strongest_failure_sigma"] <= 0]
    weak = [e["model"] for e in out[1:] if 0 < e["strongest_failure_sigma"] < 5]
    print(f"\nother models that pass the whole rule: {passing if passing else 'none'}")
    print(f"borderline cases, where shot noise decides: {weak if weak else 'none'}")
    if out[0]["strongest_failure_sigma"] > 0:
        raise SystemExit("the contract itself fails the rule: the rule is broken")
    if args.json:
        for e in out:
            for k in ("strongest_failure_sigma",):
                if abs(e[k]) == math.inf:
                    e[k] = "discard limit" if e[k] > 0 else "-inf"
        with open(args.json, "w") as fh:
            json.dump({"prereg": prereg, "models": out}, fh, indent=1, sort_keys=True)
            fh.write("\n")


if __name__ == "__main__":
    main()
