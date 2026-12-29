"""Offline QuantumH2 draft. No provider imports, credentials or job submission."""

from __future__ import annotations

from dataclasses import dataclass
from math import exp, fsum, hypot, isfinite, lgamma, log, log1p, sqrt
from typing import TYPE_CHECKING

from simtheory.quantum.h2_curve import EH_EV, GRID, atom_energy, hamiltonian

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
    main()
