"""WE-AB-1, DRAFT. Compile the occupied paths of TC-AB-1 into one qubit.

Only the local Fez calibration snapshot is executable. No IBM submission path.
The engine's unique integer keys ("ticks") index cases, all detected at walk tick 9.
"""

from __future__ import annotations

import json
import re
from copy import deepcopy
from fractions import Fraction
from functools import lru_cache
from importlib.metadata import version
from math import isclose, pi
from typing import Any

from simtheory.contracts.lattice_em import EMState
from simtheory.contracts.quantum_walk import ZERO
from simtheory.contracts.quantum_walk_gauge import GaugeWalk, Layer, Links
from simtheory.quantum import hardware as hw
from simtheory.quantum import record as R
from simtheory.quantum import record_engine as E
from simtheory.quantum.schwinger_hw import distance
from simtheory.quantum.schwinger_v1 import manifest, measure_map

Data = dict[str, Any]
Counts = dict[str, int]
DRAFT_HASH = "e2f30aa255762b823dd59c0ccf2a3534cc45f5f862d48e34a4769e30a98e175e"
FEZ_MANIFEST = "c89dc49b31f562bb7e6e7105673305462c04650969e5d685ddedd53b8c2a72e4"
PREREG: Data = {
    "id": "WE-AB-1", "status": "DRAFT", "ticks": [1, 2, 3], "walk_tick": 9,
    "encoding": "TC-AB-1 occupied arms, charge +1, one bit, 0=D+, 1=D-",
    "cases": [
        {"name": "X_0", "f": 0, "single": False, "weights": [4, 0, 4]},
        {"name": "X_pi", "f": 2, "single": False, "weights": [0, 4, 4]},
        {"name": "single_0", "f": 0, "single": True, "weights": [4, 4, 8]},
    ],
    "circuit": "optional H for single, H, S^(-f), X, H, measure. Isolate preparation and phase by barriers.",
    "shots": 8192, "bootstrap": 1000, "quantile": "995/1000", "seed": 20261225,
    "radius": "1/50", "margin": "1/10",
    "rule": "All three: max(raw TV, bootstrap upper TV with seed + case ID) + radius < margin",
    "batch": "X_0, X_pi, single_0, shared all0, shared all1. Raw shots. No mitigation or exclusions.",
    "compile": {"physical_qubit": 0, "optimization_level": 0, "routing_method": "none", "seed_transpiler": 11},
    "software": {"qiskit": "2.6.3", "qiskit_aer": "0.18.4", "qiskit_ibm_runtime": "0.52.1",
                 "qiskit_qasm3_import": "0.6.0"},
    "snapshot": {"name": "fake_fez", "seed": 2026,
                 "calibration_blake2b": "ccf95cffc004d888107d7edf7c3380629c5445b4e4a506159bba603aa40fc185"},
    "future_only": "Least pending operational Heron r2+, name breaks ties. One job, no retries, publish all.",
}


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _links(f: int) -> Links:
    _require(type(f) is int and 0 <= f < 4, "expected quarter-turns in 0..3")
    em = EMState.vacuum(12, 10)
    em.bz[4][4], em.bz[4][8] = f, -f
    return Links.from_em(em)


def walk(f: int, single: bool) -> GaugeWalk:
    """Run the integer contract, independently of the compressed circuit."""
    one = (1, 0)
    w = GaugeWalk.start(_links(f), {(2, 2): (one, one if single else ZERO, ZERO, ZERO)})
    turn = Layer(routes={(6, 2): (1, 0, 2, 3), (2, 6): (1, 0, 2, 3)})
    for tick in range(1, 10):
        w = w.step(turn if tick == 5 else Layer(mix=tick in (1, 9)))
        _require(w.weight() == w.denominator, "contract norm changed")
    _require(w.t == PREREG["walk_tick"] and set(w.cells) <= {(7, 6), (6, 7)}, "bad detection support")
    return w


def target(case_id: int) -> tuple[int, int, int]:
    _require(type(case_id) is int and case_id in PREREG["ticks"], "unknown case")
    case = PREREG["cases"][case_id - 1]
    w = walk(case["f"], case["single"])
    weights = w.site_weight((7, 6)), w.site_weight((6, 7)), w.denominator
    _require(list(weights) == case["weights"], "integer prediction differs from draft")
    return weights


def loop(links: Links) -> int:
    """Counterclockwise arm minus clockwise arm. Endpoint gauge offsets cancel."""
    def phase(first: int) -> int:
        p, total = (2, 2), 0
        for d in [first] * 4 + [1 - first] * 4:
            p, k = links.hop(p, d)
            total += k
        _require(p == (6, 6), "open arm")
        return total
    return (phase(0) - phase(1)) % 4


