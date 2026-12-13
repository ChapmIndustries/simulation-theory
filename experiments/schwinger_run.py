"""The Schwinger run under registration v1 (simtheory.quantum.schwinger_v1): snapshots now, hardware once frozen.

  fake_fez | fake_torino   Aer noise model built from an IBM calibration snapshot. A dry run; never to be read
                           as hardware. Works while the registration is still a candidate.
  ibm                      One job on the device the registered rule selects (fewest pending jobs among
                           operational Heron r2+ devices, ties by name), through qiskit-ibm-runtime SamplerV2
                           with twirling and dynamical decoupling switched off. Refused unless the registration
                           is FROZEN and the source tree is a clean commit. Needs QISKIT_IBM_TOKEN in the
                           environment; the token is read from there only and never written anywhere.

Before anything is submitted, every transpiled circuit is audited: its noiseless output distribution must equal
the contract's exact distribution within 1e-9. The script never cancels a job. A job that fails, is cancelled by
the provider or returns fewer than 18 results is logged and resubmitted unchanged, at most 3 submissions.

Usage: python experiments/schwinger_run.py --backend fake_fez|fake_torino|ibm [--out runs/quantum/x.jsonl] [--quick]
       python experiments/schwinger_run.py --check runs/quantum/x.jsonl     (re-verify, re-audit the stored circuits)
       --quick: 2048 shots on a snapshot, nothing written; for tests.
Needs qiskit, qiskit-aer, qiskit-ibm-runtime (pip install simtheory[hardware-plan]).
"""

from __future__ import annotations

import argparse
import gzip
import os
import sys
import time
import warnings
from fractions import Fraction
from typing import Any

from qiskit import QuantumCircuit, qasm3, transpile
from qiskit.quantum_info import Statevector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import walk_hardware_run as whr  # noqa: E402  (snapshot backends, calibration and software helpers)

from simtheory.quantum import record as R  # noqa: E402
from simtheory.quantum import schwinger_circuit as sc  # noqa: E402
from simtheory.quantum import schwinger_record as SR  # noqa: E402
from simtheory.quantum import schwinger_v1 as V  # noqa: E402

warnings.filterwarnings("ignore")
MAX_SUBMISSIONS = 3


def ideal_distribution(tc: QuantumCircuit) -> dict[int, float]:
    """Noiseless outcome distribution of a measured circuit, by classical bit, using only the qubits it touches."""
    active = sorted({tc.find_bit(q).index for inst in tc.data for q in inst.qubits
                     if inst.operation.name not in ("barrier", "delay")})
    pos = {q: i for i, q in enumerate(active)}
    small = QuantumCircuit(len(active))
    measured: dict[int, int] = {}                       # classical bit -> position in the small circuit
    for inst in tc.data:
        name = inst.operation.name
        qs = [pos[tc.find_bit(q).index] for q in inst.qubits] if name not in ("barrier", "delay") else []
        if name == "measure":
            measured[tc.find_bit(inst.clbits[0]).index] = qs[0]
        elif name not in ("barrier", "delay"):
            if any(q in measured.values() for q in qs):
                raise ValueError("gate after a measurement: not a circuit this audit understands")
            small.append(inst.operation, qs)
    probs = Statevector.from_instruction(small).probabilities()
    out: dict[int, float] = {}
    for idx, p in enumerate(probs):
        z = sum(((idx >> q) & 1) << c for c, q in measured.items())
        out[z] = out.get(z, 0.0) + float(p)
    return out


def audit(tc: QuantumCircuit, tick: int, prereg: dict[str, Any]) -> float:
    """Largest difference between the transpiled circuit's noiseless output and the contract's exact one."""
    q, _, _ = SR.targets(tick, prereg)
    got = ideal_distribution(tc)
    return max(abs(got.get(z, 0.0) - float(q.get(z, 0))) for z in set(got) | set(q))


