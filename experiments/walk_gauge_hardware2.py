"""WE-AB-2 local rehearsal and deterministic replay. No live provider path."""

from __future__ import annotations

import argparse
import math
import os
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

from simtheory.quantum import gauge_packet as prior
from simtheory.quantum import gauge_walk_hw2 as g
from simtheory.quantum.ibm_readonly import digest, encode, need, parse
from simtheory.quantum.schwinger_hw import distance

Data = dict[str, Any]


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
        measured = []
        edges = []
        for inst in obj.data:
            op = inst.operation.name
            if op == "barrier":
                continue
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
    need(math.isfinite(delay) and delay > 0, "repetition delay")
    target = backend.target
    props = {k: dict(target[k]) for k in ("reset", "measure", "x", "sx", "rz", "cz")}

    def seconds(op: str, wires: tuple[int, ...]) -> float:
        value = props[op][wires].duration
        need(value is not None and math.isfinite(value) and value >= 0, "missing duration")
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

    layout = g.LAYOUT[backend.name]
    circuits, rows = [], []
    for case in g.CASES:
        qc, weights, den, root = g.build(case)
        target = {z: Fraction(w, den) for z, w in enumerate(weights)}
        tc = transpile(qc, backend, initial_layout=list(layout), routing_method="none",
                       optimization_level=0, seed_transpiler=11)
        audit(qc, tc, case, layout, target)
        texts = [qasm3.dumps(obj) for obj in (qc, tc)]
        rows.append({"case": case.name, "em_root": root, "weights": weights, "denominator": den,
                     "depth": [qc.depth(), tc.depth()], "cz": tc.count_ops().get("cz", 0),
                     "qasm3": texts, "sha256": [digest(s.encode()) for s in texts]})
        circuits.append(tc)
    need(rows[0]["qasm3"] == rows[2]["qasm3"] and rows[0]["em_root"] != rows[2]["em_root"],
         "noise control mismatch")
    return circuits, rows


def rehearse(name: str) -> Data:
    """Rebuild from trusted code only. Never execute text or options supplied by a packet."""
    g.registration()
    sw = prior.software()
    backend, pins = device(name)
    from qiskit_aer import AerSimulator

    circuits, rows = prepare(backend)
    budget = timing(backend, circuits, g.LAYOUT[name])
    sim = AerSimulator.from_backend(backend, seed_simulator=g.SEED, max_parallel_threads=1)
    result = sim.run(circuits, shots=g.SHOTS, memory=True).result()
    need(result.success and len(result.results) == len(rows), "Aer batch")
    for i, row in enumerate(rows):
        bits = result.get_memory(i)
        need(len(bits) == g.SHOTS and all(len(b) == 6 for b in bits), "shot width")
        memory = "".join(bits)
        counts = g.histogram(memory)
        need({k: n for k, n in counts.items() if n} == result.get_counts(i), "Aer histogram")
        row.update(memory=memory, counts=counts)
    score = g.decision(name, [row["counts"] for row in rows])
    body = {"schema": "WE-AB-2/local/1", "registration": g.REG, "backend": name,
            "snapshot_sha256": pins, "software": sw, "layout": list(g.LAYOUT[name]),
            "seed_simulator": g.SEED, "seed_transpiler": 11, "optimization_level": 0,
            "routing": "none", "shots": g.SHOTS, "timing": budget, "circuits": rows, "score": score}
    return {"body": body, "sha256": digest(encode(body))}


def save(path: Path, packet: Data) -> None:
    data = encode(packet)
    with path.open("xb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    need(path.read_bytes() == data, "packet readback")


def verify(path: Path) -> Data:
    """Byte replay, including seeded shot order. No trust in self-reported scores or hashes."""
    with path.open("rb") as handle:
        data = handle.read(2_000_001)
    need(len(data) <= 2_000_000, "oversize packet")
    packet = parse(data)
    body = packet["body"]
    need(encode(packet) == data and digest(encode(body)) == packet["sha256"], "packet digest or encoding")
    need(body["registration"] == g.REG and body["schema"] == "WE-AB-2/local/1", "packet type")
    name = body["backend"]
    need(name in g.LAYOUT, "snapshot only")
    need(encode(rehearse(name)) == data, "seeded replay differs")
    return packet


def report(packet: Data) -> bool:
    body = packet["body"]
    score, timing_row = body["score"], body["timing"]
    print(body["backend"], "layout", *body["layout"], "packet_sha256", digest(encode(packet)))
    print("  us serial", timing_row["serial_us"], "planned", timing_row["estimate_us"],
          "ceiling", timing_row["limit_us"], "QPU used 0")
    offset = 0
    for row in body["circuits"]:
        size = 2 if offset < 10 else 1
        span = slice(offset, offset + size)
        print(f"  {row['case']:7} depth={row['depth'][0]}/{row['depth'][1]} CZ={row['cz']}",
              "observed", *score["events"][span], "forecast", *score["forecast"][span])
        offset += size
    print("  max absolute forecast error", score["max_abs_error"], "shots")
    print(" ", *(f"{key}={float(Fraction(score[key])):.6f}" for key in ("C", "N", "T", "guarded_gap", "guarded_mid")))
    print("  slack", *(f"{k}={float(Fraction(v)):.6f}" for k, v in sorted(score["slack"].items())))
    print("  local", score["verdict"])
    return score["verdict"] == "PASS"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--dry-run", type=Path, metavar="NEW_DIR", help="all three local noise models")
    action.add_argument("--backend", choices=tuple(g.LAYOUT), help="one local snapshot")
    action.add_argument("--verify", "--check", type=Path, metavar="FILE", help="fresh offline seeded replay")
    parser.add_argument("--out", type=Path, metavar="NEW_JSON")
    args = parser.parse_args(argv)
    if (args.backend is None) != (args.out is None):
        parser.error("--out is required with --backend only")
    try:
        g.registration()
        print("WE-AB-2 DRAFT | local Aer only | registration", g.REG)
        print("9 x 8192 | simulator seed 2026 | transpiler seed 11 | no hardware verdict")
        if args.verify is not None:
            return 0 if report(verify(args.verify)) else 1
        if args.backend is not None:
            packet = rehearse(args.backend)
            save(args.out, packet)
            return 0 if report(packet) else 1
        args.dry_run.mkdir(parents=True, exist_ok=False)
        outcomes = {}
        for name in g.LAYOUT:
            packet = rehearse(name)
            save(args.dry_run / (name + ".json"), packet)
            outcomes[name] = report(packet)
        print("all-device forecast", "MATCH" if all(outcomes.values()) else "MISMATCH")
        return 0 if outcomes["fake_fez"] else 1
    except Exception as exc:
        print(f"INVALID {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
