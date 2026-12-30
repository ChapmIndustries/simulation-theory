"""Offline HeH+ protocols. VC grouped Paulis and WC folded spectral readout."""

from __future__ import annotations

import hashlib
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass
from functools import lru_cache
from math import ceil, isfinite, pi
from pathlib import Path
from typing import TYPE_CHECKING, Any

import numpy as np

from simtheory.quantum import h2_curve as m
from simtheory.quantum import h2_draft as tc

if TYPE_CHECKING:
    from qiskit import QuantumCircuit
    from qiskit.transpiler import Target

BASES = ("ZZ", "XX", "ZX", "XZ")
CAL = (6144, 2048, 2048, 2048)
SHOTS = (7168, 5120, 1024, 1024)


def plan() -> tuple[tc.Pub, ...]:
    cal = [tc.Pub("vc_cal_" + w, CAL[i], i) for i, w in enumerate(tc.WORDS)]
    sci = [tc.Pub(f"vc_{j}_{b}", n, basis=b, theta=m.heh(r).theta, r_a=r)
           for j, r in enumerate(m.radii()) for b, n in zip(BASES, SHOTS, strict=True)]
    return tuple(cal + sci)


def budget(subjobs: int, shot_us: float, overhead_s: float) -> float:
    if (type(subjobs) is not int or subjobs not in (1, 2)
            or any(isinstance(x, (bool, np.bool_)) or not isfinite(x) or x <= 0 for x in (shot_us, overhead_s))):
        raise ValueError("missing timing bound")
    count = sum(s.shots for s in plan())
    bound = subjobs * max(2., overhead_s) + count * max(350., shot_us) / 1e6
    if count != 40960 or bound >= 20:
        raise ValueError("abort VC")
    return bound


def circuits() -> list[QuantumCircuit]:
    from qiskit import QuantumCircuit

    jobs: list[QuantumCircuit] = []
    for s in plan():
        qc = QuantumCircuit(2, 2, name=s.name)
        if s.prep is not None:
            for q in range(2):
                if s.prep & (1 << q):
                    qc.x(q)
        else:
            qc.ry(s.theta, 0)
            qc.cx(0, 1)
            for q in range(2):
                qc.ry(2*m.heh(s.r_a).phi, q)
            qc.barrier(0, 1)
            for q, axis in enumerate(reversed(s.basis)):
                if axis == "X":
                    qc.h(q)
        qc.measure([0, 1], [0, 1])
        jobs.append(qc)
    return jobs


def ideal(s: tc.Pub) -> np.ndarray:
    if s.prep is not None:
        return np.eye(4)[s.prep]
    x = np.array([[1., 1.], [1., -1.]]) / np.sqrt(2)
    a, b = (x if axis == "X" else np.eye(2) for axis in s.basis)
    return (np.kron(a, b) @ m.heh(s.r_a).state)**2


def compile_vc(target: Target) -> list[QuantumCircuit]:
    """Use a supplied target only. Helpers check both active wires and readout order."""
    from qiskit import transpile

    raw = circuits()
    isa = list(transpile(raw, target=target, initial_layout=list(tc.PAIR), optimization_level=0,
                         seed_transpiler=29, num_processes=1))
    for s, logical, compiled in zip(plan(), raw, isa, strict=True):
        for qc, machine in ((logical, None), (compiled, target)):
            if not tc._prob_error(s, qc, machine, ideal(s)) <= 1e-10:
                raise ValueError(f"probability error {s.name}")
    return isa


def weights(law: m.HeH) -> np.ndarray:
    """One 4x4 outcome table per functional, ordered as E-II, eight Paulis, W."""
    p = np.zeros((8, 4, 4))
    p[0, 0], p[1, 0], p[2, 0] = tc.ZI, tc.IZ, tc.PARITY
    p[3, 1] = tc.PARITY
    p[4, 2], p[5, 2] = tc.IZ, tc.PARITY
    p[6, 3], p[7, 3] = tc.ZI, tc.PARITY
    h = np.einsum("k,kgo->go", law.coeff[1:], p)
    return np.stack([h, *p, p[2]-p[3]])