def pick_device() -> tuple[Any, list[list[Any]]]:
    """The registered selection rule. Returns the backend and the list [name, pending jobs] it was chosen from."""
    from qiskit_ibm_runtime import QiskitRuntimeService
    token = os.environ.get("QISKIT_IBM_TOKEN")
    if not token:
        sys.exit("set QISKIT_IBM_TOKEN to your IBM Quantum API key; nothing was submitted")
    kw: dict[str, Any] = {"channel": "ibm_quantum_platform", "token": token}
    if os.environ.get("QISKIT_IBM_INSTANCE"):
        kw["instance"] = os.environ["QISKIT_IBM_INSTANCE"]
    service = QiskitRuntimeService(**kw)
    found = [(b, int(b.status().pending_jobs)) for b in service.backends(operational=True, simulator=False)
             if whr.heron_r2_plus(b)]
    if not found:
        sys.exit("no eligible device is available: the run is postponed and nothing was submitted")
    eligible = sorted([[b.name, n] for b, n in found])
    name = min((n, nm) for nm, n in eligible)[1]
    return next(b for b, _ in found if b.name == name), eligible


def submit(backend: Any, circuits: list[QuantumCircuit], shots: int) -> tuple[list[dict[str, int]], list[dict[str, str]]]:
    """Registered runtime options and retry rule. Returns the counts and the log of every attempt."""
    from qiskit_ibm_runtime import SamplerV2
    sampler = SamplerV2(mode=backend)
    sampler.options.dynamical_decoupling.enable = False
    sampler.options.twirling.enable_gates = False
    sampler.options.twirling.enable_measure = False
    attempts: list[dict[str, str]] = []
    for _ in range(MAX_SUBMISSIONS):
        job = sampler.run(circuits, shots=shots)
        print(f"submitted job {job.job_id()} to {backend.name}; waiting (this script never cancels a job)")
        try:
            out = job.result()
            counts = [getattr(pub.data, c.cregs[0].name).get_counts() for pub, c in zip(out, circuits)]
            if len(counts) != len(circuits):
                raise RuntimeError("partial result")
        except Exception as exc:  # noqa: BLE001 - any failure is logged and the same job resubmitted
            state = str(job.status())
            attempts.append({"job": job.job_id(), "state": state if state != "DONE" else "PARTIAL"})
            print(f"job {job.job_id()} did not return a full result ({type(exc).__name__}); state {attempts[-1]['state']}")
            continue
        attempts.append({"job": job.job_id(), "state": "DONE"})
        return counts, attempts
    sys.exit(f"{MAX_SUBMISSIONS} submissions without a full result; attempts: {attempts}. Publish this log.")


