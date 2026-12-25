"""Shared helpers for the registered four-site Schwinger runs: circuit preparation, the hardware audit,
record construction and atomic state saving. Used by experiments/schwinger_run.py (hardware) and
experiments/schwinger_noise_run.py (classical control). Only circuit work imports Qiskit."""

from __future__ import annotations

import json
import math
import os
import sys
import tempfile
from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING, Any

from simtheory.quantum import record as R
from simtheory.quantum import schwinger_v1 as V

if TYPE_CHECKING:
    from qiskit import QuantumCircuit


def ideal_distribution(tc: QuantumCircuit) -> dict[int, float]:
    """Noiseless outcome distribution of a measured circuit, by classical bit, using only the qubits it touches."""
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector

    skip = ("barrier", "delay")
    active = sorted({tc.find_bit(q).index for inst in tc.data for q in inst.qubits if inst.operation.name not in skip})
    pos = {q: i for i, q in enumerate(active)}
    small = QuantumCircuit(len(active))
    measured: dict[int, int] = {}                       # classical bit -> position in the small circuit
    for inst in tc.data:
        name = inst.operation.name
        if name in skip:
            continue
        qs = [pos[tc.find_bit(q).index] for q in inst.qubits]
        if name == "measure":
            measured[tc.find_bit(inst.clbits[0]).index] = qs[0]
        elif any(q in measured.values() for q in qs):
            raise ValueError("gate after a measurement: not a circuit this audit understands")
        else:
            small.append(inst.operation, qs)
    probs = Statevector.from_instruction(small).probabilities()
    out: dict[int, float] = {}
    for idx, p in enumerate(probs):
        z = sum(((idx >> q) & 1) << c for c, q in measured.items())
        out[z] = out.get(z, 0.0) + float(p)
    return out


def distance(tc: QuantumCircuit, target: dict[int, Any]) -> float:
    """Largest difference between a circuit's noiseless output and a target distribution."""
    got = ideal_distribution(tc)
    worst = max(abs(got.get(z, 0.0) - float(target.get(z, 0))) for z in set(got) | set(target))
    return worst if math.isfinite(worst) else math.inf


def audit(tc: QuantumCircuit, tick: int, prereg: dict[str, Any]) -> float:
    return distance(tc, V.targets(tick, prereg)[0])


def hardware_audit(records: list[dict[str, Any]], prereg: dict[str, Any]) -> list[str]:
    """Simulate every stored circuit again. Returns problems (empty = every circuit is what the record says).

    Fails closed: a text that does not parse, an output that is not finite, or a difference above 1e-9 is a
    problem. Checked per record: the stored logical text and the stored transpiled text both give the
    contract's distribution for that tick; the two readout circuits give all zeros and all ones.
    """
    from qiskit import qasm3

    limit, problems = float(V.AUDIT_LIMIT), []
    sites = prereg["sites"]
    for r in records:
        tag = f"tick {r.get('ticks')}"
        try:
            q = V.targets(r["ticks"], prereg)[0]
            checks: list[tuple[str, Any, Any]] = [("logical circuit", r["circuit"]["logical_qasm3"], q),
                      ("transpiled circuit", r["circuit"]["transpiled_qasm3"], q),
                      ("all-0 readout circuit", r["readout"]["all0_qasm3"], {0: 1}),
                      ("all-1 readout circuit", r["readout"]["all1_qasm3"], {(1 << sites) - 1: 1})]
        except (KeyError, TypeError) as exc:
            problems.append(f"{tag}: record incomplete ({exc!r})")
            continue
        for what, text, target in checks:
            try:
                worst = distance(qasm3.loads(text), target)
            except Exception as exc:  # noqa: BLE001 - anything that stops the audit is a failed audit
                problems.append(f"{tag}: {what} could not be audited ({type(exc).__name__})")
                continue
            if not worst <= limit:
                problems.append(f"{tag}: {what} differs from what the record says by {worst:.2e}")
    return problems


