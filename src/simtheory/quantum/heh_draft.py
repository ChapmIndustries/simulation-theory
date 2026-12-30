"""VC, offline HeH+ only. Fixed readout calibration, grouped energy and witness."""

from __future__ import annotations

import hashlib
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass
from math import ceil, isfinite
from pathlib import Path
from typing import TYPE_CHECKING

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


def uncertainty(cal: np.ndarray, f: np.ndarray, p: np.ndarray, w: np.ndarray) -> np.ndarray:
    """cal[j] is observed given true j. q[k,g] is the gradient wrt frequency g."""
    q = w @ np.linalg.inv(cal.T)
    d = np.einsum("gj,kgo->kjo", p, q)

    def var(prob: np.ndarray, grad: np.ndarray, shots: tuple[int, ...]) -> np.ndarray:
        residual = grad - (grad * prob).sum(axis=2, keepdims=True)
        return (((residual**2 * prob).sum(axis=2)) / (np.array(shots)-1)).sum(axis=1)

    return np.sqrt(var(f, q, SHOTS) + var(cal, d, CAL))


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
    for batch in range(32):
        block: list[dict[int, list[str]]] = [{} for _ in range(16)]
        for group, n in enumerate(sorted({s.shots for s in specs})):
            idx = [i for i, s in enumerate(specs) if s.shots == n]
            payload = [isa[i] for i in idx]*16
            seed = 29100000 + 10000*batch + group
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


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="fresh local evidence directory")
    forecast(parser.parse_args().output)
