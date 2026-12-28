"""Shared, provider-free WE-AB-2 compilation, resource checks and exclusive evidence writes."""

from __future__ import annotations

import math
import os
import platform
from fractions import Fraction
from pathlib import Path
from typing import Any

from simtheory.quantum import gauge_packet as prior
from simtheory.quantum import gauge_walk_hw2 as g
from simtheory.quantum.ibm_readonly import digest, encode, need
from simtheory.quantum.schwinger_hw import distance, sync_directory

Data = dict[str, Any]
DEVICE = "ibm_fez"
FEZ = (141, 142, 143, 136, 123, 124)
MANIFEST = "5ac79ec8b6671027ed15051ce1ee3325e35330d63dbec34edbb85d82e4df2c47"


def software() -> Data:
    need(platform.python_implementation() == "CPython", "CPython required")
    return prior.software()


def check_manifest(rows: list[Data]) -> None:
    need(len(rows) == len(g.CASES) == 9 and g.SHOTS == 8192 and g.LIMIT_US == 40_000_000, "batch constants")
    entries = []
    for case, row in zip(g.CASES, rows, strict=True):
        hashes = [digest(s.encode()) for s in row["qasm3"]]
        need(row["case"] == case.name and len(hashes) == 2 and row["sha256"] == hashes, "export identity")
        entries.append([case.name, *hashes, g.SHOTS])
    need(digest(encode(entries)) == MANIFEST, "Fez QASM manifest")


def device(name: str) -> tuple[Any, list[str]]:
    from qiskit_ibm_runtime.fake_provider import FakeFez, FakeKingston, FakeTorino

    classes = {"fake_fez": FakeFez, "fake_kingston": FakeKingston, "fake_torino": FakeTorino}
    need(name in classes, "local snapshot required")
    backend = classes[name]()
    pins = [digest((Path(backend.dirname) / filename).read_bytes())
            for filename in (backend.conf_filename, backend.props_filename)]
    need(backend.name == name and pins == prior.SNAPSHOTS[name], "snapshot identity")
    return backend, pins


def audit(qc: Any, native: Any, spec: g.Case, layout: tuple[int, ...], target: dict[int, Fraction]) -> None:
    """Check the actual wire trace, including every intermediate two-bit operation."""
    expected = [] if spec.readout is not None else [
        (a, b) for t, moves in enumerate(g.MOVES[:spec.stop], 1)
        for a, b in (*moves, *(((g.P3, g.ENV),) if spec.tag and t == 3 else ())) if a >= 0
    ]
    need(len(expected) == spec.pairs, "two-qubit specification")
    for obj, wires, depth, entangler in (
        (qc, tuple(range(6)), spec.logical, "cx"), (native, layout, spec.native, "cz")
    ):
        need(obj.num_clbits == 6 and obj.depth() == depth, f"{spec.name} depth or bits")
        measured: list[tuple[int, int]] = []
        edges = []
        barriers = 0
        last = None
        for inst in obj.data:
            op = inst.operation.name
            if op == "barrier":
                need(spec.readout is None and not measured and last not in (None, "barrier")
                     and {obj.find_bit(bit).index for bit in inst.qubits} == set(wires), "barrier rule")
                barriers += 1
                last = op
                continue
            if op == "measure" and not measured:
                need((spec.readout is not None and barriers == 0) or
                     (last == "barrier" and barriers == spec.logical - 1), "readout boundary")
            last = op
            q = tuple(obj.find_bit(bit).index for bit in inst.qubits)
            need(all(i in wires for i in q), "wire outside layout")
            if op == "measure":
                measured.append((q[0], obj.find_bit(inst.clbits[0]).index))
                continue
            need(not measured, "operation after measurement")
            if len(q) == 2:
                need(op == entangler, "unexpected entangler")
                edges.append(q)
            else:
                allowed = ("h", "x", "z") if entangler == "cx" else ("sx", "x", "rz")
                need(len(q) == 1 and op in allowed, "gate set")
        need(sorted(measured) == sorted(zip(wires, range(6), strict=True)), "measurement map")
        need(edges == [(wires[a], wires[b]) for a, b in expected], "ordered shift edges")
        need(distance(obj, target) <= 1e-9, "ideal probability audit")


def timing(backend: Any, circuits: list[Any], layout: tuple[int, ...]) -> dict[str, int]:
    need(len(circuits) == 9 and g.SHOTS == 8192, "batch size")
    delay = backend.default_rep_delay
    need(type(delay) in (int, float) and math.isfinite(delay) and delay > 0, "repetition delay")
    target = backend.target
    props = {k: dict(target[k]) for k in ("reset", "measure", "x", "sx", "rz", "cz")}

    def seconds(op: str, wires: tuple[int, ...]) -> float:
        value = props[op][wires].duration
        need(type(value) in (int, float) and math.isfinite(value) and value >= 0, "missing duration")
        return float(value)

    lengths = []
    for qc in circuits:
        total = delay + sum(seconds("reset", (q,)) for q in layout)
        for inst in qc.data:
            if inst.operation.name != "barrier":
                total += seconds(inst.operation.name, tuple(qc.find_bit(q).index for q in inst.qubits))
        lengths.append(total)
    baseline = 2_000_000 + 350 * len(circuits) * g.SHOTS
    serial = math.ceil(1e6 * (2 + g.SHOTS * sum(lengths)))
    estimate = max(serial, baseline)
    need(estimate <= g.LIMIT_US, "time estimate exceeds ceiling")
    return {"serial_us": serial, "baseline_us": baseline, "estimate_us": estimate,
            "limit_us": g.LIMIT_US, "used_us": 0}


def prepare(backend: Any) -> tuple[list[Any], list[Data]]:
    from qiskit import qasm3, transpile

    layout = FEZ if backend.name == DEVICE else g.LAYOUT[backend.name]
    if backend.name in (DEVICE, "fake_fez"):
        need(layout == g.LAYOUT["fake_fez"] == FEZ, "frozen Fez layout")
    circuits, rows = [], []
    for case in g.CASES:
        qc, weights, den, root = g.build(case)
        target = {z: Fraction(w, den) for z, w in enumerate(weights)}
        tc = transpile(qc, backend, initial_layout=list(layout), routing_method="none",
                       optimization_level=0, seed_transpiler=11)
        need(tuple(tc.layout.final_index_layout()) == layout, "compiled layout")
        audit(qc, tc, case, layout, target)
        texts = [qasm3.dumps(obj) for obj in (qc, tc)]
        rows.append({"case": case.name, "em_root": root, "weights": weights, "denominator": den,
                     "depth": [qc.depth(), tc.depth()], "cz": tc.count_ops().get("cz", 0),
                     "qasm3": texts, "sha256": [digest(s.encode()) for s in texts]})
        circuits.append(tc)
    need(rows[0]["qasm3"] == rows[2]["qasm3"] and rows[0]["em_root"] != rows[2]["em_root"],
         "noise control mismatch")
    if backend.name in (DEVICE, "fake_fez"):
        check_manifest(rows)
    return circuits, rows


def save(path: Path, packet: Data) -> None:
    data = encode(packet)
    with path.open("xb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    sync_directory(path.parent)
    need(path.read_bytes() == data, "packet readback")
