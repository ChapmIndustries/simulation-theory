"""Phase-sensitive witness for the quantum walk, planned before any hardware time: measure it in momentum.

The frozen hardware test reads the walker's position. This plan Fourier transforms the position
register first, so the counts depend on the phases between positions, and scores the run by the
interference contrast C (simtheory.quantum.momentum_record): 1 for the ideal walk, exactly 0 on
average for any state with no coherence between positions.

What this script does, in order:

  1. Exact tables from the integer contract: per tick, the predicted distribution over (momentum, coin),
     its distance from the phase-erased rival, and a check that an ideal circuit with the phases erased
     on purpose (each register qubit copied to a spare qubit before the transform) gives contrast 0.
  2. Dry runs on IBM calibration snapshots (Aer noise models; no account, no hardware): the chosen
     registration through the full record pipeline, written as chained records and re-verified with
     the pure-Python checker.
  3. False-pass rates of the two tests at their boundaries C = 1/2 and of the coherence flag at C = 0
     (NumPy multinomial stands in for the record's SplitMix64 stream: same statistic, different numbers).

Both registrations are closed to hardware. For a single snapshot run use experiments/walk_momentum_run.py.

Usage: python experiments/walk_momentum_plan.py [--quick] [--backends fake_fez,fake_torino] [--outdir DIR]
       By default each plan gets a new directory under runs/snapshots/. In a specified directory
       the plan refuses any existing record or calibration path before running the first backend.
       --quick: 1024 shots, 100 resamples, one backend, 50 coverage trials, nothing written to runs/.
Needs numpy, qiskit, qiskit-aer, qiskit-ibm-runtime (pip install simtheory[hardware-plan]).
"""

from __future__ import annotations

import argparse
import os
import tempfile
import time
import warnings

import numpy as np

from simtheory.quantum import momentum_record as MR
from simtheory.quantum import record as R
from simtheory.quantum.momentum_run import dry_run, snapshot_path

warnings.filterwarnings("ignore")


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
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector

    from simtheory.quantum import momentum_circuit as mc
    from simtheory.quantum import walk_circuit as wc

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
    from qiskit.quantum_info import Statevector

    from simtheory.quantum import momentum_circuit as mc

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


def coverage(prereg: dict, trials: int, seed: int = 11) -> None:
    """How often a state sitting exactly on a boundary is wrongly passed."""
    shots, boot = prereg["shots"], prereg["bootstrap"]
    rng = np.random.default_rng(seed)
    print(f"\n== 3. False passes at the boundary ({trials} trials per row, {shots} shots, bounds = smallest and "
          f"largest of {boot} resamples; nominal 1/{boot + 1} = {1 / (boot + 1):.4f} for one test alone) ==")
    print("tick  boundary        true state                          contrast  closeness  both (the rule)")
    pooled: dict[str, list[int]] = {}
    for t in prereg["ticks"]:
        keys, q, d, w, off = vectors(t)
        gap = 0.25 * np.abs(q - d).sum()                    # the closeness limit, TV(q, d) / 2
        uni = np.full(len(keys), 1 / len(keys))
        lam = 0.5 / (1 - ((uni * w).sum() - off))           # (1 - lam) q + lam u has C = 1/2
        mu = gap / (0.5 * np.abs(q - uni).sum())            # (1 - mu) q + mu u has TV to q = limit
        skew = d * np.array([1.6 if c == 0 else 1.0 for _, c in keys])
        skew = skew / skew.sum()
        cases = [("C = 1/2, TV at limit", "half walk, half phase-erased", 0.5, 0.5 * q + 0.5 * d),
                 ("C = 1/2", "walk mixed with uniform noise", 0.5, (1 - lam) * q + lam * uni),
                 ("TV at limit", "walk mixed with uniform noise", None, (1 - mu) * q + mu * uni),
                 ("C = 0", "phase-erased walk", 0.0, d),
                 ("C = 0", "phase-erased, coin weights wrong", 0.0, skew)]
        for label, name, level, p in cases:
            if level is not None:
                assert abs((p * w).sum() - off - level) < 1e-9, (t, name)
            if "TV" in label:
                assert abs(0.5 * np.abs(p - q).sum() - gap) < 1e-9, (t, name)
            hits = [0, 0, 0]
            for _ in range(trials):
                c = rng.multinomial(shots, p)
                b = rng.multinomial(shots, c / shots, size=boot) / shots
                ok_c = (b @ w - off).min() > (0.5 if level is None else level)
                ok_k = (0.5 * np.abs(b - q).sum(-1)).max() < gap
                hits[0] += ok_c
                hits[1] += ok_k
                hits[2] += ok_c and ok_k
            tot = pooled.setdefault(label, [0, 0, 0, 0])
            for i in range(3):
                tot[i] += hits[i]
            tot[3] += trials
            print(f"{t:4d}  {label:20s}  {name:34s}  {hits[0]:5d}  {hits[1]:9d}  {hits[2]:6d}   of {trials}")
    print("pooled (contrast alone, closeness alone, both):")
    for label, tot in pooled.items():
        print(f"  {label:20s}  {tot[0]}/{tot[3]}  {tot[1]}/{tot[3]}  {tot[2]}/{tot[3]}")
    print("Rows 'C = 0': the contrast column counts the coherence flag (lower bound above 0); the last column "
          "still counts the full rule.")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--backends", default="fake_fez,fake_torino")
    ap.add_argument("--outdir", help="output directory (default: fresh directory under runs/snapshots/)")
    ap.add_argument("--trials", type=int, default=2000)
    ap.add_argument("--registration", choices=("v1", "v2"), default="v1",
                    help="v1: the first registration (closed); v2: the second, with the phase check")
    args = ap.parse_args()
    t0 = time.time()
    prereg = dict(MR.PREREG if args.registration == "v1" else MR.PREREG_V2)
    backends = args.backends.split(",")
    if args.quick:
        prereg.update(shots=1024, bootstrap=100, id=prereg["id"] + "-quick")
        if "phase_check" in prereg:
            prereg["phase_check"] = dict(prereg["phase_check"], shots=1024)
        backends, args.outdir, args.trials = backends[:1], None, 50
    else:
        if len(set(backends)) != len(backends):
            ap.error("repeated backend would produce duplicate output paths")
        if args.outdir is None:
            os.makedirs("runs/snapshots", exist_ok=True)
            args.outdir = tempfile.mkdtemp(prefix=f"momentum-{args.registration}-", dir="runs/snapshots")
        for name in backends:
            snapshot_path(name, prereg, args.outdir)
        print(f"snapshot directory: {args.outdir}")
    print(f"pre-registration {prereg['id']}, hash {R.blake(R.canonical(prereg))}")
    exact_tables(prereg["ticks"] + [7])
    print("\n== 2. Dry runs on calibration snapshots ==")
    verdicts = [dry_run(b, prereg, args.outdir) for b in backends]
    coverage(prereg, args.trials)
    print(f"\ndry-run verdicts: {dict(zip(backends, verdicts))}   {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
