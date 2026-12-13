"""One command for the first quantum-hardware run: pre-registered Hadamard walk, recorded as quantum blocks.

Runs the frozen pre-registration (simtheory.quantum.record.PREREG v2: steps-grow encoding, coin |L>
start, t = 3..7, 8192 shots) plus two readout-calibration circuits per walk circuit (all 0, all 1 on
its own physical qubits), writes one chained record per circuit to a JSONL file and the backend's full
calibration data to <run>.calibration.json.gz, then re-verifies the file
with the pure-Python checker and prints the verdict.

Backends:
  fake_fez, fake_torino   calibration snapshots run on Aer with their noise model (dry run, no account)
  ibm                     the least busy operational IBM Heron r2+ device (the pre-registered rule) through
                          qiskit-ibm-runtime SamplerV2; a hand-picked device is refused. Needs an IBM Quantum
                          account: export QISKIT_IBM_TOKEN (and QISKIT_IBM_INSTANCE if you have several).
                          The token is read from the environment only and never written anywhere.
                          Budget: 15 circuits (5 walk + 10 readout) x 8192 shots, about 1-2 min of QPU time on Heron.

  ibm --replication       the registered replication (simtheory.quantum.record.REPLICATION): the same frozen test,
                          with the first run's device (ibm_fez) excluded from the least-busy rule.

Usage: python experiments/walk_hardware_run.py --backend fake_fez|fake_torino|ibm [--out runs/quantum/x.jsonl] [--quick]
                                               [--replication]
       --quick uses 1024 shots and 100 bootstrap resamples (smoke test only; does not match PREREG).
Needs qiskit, qiskit-aer, qiskit-ibm-runtime (pip install simtheory[hardware-plan]).
"""

from __future__ import annotations

import argparse
import gzip
import json
import os
import subprocess
import sys
import time
import warnings
from fractions import Fraction
from typing import Any

from qiskit import QuantumCircuit, qasm3, transpile

from simtheory.quantum import record as R
from simtheory.quantum import walk_circuit as wc

warnings.filterwarnings("ignore")
SEED_TRANSPILER = 11
SEED_SIMULATOR = 2026


def get_backend(name: str, exclude: tuple[str, ...] = ()) -> tuple[Any, str]:
    if name.startswith("fake_"):
        from qiskit_ibm_runtime import fake_provider
        cls = getattr(fake_provider, "Fake" + name[5:].capitalize())
        return cls(), "fake-snapshot"
    if name != "ibm":
        sys.exit("hardware runs pick the device by the pre-registered rule: use --backend ibm (least busy eligible "
                 "Heron r2+ device at submission); a hand-picked device is refused")
    from qiskit_ibm_runtime import QiskitRuntimeService
    token = os.environ.get("QISKIT_IBM_TOKEN")
    if not token:
        sys.exit("set QISKIT_IBM_TOKEN to your IBM Quantum API key (see the run note for steps)")
    kw: dict[str, Any] = {"channel": "ibm_quantum_platform", "token": token}
    if os.environ.get("QISKIT_IBM_INSTANCE"):
        kw["instance"] = os.environ["QISKIT_IBM_INSTANCE"]
    service = QiskitRuntimeService(**kw)
    return pick_device(service.backends(operational=True, simulator=False), exclude), "hardware"


def pick_device(backends: list[Any], exclude: tuple[str, ...] = ()) -> Any:
    """The registered device rule: least busy eligible Heron r2+ device, minus the replication's excluded ones."""
    eligible = [b for b in backends if heron_r2_plus(b) and b.name not in exclude]
    if not eligible:
        sys.exit("no operational Heron r2+ device is available to this account"
                 + (f" other than {', '.join(exclude)}" if exclude else "") + "; nothing was submitted")
    queue = {b.name: b.status().pending_jobs for b in eligible}
    print("eligible devices and pending jobs:", queue)
    return min(eligible, key=lambda b: queue[b.name])


def heron_r2_plus(backend: Any) -> bool:
    """PREREG device rule: IBM Heron revision 2 or newer."""
    proc = getattr(backend, "processor_type", None) or {}
    return proc.get("family") == "Heron" and float(proc.get("revision", 0)) >= 2


def calibration_blob(backend: Any) -> bytes:
    """The backend's full calibration data as canonical JSON bytes (stored beside the records, gzipped)."""
    try:
        props = backend.properties()
        blob = props.to_dict() if props is not None else {}
    except Exception:  # noqa: BLE001 - some backends expose no properties
        blob = {}
    return json.dumps(blob, sort_keys=True, default=str, separators=(",", ":")).encode()


def software_info() -> dict[str, str]:
    import platform

    import qiskit
    import qiskit_aer
    import qiskit_ibm_runtime
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        dirty = bool(subprocess.run(["git", "status", "--porcelain", "src", "experiments"],
                                    capture_output=True, text=True).stdout.strip())
    except OSError:
        commit, dirty = "", False
    return {"python": platform.python_version(), "qiskit": qiskit.__version__, "qiskit_aer": qiskit_aer.__version__,
            "qiskit_ibm_runtime": qiskit_ibm_runtime.__version__, "repo_commit": commit + ("+dirty" if dirty else "")}