def prepare(backend: Any, prereg: dict[str, Any]) -> tuple[list[QuantumCircuit], list[dict[str, Any]], dict[str, Any]]:
    """Transpile and audit. Returns the 18 circuits in manifest order, per-tick record blocks, and the manifest."""
    from qiskit import QuantumCircuit, qasm3, transpile

    from simtheory.quantum import schwinger_circuit as sc

    comp, params, sites = prereg["compile"], V.params_of(prereg), prereg["sites"]
    science, readout, blocks = [], [], []
    for t in prereg["ticks"]:
        logical = sc.circuit_from_gates(V.logical_gates(t, prereg), params.sites, params.triple)
        tc = transpile(logical, backend, optimization_level=comp["optimization_level"],
                       seed_transpiler=comp["seed_transpiler"])
        worst = audit(tc, t, prereg)
        if not worst <= float(V.AUDIT_LIMIT):
            sys.exit(f"tick {t}: the transpiled circuit differs from the contract by {worst:.2e}; nothing was submitted")
        lq, tq = qasm3.dumps(logical), qasm3.dumps(tc)
        phys = V.measure_map(tq, sites)                 # from the measurement instructions actually emitted
        if phys is None:
            sys.exit(f"tick {t}: cannot read the measured qubits from the transpiled circuit; nothing was submitted")
        ro: dict[str, Any] = {"physical_qubits": phys}
        for fill in (0, 1):
            qc = QuantumCircuit(sites, sites, name=f"readout_{fill}")
            if fill:
                qc.x(range(sites))
            qc.measure(range(sites), range(sites))
            rc = transpile(qc, backend, initial_layout=phys, optimization_level=0)
            text = qasm3.dumps(rc)
            if V.measure_map(text, sites) != phys or not distance(rc, {((1 << sites) - 1) * fill: 1}) <= float(V.AUDIT_LIMIT):
                sys.exit(f"tick {t}: readout circuit {fill} is not on the science circuit's qubits; nothing was submitted")
            readout.append(rc)
            ro[f"all{fill}_qasm3"], ro[f"all{fill}_qasm3_blake2b"] = text, R.blake(text.encode())
        science.append(tc)
        blocks.append({"tick": t, "readout": ro, "circuit": {
            "logical_qasm3": lq, "logical_qasm3_blake2b": R.blake(lq.encode()),
            "transpiled_qasm3": tq, "transpiled_qasm3_blake2b": R.blake(tq.encode()),
            "two_qubit_gates": sum(v for k, v in tc.count_ops().items() if k in ("cz", "ecr", "cx")),
            "depth": tc.depth(), "physical_qubits": phys,
            "seed_transpiler": comp["seed_transpiler"], "optimization_level": comp["optimization_level"],
            "audit_max_abs_diff": R.frac(Fraction(worst).limit_denominator(10 ** 15))}})
    entries = [["science", b["tick"], b["circuit"]["transpiled_qasm3_blake2b"], b["circuit"]["physical_qubits"]]
               for b in blocks]
    for b in blocks:
        for kind in ("all0", "all1"):
            entries.append([kind, b["tick"], b["readout"][f"{kind}_qasm3_blake2b"], b["readout"]["physical_qubits"]])
    return science + readout, blocks, V.manifest(prereg, backend.name, entries)


def records_from(blocks: list[dict[str, Any]], counts: list[dict[str, int]], backend: dict[str, Any],
                 software: dict[str, str], prereg: dict[str, Any]) -> list[dict[str, Any]]:
    n = len(blocks)
    records: list[dict[str, Any]] = []
    parent = None
    for i, b in enumerate(blocks):
        ro = dict(b["readout"], all0=dict(sorted(counts[n + 2 * i].items())), all1=dict(sorted(counts[n + 2 * i + 1].items())))
        rec = V.build(b["tick"], counts[i], backend, b["circuit"], ro, parent, prereg, software)
        records.append(rec)
        parent = rec["record_hash"]
    return records


def sync_directory(directory: Path) -> None:
    """On POSIX, make a rename durable before the next irreversible action."""
    if os.name == "posix":
        fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


def save_state(path: str, state: dict[str, Any]) -> None:
    directory = Path(path).parent
    fd, tmp = tempfile.mkstemp(dir=directory)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(state, f, sort_keys=True)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
        sync_directory(directory)
    finally:
        Path(tmp).unlink(missing_ok=True)
