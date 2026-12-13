"""Phase-sensitive witness for the quantum walk, planned before any hardware time: measure it in momentum.

The frozen hardware test reads the walker's position. This plan Fourier transforms the position
register first, so the counts depend on the phases between positions, and scores the run by the
interference contrast C (simtheory.quantum.momentum_record): 1 for the ideal walk, exactly 0 on
average for any state with no coherence between positions.

What this script does, in order:

  1. Exact tables from the integer contract: per tick, the predicted distribution over (momentum, coin),
     its distance from the phase-erased rival, and a check that an ideal circuit with the phases erased
     on purpose (each register qubit copied to a spare qubit before the transform) gives contrast 0.
  2. Dry runs on IBM calibration snapshots (Aer noise models; no account, no hardware): the draft
     pre-registration through the full record pipeline, written as chained records and re-verified with
     the pure-Python checker.
  3. False-pass rates of the draft test at its boundary C = 1/2 and of the coherence flag at C = 0
     (NumPy multinomial stands in for the record's SplitMix64 stream: same statistic, different numbers).

Real devices are refused: the pre-registration is a draft until an outside review is answered.

Usage: python experiments/walk_momentum_plan.py [--quick] [--backends fake_fez,fake_torino] [--outdir runs/quantum]
       --quick: 1024 shots, 100 resamples, one backend, 50 coverage trials, nothing written to runs/.
Needs numpy, qiskit, qiskit-aer, qiskit-ibm-runtime (pip install simtheory[hardware-plan]).
"""

from __future__ import annotations

import argparse
import gzip
import os
import sys
import time
import warnings

import numpy as np
from qiskit import QuantumCircuit, qasm3, transpile
from qiskit.quantum_info import Statevector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import walk_hardware_run as whr  # noqa: E402  (backend, sampling and calibration helpers of the walk run)

from simtheory.quantum import momentum_circuit as mc  # noqa: E402
from simtheory.quantum import momentum_record as MR  # noqa: E402
from simtheory.quantum import record as R  # noqa: E402
from simtheory.quantum import walk_circuit as wc  # noqa: E402

warnings.filterwarnings("ignore")
DATE = "2026-12-13"


def vectors(t: int) -> tuple[list[tuple[int, int]], np.ndarray, np.ndarray, np.ndarray, float]:
    """(outcomes, q, d, w, offset) as floats, outcomes in a fixed order."""
    q = MR.momentum_target(t)
    d = MR.dephased_target(q)
    w, off = MR.weights(t)
    keys = sorted(q)
    return (keys, np.array([float(q[o]) for o in keys]), np.array([float(d[o]) for o in keys]),
            np.array([float(w[o]) for o in keys]), float(off))


def erased_probabilities(t: int) -> dict[tuple[int, int], float]:
    """Ideal circuit with the phases between positions erased on purpose, as (k, c) probabilities."""
    walk = wc.walk_circuit_steps(t, start="L", measure=False, grow=True)
    m = walk.num_qubits - 1
    qc = QuantumCircuit(2 * m + 1)
    qc.compose(walk, qubits=range(m + 1), inplace=True)
    for j in range(m):
        qc.cx(1 + j, m + 1 + j)              # a spare qubit learns each register bit: coherence in y is gone
    mc.fourier_no_swaps(qc, list(range(1, m + 1)))
    probs = Statevector(qc).probabilities(range(m + 1))
    out: dict[tuple[int, int], float] = {}
    for z, p in enumerate(probs):
        k = int(format(z >> 1, f"0{m}b")[::-1], 2)
        out[(k, z & 1)] = out.get((k, z & 1), 0.0) + float(p)
    return out


def exact_tables(ticks: list[int]) -> None:
    print("\n== 1. Exact prediction (integer contract), coin |L> start ==")
    print("tick  N   TV(q, phase-erased)  ideal circuit: max |p - q|   erased circuit: contrast")
    for t in ticks:
        keys, q, d, w, off = vectors(t)
        m = MR.register_bits(t)
        probs = Statevector(mc.momentum_circuit(t)).probabilities()
        ideal = np.zeros(len(keys))
        for z, p in enumerate(probs):
            k = int(format(z >> 1, f"0{m}b")[::-1], 2)
            ideal[keys.index((k, z & 1))] += p
        er = erased_probabilities(t)
        c_er = sum(er[o] * w[i] for i, o in enumerate(keys)) - off
        print(f"{t:4d}  {2 ** m}   {0.5 * np.abs(q - d).sum():19.4f}  {np.abs(ideal - q).max():26.1e}   {c_er:+24.1e}")
    t = 3
    q3 = MR.momentum_target(t)
    print(f"\nq(k, c) at t = {t} (N = 4), exact:")
    for c in (0, 1):
        print(f"  coin {'LR'[c]}: " + "  ".join(f"k={k}: {R.frac(q3[(k, c)].a)}" for k in range(4)))


