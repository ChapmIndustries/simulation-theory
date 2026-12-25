"""Reproduce the position walk on a local calibration snapshot and verify the chained records.

The registered Fez run and Kingston replication are closed. Check their stored records with
simtheory.quantum.record.verify and verify_replication. A new hardware test needs its own registration.

Usage: python experiments/walk_hardware_run.py --backend fake_fez|fake_torino [--out x.jsonl] [--quick]
       --quick uses 1024 shots and 100 bootstrap resamples (smoke test only).
Needs qiskit, qiskit-aer, qiskit-ibm-runtime (pip install simtheory[hardware-plan]).
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import warnings
from fractions import Fraction

from simtheory.quantum import hardware as hw
from simtheory.quantum import record as R
from simtheory.quantum.snapshot import preflight_snapshot, write_snapshot

warnings.filterwarnings("ignore")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default="fake_fez")
    ap.add_argument("--out", default=None)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--replication", action="store_true", help="closed after the Kingston hardware run")
    ap.add_argument("--explore", default=None, metavar="START,ENCODING,T1:T2:...",
                    help="design study only, e.g. L,steps-grow,3:4:5:6 (does not match PREREG; not verifiable)")
    args = ap.parse_args()
    # Quick and exploratory runs have distinct, unregistered IDs. Neither can be a replication.
    if args.replication or (args.backend == "ibm" and not (args.explore or args.quick)):
        sys.exit("both registered position-walk jobs are closed; verify the stored records offline")
    if args.out is not None:
        preflight_snapshot(args.out)

    from qiskit import QuantumCircuit, qasm3, transpile

    from simtheory.quantum import walk_circuit as wc

    prereg = dict(R.PREREG)
    if args.quick:
        prereg.update(shots=1024, bootstrap=100, id=prereg["id"] + "-quick")
    if args.explore:
        st, enc, ts = args.explore.split(",")
        prereg.update(start=st, encoding=enc, ticks=[int(x) for x in ts.split(":")], bootstrap=200,
                      id=f"explore-{st}-{enc}")
    t0 = time.time()
    backend, kind = hw.get_backend(args.backend)
    out = args.out or f"runs/quantum/{time.strftime('%Y-%m-%d')}_{backend.name}{'' if prereg == R.PREREG else '_' + prereg['id']}.jsonl"
    preflight_snapshot(out)
    circuits, meta = [], []
    for t in prereg["ticks"]:
        logical = wc.walk_circuit_steps(t, start=prereg["start"], measure=True,
                                        grow=prereg["encoding"] == "steps-grow")
        tc = transpile(logical, backend, optimization_level=3, seed_transpiler=hw.SEED_TRANSPILER)
        ops = tc.count_ops()
        twoq = sum(v for k, v in ops.items() if k in ("cz", "ecr", "cx"))
        layout = tc.layout.final_index_layout() if tc.layout else list(range(logical.num_qubits))
        circuits.append(tc)
        lq, tq = qasm3.dumps(logical), qasm3.dumps(tc)
        meta.append({"logical_qasm3": lq, "logical_qasm3_blake2b": R.blake(lq.encode()),
                     "transpiled_qasm3": tq, "transpiled_qasm3_blake2b": R.blake(tq.encode()),
                     "two_qubit_gates": twoq, "depth": tc.depth(), "physical_qubits": layout,
                     "seed_transpiler": hw.SEED_TRANSPILER})
    # Readout calibration (all 0, all 1) on each circuit's own physical qubits, in the same job.
    for m in meta:
        phys = m["physical_qubits"]
        for fill in (0, 1):
            qc = QuantumCircuit(len(phys), len(phys), name=f"readout_{fill}")
            if fill:
                qc.x(range(len(phys)))
            qc.measure(range(len(phys)), range(len(phys)))
            circuits.append(transpile(qc, backend, initial_layout=phys, optimization_level=0))
    counts, job = hw.sample(backend, kind, circuits, prereg["shots"])
    n = len(meta)
    readouts = [{"physical_qubits": m["physical_qubits"], "all0": dict(sorted(counts[n + 2 * i].items())),
                 "all1": dict(sorted(counts[n + 2 * i + 1].items()))} for i, m in enumerate(meta)]
    calib = hw.calibration_blob(backend)
    if calib == b"{}":
        sys.exit("the backend returned no calibration data; the run cannot be recorded (fail closed)")
    stamp = str(json.loads(calib).get("last_update_date", "")) if calib != b"{}" else ""
    bk = {"name": backend.name, "kind": kind, "job": job, "calibration_blake2b": R.blake(calib),
          "calibration_time": stamp, "retrieved_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    sw = hw.software_info()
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
    write_snapshot(out, records, calib)
    problems = R.verify(R.load(out), calibration=calib) if prereg == R.PREREG else []
    verdict = "INVALID" if problems else ("PASS" if R.run_verdict(records) else "FAIL")
    print(f"run verdict: {verdict}  ({out}; verify: "
          f"{'skipped: not the frozen PREREG' if prereg != R.PREREG else ('OK' if not problems else problems)})  {time.time()-t0:.0f} s")
    if problems:
        sys.exit(1)


if __name__ == "__main__":
    main()
