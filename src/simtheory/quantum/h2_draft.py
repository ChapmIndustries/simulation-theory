"""Offline QuantumH2. Retain SD and use --tc for the registered two-qubit forecast."""

from __future__ import annotations

import hashlib
from collections import Counter
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from functools import lru_cache
from importlib.metadata import version
from math import cos, exp, fsum, hypot, isfinite, lgamma, log, log1p, sin, sqrt
from pathlib import Path
from typing import TYPE_CHECKING, Any

import numpy as np

from simtheory.quantum.h2_curve import EH_EV, GRID, SpinParity, atom_energy, hamiltonian, spin_parity

if TYPE_CHECKING:
    from qiskit import QuantumCircuit
    from qiskit.transpiler import Target

SHOTS = 1536
VISIBILITY = 0.996 * (1 - 2 * 0.0125)
BASES = ("Z", "X")


@dataclass(frozen=True)
class Setting:
    name: str
    r_a: float
    basis: str
    theta: float


def settings() -> tuple[Setting, ...]:
    return tuple(Setting(f"h2_{idx:02d}_{axis}", r, axis, hamiltonian(r).angle())
                 for idx, r in enumerate(GRID) for axis in BASES)


def circuits() -> list[QuantumCircuit]:
    """One classical register c. The shot count belongs to each circuit separately."""
    from qiskit import QuantumCircuit

    jobs: list[QuantumCircuit] = []
    for s in settings():
        qc = QuantumCircuit(1, 1, name=s.name)
        qc.ry(s.theta, 0)
        if s.basis == "X":
            qc.h(0)
        qc.measure(0, 0)
        jobs.append(qc)
    return jobs


def compile_offline(target: Target, physical: int) -> list[QuantumCircuit]:
    """Use only a supplied local target. A synthetic target never qualifies a machine."""
    from qiskit import transpile

    if type(physical) is not int or not 0 <= physical < target.num_qubits:
        raise ValueError("invalid physical qubit")
    compiled = transpile(circuits(), target=target, initial_layout=[physical],
                         optimization_level=0, seed_transpiler=29, num_processes=1)
    for spec, qc in zip(settings(), compiled, strict=True):
        if qc.name != spec.name or qc.num_clbits != 1 or qc.count_ops().get("measure") != 1:
            raise ValueError("unexpected circuit identity or measurement")
        if qc.data[-1].operation.name != "measure":
            raise ValueError("expected terminal measurement")
        for op in qc.data:
            wires = tuple(qc.find_bit(q).index for q in op.qubits)
            if wires != (physical,) or not target.instruction_supported(op.operation.name, wires):
                raise ValueError("wrong layout or unsupported instruction")
    return list(compiled)


def budget(subjobs: int = 1, shot_us: float = 350.0) -> float:
    """Planning bound only. Includes a nominal two seconds per sub-job."""
    if type(subjobs) is not int or subjobs < 1 or not isfinite(shot_us) or shot_us < 350.0:
        raise ValueError("invalid or discounted estimate")
    seconds = 2.0 * subjobs + len(GRID) * len(BASES) * SHOTS * shot_us / 1e6
    if seconds >= 20:
        raise ValueError("outside the SD budget")
    return seconds


def count_bounds(p: float) -> tuple[int, int]:
    """Inclusive equal-tail binomial quantiles for a registered zero probability."""
    if not 0 < p < 1:
        raise ValueError("expected a nondegenerate probability")
    n = SHOTS
    logs = [k * log(p) + (n - k) * log1p(-p) - lgamma(k + 1) - lgamma(n - k + 1)
            for k in range(n + 1)]
    peak = max(logs)
    weights = [exp(w - peak) for w in logs]
    total = fsum(weights)
    tail = 0.05 / 48
    lo = -1
    cumulative = 0.0
    for k, mass in enumerate(weights):
        cumulative += mass
        if lo < 0 and cumulative >= tail * total:
            lo = k
        if cumulative >= (1 - tail) * total:
            return lo, k
    raise ArithmeticError("unresolved binomial quantile")


@dataclass(frozen=True)
class Forecast:
    pz: float
    px: float
    mean_eh: float
    sd_eh: float