def uncertainty(cal: np.ndarray, f: np.ndarray, p: np.ndarray, w: np.ndarray,
                science: tuple[int, ...] = SHOTS, calibration: tuple[int, ...] = CAL) -> np.ndarray:
    """cal[j] is observed given true j. q[k,g] is the gradient wrt frequency g."""
    q = w @ np.linalg.inv(cal.T)
    d = np.einsum("gj,kgo->kjo", p, q)

    def var(prob: np.ndarray, grad: np.ndarray, shots: tuple[int, ...]) -> np.ndarray:
        residual = grad - (grad * prob).sum(axis=2, keepdims=True)
        return (((residual**2 * prob).sum(axis=2)) / (np.array(shots)-1)).sum(axis=1)

    return np.sqrt(var(f, q, science) + var(cal, d, calibration))


@dataclass(frozen=True)
class Point:
    raw_energy: float
    raw_w: float
    energy: float
    error: float
    sem: float
    paulis: tuple[float, ...]
    sigma: tuple[float, ...]
    witness: float
    witness_sem: float

    def failures(self) -> list[str]:
        misses: list[str] = []
        values = (self.raw_energy, self.raw_w, self.energy, self.error, self.sem, *self.paulis,
                  *self.sigma, self.witness, self.witness_sem)
        if (len(self.paulis) != 8 or len(self.sigma) != 8 or not all(map(isfinite, values))
                or min(self.sem, self.witness_sem, *self.sigma) < 0):
            return ["invalid estimate"]
        if abs(self.error) > 0.0016:
            misses.append("accuracy")
        if self.sem > 0.0005:
            misses.append("SEM")
        if any(abs(x) > 1 + 3*s for x, s in zip(self.paulis, self.sigma, strict=True)):
            misses.append("Pauli")
        if self.witness - 3*self.witness_sem <= 1:
            misses.append("witness")
        return misses


def point(law: m.HeH, cal: np.ndarray, f: np.ndarray, p: np.ndarray) -> Point:
    w = weights(law)
    raw, est = (np.einsum("kgo,go->k", w, data) for data in (f, p))
    sd = uncertainty(cal, f, p, w)
    energy = float(law.coeff[0] + est[0])
    return Point(float(law.coeff[0] + raw[0]), float(raw[-1]), energy, energy - law.roots[0], float(sd[0]),
                 tuple(map(float, est[1:-1])), tuple(map(float, sd[1:-1])), float(est[-1]), float(sd[-1]))


@dataclass(frozen=True)
class Score:
    points: tuple[Point, ...]

    def failures(self) -> tuple[str, ...]:
        if len(self.points) != 2:
            return ("calibration",)
        return tuple(f"{j}.{name}" for j, item in enumerate(self.points) for name in item.failures())


def score(rows: tuple[tc.Histogram, ...]) -> Score:
    """Use only after independently checking provenance, registers and raw bits."""
    freq = tc._frequencies(rows, plan())
    p = tc._correct(freq)
    if p is None:
        return Score(())
    return Score(tuple(point(m.heh(r), freq[:4], freq[4+4*j:8+4*j], p[4*j:4*j+4])
                       for j, r in enumerate(m.radii())))


def ideal_limits() -> None:
    """Exact distribution variances (denominator N), independent product-basis groups."""
    total = 0
    for j, r in enumerate(m.radii()):
        law = m.heh(r)
        p = np.stack([ideal(s) for s in plan()[4+4*j:8+4*j]])
        check = point(law, np.eye(4), p, p)
        if not abs(check.error) <= 1e-10:
            raise ValueError("grouped contraction")
        h = weights(law)[0]
        sd = np.sqrt(np.sum(p * (h - (p*h).sum(axis=1, keepdims=True))**2, axis=1))
        shots = ceil((float(sd.sum())/0.0005)**2)
        total += shots
        print("R, ideal error Eh, W", r, check.error, check.witness)
        print("per-group SD Eh", sd, "fixed and optimal mEh", 1000*np.sqrt(np.sum(sd**2/SHOTS)),
              1000*sd.sum()/np.sqrt(sum(SHOTS)), "necessary science shots", shots)
    print("combined ideal lower bound on shots (science only)", total)