def run(name: str, prereg: dict[str, Any], out_path: str | None) -> str:
    if name == "ibm":
        if not V.frozen(prereg):
            sys.exit("the registration is not frozen: hardware submission is refused")
        software = whr.software_info()
        if len(software["repo_commit"]) != 40:
            sys.exit("hardware runs need a clean commit of the repository (git status must be clean)")
        backend, eligible = pick_device()
        kind = "hardware"
        pending = dict((nm, n) for nm, n in eligible)[backend.name]
    else:
        backend, kind = whr.get_backend(name)
        software, eligible, pending = whr.software_info(), [], 0
    comp = prereg["compile"]
    params = SR.params_of(prereg)
    circuits, meta = [], []
    for t in prereg["ticks"]:
        logical = sc.circuit_from_gates(V.logical_gates(t, prereg), params.sites, params.triple)
        tc = transpile(logical, backend, optimization_level=comp["optimization_level"],
                       seed_transpiler=comp["seed_transpiler"])
        worst = audit(tc, t, prereg)
        if worst > float(V.AUDIT_LIMIT):
            sys.exit(f"tick {t}: the transpiled circuit differs from the contract by {worst:.2e}; nothing was submitted")
        layout = tc.layout.final_index_layout() if tc.layout else list(range(logical.num_qubits))
        circuits.append(tc)
        lq, tq = qasm3.dumps(logical), qasm3.dumps(tc)
        meta.append({"logical_qasm3": lq, "logical_qasm3_blake2b": R.blake(lq.encode()),
                     "transpiled_qasm3": tq, "transpiled_qasm3_blake2b": R.blake(tq.encode()),
                     "two_qubit_gates": sum(v for k, v in tc.count_ops().items() if k in ("cz", "ecr", "cx")),
                     "depth": tc.depth(), "physical_qubits": [int(x) for x in layout],
                     "seed_transpiler": comp["seed_transpiler"], "optimization_level": comp["optimization_level"],
                     "audit_max_abs_diff": R.frac(Fraction(worst).limit_denominator(10 ** 15))})
    for m in meta:
        for fill in (0, 1):
            qc = QuantumCircuit(params.sites, params.sites, name=f"readout_{fill}")
            if fill:
                qc.x(range(params.sites))
            qc.measure(range(params.sites), range(params.sites))
            circuits.append(transpile(qc, backend, initial_layout=m["physical_qubits"], optimization_level=0))
    calib = whr.calibration_blob(backend)
    if kind == "hardware":
        counts, attempts = submit(backend, circuits, prereg["shots"])
    else:
        counts, job = whr.sample(backend, kind, circuits, prereg["shots"])
        attempts = [{"job": job, "state": "DONE"}]
    bk = {"name": backend.name, "kind": kind, "job": attempts[-1]["job"], "attempts": attempts,
          "calibration_blake2b": R.blake(calib), "pending_jobs": pending, "eligible": eligible,
          "retrieved_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    n = len(meta)
    records: list[dict[str, Any]] = []
    parent = None
    for i, (t, m) in enumerate(zip(prereg["ticks"], meta)):
        ro = {"physical_qubits": m["physical_qubits"], "all0": dict(sorted(counts[n + 2 * i].items())),
              "all1": dict(sorted(counts[n + 2 * i + 1].items()))}
        rec = V.build(t, counts[i], bk, m, ro, parent, prereg, software)
        records.append(rec)
        parent = rec["record_hash"]
    report(records, prereg)
    verdict, problems = V.accept(records, prereg, calibration=calib)
    label = "hardware" if kind == "hardware" else "DRY RUN on a calibration snapshot, not hardware"
    print(f"run verdict ({label}; registration '{prereg['id']}'): {verdict}" + (f"; problems: {problems}" if problems else ""))
    if out_path:
        os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
        R.dump(records, out_path)
        with gzip.GzipFile(R.calibration_path(out_path), "wb", mtime=0) as gz:
            gz.write(calib)
        print(f"records: {out_path}; calibration: {R.calibration_path(out_path)}")
    return verdict


def report(records: list[dict[str, Any]], prereg: dict[str, Any]) -> None:
    b = records[0]["backend"]
    print(f"\n-- {b['name']} ({b['kind']}), job {b['job']}, {prereg['shots']} shots per circuit --")
    print("tick  2q gates  kept   discarded  density raw/kept/exact   |dev|    TV to model raw/kept   S        A     B     C")
    for r in records:
        x, c = r["result"], r["circuit"]

        def f(key: str, x: dict[str, Any] = x) -> float:
            return float(Fraction(x[key])) if x[key] is not None else float("nan")
        marks = [{True: "PASS", False: "fail", None: "-"}[x[k]] for k in ("pass_agreement", "pass_field", "pass_distance")]
        print(f"{r['ticks']:4d}  {c['two_qubit_gates']:8d}  {x['kept']:5d}  {f('discard'):9.3f}  "
              f"{f('density_raw'):.3f}/{f('density_kept'):.3f}/{f('density_exact'):.3f}        {f('deviation'):.4f}   "
              f"{f('tv_raw_model'):.3f}/{f('tv_kept_model'):.3f}            {f('stat'):+.4f}  " + "  ".join(f"{m:4s}" for m in marks))


def check(path: str, prereg: dict[str, Any]) -> None:
    records = R.load(path)
    cal_path = R.calibration_path(path)
    calib = gzip.open(cal_path).read() if os.path.exists(cal_path) else None
    report(records, prereg)
    verdict, problems = V.accept(records, prereg, calibration=calib)
    print(f"accept(): {verdict}" + (f"; problems: {problems}" if problems else ""))
    for r in records:
        tc = qasm3.loads(r["circuit"]["transpiled_qasm3"])
        print(f"tick {r['ticks']}: stored transpiled circuit re-audited against the contract: "
              f"largest difference {audit(tc, r['ticks'], prereg):.1e}")
    if verdict == "INVALID":
        sys.exit(1)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default="fake_fez")
    ap.add_argument("--out", default=None)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--check", default=None, metavar="RECORDS")
    args = ap.parse_args()
    prereg = dict(V.PREREG)
    if args.check:
        check(args.check, prereg)
        return
    if args.quick:
        if args.backend == "ibm":
            sys.exit("--quick is for snapshots only")
        prereg.update(shots=2048, id=prereg["id"] + "-quick")
        args.out = None
    run(args.backend, prereg, args.out)


if __name__ == "__main__":
    main()