def forecast(r_a: float) -> Forecast:
    h = hamiltonian(r_a)
    d = hypot(h.z, h.x)
    mz, mx = -VISIBILITY * h.z / d, -VISIBILITY * h.x / d
    var = (h.z**2 * (1 - mz**2) + h.x**2 * (1 - mx**2)) / SHOTS
    return Forecast((1 + mz) / 2, (1 + mx) / 2, h.i - VISIBILITY * d, sqrt(var))


@dataclass(frozen=True)
class Counts:
    name: str
    zero: int
    one: int


def check_counts(rows: tuple[Counts, ...]) -> tuple[bool, tuple[float, ...]]:
    """Numerical gate only, after an external provenance check. Invalid data raise."""
    passed = True
    energies: list[float] = []
    plan = settings()
    if len(rows) != len(plan):
        raise ValueError("incomplete or extra settings")
    for idx, r in enumerate(GRID):
        h = hamiltonian(r)
        forecast_row = forecast(r)
        value = h.i
        for offset, (coefficient, p) in enumerate(((h.z, forecast_row.pz), (h.x, forecast_row.px))):
            j = 2 * idx + offset
            row = rows[j]
            if (row.name != plan[j].name or type(row.zero) is not int or type(row.one) is not int
                    or min(row.zero, row.one) < 0 or row.zero + row.one != SHOTS):
                raise ValueError("unmatched or invalid counts")
            low, high = count_bounds(p)
            passed &= low <= row.zero <= high
            value += coefficient * (2 * row.zero / SHOTS - 1)
        energies.append(value)
    return passed, tuple(energies)


# TC spin-parity protocol. No live service or account is used.
PAIR = (136, 143)
RADII = (0.50, 0.74144, 1.40)
ANGLES = (-0.65, -0.226152585255770, 0.25)
WORDS = ("00", "01", "10", "11")
PRIMARY = 4  # flattened 3 by 3 cell, after removing the calibration rows
BOOT = 3999
ZI = np.array([1, 1, -1, -1])
IZ = np.array([1, -1, 1, -1])
PARITY = ZI * IZ


@dataclass(frozen=True)
class Pub:
    name: str
    shots: int
    prep: int | None = None
    basis: str = "Z"
    theta: float = 0.0
    r_a: float = 0.0


def parity_plan() -> tuple[Pub, ...]:
    cal = [Pub(f"tc_cal_{word}", 4096 if n == 0 else 2048, n) for n, word in enumerate(WORDS)]
    science = [Pub(f"tc_{j}_{k}_{b}", (10240, 8192)[axis] if (j, k) == (1, 1) else 768,
                   basis=b, theta=theta, r_a=r)
               for j, r in enumerate(RADII) for k, theta in enumerate(ANGLES) for axis, b in enumerate(BASES)]
    return tuple(cal + science)


def parity_budget(subjobs: int, shot_us: float, overhead_s: float) -> float:
    """Check a supplied bound. Caller must independently establish and enforce it."""
    if (type(subjobs) is not int or subjobs not in (1, 2)
            or any(isinstance(x, bool) or not isfinite(x) or x <= 0 for x in (shot_us, overhead_s))):
        raise ValueError("unknown or invalid timing")
    total = sum(p.shots for p in parity_plan())
    seconds = subjobs * max(2.0, overhead_s) + total * max(350.0, shot_us) / 1e6
    if total != 40960 or seconds >= 20:
        raise ValueError("outside TC budget")
    return seconds


def parity_circuits() -> list[QuantumCircuit]:
    from qiskit import QuantumCircuit

    jobs: list[QuantumCircuit] = []
    for p in parity_plan():
        circuit = QuantumCircuit(2, 2, name=p.name)
        if p.prep is not None:
            for bit in range(2):
                if p.prep & (1 << bit):
                    circuit.x(bit)
        else:
            circuit.ry(p.theta, 0)
            circuit.cx(0, 1)
            circuit.barrier(0, 1)
            if p.basis == "X":
                circuit.h(0)
                circuit.h(1)
        circuit.measure([0, 1], [0, 1])
        jobs.append(circuit)
    return jobs


