"""Second quantum contract, planned before any hardware time: the lattice Schwinger model on 4 qubits.

What this script does, in order:

  1. Exact tables from the integer contract (simtheory.contracts.schwinger): particle density per tick for
     the model and for the same model with the electric field switched off, and how far the discrete
     automaton is from the continuous-time Hamiltonian (dense diagonalisation, NumPy) for four time steps.
  2. Dry runs on IBM calibration snapshots (Aer noise models; no account, no hardware): the draft
     pre-registration (simtheory.quantum.schwinger_record.PREREG_DRAFT) through the full record pipeline,
     written as chained records and re-verified with the pure-Python checker. Also the same circuits on
     6 sites, as a plain table, to show where today's noise ends the experiment.
  3. False-pass rates of the two draft tests at their acceptance boundaries (NumPy multinomial stands in
     for the record's SplitMix64 stream: same statistic, different random numbers).

Real devices are refused: the pre-registration is a draft until an outside review is answered.

Usage: python experiments/schwinger_plan.py [--quick] [--backends fake_fez,fake_torino] [--outdir runs/quantum]
       --quick: 1024 shots, 100 resamples, one backend, 20 coverage trials, nothing written to runs/.
Needs numpy, qiskit, qiskit-aer, qiskit-ibm-runtime (pip install simtheory[hardware-plan]).
"""

from __future__ import annotations

import argparse
import gzip
import math
import os
import sys
import time
import warnings
from fractions import Fraction

import numpy as np
from qiskit import QuantumCircuit, qasm3, transpile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import walk_hardware_run as whr  # noqa: E402  (backend, sampling and calibration helpers of the walk run)

from simtheory.contracts import schwinger as sw  # noqa: E402
from simtheory.quantum import record as R  # noqa: E402
from simtheory.quantum import schwinger_circuit as sc  # noqa: E402
from simtheory.quantum import schwinger_record as SR  # noqa: E402

warnings.filterwarnings("ignore")
TRIPLES = [(12, 5, 13), (40, 9, 41), (180, 19, 181), (760, 39, 761)]


def hamiltonian(n: int, w: float, m: float, j: float) -> np.ndarray:
    dim = 1 << n
    h = np.zeros((dim, dim))
    for z in range(dim):
        h[z, z] = m * sw.particles(z, n) + j * sw.field_energy(z, n)
        for b in range(n - 1):
            mask = (1 << b) | (1 << (b + 1))
            if (z & mask) not in (0, mask):
                h[z ^ mask, z] += w
    return h


def continuous_density(n: int, times: list[float], m: float, j: float) -> list[float]:
    ev, vec = np.linalg.eigh(hamiltonian(n, 1.0, m, j))
    v0 = vec.T[:, sw.vacuum(n)]
    parts = np.array([sw.particles(z, n) for z in range(1 << n)])
    return [float((np.abs(vec @ (np.exp(-1j * ev * t) * v0)) ** 2) @ parts) / n for t in times]


def exact_tables(n: int, ticks: int) -> None:
    p = sw.Params(n)
    dt = 2 * math.atan2(9, 40)
    cont = continuous_density(n, [dt * t for t in range(ticks + 1)], 0.5, 1.0)
    print(f"\n== 1. Exact tables, {n} sites, m/w = 1/2, J/w = 1, w dt = {dt:.4f} ==")
    print("tick  w*t    density(automaton)  density(continuous H)  density(no field)  TV(model, no field)")
    for t in range(ticks + 1):
        s, f = sw.run(t, p, final_diagonal=False), sw.run(t, p.free(), final_diagonal=False)
        assert s.weight() == s.den ** 2 and s.charges() == {0}
        print(f"{t:4d}  {dt * t:5.3f}  {float(s.density()):18.6f}  {cont[t]:21.6f}  {float(f.density()):17.6f}  "
              f"{float(R.tv_exact(s.distribution(), f.distribution())):19.6f}")
    print("\nTime-step error (largest |automaton - continuous| in density for w*t <= 3.1):")
    print("triple (cos, sin = a/c, b/c)   w*dt     ticks   max error   error / (w*dt)   error / (w*dt)^2")
    for a, b, c in TRIPLES:
        q = sw.Params(n, (a, b, c))
        step = 2 * math.atan2(b, a)
        k = int(3.1 / step)
        cont_q = continuous_density(n, [step * t for t in range(k + 1)], 0.5, 1.0)
        err = max(abs(float(sw.run(t, q, final_diagonal=False).density()) - cont_q[t]) for t in range(k + 1))
        print(f"({a}, {b}, {c})".ljust(30) + f" {step:6.4f}  {k:5d}   {err:9.5f}   {err / step:14.4f}   {err / step ** 2:16.4f}")