def fringe(links: Links, single: bool) -> Any:
    """Branch 0 turns north, branch 1 turns east. Swap into E,N order before mixing."""
    from qiskit import QuantumCircuit

    qc = QuantumCircuit(1, 1)
    if single:
        qc.h(0)
        qc.barrier()
    qc.h(0)
    qc.barrier()
    phase = (None, qc.sdg, qc.z, qc.s)[loop(links)]
    if phase is not None:
        phase(0)
    qc.barrier()
    qc.x(0)
    qc.h(0)
    qc.measure(0, 0)
    return qc


def _counts(raw: Counts) -> None:
    _require(isinstance(raw, dict) and set(raw) <= {"0", "1"}
             and all(type(v) is int and v > 0 for v in raw.values())
             and sum(raw.values()) == PREREG["shots"], "bad one-bit counts or shots")


@lru_cache(maxsize=32)
def _upper(n0: int, n1: int, p0: Fraction, draws: int, quantile: Fraction, seed: int) -> Fraction:
    """Cache only a pure scalar statistic. Ratio zero reduces the v2 statistic to TV."""
    return R.bootstrap_upper({0: n0, 1: n1}, {0: p0, 1: 1 - p0}, {0: Fraction(1, 2), 1: Fraction(1, 2)},
                             Fraction(0), draws, quantile, seed)


def score(raw: Counts, case_id: int, pre: Data) -> Data:
    _counts(raw)
    a, b, d = target(case_id)
    q = {0: Fraction(a, d), 1: Fraction(b, d)}
    n0, n1 = raw.get("0", 0), raw.get("1", 0)
    tv = R.tv({0: n0, 1: n1}, q)
    upper = _upper(n0, n1, q[0], pre["bootstrap"], Fraction(pre["quantile"]), pre["seed"] + case_id)
    guarded = max(tv, upper) + Fraction(pre["radius"])
    return {"weights": [a, b, d], "tv": R.frac(tv), "upper": R.frac(upper), "guarded": R.frac(guarded),
            "pass": guarded < Fraction(pre["margin"])}


_ENGINE = E.Engine("simtheory.gauge_walk/1", "CONTRACT_QuantumWalk_v0.2", "all", score, lambda t, p: 1)


def _audit_native(tc: Any, name: str) -> None:
    """Reject rerouting and equivalent constant-output replacements before sampling."""
    h = ["rz", "sx", "rz"]
    expected = {
        "X_0": h + ["barrier", "barrier", "x"] + h,
        "X_pi": h + ["barrier", "rz", "barrier", "x"] + h,
        "single_0": h + ["barrier"] + h + ["barrier", "barrier", "x"] + h,
        "all0": [], "all1": ["x"],
    }[name] + ["measure"]
    _require([inst.operation.name for inst in tc.data] == expected, "native gate sequence changed")
    for i, inst in enumerate(tc.data):
        _require([tc.find_bit(q).index for q in inst.qubits] == [0], "wrong physical wire")
        if inst.operation.name == "rz":
            angle = pi if name == "X_pi" and i == 4 else pi / 2
            _require(isclose(float(inst.operation.params[0]), angle, abs_tol=1e-12, rel_tol=0), "wrong Rz")
    _require(tc.num_clbits == 1 and tc.find_bit(tc.data[-1].clbits[0]).index == 0, "wrong measured bit")


def _prepare(device: Any) -> tuple[list[Any], list[Data], Data, Data]:
    """Build and audit all five circuits. Never parse circuit text supplied by a record."""
    from qiskit import QuantumCircuit, qasm3, transpile

    pre, comp = PREREG, PREREG["compile"]
    circuits, blocks, entries = [], [], []
    ro: Data = {"physical_qubits": [0]}
    for i, name in enumerate([c["name"] for c in pre["cases"]] + ["all0", "all1"]):
        if i < 3:
            case = pre["cases"][i]
            a, b, d = target(i + 1)
            q = {0: Fraction(a, d), 1: Fraction(b, d)}
            links = _links(case["f"])
            _require(loop(links) == case["f"], "wrong enclosed phase")
            qc = fringe(links, case["single"])
        else:
            q = {i - 3: Fraction(1)}
            qc = QuantumCircuit(1, 1)
            if i == 4:
                qc.x(0)
            qc.measure(0, 0)
        tc = transpile(qc, device, initial_layout=[comp["physical_qubit"]],
                       optimization_level=comp["optimization_level"], routing_method=comp["routing_method"],
                       seed_transpiler=comp["seed_transpiler"])
        _audit_native(tc, name)
        logical, native = qasm3.dumps(qc), qasm3.dumps(tc)
        _require(measure_map(native, 1) == [0], "wrong measurement map")
        for circuit in (qc, tc, qasm3.loads(logical), qasm3.loads(native)):
            _require(distance(circuit, q) <= 1e-9, f"ideal audit failed for {name}")
        digest = R.blake(native.encode())
        entries.append([name, i, digest, [0]])
        circuits.append(tc)
        if i < 3:
            blocks.append({"name": name, "walk_tick": pre["walk_tick"], "physical_qubits": [0],
                           "depth": tc.depth(), "two_qubit_gates": 0, **comp,
                           "logical_qasm3": logical, "logical_qasm3_blake2b": R.blake(logical.encode()),
                           "transpiled_qasm3": native, "transpiled_qasm3_blake2b": digest})
        else:
            ro[name + "_qasm3"], ro[name + "_qasm3_blake2b"] = native, digest
    plan = manifest(pre, device.name, entries)
    _require(R.blake(R.canonical(plan)) == FEZ_MANIFEST, "snapshot manifest differs from draft")
    return circuits, blocks, ro, plan


