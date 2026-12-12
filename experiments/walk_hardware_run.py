"""One command for the first quantum-hardware run: pre-registered Hadamard walk, recorded as quantum blocks.

Runs the frozen pre-registration (simtheory.quantum.record.PREREG v2: steps-grow encoding, coin |L>
start, t = 3..7, 8192 shots) plus two readout-calibration circuits (all 0, all 1 on the same
physical qubits), writes one chained record per circuit to a JSONL file, then re-verifies the file
with the pure-Python checker and prints the verdict.

Backends:
  fake_fez, fake_torino   calibration snapshots run on Aer with their noise model (dry run, no account)
  ibm_<name>              a real IBM device through qiskit-ibm-runtime SamplerV2. Needs an IBM Quantum
                          account: export QISKIT_IBM_TOKEN (and QISKIT_IBM_INSTANCE if you have several).
                          The token is read from the environment only and never written anywhere.
                          Budget: 7 circuits x 8192 shots, about 30-60 s of QPU time on Heron.

Usage: python experiments/walk_hardware_run.py --backend fake_fez [--out runs/quantum/x.jsonl] [--quick]
       --quick uses 1024 shots and 100 bootstrap resamples (smoke test only; does not match PREREG).
Needs qiskit, qiskit-aer, qiskit-ibm-runtime (pip install simtheory[hardware-plan]).
"""

from __future__ import annotations

import argparse
import json
import os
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


def get_backend(name: str) -> tuple[Any, str]:
    if name.startswith("fake_"):
        from qiskit_ibm_runtime import fake_provider
        cls = getattr(fake_provider, "Fake" + name[5:].capitalize())
        return cls(), "fake-snapshot"
    from qiskit_ibm_runtime import QiskitRuntimeService
    token = os.environ.get("QISKIT_IBM_TOKEN")
    if not token:
        sys.exit("set QISKIT_IBM_TOKEN to your IBM Quantum API key (see the run note for steps)")
    kw: dict[str, Any] = {"channel": "ibm_quantum_platform", "token": token}
    if os.environ.get("QISKIT_IBM_INSTANCE"):
        kw["instance"] = os.environ["QISKIT_IBM_INSTANCE"]
    return QiskitRuntimeService(**kw).backend(name), "hardware"


def calibration_info(backend: Any) -> dict[str, Any]:
    try:
        props = backend.properties()
        blob = props.to_dict() if props is not None else {}
    except Exception:  # noqa: BLE001 - some backends expose no properties
        blob = {}
    stamp = str(blob.get("last_update_date", "")) if blob else ""
    return {"calibration_blake2b": R.blake(json.dumps(blob, sort_keys=True, default=str).encode()),
            "calibration_time": stamp}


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
    t0 = time.time()
    backend, kind = get_backend(args.backend)
    circuits, meta = [], []
    for t in prereg["ticks"]:
        logical = wc.walk_circuit_steps(t, start=prereg["start"], measure=True,
                                        grow=prereg["encoding"] == "steps-grow")
        tc = transpile(logical, backend, optimization_level=3, seed_transpiler=SEED_TRANSPILER)
        ops = tc.count_ops()
        twoq = sum(v for k, v in ops.items() if k in ("cz", "ecr", "cx"))
        layout = tc.layout.final_index_layout() if tc.layout else list(range(logical.num_qubits))
        circuits.append(tc)
        meta.append({"logical_qasm3_blake2b": R.blake(qasm3.dumps(logical).encode()),
                     "transpiled_qasm3_blake2b": R.blake(qasm3.dumps(tc).encode()),
                     "two_qubit_gates": twoq, "depth": tc.depth(), "physical_qubits": layout,
                     "seed_transpiler": SEED_TRANSPILER})
    # Readout calibration on the physical qubits of the largest circuit (t = 7 uses them all).
    phys = meta[-1]["physical_qubits"]
    for fill in (0, 1):
        qc = QuantumCircuit(len(phys), len(phys), name=f"readout_{fill}")
        if fill:
            qc.x(range(len(phys)))
        qc.measure(range(len(phys)), range(len(phys)))
        circuits.append(transpile(qc, backend, initial_layout=phys, optimization_level=0))
    counts, job = sample(backend, kind, circuits, prereg["shots"])
    readout = {"physical_qubits": phys, "all0": dict(sorted(counts[-2].items())),
               "all1": dict(sorted(counts[-1].items()))}
    bk = {"name": backend.name, "kind": kind, "job": job, **calibration_info(backend)}
    def f(x: str) -> float:
        return float(Fraction(x))

    records, parent = [], None
    for t, raw, m in zip(prereg["ticks"], counts, meta):
        rec = R.build(t, raw, bk, m, readout, parent, prereg)
        records.append(rec)
        parent = rec["record_hash"]
        res = rec["result"]
        print(f"t={t}: 2q={m['two_qubit_gates']:4d} depth={m['depth']:4d}  TV(hw,q)={f(res['tv_quantum']):.3f} "
              f"TV(hw,c)={f(res['tv_classical']):.3f}  S={f(res['stat']):+.3f} upper95={f(res['upper']):+.3f}  "
              f"{'PASS' if res['pass'] else 'fail'}")
    out = args.out or f"runs/quantum/{time.strftime('%Y-%m-%d')}_{backend.name}{'' if prereg == R.PREREG else '_' + prereg['id']}.jsonl"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    R.dump(records, out)
    problems = R.verify(R.load(out)) if prereg == R.PREREG else []
    print(f"run verdict: {'PASS' if R.run_verdict(records) else 'FAIL'}  ({out}; verify: "
          f"{'skipped: not the frozen PREREG' if prereg != R.PREREG else ('OK' if not problems else problems)})  {time.time()-t0:.0f} s")


if __name__ == "__main__":
    main()