def ideal_probs(p: Pub) -> np.ndarray:
    if p.prep is not None:
        return np.eye(4)[p.prep]
    if p.basis == "Z":
        return np.array([cos(p.theta / 2) ** 2, 0, 0, sin(p.theta / 2) ** 2])
    return (1 + PARITY * sin(p.theta)) / 4


def _prob_error(p: Pub, qc: QuantumCircuit, target: Target | None, expected: np.ndarray | None = None) -> float:
    """Check active wires before simulating just those wires, never a 156-qubit vector."""
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector

    physical = PAIR if target is not None else (0, 1)
    if qc.name != p.name or qc.num_clbits != 2 or [r.name for r in qc.cregs] != ["c"]:
        raise ValueError("unexpected circuit or register")
    active = QuantumCircuit(2)
    two = 0
    measured: list[tuple[int, int]] = []
    for item in qc.data:
        op = item.operation
        wires = tuple(qc.find_bit(q).index for q in item.qubits)
        local = [physical.index(w) for w in wires]
        if op.name == "barrier":
            continue
        if target is not None and not target.instruction_supported(op.name, wires):
            raise ValueError("unsupported instruction")
        if op.name == "measure":
            measured.append((local[0], qc.find_bit(item.clbits[0]).index))
            continue
        if measured or op.num_qubits not in (1, 2):
            raise ValueError("unexpected operation or nonterminal readout")
        if op.num_qubits == 2:
            if op.name != ("cz" if target is not None else "cx"):
                raise ValueError("wrong entangler")
            two += 1
        active.append(op, local)
    if sorted(measured) != [(0, 0), (1, 1)] or two != int(p.prep is None):
        raise ValueError("measurement map or entangler count")
    probs = Statevector.from_instruction(active).probabilities()
    return float(np.max(abs(probs - (ideal_probs(p) if expected is None else expected))))


def compile_parity(target: Target) -> list[QuantumCircuit]:
    """Compile against a supplied offline target and check both payloads."""
    from qiskit import transpile

    logical = parity_circuits()
    isa = list(transpile(logical, target=target, initial_layout=list(PAIR), optimization_level=0,
                         seed_transpiler=29, num_processes=1))
    for p, raw, built in zip(parity_plan(), logical, isa, strict=True):
        for qc, machine in ((raw, None), (built, target)):
            if not _prob_error(p, qc, machine) <= 1e-11:
                raise ValueError(f"ideal probabilities disagree for {p.name}")
    return isa


@dataclass(frozen=True)
class Histogram:
    name: str
    counts: Mapping[str, int]


def _frequencies(rows: tuple[Histogram, ...], plan: tuple[Pub, ...] | None = None) -> np.ndarray:
    if plan is None:
        plan = parity_plan()
    if len(rows) != len(plan):
        raise ValueError("missing or extra PUB")
    data: list[list[int]] = []
    for row, spec in zip(rows, plan, strict=True):
        counts = row.counts
        if (row.name != spec.name or not isinstance(counts, Mapping) or set(counts).difference(WORDS)
                or any(type(v) is not int or v < 0 for v in counts.values()) or sum(counts.values()) != spec.shots):
            raise ValueError(f"bad counts or name at {spec.name}")
        data.append([counts.get(word, 0) for word in WORDS])
    return np.array(data, dtype=float) / np.array([p.shots for p in plan])[:, None]


def _correct(freq: np.ndarray) -> np.ndarray | None:
    """Rows are cal then science. Support a batch dimension for resampling."""
    a = freq[..., :4, :].swapaxes(-1, -2)
    if np.any(np.diagonal(a, axis1=-2, axis2=-1) < 0.90) or np.any(np.linalg.cond(a) > 2):
        return None
    return np.linalg.solve(a, freq[..., 4:, :].swapaxes(-1, -2)).swapaxes(-1, -2)


def _observe(h: SpinParity, pair: np.ndarray) -> np.ndarray:
    z, x = pair[..., 0, :], pair[..., 1, :]
    zz, xx = z @ PARITY, x @ PARITY
    e = h.ii + h.zi * (z @ ZI) + h.iz * (z @ IZ) + h.zz * zz + h.xx * xx
    return np.stack((e, zz, zz - xx), axis=-1)


