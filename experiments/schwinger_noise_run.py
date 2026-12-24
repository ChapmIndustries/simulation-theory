"""Local Schwinger control. Use --dry-run for one small smoke or --out NEW_DIR after freeze."""

from __future__ import annotations

import argparse
import gzip
import math
import time
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

from simtheory.quantum import hardware as hw
from simtheory.quantum import record as R
from simtheory.quantum import schwinger_noise as N
from simtheory.quantum import schwinger_v1 as V


def cz_error(rate):
    from qiskit_aer.noise import depolarizing_error

    # For d=4 the infidelity of replacing the state by I/4 with probability lambda is 3*lambda/4.
    return depolarizing_error(float(4 * Fraction(rate) / 3), 2)


def synthetic(backend, circuits, p, rate):
    from qiskit_aer import AerSimulator
    from qiskit_aer.noise import NoiseModel

    # Keep the device's native basis: a bare NoiseModel() would shrink it to {id, rz, sx, cx, cz}.
    noise = NoiseModel(basis_gates=[g for g in ("id", "rz", "sx", "x", "cz") if g in backend.operation_names])
    noise.add_all_qubit_quantum_error(cz_error(rate), ["cz"])
    sim = AerSimulator.from_backend(backend, noise_model=noise, method="density_matrix",
                                    seed_simulator=p["seed_simulator"])
    return sim.run(circuits, shots=p["shots"]).result().get_counts(), "aer-local"


def mean_cz(backend, circuits):
    errors = []
    for circuit in circuits:
        for inst in circuit.data:
            if len(inst.qubits) < 2 or inst.operation.name == "barrier":
                continue
            if inst.operation.name != "cz":
                raise ValueError("unexpected entangling gate")
            pair = tuple(circuit.find_bit(q).index for q in inst.qubits)
            errors.append(backend.target["cz"][pair].error)
    if not errors or not all(e is not None and math.isfinite(e) for e in errors):
        raise ValueError("missing CZ calibration")
    return sum(errors) / len(errors)


def prepare(S, name, p):
    if not name.startswith("fake_") or name not in p["calibration_blake2b"]:
        raise ValueError("only registered local snapshots are allowed")
    backend, kind = hw.get_backend(name)
    if kind != "fake-snapshot" or backend.name != name:
        raise ValueError("wrong snapshot")
    calib = hw.calibration_blob(backend)
    if R.blake(calib) != p["calibration_blake2b"][name]:
        raise ValueError(f"{name} calibration changed")
    circuits, blocks, man = S.prepare(backend, p)
    error = mean_cz(backend, circuits[:len(blocks)])
    return backend, circuits, blocks, man, calib, error


def run_model(S, out, p, software, prepared, name, rate):
    backend, circuits, blocks, man, calib, error = prepared
    if rate is not None:
        man = V.manifest(p, name, man["circuits"])
        calib = R.canonical({"layout": backend.name, "layout_blake2b": R.blake(calib),
                             "channel": p["channel"], "cz_infidelity": rate})
    path = str(out / f"{name}.jsonl")
    state = str(out / f"{name}.state.json")
    with gzip.GzipFile(R.calibration_path(path), "wb", mtime=0) as gz:
        gz.write(calib)
    bk = {"name": name, "kind": "fake-snapshot", "eligible": [], "pending_jobs": 0,
          "calibration_blake2b": R.blake(calib), "manifest_blake2b": R.blake(R.canonical(man))}
    data = {"manifest": man, "blocks": blocks, "backend": bk, "software": software}
    S.save_state(state, data)
    if rate is None:
        counts, job = hw.sample(backend, "fake-snapshot", circuits, p["shots"])
    else:
        counts, job = synthetic(backend, circuits, p, rate)
    bk.update(job=job, attempts=[{"job": job, "state": "DONE"}],
              retrieved_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    S.save_state(state, dict(data, raw=counts))
    if len(counts) != len(man["circuits"]):
        raise ValueError(f"{name} returned an incomplete batch")
    R.dump(S.records_from(blocks, counts, bk, software, p), path)
    records = R.load(path)
    with gzip.open(R.calibration_path(path)) as gz:
        verdict, problems = V.accept(records, p, gz.read())
    problems += S.hardware_audit(records, p)
    if problems or records[0]["backend"] != bk:
        raise ValueError(f"{name} INVALID, no decision: {problems}")
    passed = sum(rec["result"][key] is True for rec in records
                 for key in ("pass_agreement", "pass_field", "pass_distance"))
    return rate or f"{error:.6f}", passed, verdict


def run(out, dry_run=False):
    p = deepcopy(N.PREREG_NOISE)
    if not dry_run and not V.frozen(p):
        raise SystemExit("DRAFT: only --dry-run is allowed until freeze")
    N.check_shared(p)
    plan = N.models(p)
    if dry_run:
        p.update(id=p["id"] + "-smoke", status="DRY RUN", shots=64)
        plan = plan[:1]
    elif out is None:
        raise SystemExit("a frozen run needs --out NEW_DIR")
    if __package__:
        from experiments import schwinger_run as S
    else:
        import schwinger_run as S
    software = hw.software_info()
    if dry_run:
        software["repo_commit"] = software["repo_commit"] or "unversioned-smoke"
    else:
        versions = dict(p["software"], qiskit_aer=p["aer_version"])
        if any(software[k] != v for k, v in versions.items()) or len(software["repo_commit"]) != 40:
            raise SystemExit(f"need a clean commit and {versions}")
    out.mkdir(parents=True, exist_ok=False)
    print(p["id"], p["status"], R.blake(R.canonical(p)), flush=True)
    total = 2 * len(p["ticks"]) + len(p["field_ticks"])
    if not dry_run:
        print("model              2q error   tests passed   verdict")
    rows = []
    # Validate every required snapshot before drawing any shots. Reuse the same Fez objects.
    layouts = {name: prepare(S, name, p) for name, rate in plan if rate is None}
    for name, rate in plan:
        prepared = layouts[name if rate is None else p["sweep_layout"]]
        error, passed, verdict = run_model(S, out, p, software, prepared, name, rate)
        rows.append((name, verdict))
        if dry_run:
            print(f"{name}: {p['shots']} shots per circuit, chain and circuit audit OK, no decision")
        else:
            print(f"{name:18} {error:10} {passed:2}/{total:<10}  {verdict}", flush=True)
    if not dry_run:
        print("First tested failing CZ error:", N.first_failure(p, rows))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--out", type=Path, help="new directory for records, calibrations and state")
    args = parser.parse_args(argv)
    if args.dry_run and args.out is None:
        with TemporaryDirectory() as tmp:
            run(Path(tmp) / "smoke", True)
    else:
        run(args.out, args.dry_run)


if __name__ == "__main__":
    main()