def _software(software: Data) -> None:
    _require(set(software) == set(PREREG["software"]) | {"python", "repo_commit"}
             and all(software[k] == v for k, v in PREREG["software"].items()), "wrong software pins")
    _require(bool(re.fullmatch(r"3\.(?:1[1-9]|[2-9][0-9])\.\d+", software["python"]))
             and bool(re.fullmatch(r"(?:[0-9a-f]{40}(?:\+dirty)?)?", software["repo_commit"])),
             "invalid software provenance")


def _snapshot() -> tuple[Any, bytes, Data]:
    # No name, backend kind, credential or option taken from a record or the environment.
    _require(R.blake(R.canonical(PREREG)) == DRAFT_HASH, "draft hash changed")
    device, kind = hw.get_backend("fake_fez")
    _require(kind == "fake-snapshot" and device.name == "fake_fez", "local Fez snapshot required")
    calibration = hw.calibration_blob(device)
    snap = PREREG["snapshot"]
    _require(PREREG["status"] == "DRAFT" and snap["name"] == device.name
             and R.blake(calibration) == snap["calibration_blake2b"]
             and hw.SEED_SIMULATOR == snap["seed"], "snapshot, seed or draft status changed")
    software = dict(hw.software_info(), qiskit_qasm3_import=version("qiskit-qasm3-import"))
    _software(software)
    return device, calibration, software


def _records(blocks: list[Data], ro: Data, plan: Data, counts: list[Counts], software: Data,
             calibration: bytes) -> list[Data]:
    _require(len(counts) == 5, "missing or excess circuit results")
    for raw in counts:
        _counts(raw)
    backend = {"name": "fake_fez", "kind": "fake-snapshot", "job": "aer-local",
               "calibration_blake2b": R.blake(calibration), "calibration_time": json.loads(calibration)["last_update_date"],
               "manifest_blake2b": R.blake(R.canonical(plan))}
    shared = dict(ro, all0=counts[3], all1=counts[4])
    records: list[Data] = []
    for t, block in zip(PREREG["ticks"], blocks, strict=True):
        parent = records[-1]["record_hash"] if records else None
        row = _ENGINE.build(t, counts[t - 1], backend, block, shared, parent, PREREG, software)
        records.append(deepcopy(row))
    return records


def rehearse() -> tuple[list[Data], bytes]:
    device, calibration, software = _snapshot()
    circuits, blocks, ro, plan = _prepare(device)
    counts, job = hw.sample(device, "fake-snapshot", circuits, PREREG["shots"])
    _require(job == "aer-local", "unexpected job identity")
    return _records(blocks, ro, plan, counts, software, calibration), calibration


def accept(rows: list[Data], calibration: bytes | None) -> tuple[str, list[str]]:
    """Rebuild the batch without redrawing. Only a complete validated local run can pass."""
    try:
        _require(len(rows) == 3, "expected three walk records")
        _require(calibration is not None and R.blake(calibration) == PREREG["snapshot"]["calibration_blake2b"],
                 "missing or wrong calibration")
        first = rows[0]
        _software(first["software"])
        for i, row in enumerate(rows, 1):
            _require(type(row["ticks"]) is int and row["ticks"] == i, "wrong case order")
            _require(R.canonical(row["prereg"]) == R.canonical(PREREG), "wrong draft")
            _require(row["backend"]["kind"] == "fake-snapshot" and row["backend"]["name"] == "fake_fez"
                     and row["backend"]["job"] == "aer-local", "only local Fez evidence is admissible")
            for raw in (row["raw_counts"], row["readout"]["all0"], row["readout"]["all1"]):
                _counts(raw)
        problems = _ENGINE.verify(rows, PREREG, recompute=True, calibration=calibration)
        _require(not problems, str(problems))
        device, fresh, _ = _snapshot()
        _require(calibration == fresh, "calibration differs from installed snapshot")
        _, blocks, ro, plan = _prepare(device)
        batch = [row["raw_counts"] for row in rows] + [first["readout"][k] for k in ("all0", "all1")]
        rebuilt = _records(blocks, ro, plan, batch, first["software"], fresh)
        _require(R.canonical(rebuilt) == R.canonical(rows), "records differ from rebuilt plan or scores")
        return ("PASS" if _ENGINE.run_verdict(rebuilt) else "FAIL"), []
    except (Exception, SystemExit) as exc:
        return "INVALID", [f"{type(exc).__name__}: {exc}"]
