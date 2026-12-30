"""YC offline WE-AB-3 reconstruction. Only the contract, registration and pinned SDK.

Run with python -m impl.gauge_walk_hw3_ref OUTPUT.json. No live interface.
The quantum libraries are imported only for the circuit checks and local Aer.
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
from fractions import Fraction as Q
from importlib.metadata import version
from pathlib import Path
from typing import Any

Site = tuple[int, int]
G = tuple[int, int]  # real and imaginary parts
Links = dict[Site, tuple[int, int]]
Wave = dict[tuple[Site, int], G]
W, H = 12, 10
ZERO: G = (0, 0)
PLUS, MINUS = (7, 6), (6, 7)
SOURCE: dict[str, tuple[G, G]] = {
    "X": ((1, 0), ZERO),
    "Y": ((1, 0), (0, -1)),
    "K": ((1, 1), (0, -1)),
    "single": ((1, 0), (1, 0)),
}
PLAN = (
    ("X0", "X", 0),
    ("Xpi", "X", 2),
    ("single0", "single", 0),
    ("Outside", "X", 2),
    ("Y1", "Y", 1),
    ("Y3", "Y", 3),
    ("K0", "K", 0),
    ("K1", "K", 1),
    ("K2", "K", 2),
    ("K3", "K", 3),
    ("all0", "0", 0),
    ("all1", "1", 0),
)
N, GRID, ERROR = 3072, 10**9, Q("0.011474609375")
PINS = {
    "numpy": "2.3.5",
    "qiskit": "2.6.3",
    "qiskit-aer": "0.18.4",
    "qiskit-ibm-runtime": "0.53.0",
    "qiskit-qasm3-import": "0.6.0",
}
FILES = {
    "conf_fez.json": "74e356537d86a2d6ca057a954556e5d140f2aeeca6c447a71a5710af6d45093f",
    "props_fez.json": "7657d388bba0530c0c3cb7ebbb55d4f66c7cf5d21f81e55b4f97aaaf804b8693",
}
# Set from the first audited --compile. No sampling until pinned.
MANIFEST = "c56e9a4cfa84ce11f2638b92bb4056a5e7c94b8dc8535c22ad8e96a423cc57a8"


def require(ok: bool, what: str) -> None:
    if not ok:
        raise ValueError(what)


def sha(s: str) -> str:
    return hashlib.sha256(s.encode("ascii")).hexdigest()


def compact(x: Any) -> str:
    return json.dumps(x, separators=(",", ":"), allow_nan=False)


def phase(g: G, n: int) -> G:
    a, b = g
    return ((a, b), (-b, a), (-a, -b), (b, -a))[n % 4]


def mix(u: G, v: G) -> tuple[G, G]:
    a, b = u
    c, d = v
    return (a + c, b + d), (a - c, b - d)


def norm(g: G) -> int:
    return g[0] ** 2 + g[1] ** 2


def hop(p: Site, d: int) -> Site:
    x, y = p
    return ((x + 1) % W, y) if d == 0 else (x, (y + 1) % H)


def chi(p: Site) -> int:
    x, y = p
    return (x * y + 2 * x + y + 1) % 4


def lift(b: tuple[tuple[int, ...], ...]) -> Links:
    east = {(x, y): 0 for y in range(H) for x in range(W)}
    north = east.copy()
    for x in range(1, W):
        for y in range(H):
            north[x, y] = (north[x - 1, y] + b[y][x - 1]) % 4
    for y in range(1, H):
        east[W - 1, y] = (east[W - 1, y - 1] - north[W - 1, y - 1] - b[y - 1][W - 1]) % 4
    return {p: (east[p], north[p]) for p in east}


def curls(a: Links, b: tuple[tuple[int, ...], ...]) -> None:
    for p, (e, n) in a.items():
        require((e + a[hop(p, 0)][1] - a[hop(p, 1)][0] - n - b[p[1]][p[0]]) % 4 == 0, "curl")


def step(wave: Wave, a: Links, t: int) -> Wave:
    # W,S are invariant zeros under this schedule. Only send along occupied E,N channels.
    new: Wave = {}
    for p in {k[0] for k in wave}:
        e, n = wave.get((p, 0), ZERO), wave.get((p, 1), ZERO)
        if t in (1, 9):
            e, n = mix(e, n)
        if t == 5 and p in ((6, 2), (2, 6)):
            e, n = n, e
        for d, g in enumerate((e, n)):
            if g != ZERO:
                new[hop(p, d), d] = phase(g, a[p][d])
    return new


def walk(kind: str, f: int, outside: bool = False) -> dict[str, Any]:
    require(0 <= f < 4, "flux")
    u, v = SOURCE[kind]
    pos = 9 if outside else 4
    b = tuple(tuple(f * ((x == pos) - (x == 8)) if y == 4 else 0 for x in range(W)) for y in range(H))
    # Tick zero vacuum. This is our local frame hash, not a claim about the project's EM codec.
    z = ((0,) * W,) * H
    snapshot = sha(compact([W, H, 0, z, z, b]))
    a = lift(b)
    gauge = {p: ((e + chi(hop(p, 0)) - chi(p)) % 4, (n + chi(hop(p, 1)) - chi(p)) % 4) for p, (e, n) in a.items()}
    curls(a, b)
    curls(gauge, b)
    points = {PLUS, MINUS}
    sums: list[int] = []
    for d in (0, 1):
        p = (2, 2)
        points.add(p)
        s = 0
        for direction in [d] * 4 + [1 - d] * 4:
            s += a[p][direction]
            p = hop(p, direction)
            points.add(p)
        require(p == (6, 6), "meeting")
        sums.append(s % 4)
    for x, y in points:
        for i in (x - 1, x):
            for j in (y - 1, y):
                require(b[j][i] == z[j][i] == 0, "incident fields")
    flux = (sums[0] - sums[1]) % 4
    require(flux == (0 if outside else f), "oriented flux")
    wave: Wave = {((2, 2), 0): u, ((2, 2), 1): v}
    rotated = {k: phase(g, chi(k[0])) for k, g in wave.items()}
    weights = [norm(u) + norm(v)]
    for t in range(1, 10):
        wave = step(wave, a, t)
        rotated = step(rotated, gauge, t)
        require(rotated == {k: phase(g, chi(k[0])) for k, g in wave.items()}, "gauge")
        weights.append(sum(map(norm, wave.values())))
        require(weights[-1] == weights[0] << (1 + int(t == 9)), "weight")
    plus, minus = wave.get((PLUS, 0), ZERO), wave.get((MINUS, 1), ZERO)
    arm, other = mix(u, v)
    formula = mix(other, phase(arm, flux))
    require((plus, minus) == tuple(phase(g, sums[1]) for g in formula), "detectors")
    require(sha(compact([W, H, 0, z, z, b])) == snapshot, "frame changed")
    return dict(
        orientation=sums,
        F=flux,
        weights=weights,
        frame=snapshot,
        amplitudes=[plus, minus],
        numerators=[norm(plus), norm(minus)],
        denominator=weights[-1],
    )


def interval(k: int) -> tuple[int, int]:
    require(type(k) is int and 0 <= k <= N, "count")
    # Scale the radical first. Ceil it once to direct both divisions outwards.
    a, den = (8 * k + 49) * GRID, 8 * N + 98
    r2 = 49 * GRID**2 * (49 * N + 16 * k * (N - k))
    r = math.isqrt(r2 // N)
    r += int(r * r * N < r2)
    return (a - r) // den, -(-(a + r) // den)


def score(counts: dict[str, int], ideal: dict[str, Q]) -> dict[str, Any]:
    require(set(counts) == set(ideal) == {key for key, _, _ in PLAN}, "case set")
    bounds = {key: interval(k) for key, k in counts.items()}
    margins: dict[str, Q] = {}
    contrasts: dict[str, Q] = {}
    for key, (lo, hi) in bounds.items():
        margins[key + " low"] = Q(lo, GRID) - ideal[key] + Q(1, 10)
        margins[key + " high"] = ideal[key] + Q(1, 10) - Q(hi, GRID)
    for x, y, threshold in (
        ("X0", "Xpi", 80),
        ("Y1", "Y3", 80),
        ("K1", "K0", 5),
        ("K0", "K2", 20),
        ("K2", "K3", 5),
        ("K1", "K3", 50),
    ):
        delta = Q(bounds[x][0] - bounds[y][1], GRID)
        contrasts[x + "-" + y] = delta
        margins[x + "-" + y] = delta - Q(threshold, 100)
    margins["K0-K2 adjacent"] = contrasts["K0-K2"] - Q(5, 100)
    upper = Q(max(bounds[x][1] - bounds[y][0] for x, y in (("X0", "Outside"), ("Outside", "X0"))), GRID)
    contrasts["repeat"] = upper
    margins["repeat"] = Q(1, 10) - upper
    return dict(
        bounds=bounds,
        contrasts={k: str(v) for k, v in contrasts.items()},
        margins={k: str(v) for k, v in margins.items()},
        minimum=str(min(margins.values())),
        max_departure=str(max(abs(counts[k] - mean(p)) for k, p in ideal.items())),
        decision="PASS" if min(margins.values()) > 0 else "FAIL",
    )


def mean(p: Q) -> Q:
    return N * (ERROR + (1 - 2 * ERROR) * p)


def circuit(kind: str, flux: int) -> Any:
    from qiskit import QuantumCircuit

    qc = QuantumCircuit(1, 1)
    if kind in SOURCE:
        if kind == "single":
            qc.h(0)
        if kind == "Y":
            qc.h(0)
            qc.sdg(0)
        if kind == "K":
            qc.ry(2 * math.atan(1 / math.sqrt(2)), 0)
            qc.rz(-3 * math.pi / 4, 0)
        if kind != "X":
            qc.barrier()
        qc.h(0)
        qc.barrier()
        if flux:
            (qc.sdg, qc.z, qc.s)[flux - 1](0)
        qc.barrier()
        qc.x(0)
        qc.h(0)
    elif kind == "1":
        qc.x(0)
    else:
        require(kind == "0", "control")
    qc.measure(0, 0)
    return qc


def audit(qc: Any, ideal: Q) -> float:
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector

    active = QuantumCircuit(1)
    require(qc.num_clbits == 1 and qc.cregs[0].name == "c", "classical output")
    for i, inst in enumerate(qc.data):
        op = inst.operation
        require(len(inst.qubits) == 1 and qc.find_bit(inst.qubits[0]).index == 0, "other wire")
        if i == len(qc.data) - 1:
            require(op.name == "measure" and inst.clbits == (qc.clbits[0],), "measurement")
        elif op.name != "barrier":
            require(not inst.clbits and op.name != "measure", "intermediate measurement")
            active.append(op, [0])
    p = float(Statevector.from_instruction(active).probabilities()[0])
    require(abs(p - float(ideal)) <= 1e-9, "circuit probability")
    return p


def timing(qc: Any, backend: Any) -> dict[str, Any]:
    def ns(x: Any, virtual: bool = False) -> int:
        require(type(x) in (int, float) and math.isfinite(x), "missing duration")
        n = Q(str(x)) * GRID
        require(n.denominator == 1 and (n > 0 or (virtual and not n)), "timing")
        return int(n)

    delay = ns(backend.configuration().default_rep_delay)
    operations = ["reset"] + [it.operation.name for it in qc.data if it.operation.name != "barrier"]
    durations = [ns(backend.target[op][(0,)].duration, op == "rz") for op in operations]
    total = delay + sum(durations)
    require(total <= 400_000, "shot bound")
    return dict(depth=qc.depth(), layers=len(qc.data), ops=operations, ns=durations, rep_ns=delay, total_ns=total)


def reference(backend: Any) -> tuple[dict[str, Any], list[Any], dict[str, Q]]:
    from qiskit import qasm3, transpile

    compiled: list[Any] = []
    cases: dict[str, Any] = {}
    manifest: list[list[str | int]] = []
    ideals: dict[str, Q] = {}
    for key, kind, f in PLAN:
        model = walk(kind, f, key == "Outside") if kind in SOURCE else None
        p = Q(model["numerators"][0], model["denominator"]) if model else Q(int(kind == "0"))
        ideals[key] = p
        qc = circuit(kind, model["F"] if model else 0)
        native = transpile(
            qc, backend, initial_layout=[0], routing_method="none", optimization_level=0, seed_transpiler=11
        )
        exported: dict[str, Any] = {}
        for stage, circ in (("logical", qc), ("native", native)):
            s = qasm3.dumps(circ)
            require(s.endswith("\n") and "\r" not in s, "LF")
            exported[stage] = dict(
                qasm=s, sha256=sha(s), depth=circ.depth(), p=audit(circ, p), imported_p=audit(qasm3.loads(s), p)
            )
        manifest.append([key, exported["logical"]["sha256"], exported["native"]["sha256"], N])
        compiled.append(native)
        cases[key] = dict(
            kind=kind,
            f=f,
            model=model,
            probabilities=[str(p), str(1 - p)],
            ideal_zeros=int(N * p),
            mean_zeros=str(mean(p)),
            timing=timing(native, backend),
            **exported,
        )
    for stage in ("logical", "native"):
        require(cases["Outside"][stage] == cases["X0"][stage], "repeat exports")
    require(cases["Outside"]["model"]["frame"] != cases["X0"]["model"]["frame"], "displaced flux")
    shots = N * len(compiled)
    serial = sum(row["timing"]["total_ns"] for row in cases.values()) * N
    bound = 4 * GRID + shots * 400000
    return (
        dict(
            pins=PINS,
            snapshots=FILES,
            manifest=manifest,
            sha256=sha(compact(manifest)),
            shots=shots,
            baseline_ns=2 * GRID + shots * 350000,
            bound_ns=bound,
            serial_ns=serial,
            cases=cases,
        ),
        compiled,
        ideals,
    )


def simulate(backend: Any, circuits: list[Any], ideals: dict[str, Q]) -> dict[str, Any]:
    from qiskit_aer import AerSimulator

    results: dict[str, Any] = {}
    for name in ("noisy", "ideal"):
        machine = AerSimulator.from_backend(backend) if name == "noisy" else AerSimulator()
        job = machine.run(
            circuits, shots=N, seed_simulator=20261230, method="density_matrix", memory=True, max_parallel_threads=1
        )
        answer = job.result()
        require(answer.success and len(answer.results) == len(PLAN), "batch")
        words: dict[str, str] = {}
        counts: dict[str, int] = {}
        for i, (key, _, _) in enumerate(PLAN):
            row = answer.get_memory(i)
            require(len(row) == N and set(row) <= {"0", "1"}, "memory")
            words[key] = "".join(row)
            counts[key] = row.count("0")
            require(counts[key] == answer.get_counts(i).get("0", 0), "histogram")
        results[name] = dict(
            words=words, zeros=counts, ones={k: N - v for k, v in counts.items()}, **score(counts, ideals)
        )
    return results


def main(target: Path, compile_only: bool) -> None:
    from importlib.util import find_spec

    require(sys.version_info[:2] == (3, 12) and sys.implementation.name == "cpython", "Python")
    require(all(version(pkg) == v for pkg, v in PINS.items()), "SDK")
    spec = find_spec("qiskit_ibm_runtime")
    if not spec or not spec.origin:
        raise ImportError("offline provider")
    root = Path(spec.origin).parent / "fake_provider/backends/fez"
    for name, digest in FILES.items():
        require(hashlib.sha256((root / name).read_bytes()).hexdigest() == digest, name)
    from qiskit_ibm_runtime.fake_provider import FakeFez

    fake = FakeFez()
    require(Q(str(fake.target["measure"][(0,)].error)) == ERROR, "readout")
    data, native, ideal = reference(fake)
    print("manifest", data["sha256"], "shots", data["shots"], "ceiling ns", data["bound_ns"], flush=True)
    for key, c in data["cases"].items():
        t = c["timing"]
        print(key, *c["probabilities"], c["mean_zeros"], t["depth"], t["layers"], t["total_ns"])
    if not compile_only:
        require(data["sha256"] == MANIFEST, "unwitnessed exports")
        data["batches"] = simulate(fake, native, ideal)
        for name, batch in data["batches"].items():
            print(name, batch["decision"], batch["zeros"], batch["minimum"])
    with target.open("x", encoding="ascii", newline="\n") as out:
        out.write(compact(data) + "\n")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3) or (len(sys.argv) == 3 and sys.argv[2] != "--compile"):
        raise SystemExit("usage: python -m impl.gauge_walk_hw3_ref OUTPUT.json [--compile]")
    main(Path(sys.argv[1]), len(sys.argv) == 3)