def dry_run(name: str, prereg: dict, outdir: str | None) -> bool:
    backend, kind = whr.get_backend(name)
    if kind != "fake-snapshot":
        sys.exit("draft pre-registration: only calibration snapshots are allowed")
    circuits, meta = [], []
    for t in prereg["ticks"]:
        logical = mc.momentum_circuit(t, start=prereg["start"], measure=True)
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
    print(f"\n-- {backend.name}: {prereg['shots']} shots, draft '{prereg['id']}' --")
    print("tick  2q gates  depth  contrast  lower bound  TV(hw, q)  TV(hw, erased)  coherent  above 1/2  in verdict")
    for i, (t, m) in enumerate(zip(prereg["ticks"], meta)):
        ro = {"physical_qubits": m["physical_qubits"], "all0": dict(sorted(counts[n + 2 * i].items())),
              "all1": dict(sorted(counts[n + 2 * i + 1].items()))}
        rec = MR.build(t, counts[i], bk, m, ro, parent, prereg, software)
        records.append(rec)
        parent = rec["record_hash"]
        r = rec["result"]
        keys, q, d, _, _ = vectors(t)
        kc = MR.kc_counts(counts[i], t)
        p = np.array([kc.get(o, 0) for o in keys]) / prereg["shots"]
        print(f"{t:4d}  {m['two_qubit_gates']:8d}  {m['depth']:5d}  {float(MR.from_text(r['contrast'])):8.3f}  "
              f"{float(MR.from_text(r['contrast_lower'])):11.3f}  {0.5 * np.abs(p - q).sum():9.3f}  "
              f"{0.5 * np.abs(p - d).sum():14.3f}  {'yes' if r['coherent'] else 'NO':>8}  "
              f"{'PASS' if r['pass'] else 'fail':>9}  {'yes' if t in prereg['verdict_ticks'] else 'no'}")
    problems = MR.verify(records, prereg, calibration=calib)
    verdict = "INVALID" if problems else ("PASS" if MR.run_verdict(records) else "FAIL")
    print(f"run verdict (dry run, draft rule): {verdict}; verify: {'OK' if not problems else problems}")
    if outdir:
        os.makedirs(outdir, exist_ok=True)
        out = os.path.join(outdir, f"{DATE}_walk_momentum_{backend.name}.jsonl")
        R.dump(records, out)
        archived = False
        for fname in sorted(os.listdir(outdir)):
            if fname.endswith(".calibration.json.gz"):
                with gzip.open(os.path.join(outdir, fname)) as gz:
                    archived = archived or R.blake(gz.read()) == bk["calibration_blake2b"]
        if not archived:
            with gzip.GzipFile(R.calibration_path(out), "wb", mtime=0) as gz:
                gz.write(calib)
        print(f"calibration snapshot: {'identical archived copy found' if archived else 'written beside the records'}")
    if problems:
        sys.exit(1)
    return verdict == "PASS"


def coverage(prereg: dict, trials: int, seed: int = 11) -> None:
    """How often a state sitting exactly on a boundary is wrongly passed."""
    shots, boot = prereg["shots"], prereg["bootstrap"]
    rng = np.random.default_rng(seed)
    print(f"\n== 3. False passes at the boundary ({trials} trials per row, {shots} shots, bound = smallest of "
          f"{boot} resamples; nominal 1/{boot + 1} = {1 / (boot + 1):.4f}) ==")
    print("tick  boundary   true state                               false passes")
    bad = {"C = 1/2": 0, "C = 0": 0}
    tot = {"C = 1/2": 0, "C = 0": 0}
    for t in prereg["ticks"]:
        keys, q, d, w, off = vectors(t)
        uni = np.full(len(keys), 1 / len(keys))
        lam = 0.5 / (1 - ((uni * w).sum() - off))          # (1 - lam) q + lam u has C = 1/2
        skew = d * np.array([1.6 if c == 0 else 1.0 for _, c in keys])
        skew = skew / skew.sum()
        cases = [("C = 1/2", "half walk, half phase-erased", 0.5, 0.5 * q + 0.5 * d),
                 ("C = 1/2", "walk mixed with uniform noise", 0.5, (1 - lam) * q + lam * uni),
                 ("C = 0", "phase-erased walk", 0.0, d),
                 ("C = 0", "phase-erased, coin weights wrong", 0.0, skew)]
        for label, name, level, p in cases:
            assert abs((p * w).sum() - off - level) < 1e-9, (t, name)
            hits = 0
            for _ in range(trials):
                c = rng.multinomial(shots, p)
                low = ((rng.multinomial(shots, c / shots, size=boot) / shots) @ w - off).min()
                hits += low > level
            bad[label] += hits
            tot[label] += trials
            print(f"{t:4d}  {label:9s}  {name:38s}  {hits}/{trials}")
    for label in bad:
        print(f"pooled at {label}: {bad[label]}/{tot[label]} = {bad[label] / tot[label]:.5f}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--backends", default="fake_fez,fake_torino")
    ap.add_argument("--outdir", default="runs/quantum")
    ap.add_argument("--trials", type=int, default=2000)
    args = ap.parse_args()
    t0 = time.time()
    prereg = dict(MR.PREREG_DRAFT)
    backends = args.backends.split(",")
    if args.quick:
        prereg.update(shots=1024, bootstrap=100, id=prereg["id"] + "-quick")
        backends, args.outdir, args.trials = backends[:1], None, 50
    print(f"pre-registration draft {prereg['id']}, hash {R.blake(R.canonical(prereg))}")
    exact_tables(prereg["ticks"] + [7])
    print("\n== 2. Dry runs on calibration snapshots ==")
    verdicts = [dry_run(b, prereg, args.outdir) for b in backends]
    coverage(prereg, args.trials)
    print(f"\ndry-run verdicts: {dict(zip(backends, verdicts))}   {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