def sample(backend: Any, kind: str, circuits: list[QuantumCircuit], shots: int) -> tuple[list[dict[str, int]], str]:
    if kind == "fake-snapshot":
        from qiskit_aer import AerSimulator
        sim = AerSimulator.from_backend(backend, seed_simulator=SEED_SIMULATOR)
        res = sim.run(circuits, shots=shots).result()
        return [res.get_counts(i) for i in range(len(circuits))], "aer-local"
    from qiskit_ibm_runtime import SamplerV2
    job = SamplerV2(mode=backend).run(circuits, shots=shots)
    out = job.result()
    return [getattr(pub.data, c.cregs[0].name).get_counts() for pub, c in zip(out, circuits)], job.job_id()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default="fake_fez")
    ap.add_argument("--out", default=None)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--replication", action="store_true",
                    help="run the registered replication (record.REPLICATION): same frozen test, the first run's "
                         "device excluded; needs --backend ibm")
    ap.add_argument("--explore", default=None, metavar="START,ENCODING,T1:T2:...",
                    help="design study only, e.g. L,steps-grow,3:4:5:6 (does not match PREREG; not verifiable)")
    args = ap.parse_args()
    prereg = dict(R.PREREG)
    if args.quick:
        prereg.update(shots=1024, bootstrap=100, id=prereg["id"] + "-quick")
    if args.explore:
        st, enc, ts = args.explore.split(",")
        prereg.update(start=st, encoding=enc, ticks=[int(x) for x in ts.split(":")], bootstrap=200,
                      id=f"explore-{st}-{enc}")
    if args.replication and (args.backend != "ibm" or args.quick or args.explore):
        sys.exit("--replication runs the frozen test on hardware only: use it with --backend ibm and nothing else")
    t0 = time.time()
    backend, kind = get_backend(args.backend, tuple(R.REPLICATION["exclude_devices"]) if args.replication else ())
    circuits, meta = [], []
    for t in prereg["ticks"]:
        logical = wc.walk_circuit_steps(t, start=prereg["start"], measure=True,
                                        grow=prereg["encoding"] == "steps-grow")
        tc = transpile(logical, backend, optimization_level=3, seed_transpiler=SEED_TRANSPILER)
        ops = tc.count_ops()
        twoq = sum(v for k, v in ops.items() if k in ("cz", "ecr", "cx"))
        layout = tc.layout.final_index_layout() if tc.layout else list(range(logical.num_qubits))
        circuits.append(tc)
        lq, tq = qasm3.dumps(logical), qasm3.dumps(tc)
        meta.append({"logical_qasm3": lq, "logical_qasm3_blake2b": R.blake(lq.encode()),
                     "transpiled_qasm3": tq, "transpiled_qasm3_blake2b": R.blake(tq.encode()),
                     "two_qubit_gates": twoq, "depth": tc.depth(), "physical_qubits": layout,
                     "seed_transpiler": SEED_TRANSPILER})
    # Readout calibration (all 0, all 1) on each circuit's own physical qubits, in the same job.
    for m in meta:
        phys = m["physical_qubits"]
        for fill in (0, 1):
            qc = QuantumCircuit(len(phys), len(phys), name=f"readout_{fill}")
            if fill:
                qc.x(range(len(phys)))
            qc.measure(range(len(phys)), range(len(phys)))
            circuits.append(transpile(qc, backend, initial_layout=phys, optimization_level=0))
    counts, job = sample(backend, kind, circuits, prereg["shots"])
    n = len(meta)
    readouts = [{"physical_qubits": m["physical_qubits"], "all0": dict(sorted(counts[n + 2 * i].items())),
                 "all1": dict(sorted(counts[n + 2 * i + 1].items()))} for i, m in enumerate(meta)]
    calib = calibration_blob(backend)
    if calib == b"{}":
        sys.exit("the backend returned no calibration data; the run cannot be recorded (fail closed)")
    stamp = str(json.loads(calib).get("last_update_date", "")) if calib != b"{}" else ""
    bk = {"name": backend.name, "kind": kind, "job": job, "calibration_blake2b": R.blake(calib),
          "calibration_time": stamp, "retrieved_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    if args.replication:
        bk["replication"] = {"id": R.REPLICATION["id"], "hash": R.replication_hash()}
    sw = software_info()
    def f(x: str) -> float:
        return float(Fraction(x))

    records, parent = [], None
    for t, raw, m, ro in zip(prereg["ticks"], counts, meta, readouts):
        rec = R.build(t, raw, bk, m, ro, parent, prereg, sw)
        records.append(rec)
        parent = rec["record_hash"]
        res = rec["result"]
        print(f"t={t}: 2q={m['two_qubit_gates']:4d} depth={m['depth']:4d}  TV(hw,q)={f(res['tv_quantum']):.3f} "
              f"TV(hw,c)={f(res['tv_classical']):.3f}  S={f(res['stat']):+.3f} upper995={f(res['upper']):+.3f}  "
              f"{'PASS' if res['pass'] else 'fail'}")
    out = args.out or f"runs/quantum/{time.strftime('%Y-%m-%d')}_{backend.name}{'' if prereg == R.PREREG else '_' + prereg['id']}.jsonl"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    R.dump(records, out)
    cal_path = R.calibration_path(out)
    with gzip.GzipFile(cal_path, "wb", mtime=0) as gz:
        gz.write(calib)
    if args.replication:
        problems = R.verify_replication(R.load(out), calibration=calib)
    else:
        problems = R.verify(R.load(out), calibration=calib) if prereg == R.PREREG else []
    verdict = "INVALID" if problems else ("PASS" if R.run_verdict(records) else "FAIL")
    print(f"run verdict: {verdict}  ({out}; verify: "
          f"{'skipped: not the frozen PREREG' if prereg != R.PREREG else ('OK' if not problems else problems)})  {time.time()-t0:.0f} s")
    if problems:
        sys.exit(1)


if __name__ == "__main__":
    main()