@lru_cache(maxsize=1)
def _references() -> tuple[tuple[SpinParity, ...], np.ndarray, float]:
    laws = tuple(spin_parity(r) for r in RADII)
    refs = np.array([h.i + h.z * cos(t) + h.x * sin(t) for h in map(hamiltonian, RADII) for t in ANGLES])
    return laws, refs, hamiltonian(RADII[1]).spectrum()[0]


def _bootstrap(freq: np.ndarray, law: SpinParity) -> np.ndarray | None:
    rng = np.random.Generator(np.random.PCG64(122902))
    plan = parity_plan()
    start = 4 + 2 * PRIMARY
    samples: list[np.ndarray] = []
    for j in (0, 1, 2, 3, start, start + 1):
        shots = plan[j].shots
        samples.append(rng.multinomial(shots, freq[j], size=BOOT) / shots)
    adjusted = _correct(np.stack(samples, axis=1))
    if adjusted is None:
        return None
    ordered = np.sort(_observe(law, adjusted), axis=0)
    return ordered[[49, 3949]]


@dataclass(frozen=True)
class Score:
    failures: tuple[str, ...]
    energies: tuple[float, ...] = ()
    interval: tuple[float, ...] = ()
    zz: float = 0.0
    zz_lower: float = 0.0
    witness: float = 0.0
    witness_lower: float = 0.0
    raw_witness: float = 0.0

    @property
    def passed(self) -> bool:
        return not self.failures


def _gates(points: np.ndarray, bounds: np.ndarray, raw: float) -> Score:
    _, refs, exact = _references()
    energies = points[:, 0]
    center, zz, w = points[PRIMARY]
    lo, hi = bounds[:, 0]
    zz_lo, w_lo = bounds[0, 1:]
    checks = {
        "energy": all(exact - 0.020 <= e <= exact + 0.020 for e in (center, lo, hi)),
        "ZZ": zz > 0.90 and zz_lo > 0.90,
        "witness": w > 1.05 and w_lo > 1.05,
        "raw": raw > 1.0,
        "grid": np.all(abs(energies - refs) <= 0.090),
        "shape": all(center < energies[j] for j in (1, 3, 5, 7)),
    }
    return Score(tuple(k for k, ok in checks.items() if not ok), tuple(map(float, energies)),
                 (float(lo), float(hi)), float(zz), float(zz_lo), float(w), float(w_lo), float(raw))