def dry_run(name: str, prereg: dict, outdir: str | None) -> bool:
    backend, kind = whr.get_backend(name)
    if kind != "fake-snapshot":
        sys.exit("draft pre-registration: only calibration snapshots are allowed")
    params = SR.params_of(prereg)
    circuits, meta = [], []
    for t in prereg["ticks"]:
        logical = sc.schwinger_circuit(t, params, measure=True)
        tc = transpile(logical, backend, optimization_level=3, seed_transpiler=whr.SEED_TRANSPILER)
        twoq = sum(v for k, v in tc.count_ops().items() if k in ("cz", "ecr", "cx"))
        layout = tc.layout.final_index_layout() if tc.layout else list(range(logical.num_qubits))
        circuits.append(tc)
        lq, tq = qasm3.dumps(logical), qasm3.dumps(tc)
        meta.append({"logical_qasm3": lq, "logical_qasm3_blake2b": R.blake(lq.encode()),
                     "transpiled_qasm3": tq, "transpiled_qasm3_blake2b": R.blake(tq.encode()),
                     "two_qubit_gates": twoq, "depth": tc.depth(), "physical_qubits": layout,
                     "seed_transpiler": whr.SEED_TRANSPILER})
    for m in meta:
        phys = m["physical_qubits"]
        for fill in (0, 1):
            qc = QuantumCircuit(len(phys), len(phys), name=f"readout_{fill}")
            if fill:
                qc.x(range(len(phys)))
            qc.measure(range(len(phys)), range(len(phys)))
            circuits.append(transpile(qc, backend, initial_layout=phys, optimization_level=0))
    counts, job = whr.sample(backend, kind, circuits, prereg["shots"])
    n = len(meta)
    calib = whr.calibration_blob(backend)
    bk = {"name": backend.name, "kind": kind, "job": job, "calibration_blake2b": R.blake(calib),
          "retrieved_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    software = whr.software_info()
    records, parent = [], None
    print(f"\n-- {backend.name}: {prereg['sites']} sites, {prereg['shots']} shots, draft '{prereg['id']}' --")
    print("tick  2q gates  depth  discarded  density raw/kept/exact/no-field   |dev| (upper)    S (upper)        A     B")
    for i, (t, m) in enumerate(zip(prereg["ticks"], meta)):
        ro = {"physical_qubits": m["physical_qubits"], "all0": dict(sorted(counts[n + 2 * i].items())),
              "all1": dict(sorted(counts[n + 2 * i + 1].items()))}
        rec = SR.build(t, counts[i], bk, m, ro, parent, prereg, software)
        records.append(rec)
        parent = rec["record_hash"]
        r = rec["result"]

        def f(key: str, r: dict = r) -> float:
            return float(Fraction(r[key]))
        b = {True: "PASS", False: "fail", None: "-"}[r["pass_field"]]
        print(f"{t:4d}  {m['two_qubit_gates']:8d}  {m['depth']:5d}  {f('discard'):9.3f}  "
              f"{f('density_raw'):.3f}/{f('density_kept'):.3f}/{f('density_exact'):.3f}/{f('density_free'):.3f}"
              f"         {f('deviation'):.3f} ({f('deviation_upper'):.3f})   {f('stat'):+.3f} ({f('stat_upper'):+.3f})"
              f"  {'PASS' if r['pass_agreement'] else 'fail'}  {b}")
    half = sw.Params(params.sites, params.triple, params.hop, params.mass, params.field // 2)
    print("diagnostic, not part of the rule: TV(kept, model) against TV(kept, model with half the field)")
    for t, raw in zip(prereg["ticks"], counts):
        c = SR.basis_counts(raw)
        kept = {z: v for z, v in c.items() if sw.charge(z, params.sites) == 0}
        tq = float(R.tv(kept, sw.run(t, params, final_diagonal=False).distribution()))
        th = float(R.tv(kept, sw.run(t, half, final_diagonal=False).distribution()))
        print(f"{t:4d}  {tq:.3f}  {th:.3f}  {'closer to the model' if tq < th else 'CLOSER TO HALF FIELD'}")
    problems = SR.verify(records, prereg, calibration=calib)
    verdict = "INVALID" if problems else ("PASS" if SR.run_verdict(records, prereg) else "FAIL")
    print(f"run verdict (dry run, draft rule): {verdict}; verify: {'OK' if not problems else problems}")
    if outdir:
        os.makedirs(outdir, exist_ok=True)
        out = os.path.join(outdir, f"2026-12-12_schwinger_{backend.name}.jsonl")
        R.dump(records, out)
        # The calibration snapshot must be on disk next to the records. An identical archived copy (the walk
        # dry run stored the same snapshots) is enough; otherwise write one (Codex review of PR #34).
        archived = False
        for name in sorted(os.listdir(outdir)):
            if name.endswith(".calibration.json.gz"):
                with gzip.open(os.path.join(outdir, name)) as gz:
                    archived = archived or R.blake(gz.read()) == bk["calibration_blake2b"]
        if not archived:
            with gzip.GzipFile(R.calibration_path(out), "wb", mtime=0) as gz:
                gz.write(calib)
        print(f"calibration snapshot: {'identical archived copy found' if archived else 'written beside the records'}")
    if problems:
        sys.exit(1)
    return verdict == "PASS"


def six_sites(name: str, shots: int) -> None:
    backend, kind = whr.get_backend(name)
    p = sw.Params(6)
    ticks = list(range(1, 8))
    tcs = [transpile(sc.schwinger_circuit(t, p, measure=True), backend, optimization_level=3,
                     seed_transpiler=whr.SEED_TRANSPILER) for t in ticks]
    counts, _ = whr.sample(backend, kind, tcs, shots)
    print(f"\n-- {backend.name}: 6 sites (exploration only, not registered) --")
    print("tick  2q gates  discarded  density kept/exact   TV(kept, model)  TV(model, no field)")
    for t, tc, raw in zip(ticks, tcs, counts):
        c = SR.basis_counts(raw)
        kept = {z: v for z, v in c.items() if sw.charge(z, 6) == 0}
        q, f = sw.run(t, p, final_diagonal=False), sw.run(t, p.free(), final_diagonal=False)
        twoq = sum(v for k, v in tc.count_ops().items() if k in ("cz", "ecr", "cx"))
        print(f"{t:4d}  {twoq:8d}  {1 - sum(kept.values()) / shots:9.3f}  "
              f"{float(sw.density_of_counts(kept, 6)):.3f}/{float(q.density()):.3f}          "
              f"{float(R.tv(kept, q.distribution())):.3f}            "
              f"{float(R.tv_exact(q.distribution(), f.distribution())):.3f}")


def coverage(prereg: dict, trials: int, seed: int = 7) -> None:
    """False-pass rates at the acceptance boundaries, with 20% of shots outside the charge sector."""
    n, shots, boot = prereg["sites"], prereg["shots"], prereg["bootstrap"]
    margin, ratio = float(Fraction(prereg["margin"])), float(Fraction(prereg["ratio"]))
    quant = Fraction(prereg["quantile"])
    idx = -(-quant.numerator * boot // quant.denominator) - 1
    dim = 1 << n
    sector = np.array([sw.charge(z, n) == 0 for z in range(dim)])
    parts = np.array([sw.particles(z, n) for z in range(dim)]) / n
    rng = np.random.default_rng(seed)
    leak = 0.2

    def vec(d: dict) -> np.ndarray:
        v = np.zeros(dim)
        for k, x in d.items():
            v[k] = float(x)
        return v

    def stats(c: np.ndarray, q: np.ndarray, f: np.ndarray, nu: float) -> tuple[np.ndarray, np.ndarray]:
        kept = c * sector
        tot = np.maximum(kept.sum(-1, keepdims=True), 1)
        ph = kept / tot
        dev = np.abs(ph @ parts - nu)
        s = 0.5 * np.abs(ph - q).sum(-1) - ratio * 0.5 * np.abs(ph - f).sum(-1)
        return dev, s

    def solve(fn) -> float:
        lo, hi = 0.0, 1.0
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if fn(mid) < 0 else (lo, mid)
        return (lo + hi) / 2

    uni = sector / sector.sum()
    print(f"\n== 3. False passes at the boundary ({trials} trials per cell, {shots} shots, {boot} resamples, "
          f"bound = resample number {idx + 1} of {boot} in increasing order, {leak:.0%} of shots outside the "
          f"charge sector) ==")
    print("test  tick  direction        false passes")
    worst, pooled_bad, pooled_n = 0.0, 0, 0
    for test in ("A", "B"):
        for t in (prereg["ticks"] if test == "A" else prereg["field_ticks"]):
            qd, fd, nu_f = SR.targets(t, prereg)
            q, f, nu = vec(qd), vec(fd), float(nu_f)
            for label, other in (("toward no-field", f), ("toward uniform", uni)):
                def mix(lam: float, other: np.ndarray = other, q: np.ndarray = q) -> np.ndarray:
                    return (1 - lam) * q + lam * other

                def edge(lam: float, test: str = test, f: np.ndarray = f, nu: float = nu, mix=mix,
                         q: np.ndarray = q) -> float:
                    p = mix(lam)
                    if test == "A":
                        return abs(p @ parts - nu) - margin
                    return 0.5 * np.abs(p - q).sum() - ratio * 0.5 * np.abs(p - f).sum()
                if edge(1.0) <= 0:
                    print(f"{test:4s}  {t:4d}  {label:15s}  boundary not reachable in this direction")
                    continue
                p_true = mix(solve(edge))
                full = (1 - leak) * p_true + leak * (~sector) / (~sector).sum()
                bad = 0
                for _ in range(trials):
                    c = rng.multinomial(shots, full)
                    res = rng.multinomial(shots, c / shots, size=boot)
                    dev, s = stats(res, q, f, nu)
                    bad += bool(np.sort(dev if test == "A" else s)[idx] < (margin if test == "A" else 0.0))
                worst = max(worst, bad / trials)
                pooled_bad += bad
                pooled_n += trials
                print(f"{test:4s}  {t:4d}  {label:15s}  {bad}/{trials} = {bad / trials:.2%}")
    print(f"worst cell {worst:.2%}; pooled {pooled_bad}/{pooled_n} = {pooled_bad / max(pooled_n, 1):.3%}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--backends", default="fake_fez,fake_torino")
    ap.add_argument("--outdir", default="runs/quantum")
    ap.add_argument("--trials", type=int, default=2000, help="coverage trials per cell; 0 skips part 3")
    args = ap.parse_args()
    t0 = time.time()
    prereg = dict(SR.PREREG_DRAFT)
    backends = args.backends.split(",")
    if args.quick:
        prereg.update(shots=1024, bootstrap=100, id=prereg["id"] + "-quick")
        backends, args.outdir, args.trials = backends[:1], None, 20
    exact_tables(4, 8)
    print("\n== 2. Dry runs on calibration snapshots (never to be read as hardware) ==")
    verdicts = [dry_run(b, prereg, args.outdir) for b in backends]
    for b in backends:
        six_sites(b, prereg["shots"])
    if args.trials:
        coverage(prereg, args.trials)
    print(f"\ndry-run verdicts: {dict(zip(backends, verdicts))}   {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
