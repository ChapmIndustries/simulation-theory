"""Momentum-walk recording shared by the plan and the single-run command."""

from __future__ import annotations

import gzip
import os
import sys
import time
from typing import Any

from qiskit import QuantumCircuit, qasm3, transpile

from simtheory.quantum import hardware as hw
from simtheory.quantum import momentum_circuit as mc
from simtheory.quantum import momentum_record as MR
from simtheory.quantum import record as R

DATE = "2026-12-13"


def dry_run(name: str, prereg: dict, outdir: str | None, out: str | None = None, hardware: bool = False) -> bool:
    """Run every registered circuit plus readout calibration on one backend and write verified records.

    Both registrations are closed. Retain the distinct refusals for plan and runner.
    """
    if name == "ibm" and not hardware:
        sys.exit("the plan runs on calibration snapshots only; hardware goes through walk_momentum_run.py")
    if name == "ibm":
        sys.exit("both registrations have been used once (v1: ibm_kingston, FAIL; v2: ibm_fez, PASS) and are "
                 "closed; a further hardware job needs a new registration with a new id")
    backend, kind = hw.get_backend(name, tuple(prereg.get("exclude_devices", ())))
    circuits: list[QuantumCircuit] = []
    meta: list[dict[str, Any]] = []
    for t in prereg["ticks"]:
        logical = mc.momentum_circuit(t, start=prereg["start"], measure=True)
        tc = transpile(logical, backend, optimization_level=3, seed_transpiler=hw.SEED_TRANSPILER)
        twoq = sum(v for k, v in tc.count_ops().items() if k in ("cz", "ecr", "cx"))
        layout = tc.layout.final_index_layout() if tc.layout else list(range(logical.num_qubits))
        circuits.append(tc)
        lq, tq = qasm3.dumps(logical), qasm3.dumps(tc)
        meta.append({"logical_qasm3": lq, "logical_qasm3_blake2b": R.blake(lq.encode()),
                     "transpiled_qasm3": tq, "transpiled_qasm3_blake2b": R.blake(tq.encode()),
                     "two_qubit_gates": twoq, "depth": tc.depth(), "physical_qubits": layout,
                     "seed_transpiler": hw.SEED_TRANSPILER})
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
                               seed_transpiler=hw.SEED_TRANSPILER)
                circuits.append(tc)
                lq, tq = qasm3.dumps(logical), qasm3.dumps(tc)
                check_meta[i].append({
                    "momentum": k, "logical_qasm3": lq, "logical_qasm3_blake2b": R.blake(lq.encode()),
                    "transpiled_qasm3": tq, "transpiled_qasm3_blake2b": R.blake(tq.encode()),
                    "two_qubit_gates": sum(v for g, v in tc.count_ops().items() if g in ("cz", "ecr", "cx")),
                    "initial_physical_qubits": m["physical_qubits"],
                    "final_physical_qubits": tc.layout.final_index_layout(),
                    "seed_transpiler": hw.SEED_TRANSPILER})
    if spec and spec["shots"] != prereg["shots"]:
        sys.exit("one job, one shot count: the sampler refuses circuits with different shots in a job")
    counts, job = hw.sample(backend, kind, circuits, prereg["shots"], announce=True)
    calib = hw.calibration_blob(backend)
    if kind == "hardware" and calib == b"{}":
        sys.exit("the backend returned no calibration data; the run cannot be recorded (fail closed)")
    bk = {"name": backend.name, "kind": kind, "job": job, "calibration_blake2b": R.blake(calib),
          "retrieved_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    software = hw.software_info()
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