def score_parity(rows: tuple[Histogram, ...]) -> Score:
    """Numerical test only. Verify provenance and register schema separately."""
    freq = _frequencies(rows)
    adjusted = _correct(freq)
    if adjusted is None:
        return Score(("calibration",))
    laws, _, _ = _references()
    points = np.stack([_observe(laws[j // 3], adjusted[2*j:2*j+2]) for j in range(9)])
    law = laws[1]
    start = 4 + 2 * PRIMARY
    raw = float(_observe(law, freq[start:start+2])[2])
    bounds = _bootstrap(freq, law)
    if bounds is None:
        return Score(("bootstrap calibration",))
    return _gates(points, bounds, raw)


def _wilson(hits: int, n: int) -> tuple[float, float]:
    z = 1.95996398454
    p = hits / n
    mid = p + z**2 / (2 * n)
    half = z * sqrt((p * (1 - p) + z**2 / (4 * n)) / n)
    scale = 1 + z**2 / n
    return (mid - half) / scale, (mid + half) / scale


def offline_device() -> tuple[Any, Any]:
    """Shared TC/VC pinned snapshot and single-thread density-matrix simulator."""
    from qiskit_aer import AerSimulator
    from qiskit_aer.noise import NoiseModel
    from qiskit_ibm_runtime.fake_provider import FakeFez

    for package, expected in (("qiskit", "2.6.3"), ("qiskit-aer", "0.18.4"),
                              ("qiskit-ibm-runtime", "0.53.0"), ("numpy", "2.3.5")):
        if version(package) != expected:
            raise ValueError(f"wrong {package} version")
    fake = FakeFez()
    for stem, digest in (("conf", "74e356537d86a2d6ca057a954556e5d140f2aeeca6c447a71a5710af6d45093f"),
                         ("props", "7657d388bba0530c0c3cb7ebbb55d4f66c7cf5d21f81e55b4f97aaaf804b8693")):
        path = Path(fake.dirname) / f"{stem}_fez.json"
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("wrong FakeFez snapshot")
    noise = NoiseModel.from_backend(fake)
    if noise.is_ideal() or not {"cz", "measure", "sx"} <= set(noise.noise_instructions):
        raise ValueError("missing gate or measurement noise")
    sim = AerSimulator(method="density_matrix", noise_model=noise, max_parallel_threads=1,
                       enable_truncation=True)
    return fake, sim


def _fake_trials() -> Iterator[tuple[Histogram, ...]]:
    fake, sim = offline_device()
    plan = parity_plan()
    isa = compile_parity(fake.target)
    print(fake.name, PAIR, fake.properties().last_update_date, sim.options.noise_model.noise_instructions, flush=True)
    for batch in range(32):
        records: list[dict[int, Histogram]] = [{} for _ in range(16)]
        for group, shots in enumerate(sorted({p.shots for p in plan})):
            indices = [i for i, p in enumerate(plan) if p.shots == shots]
            inputs = [isa[i] for i in indices] * 16
            seed = 29000000 + 10000 * batch + group
            result = sim.run(inputs, shots=shots, seed_simulator=seed).result()
            if not result.success or len(result.results) != len(inputs):
                raise RuntimeError("incomplete Aer group")
            for k, i in enumerate(indices * 16):
                records[k // len(indices)][i] = Histogram(plan[i].name, dict(result.get_counts(k)))
        for record in records:
            yield tuple(record[i] for i in range(len(plan)))


def parity_forecast() -> None:
    """No service. Only the registered packaged snapshot and exact trial count."""
    print("TC offline only | hardware UNRUN | shots, planned seconds (1,2 sub-jobs)",
          sum(p.shots for p in parity_plan()), *(parity_budget(n, 350, 2) for n in (1, 2)))
    scores: list[Score] = []
    counts_digest = hashlib.sha256()
    for rows in _fake_trials():
        for row in rows:
            line = " ".join([row.name, *(str(row.counts.get(w, 0)) for w in WORDS)]) + "\n"
            counts_digest.update(line.encode("ascii"))
            if not scores:
                print(line, end="")
        scores.append(score_parity(rows))
        if len(scores) == 1:
            print("first synthetic record", scores[0], flush=True)
        if len(scores) % 16 == 0:
            print("cumulative", len(scores), "passes", sum(s.passed for s in scores), flush=True)
    if len(scores) != 512:
        raise RuntimeError("incomplete trial count")
    hits = sum(s.passed for s in scores)
    lower, upper = _wilson(hits, len(scores))
    print("all counts SHA-256", counts_digest.hexdigest())
    print("failure counts (overlap allowed)", dict(Counter(k for s in scores for k in s.failures)))
    exact = _references()[2]
    summary = [[1000 * (s.energies[PRIMARY] - exact), s.zz_lower, s.witness_lower, s.raw_witness]
               for s in scores if s.interval]
    if summary:
        print("n, signed mEh error, ZZ lower, W lower, raw W | quantiles 5/50/95", len(summary))
        print(np.quantile(summary, [0.05, 0.5, 0.95], axis=0))
    print("PASS count, total, fraction, Wilson 95%", hits, len(scores), hits / len(scores), lower, upper)
    print("forecast", "PASS" if lower >= 0.90 else "FAIL", "| hardware UNRUN")


def main() -> None:
    print("DRAFT UNRUN | settings shots_each total_shots seconds_1_2_3_subjobs")
    n = len(settings())
    print(n, SHOTS, n * SHOTS, *(budget(k) for k in (1, 2, 3)))
    ref = 2 * atom_energy()
    print("R_A p0Z p0X mean_Eh mean_V_eV sd_eV Z_interval X_interval")
    for r in GRID:
        f = forecast(r)
        print(f"{r:.5f} {f.pz:.10f} {f.px:.10f} {f.mean_eh:.10f} "
              f"{(f.mean_eh - ref) * EH_EV:.8f} {f.sd_eh * EH_EV:.8f}",
              count_bounds(f.pz), count_bounds(f.px))


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tc", action="store_true", help="run the fixed two-qubit FakeFez forecast")
    if parser.parse_args().tc:
        parity_forecast()
    else:
        main()