def records() -> Iterator[tuple[list[list[str]], tuple[tc.Histogram, ...]]]:
    fake, sim = tc.offline_device()
    isa = compile_vc(fake.target)
    specs = plan()
    print(fake.name, tc.PAIR, fake.properties().last_update_date)
    for s, qc in zip(specs, isa, strict=True):
        print(s.name, s.shots, "depth", qc.depth(), dict(qc.count_ops()),
              "prob error", tc._prob_error(s, qc, fake.target, ideal(s)), flush=True)
    yield from sample_jobs(specs, isa, sim, 29100000)


def sample_jobs(specs: tuple[tc.Pub, ...], isa: list[QuantumCircuit], sim: Any,
                base: int) -> Iterator[tuple[list[list[str]], tuple[tc.Histogram, ...]]]:
    for batch in range(32):
        block: list[dict[int, list[str]]] = [{} for _ in range(16)]
        for group, n in enumerate(sorted({s.shots for s in specs})):
            idx = [i for i, s in enumerate(specs) if s.shots == n]
            payload = [isa[i] for i in idx]*16
            seed = base + 10000*batch + group
            result = sim.run(payload, shots=n, memory=True, seed_simulator=seed).result()
            if not result.success or len(result.results) != len(payload):
                raise RuntimeError("incomplete group")
            for k, i in enumerate(idx*16):
                if result.results[k].header["name"] != specs[i].name:
                    raise ValueError("Aer PUB mismatch")
                bits = list(result.get_memory(k))
                if len(bits) != n or Counter(bits) != result.get_counts(k):
                    raise ValueError("memory mismatch")
                block[k//len(idx)][i] = bits
        for trial in block:
            arrays = [trial[i] for i in range(len(specs))]
            yield arrays, tuple(tc.Histogram(s.name, dict(Counter(bits)))
                                for s, bits in zip(specs, arrays, strict=True))


def forecast(out: Path) -> None:
    """Use a new directory. Raw files are replayable evidence, never consensus inputs."""
    out.mkdir(parents=True, exist_ok=False)
    print("VC offline only, hardware UNRUN | nominal seconds", budget(1, 350, 2), budget(2, 350, 2))
    ideal_limits()
    results: list[Score] = []
    with (out/"memory.txt").open("xb") as memory, (out/"counts.txt").open("xb") as counts, (
            out/"scores.txt").open("xb") as scores:
        for i, (arrays, rows) in enumerate(records()):
            result = score(rows)
            for bits, row in zip(arrays, rows, strict=True):
                prefix = f"{i} {row.name} "
                memory.write((prefix + "".join(bits) + "\n").encode("ascii"))
                line = prefix + " ".join(str(row.counts.get(w, 0)) for w in tc.WORDS) + "\n"
                counts.write(line.encode("ascii"))
                if i == 0:
                    print(line, end="")
            scores.write(f"{i} {result!r} {result.failures()}\n".encode("ascii"))
            if i == 0:
                print("first synthetic", result, result.failures(), flush=True)
            results.append(result)
    if len(results) != 512:
        raise RuntimeError("incomplete trial set")
    for path in sorted(out.iterdir()):
        print(path.name, hashlib.sha256(path.read_bytes()).hexdigest())
    print("miss counts", dict(Counter(f for s in results for f in s.failures())))
    print("joint accuracy / SEM / physicality / witness counts",
          [sum(len(s.points) == 2 and all(not {"invalid estimate", name}.intersection(p.failures()) for p in s.points)
               for s in results) for name in ("accuracy", "SEM", "Pauli", "witness")])
    for j, r in enumerate(m.radii()):
        vals = [[1000*(p.raw_energy - m.heh(r).roots[0]), 1000*p.error, 1000*p.sem,
                 p.raw_w, p.witness, p.witness - 3*p.witness_sem]
                for s in results if s.points for p in [s.points[j]]]
        if vals:
            print("R n 5/50/95%: raw error, corrected error, SEM (mEh), raw W, W, W-3s", r, len(vals))
            print(np.quantile(vals, [0.05, 0.5, 0.95], axis=0))
            print("mean signed error, empirical SD (mEh)", np.mean(vals, axis=0)[1], np.std(vals, axis=0, ddof=1)[1])
    hits = sum(not s.failures() for s in results)
    lo, hi = tc._wilson(hits, len(results))
    print("pass count, n, Wilson 95%", hits, len(results), lo, hi)
    print("forecast", "PASS" if lo >= 0.90 else "FAIL", "| hardware UNRUN")


# WC uses the same two states, response model and word convention as VC.
WC_CAL = (4096, 512, 512, 512)
WC_SHOTS = (10240, 1536, 5120, 512, 2304)
WC_BASES = ("E1", "E3", "E5", "ZZ", "XX")
LINEAR = np.array([19., 2., -5.]) / 16
QUADRATIC = np.array([15., -10., 3.]) / 8


@lru_cache(maxsize=1)
def wc_plan() -> tuple[tc.Pub, ...]:
    cal = [tc.Pub("wc_cal_" + w, WC_CAL[i], i) for i, w in enumerate(tc.WORDS)]
    science = [tc.Pub(f"wc_{j}_{b}", n, basis=b, theta=m.heh(r).theta, r_a=r)
               for j, r in enumerate(m.radii()) for b, n in zip(WC_BASES, WC_SHOTS, strict=True)]
    return tuple(cal + science)


def wc_budget(subjobs: int, shot_us: float, overhead_s: float) -> float:
    if (type(subjobs) is not int or subjobs not in (1, 2)
            or any(type(x) not in (int, float) or not isfinite(x) or x <= 0 for x in (shot_us, overhead_s))):
        raise ValueError("unknown split or timing")
    shots = sum(p.shots for p in wc_plan())
    seconds = subjobs * max(2., overhead_s) + shots * max(350., shot_us) / 1e6
    if shots != 45056 or seconds >= 20:
        raise ValueError("WC cap")
    return seconds


def analysis_basis(law: m.HeH) -> np.ndarray:
    _, v = np.linalg.eigh(law.matrix())
    return (v * np.sign(v[np.argmax(abs(v), axis=0), np.arange(4)])).T


def _fold(qc: QuantumCircuit, scale: int) -> QuantumCircuit:
    """Native local folds. A virtual Z conjugation turns SX into SX-dagger up to phase."""
    if scale not in (1, 3, 5):
        raise ValueError("fold")
    out = qc.copy_empty_like()
    for op in qc.data:
        out.append(op)
        if op.operation.name not in ("cz", "sx", "x"):
            continue
        for _ in range(scale // 2):
            if op.operation.name == "sx":
                out.rz(pi, op.qubits[0])
                out.append(op)
                out.rz(-pi, op.qubits[0])
            else:
                out.append(op)
            out.append(op)
    return out


def _check_wc(spec: tc.Pub, qc: QuantumCircuit, target: Target | None) -> float:
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Operator, Statevector

    physical = tc.PAIR if target is not None else (0, 1)
    if qc.name != spec.name or qc.num_clbits != 2 or [c.name for c in qc.cregs] != ["c"]:
        raise ValueError("register or name")
    stages = [QuantumCircuit(2)]
    measured: list[tuple[int, int]] = []
    for item in qc.data:
        op = item.operation
        wires = tuple(qc.find_bit(q).index for q in item.qubits)
        local = [physical.index(q) for q in wires]
        if op.name == "measure":
            measured.append((local[0], qc.find_bit(item.clbits[0]).index))
        elif measured:
            raise ValueError("nonterminal measurement")
        elif op.name == "barrier":
            stages.append(QuantumCircuit(2))
            continue
        else:
            stages[-1].append(op, local)
        if target is not None and not target.instruction_supported(op.name, wires):
            raise ValueError("unsupported instruction")
    if sorted(measured) != [(0, 0), (1, 1)] or len(stages) != 1 + int(spec.prep is None):
        raise ValueError("mapping or barrier")
    psi = Statevector.from_instruction(stages[0])
    if spec.prep is not None:
        err = float(np.max(abs(psi.probabilities() - ideal(spec))))
    else:
        law = m.heh(spec.r_a)
        err = float(np.max(abs(psi.to_operator().data - np.outer(law.state, law.state))))
        if spec.basis.startswith("E"):
            u = Operator(stages[1]).data
            err = max(err, float(np.max(abs(u.conj().T @ np.diag(law.roots) @ u - law.matrix()))))
            expected = np.eye(4)[0]
        else:
            expected = ideal(spec)
        err = max(err, float(np.max(abs(psi.evolve(stages[1]).probabilities() - expected))))
    if not err <= 1e-10:
        raise ValueError(f"ideal mismatch {spec.name} {err}")
    return err


def compile_wc(target: Target, verbose: bool = False) -> list[QuantumCircuit]:
    """Compile two local wires first. Map them explicitly, without a routing pass."""
    from qiskit import QuantumCircuit, transpile

    result: list[QuantumCircuit] = []
    old = circuits()
    for i, spec in enumerate(wc_plan()):
        scale = 1
        if spec.prep is not None:
            src = old[i].copy()
        else:
            src = old[4 + (i-4)//5*4 + int(spec.basis == "XX")].copy()
            if spec.basis.startswith("E"):
                scale = int(spec.basis[1])
                src.data.pop()
                src.data.pop()
                src.unitary(analysis_basis(m.heh(spec.r_a)), [0, 1])
                src.measure([0, 1], [0, 1])
        src.name = spec.name
        logical = _check_wc(spec, src, None)
        native = transpile(src, basis_gates=["rz", "sx", "x", "cz"], optimization_level=0,
                           seed_transpiler=29, num_processes=1)
        folded = _fold(native, scale)
        base = native.count_ops()
        counts = folded.count_ops()
        if (set(counts) - {"rz", "sx", "x", "cz", "measure", "barrier"}
                or any(counts.get(g, 0) != scale * base.get(g, 0) for g in ("x", "sx", "cz"))
                or (base.get("cz", 0) < 2 if spec.basis.startswith("E")
                    else base.get("cz", 0) != int(spec.prep is None))):
            raise ValueError("native payload")
        qc = QuantumCircuit(target.num_qubits, 2, name=spec.name)
        qc.compose(folded, qubits=list(tc.PAIR), clbits=[0, 1], inplace=True)
        physical = _check_wc(spec, qc, target)
        if verbose:
            print(spec.name, spec.shots, "depth", qc.depth(), dict(counts), "max errors", logical, physical)
        result.append(qc)
    return result


@dataclass(frozen=True)
class Spectral:
    raw_error: float
    scales: tuple[float, ...]  # readout-corrected errors, Eh
    quadratic: float
    error: float
    sem: float
    zz: float
    xx: float
    zz_sem: float
    xx_sem: float
    witness_sem: float

    def failures(self) -> list[str]:
        if (len(self.scales) != 3 or not all(map(isfinite, (
                self.raw_error, *self.scales, self.quadratic, self.error, self.sem, self.zz, self.xx,
                self.zz_sem, self.xx_sem, self.witness_sem)))
                or min(self.sem, self.zz_sem, self.xx_sem, self.witness_sem) < 0):
            return ["invalid"]
        misses: list[str] = []
        if abs(self.error) > 0.0016:
            misses.append("accuracy")
        if self.sem > 0.0016:
            misses.append("SEM")
        if abs(self.zz) > 1+3*self.zz_sem or abs(self.xx) > 1+3*self.xx_sem:
            misses.append("Pauli")
        if self.zz - self.xx - 3*self.witness_sem <= 1:
            misses.append("witness")
        return misses


def wc_weights(law: m.HeH) -> np.ndarray:
    # Subtract the ground constant from every outcome. This does not change the variance.
    w = np.zeros((4, 5, 4))
    w[0, :3] = np.outer(LINEAR, np.array(law.roots) - law.roots[0])
    w[1, 3], w[2, 4] = tc.PARITY, tc.PARITY
    w[3] = w[1] - w[2]
    return w


def wc_points(freq: np.ndarray) -> tuple[Spectral, ...]:
    p = tc._correct(freq)
    if p is None:
        return ()
    points: list[Spectral] = []
    for j, r in enumerate(m.radii()):
        law = m.heh(r)
        f, x = freq[4+5*j:9+5*j], p[5*j:5*j+5]
        weights_wc = wc_weights(law)
        sd = uncertainty(freq[:4], f, x, weights_wc, WC_SHOTS, WC_CAL)
        gaps = np.array(law.roots) - law.roots[0]
        errors = x[:3] @ gaps
        points.append(Spectral(float(f[0] @ gaps), tuple(map(float, errors)), float(QUADRATIC @ errors),
                               float(LINEAR @ errors), float(sd[0]), float(x[3] @ tc.PARITY),
                               float(x[4] @ tc.PARITY), *map(float, sd[1:])))
    return tuple(points)


def wc_score(rows: tuple[tc.Histogram, ...]) -> tuple[Spectral, ...]:
    return wc_points(tc._frequencies(rows, wc_plan()))


def wc_failures(points: tuple[Spectral, ...]) -> tuple[str, ...]:
    if len(points) != 2:
        return ("calibration",)
    return tuple(f"{j}.{reason}" for j, p in enumerate(points) for reason in p.failures())


def wc_predict(probs: np.ndarray) -> tuple[int, float, float]:
    """Sample the same numerical rule, including a fresh shared matrix in every trial."""
    if (probs.shape != (14, 4) or not np.isfinite(probs).all() or np.min(probs) < 0
            or np.max(abs(probs.sum(axis=1)-1)) > 1e-10):
        raise ValueError("model frequencies")
    rng = np.random.Generator(np.random.PCG64(29270000))
    draws = np.stack([rng.multinomial(s.shots, p, size=4096)/s.shots
                      for p, s in zip(probs, wc_plan(), strict=True)], axis=1)
    hits = sum(not wc_failures(wc_points(f)) for f in draws)
    return hits, *tc._wilson(hits, len(draws))


def wc_forecast(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=False)
    print("WC hardware UNRUN, nominal seconds", wc_budget(1, 350, 2), wc_budget(2, 350, 2))
    fake, sim = tc.offline_device()
    print(fake.name, tc.PAIR, fake.properties().last_update_date)
    specs = wc_plan()
    built = compile_wc(fake.target, verbose=True)
    jobs: list[tuple[Spectral, ...]] = []
    with (out/"memory.txt").open("xb") as memory, (out/"counts.txt").open("xb") as counts, (
            out/"scores.txt").open("xb") as scores:
        for i, (arrays, rows) in enumerate(sample_jobs(specs, built, sim, 29200000)):
            points = wc_score(rows)
            for bits, row in zip(arrays, rows, strict=True):
                prefix = f"{i} {row.name} "
                memory.write((prefix + "".join(bits) + "\n").encode("ascii"))
                line = prefix + " ".join(str(row.counts.get(w, 0)) for w in tc.WORDS) + "\n"
                counts.write(line.encode("ascii"))
                if i == 0:
                    print(line, end="")
            scores.write(f"{i} {points!r} {wc_failures(points)}\n".encode("ascii"))
            if i == 0:
                print("first synthetic", points, wc_failures(points), flush=True)
            jobs.append(points)
    if len(jobs) != 512:
        raise RuntimeError("incomplete")
    for path in sorted(out.iterdir()):
        print(path.name, hashlib.sha256(path.read_bytes()).hexdigest())
    print("miss counts", dict(Counter(f for pair in jobs for f in wc_failures(pair))))
    print("joint accuracy / SEM / physicality / witness counts",
          [sum(len(pair) == 2 and all(not {"invalid", key}.intersection(p.failures()) for p in pair)
               for pair in jobs) for key in ("accuracy", "SEM", "Pauli", "witness")])
    for j, r in enumerate(m.radii()):
        data = np.array([[1000*x for x in (a.raw_error, *a.scales, a.quadratic, a.error, a.sem)] +
                         [a.zz-a.xx, a.zz-a.xx-3*a.witness_sem] for job in jobs if job for a in [job[j]]])
        if data.size:
            print("R n mean SD q05 q50 q95 (raw1 corrected1,3,5 quadratic linear SEM in mEh W W-3s)", r, len(data))
            print(np.vstack([data.mean(axis=0), data.std(axis=0, ddof=1), np.quantile(data, [.05, .50, .95], axis=0)]))
    hits = sum(not wc_failures(job) for job in jobs)
    low, high = tc._wilson(hits, len(jobs))
    print("hits n Wilson95 forecast", hits, len(jobs), low, high, "PASS" if low >= .9 else "FAIL")


def channel_probs(isa: list[QuantumCircuit], noise: Any, mask: int = 7) -> np.ndarray:
    """Exact, unscheduled Fez PUBs. Mask bits select assignment, 1q gates and CZ.

    Pinned Aer local errors act after native operations. No delay or reset,
    so the backend's delay relaxation pass does nothing. ReadoutError rows
    are true states, columns observed. This is not a generic Aer executor.
    """
    from qiskit.quantum_info import DensityMatrix

    if (type(mask) is not int or not 0 <= mask <= 7 or noise._default_quantum_errors
            or noise._default_readout_error is not None
            or any(len(q) != 1 for q in noise._local_readout_errors)
            or "measure" in noise._local_quantum_errors):
        raise ValueError("unsupported noise or mask")
    response = np.eye(4)
    if mask & 1:
        a, b = (noise._local_readout_errors[(i,)].probabilities for i in tc.PAIR)
        response = np.kron(b, a)
    channels: dict[tuple[str, tuple[int, ...]], Any] = {}
    probs: list[np.ndarray] = []
    for circuit in isa:
        rho = DensityMatrix.from_label("00")
        measured: list[tuple[int, int]] = []
        for item in circuit.data:
            name = item.operation.name
            wires = tuple(circuit.find_bit(q).index for q in item.qubits)
            local = [tc.PAIR.index(q) for q in wires]
            if name == "barrier":
                continue
            if name == "measure":
                measured.append((local[0], circuit.find_bit(item.clbits[0]).index))
                continue
            if measured or name not in ("sx", "x", "rz", "cz"):
                raise ValueError("not the scheduled native gate set")
            rho = rho.evolve(item.operation, qargs=local)
            if mask & (4 if name == "cz" else 2):
                key = name, wires
                if key not in channels:
                    error = noise._local_quantum_errors.get(name, {}).get(wires)
                    if error is None and name != "rz":
                        raise ValueError(f"missing native channel {key}")
                    channels[key] = None if error is None else error.to_quantumchannel()
                if channels[key] is not None:
                    rho = rho.evolve(channels[key], qargs=local)
        if sorted(measured) != [(0, 0), (1, 1)] or not rho.is_valid(atol=1e-10, rtol=0):
            raise ValueError("bad measurement or state")
        p = rho.probabilities() @ response
        if not (np.all(p >= 0) and abs(p.sum()-1) < 1e-10):
            raise ValueError("invalid population")
        probs.append(p / p.sum())
    return np.stack(probs)


def diagnose_vc() -> None:
    """Factorial bias versus finite-shot variation, preserving the VC payload."""
    fake, sim = tc.offline_device()
    isa = compile_vc(fake.target)
    specs = plan()
    laws = [m.heh(r) for r in m.radii()]
    h = np.stack([weights(law)[0] for law in laws])
    offset = np.array([law.coeff[0] - law.roots[0] for law in laws])

    def errors(p: np.ndarray) -> np.ndarray:
        return 1000 * (offset + np.einsum("...rgo,rgo->...r", p.reshape(-1, 2, 4, 4), h))

    print("VC masks 1=RO 2=1q 4=CZ, mEh, R in", m.radii(), "8192 jobs per mask")
    for mask in range(8):
        pop = channel_probs(isa, sim.options.noise_model, mask)
        if not mask:
            diff = np.max(abs(pop - np.stack([ideal(s) for s in specs])))
            print("max compiled ideal discrepancy", diff)
            if diff > 1e-10 or np.max(abs(errors(pop[4:]))) > 1e-7:
                raise ValueError("ideal VC mismatch")
        rng = np.random.Generator(np.random.PCG64(29260000 + mask))
        draws = np.stack([rng.multinomial(s.shots, p, size=8192) / s.shots
                          for s, p in zip(specs, pop, strict=True)], axis=1)
        exact, corrected = tc._correct(pop), tc._correct(draws)
        if exact is None or corrected is None:
            raise ValueError("VC diagnostic calibration rejected")
        inv = np.linalg.inv(pop[:4].T)
        oracle = errors(draws[:, 4:] @ inv.T)
        raw, est = errors(draws[:, 4:]), errors(corrected)
        print("mask", mask, "population raw/corrected bias", errors(pop[4:])[0], errors(exact)[0])
        for label, sample in (("raw", raw), ("corrected", est), ("fixed population calibration", oracle)):
            print(label, "joint accuracy", np.sum(np.all(abs(sample) <= 1.6, axis=1)),
                  "mean", sample.mean(axis=0), "SD", sample.std(axis=0, ddof=1))
        print("paired calibration SD", (est - oracle).std(axis=0, ddof=1))


def wc_replay(out: Path) -> None:
    """Replay every word and verify saved counts, scores and block-covariance SEMs."""
    jobs: list[tuple[Spectral, ...]] = []
    worst = 0.
    shots = 0
    min_diag, max_cond = 1., 1.
    with (out/"memory.txt").open("rb") as memory, (out/"counts.txt").open("rb") as counts, (
            out/"scores.txt").open("rb") as scores:
        for i in range(512):
            hist: list[tc.Histogram] = []
            for s in wc_plan():
                prefix = f"{i} {s.name} ".encode("ascii")
                line = memory.readline()
                if not line.startswith(prefix) or len(line) != len(prefix)+2*s.shots+1 or not line.endswith(b"\n"):
                    raise ValueError("word stream")
                bits = np.frombuffer(line[len(prefix):-1], dtype=np.uint8)-48
                if bits.max() > 1:
                    raise ValueError("nonbinary")
                n = np.bincount(2*bits[::2]+bits[1::2], minlength=4)
                if counts.readline() != prefix + (" ".join(map(str, n))+"\n").encode("ascii"):
                    raise ValueError("counts mismatch")
                hist.append(tc.Histogram(s.name, dict(zip(tc.WORDS, map(int, n), strict=True))))
                shots += s.shots
            job = wc_score(tuple(hist))
            if scores.readline() != f"{i} {job!r} {wc_failures(job)}\n".encode("ascii"):
                raise ValueError("score mismatch")
            jobs.append(job)
            f = tc._frequencies(tuple(hist), wc_plan())
            a = f[:4].T
            min_diag = min(min_diag, float(a.diagonal().min()))
            max_cond = max(max_cond, float(np.linalg.cond(a)))
            for j, point_wc in enumerate(job):
                # Direct block quadratic form, with one shared block per calibration column.
                samples = np.vstack([f[:4], f[4+5*j:9+5*j]])
                p = np.linalg.solve(a, samples[4:].T)
                q = np.linalg.solve(a.T, wc_weights(m.heh(m.radii()[j])).transpose(0,2,1))
                gradients = np.concatenate([-q @ p.T, q], axis=2)
                var = np.zeros(4)
                for k, (probs, nshots) in enumerate(zip(samples, WC_CAL+WC_SHOTS, strict=True)):
                    cov = (np.diag(probs)-np.outer(probs, probs))/(nshots-1)
                    g = gradients[:, :, k]
                    var += np.diag(g @ cov @ g.T)
                expected = (point_wc.sem, point_wc.zz_sem, point_wc.xx_sem, point_wc.witness_sem)
                delta = float(np.max(abs(np.sqrt(var)-expected)))
                if not delta < 1e-10:
                    raise ValueError("covariance mismatch")
                worst = max(worst, delta)
        if any(stream.read(1) for stream in (memory, counts, scores)):
            raise ValueError("unexpected trailing records")
    print("replay jobs words max SEM discrepancy min diagonal max condition", len(jobs), shots, worst, min_diag, max_cond)
    print("overlapping failure sets", dict(Counter(wc_failures(job) for job in jobs)))
    print("both accuracy only, raw / scale 1 / primary / quadratic",
          [sum(len(job)==2 and all(abs(row[k]) <= .0016 for row in
               [(p.raw_error, p.scales[0], p.error, p.quadratic) for p in job]) for job in jobs) for k in range(4)])
    for j in (0, 1):
        valid = [job[j] for job in jobs if job]
        if valid:
            print("point min/max SEM mEh", j, min(a.sem for a in valid)*1000, max(a.sem for a in valid)*1000)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="fresh local evidence directory")
    parser.add_argument("--wc", action="store_true", help="registered WC spectral forecast")
    args = parser.parse_args()
    (wc_forecast if args.wc else forecast)(args.output)
