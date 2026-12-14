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
  3. False-pass rates of the two tests at their boundaries C = 1/2 and of the coherence flag at C = 0
     (NumPy multinomial stands in for the record's SplitMix64 stream: same statistic, different numbers).

Real devices are refused here; the hardware run is experiments/walk_momentum_run.py.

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


def dry_run(name: str, prereg: dict, outdir: str | None, out: str | None = None, hardware: bool = False) -> bool:
    """Run every registered circuit plus readout calibration on one backend and write verified records.

    hardware=False (the plan): calibration snapshots only. hardware=True is used by
    experiments/walk_momentum_run.py alone, under the frozen registration.
    """
    if name == "ibm" and not hardware:
        sys.exit("the plan runs on calibration snapshots only; hardware goes through walk_momentum_run.py")
    if name == "ibm" and (prereg != MR.PREREG_V2 or "DRAFT" in prereg["status"]):
        sys.exit("hardware runs need the open frozen registration (hwalk-momentum-L-v2), unchanged; "
                 "hwalk-momentum-L-v1 was used once and is closed")
    backend, kind = whr.get_backend(name, tuple(prereg.get("exclude_devices", ())))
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
    n = len(meta)
    spec = prereg.get("phase_check")
    check_meta: list[list[dict]] = [[] for _ in meta]
    if spec:
        for i, (t, m) in enumerate(zip(prereg["ticks"], meta)):
            for k in spec["momenta"]:
                logical = mc.phase_check_circuit(t, k, measure=True)
                tc = transpile(logical, backend, initial_layout=m["physical_qubits"], optimization_level=1,
                               seed_transpiler=whr.SEED_TRANSPILER)
                circuits.append(tc)
                lq, tq = qasm3.dumps(logical), qasm3.dumps(tc)
                check_meta[i].append({
                    "momentum": k, "logical_qasm3": lq, "logical_qasm3_blake2b": R.blake(lq.encode()),
                    "transpiled_qasm3": tq, "transpiled_qasm3_blake2b": R.blake(tq.encode()),
                    "two_qubit_gates": sum(v for g, v in tc.count_ops().items() if g in ("cz", "ecr", "cx")),
                    "initial_physical_qubits": m["physical_qubits"],
                    "final_physical_qubits": tc.layout.final_index_layout(),
                    "seed_transpiler": whr.SEED_TRANSPILER})
    if spec and spec["shots"] != prereg["shots"]:
        sys.exit("one job, one shot count: the sampler refuses circuits with different shots in a job")
    counts, job = sample_all(backend, kind, circuits, prereg["shots"])
    calib = whr.calibration_blob(backend)
    if kind == "hardware" and calib == b"{}":
        sys.exit("the backend returned no calibration data; the run cannot be recorded (fail closed)")
    bk = {"name": backend.name, "kind": kind, "job": job, "calibration_blake2b": R.blake(calib),
          "retrieved_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    software = whr.software_info()
    records, parent = [], None
    print(f"\n-- {backend.name} ({kind}): {prereg['shots']} shots, registration '{prereg['id']}' --")
    print("tick  2q gates  depth  contrast  lower bound  TV(hw, q)  upper bound  limit   coherent  contrast  closeness  in verdict")
    for i, (t, m) in enumerate(zip(prereg["ticks"], meta)):
        ro = {"physical_qubits": m["physical_qubits"], "all0": dict(sorted(counts[n + 2 * i].items())),
              "all1": dict(sorted(counts[n + 2 * i + 1].items()))}
        pc = None
        if spec:
            nk = len(spec["momenta"])
            pc = MR.build_phase_check(t, prereg, counts[3 * n + nk * i: 3 * n + nk * (i + 1)], check_meta[i])
        rec = MR.build(t, counts[i], bk, m, ro, parent, prereg, software, phase_check=pc)
        records.append(rec)
        parent = rec["record_hash"]
        r = rec["result"]
        lim = float(MR.from_text(r["tv_limit"]))
        print(f"{t:4d}  {m['two_qubit_gates']:8d}  {m['depth']:5d}  {float(MR.from_text(r['contrast'])):8.3f}  "
              f"{float(MR.from_text(r['contrast_lower'])):11.3f}  {float(MR.from_text(r['tv_prediction'])):9.3f}  "
              f"{float(MR.from_text(r['closeness_upper'])) + lim:11.3f}  {lim:.3f}  {'yes' if r['coherent'] else 'NO':>9}  "
              f"{'PASS' if r['pass_contrast'] else 'fail':>8}  {'PASS' if r['pass_closeness'] else 'fail':>9}  "
              f"{'yes' if t in prereg['verdict_ticks'] else 'no'}")
    if spec:
        print("phase check (ideal outcome certain): tick, momentum, 2q gates, ideal outcome, momentum bits wrong, coin wrong")
        for rec in records:
            for cm, res in zip(rec["phase_check"]["circuits"], rec["phase_check"]["result"]):
                print(f"  t={rec['ticks']}  k={res['momentum']}  {cm['two_qubit_gates']:3d}  "
                      f"{res['ideal_outcome']}/{res['shots']} = {res['ideal_outcome'] / res['shots']:.3f}  "
                      f"{res['momentum_bit_wrong']}  {res['coin_wrong']}")
    problems = MR.verify(records, prereg, calibration=calib)
    verdict = "INVALID" if problems else ("PASS" if MR.run_verdict(records) else "FAIL")
    print(f"run verdict ({'HARDWARE' if kind == 'hardware' else 'dry run'}): {verdict}; "
          f"verify: {'OK' if not problems else problems}")
    if out:
        outdir = os.path.dirname(out) or "."
    if outdir:
        os.makedirs(outdir, exist_ok=True)
        v2 = prereg["id"].startswith("hwalk-momentum-L-v2")
        out = out or os.path.join(outdir, f"2026-12-14_walk_momentum_v2_{backend.name}.jsonl" if v2
                                  else f"{DATE}_walk_momentum_{backend.name}.jsonl")
        R.dump(records, out)
        archived = False
        for fname in sorted(os.listdir(outdir)):
            if fname.endswith(".calibration.json.gz"):
                with gzip.open(os.path.join(outdir, fname)) as gz:
                    archived = archived or R.blake(gz.read()) == bk["calibration_blake2b"]
        if not archived or kind == "hardware":
            with gzip.GzipFile(R.calibration_path(out), "wb", mtime=0) as gz:
                gz.write(calib)
        print(f"calibration snapshot: {'identical archived copy found' if archived else 'written beside the records'}")
    if problems:
        sys.exit(1)
    return verdict == "PASS"


def sample_all(backend, kind: str, circuits: list, shots: int) -> tuple[list[dict[str, int]], str]:
    """As walk_hardware_run.sample, but prints the job id as soon as the job is submitted."""
    if kind == "fake-snapshot":
        return whr.sample(backend, kind, circuits, shots)
    from qiskit_ibm_runtime import SamplerV2
    job = SamplerV2(mode=backend).run(circuits, shots=shots)
    print(f"submitted job {job.job_id()} on {backend.name}; waiting for the result", flush=True)
    res = job.result()
    return [getattr(pub.data, c.cregs[0].name).get_counts() for pub, c in zip(res, circuits)], job.job_id()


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
    ap.add_argument("--outdir", default="runs/quantum")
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
    print(f"pre-registration {prereg['id']}, hash {R.blake(R.canonical(prereg))}")
    exact_tables(prereg["ticks"] + [7])
    print("\n== 2. Dry runs on calibration snapshots ==")
    verdicts = [dry_run(b, prereg, args.outdir) for b in backends]
    coverage(prereg, args.trials)
    print(f"\ndry-run verdicts: {dict(zip(backends, verdicts))}   {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
