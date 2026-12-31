"""Independent WE-AB-4 reference. No project imports, packet reader or live path.

The integer seam walk, histogram tests and Wilson inversion use only Python.
Quantum SDK imports are local to optional offline replication routines.
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction as F
from importlib.metadata import distribution, version
from typing import Any

N = 3072
CASES = tuple(f"k{k}{suffix}" for k in range(2, 7) for suffix in "zp") + ("all0", "all1")
EVENT = dict(zip(CASES, (0, 0, 5, 5, 2, 2, 5, 5, 0, 0, 0, 7), strict=True))
LAYOUT = (2, 3, 4)
MANIFEST = "89f5bd267fc212a55bd887867e52d4ee2bf680253990caa9cd35c26858ece270"
PINS = {
    "numpy": "2.3.5",
    "qiskit": "2.6.3",
    "qiskit-aer": "0.18.4",
    "qiskit-ibm-runtime": "0.53.0",
    "qiskit-qasm3-import": "0.6.0",
}
SNAPSHOTS = {
    "fez": (
        "74e356537d86a2d6ca057a954556e5d140f2aeeca6c447a71a5710af6d45093f",
        "7657d388bba0530c0c3cb7ebbb55d4f66c7cf5d21f81e55b4f97aaaf804b8693",
    ),
    "kingston": (
        "9947a3cf6902267afae47341b101029945d731b342ca88a1411c9ad11bfe8361",
        "0ab157926fb5002a58ef1f5a240ffbe1adaf7facbebfb0f184f86d289785efa5",
    ),
}
Histogram = tuple[int, ...]
Interval = tuple[F, F]
Row = tuple[str, str, str, int]


def parameters(case: str) -> tuple[int, bool]:
    if case not in CASES:
        raise ValueError(case)
    return (int(case[1]), case.endswith("p")) if case.startswith("k") else (0, False)


def amplitudes(steps: int, pi: bool, source: int = 0) -> tuple[int, ...]:
    """Unnormalized real amplitudes in the seam gauge, ordered by cab.

    Pull the two incoming coin components from the preceding or following
    vertex. An edge wrapping through 3--0 has sign -1 at pi in either
    direction. Endpoint rephasing to the circuit gauge preserves all weights.
    """
    if not 0 <= source < 8 or steps < 0:
        raise ValueError("basis or depth")
    state = tuple(int(w == source) for w in range(8))
    for _ in range(steps):
        out: list[int] = []
        for word in range(8):
            coin, site = divmod(word, 4)
            previous = site + (1 if coin else -1)
            sign = -1 if pi and previous not in range(4) else 1
            j = previous % 4
            out.append(sign * (state[j] + (-1 if coin else 1) * state[j + 4]))
        state = tuple(out)
    if sum(a * a for a in state) != 2**steps:
        raise ArithmeticError("lost weight")
    return state


def ideal(case: str) -> tuple[F, ...]:
    k, pi = parameters(case)
    return tuple(F(a * a, 2**k) for a in amplitudes(k, pi, 7 if case == "all1" else 0))


def histogram(words: str) -> Histogram:
    """Each character is one three-bit measurement, retaining leading zeros."""
    if type(words) is not str or len(words) != N or set(words) - set("01234567"):
        raise ValueError("incomplete or malformed memory")
    return tuple(words.count(str(w)) for w in range(8))


def wilson(hits: int, trials: int = N) -> Interval:
    """Invert the score inequality directly on the integer billionths grid."""
    if type(hits) is not int or type(trials) is not int or not 0 <= hits <= trials or not trials:
        raise ValueError("invalid binomial sample")
    scale = 10**9

    def lower(count: int) -> F:
        # On [0,count/n] the exterior (including equality) is a prefix.
        lo, hi = 0, count * scale // trials + 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if 4 * (count * scale - trials * mid) ** 2 >= 49 * trials * mid * (scale - mid):
                lo = mid
            else:
                hi = mid
        return F(lo, scale)

    return lower(hits), 1 - lower(trials - hits)


@dataclass(frozen=True)
class Fit:
    mixing: F
    rate: F
    tv: F


def _tv(row: Sequence[int], template: Sequence[F]) -> F:
    return sum((abs(F(count, N) - p) for count, p in zip(row, template, strict=True)), F(0)) / 2


def _fit(row: Sequence[int], event: int, support: set[int]) -> Fit:
    size = len(support)
    outside = N - sum(row[i] for i in support)
    mixing = min(F(1), F(8 * outside, (8 - size) * N))
    model = tuple(mixing / 8 + (1 - mixing) * int(w in support) / size for w in range(8))
    return Fit(mixing, model[event], _tv(row, model))


@dataclass(frozen=True)
class Score:
    events: dict[str, Interval]
    leakage: dict[str, Interval]
    tv: dict[str, F]
    fits: dict[tuple[str, str], Fit]
    slack: dict[str, F]
    one_bit: int
    errors: int

    @property
    def passed(self) -> bool:
        return min(self.slack.values()) > 0

    @property
    def diagnostic(self) -> Interval | None:
        return wilson(self.one_bit, self.errors) if self.errors else None


def score(counts: Mapping[str, Sequence[int]]) -> Score:
    """Assess one batch. Reject malformed input before interpreting a result."""
    if set(counts) != set(CASES):
        raise ValueError("case inventory")
    events: dict[str, Interval] = {}
    leakage: dict[str, Interval] = {}
    tv: dict[str, F] = {}
    fits: dict[tuple[str, str], Fit] = {}
    slack: dict[str, F] = {}
    errors = one_bit = 0
    for case in CASES:
        row = counts[case]
        if len(row) != 8 or any(type(x) is not int or x < 0 for x in row) or sum(row) != N:
            raise ValueError(f"invalid histogram: {case}")
        k, pi = parameters(case)
        target = ideal(case)
        word = EVENT[case]
        lo, hi = events[case] = wilson(row[word])
        slack[case + ".low"] = lo - target[word] + F(1, 5)
        slack[case + ".high"] = target[word] + F(1, 5) - hi
        tv[case] = _tv(row, target)
        slack[case + ".tv"] = F(9, 50) - tv[case]
        fits[case, "same"] = _fit(row, word, {i for i, p in enumerate(target) if p})
        if k:
            reachable = {i for i in range(8) if i % 2 == k % 2}
            wrong = sum(row[i] for i in range(8) if i not in reachable)
            leakage[case] = wilson(wrong)
            slack[case + ".parity"] = F(3, 25) - leakage[case][1]
            fits[case, "dephased"] = _fit(row, word, reachable)
            if pi:
                zero = ideal(f"k{k}z")
                fits[case, "zero"] = _fit(row, word, {i for i, p in enumerate(zero) if p})
        if case in ("k4z", "k6p"):
            errors += N - row[word]
            one_bit += sum(row[word ^ bit] for bit in (1, 2, 4))
            slack[case + ".bright"] = lo - F(3, 4)
            slack[case + ".family"] = lo - F(1, 4) - F(1, 2)
    for high, low in (("k3z", "k3p"), ("k4z", "k4p"), ("k5z", "k5p"), ("k6p", "k6z")):
        gap = events[high][0] - events[low][1]
        primary = high in ("k4z", "k6p")
        slack[high + ".gap"] = gap - (F(9, 20) if primary else F(1, 4))
        if primary:
            slack[high + ".rival"] = gap - F(1, 8)
    slack["null2"] = F(3, 25) - max(
        events["k2z"][1] - events["k2p"][0], events["k2p"][1] - events["k2z"][0]
    )
    slack["zero6"] = events["k6p"][0] - F(1, 4) - F(1, 2)
    slack["mixture4"] = F(3, 4) - events["k4p"][1] - F(7, 4) * leakage["k4p"][1]
    return Score(events, leakage, tv, fits, slack, one_bit, errors)


def logical(case: str) -> Any:
    from qiskit import QuantumCircuit

    k, pi = parameters(case)
    circuit = QuantumCircuit(3, 3)
    if case == "all1":
        circuit.x(range(3))
    for _ in range(k):
        circuit.h(2)
        if pi:
            circuit.s(0)
            circuit.sdg(2)
        circuit.cx(0, 1)
        circuit.cx(2, 1)
        circuit.x(0)
        circuit.barrier()
    circuit.measure(range(3), range(3))
    return circuit


def check_pins() -> None:
    if sys.implementation.name != "cpython" or sys.version_info[:2] != (3, 12):
        raise RuntimeError("requires CPython 3.12")
    for package, pin in PINS.items():
        if version(package) != pin:
            raise RuntimeError(package)


def _snapshot(device: str) -> tuple[dict[str, Any], dict[str, Any]]:
    expected = SNAPSHOTS[device]
    root = distribution("qiskit-ibm-runtime").locate_file(
        f"qiskit_ibm_runtime/fake_provider/backends/{device}"
    )
    data: list[dict[str, Any]] = []
    for stem, digest in zip(("conf", "props"), expected, strict=True):
        raw = (root / f"{stem}_{device}.json").read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("snapshot changed")
        data.append(json.loads(raw, parse_float=F))
    return data[0], data[1]


def compile_batch(device: str) -> tuple[Any, list[Any], list[Any]]:
    from qiskit import transpile
    from qiskit_ibm_runtime.fake_provider import FakeFez, FakeKingston

    check_pins()
    _snapshot(device)
    backend = {"fez": FakeFez, "kingston": FakeKingston}[device]()
    circuits = [logical(case) for case in CASES]
    native = transpile(
        circuits, backend=backend, optimization_level=0, initial_layout=list(LAYOUT),
        routing_method="none", seed_transpiler=11, num_processes=1,
    )
    return backend, circuits, native


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def manifest(logical_qasm: Sequence[str], native_qasm: Sequence[str]) -> tuple[list[Row], str]:
    rows = [(name, sha(a), sha(b), N) for name, a, b in zip(CASES, logical_qasm, native_qasm, strict=True)]
    return rows, sha(json.dumps(rows, separators=(",", ":")))


def sample(native: Sequence[Any], backend: Any = None) -> tuple[str, ...]:
    """The caller must audit and pin both manifests before invoking Aer."""
    from qiskit_aer import AerSimulator

    engine = AerSimulator() if backend is None else AerSimulator.from_backend(backend)
    result = engine.run(
        list(native), method="density_matrix", memory=True, shots=N,
        max_parallel_threads=1, seed_simulator=20261230,
    ).result()
    batches: list[str] = []
    if not result.success or len(result.results) != len(CASES):
        raise RuntimeError("incomplete simulation")
    for i in range(len(CASES)):
        bits = result.get_memory(i)
        if len(bits) != N or any(len(b) != 3 or set(b) - {"0", "1"} for b in bits):
            raise ValueError("expected cab")
        packed = "".join(str(int(b, 2)) for b in bits)
        if histogram(packed) != tuple(result.get_counts(i).get(f"{w:03b}", 0) for w in range(8)):
            raise ValueError("memory disagrees with counts")
        batches.append(packed)
    return tuple(batches)


def project(circuit: Any, wires: tuple[int, int, int]) -> Any:
    """Compress idle wires only after checking the literal final readout."""
    from qiskit import QuantumCircuit

    reduced = QuantumCircuit(3)
    readout: list[tuple[int, int]] = []
    for op in circuit.data:
        indices = [wires.index(circuit.find_bit(q).index) for q in op.qubits]
        if op.operation.name == "measure":
            readout.append((indices[0], circuit.find_bit(op.clbits[0]).index))
        elif readout or op.clbits:
            raise ValueError("unexpected classical use")
        elif op.operation.name != "barrier":
            reduced.append(op.operation, indices)
    if circuit.num_clbits != 3 or readout != [(0, 0), (1, 1), (2, 2)]:
        raise ValueError("readout order")
    return reduced


def serial_ps(device: str, native: Sequence[Any]) -> tuple[int, ...]:
    """Direct wheel-JSON accounting per shot. No Target duration calls."""
    config, props = _snapshot(device)
    delay = F(config["default_rep_delay"]) * 10**6  # microseconds to ps
    if delay <= 0 or len(native) != len(CASES):
        raise ValueError("delay or batch")

    def picoseconds(params: list[dict[str, Any]], name: str) -> F:
        item, = [p for p in params if p["name"] == name]
        return F(item["value"]) * {"ns": 1000, "us": 10**6, "s": 10**12}[item["unit"]]

    durations: dict[tuple[str, tuple[int, ...]], F] = {}
    for gate in props["gates"]:
        sites = tuple(gate["qubits"])
        if set(sites) <= set(LAYOUT) and gate["gate"] in {"reset", "x", "rz", "sx", "cz"}:
            durations[gate["gate"], sites] = picoseconds(gate["parameters"], "gate_length")
    for q in LAYOUT:
        durations["measure", (q,)] = picoseconds(props["qubits"][q], "readout_length")
    if any(t < 0 or (t == 0 and name != "rz") for (name, _), t in durations.items()):
        raise ValueError("invalid duration")
    base = delay + sum((durations["reset", (q,)] for q in LAYOUT), F(0))
    times: list[int] = []
    for circuit in native:
        total = base
        project(circuit, LAYOUT)
        for op in circuit.data:
            if op.operation.name != "barrier":
                idx = tuple(circuit.find_bit(q).index for q in op.qubits)
                total += durations[op.operation.name, idx]
        times.append(math.ceil(total))
    return tuple(times)


def estimates(times: Sequence[int]) -> dict[str, F]:
    if len(times) != len(CASES) or any(type(t) is not int or t <= 0 for t in times):
        raise ValueError("invalid shot times")
    executions = N * len(CASES)
    return {
        "quick": 2 + F(350 * executions, 10**6),
        "serial": 2 + F(N * sum(times), 10**12),
        "stress": 4 + F(executions * max(times), 10**12),
        "envelope": 4 + F(400 * executions, 10**6),
    }
