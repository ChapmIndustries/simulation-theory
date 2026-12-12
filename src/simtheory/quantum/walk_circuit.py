"""Gate-model circuit for the Hadamard walk, checked against the exact integer contract.

Draft CONTRACT_QuantumWalk_v0.1 section 5 (hardware plan): a position register of n qubits on a
cycle of 2^n sites plus one coin qubit; each tick is a Hadamard on the coin, then an increment
of the position controlled on coin |R> = |1> and a decrement controlled on coin |L> = |0>. For
t < 2^(n-1) ticks the walk never wraps, so the circuit's output must equal the exact reference
(simtheory.contracts.quantum_walk) with site x stored as x mod 2^n.

Qubit order: qubit 0 is the coin, qubits 1..n hold the position in little-endian binary.
Requires the optional dependency qiskit (pip install simtheory[quantum]).
"""

from __future__ import annotations

import math

from qiskit import QuantumCircuit

from simtheory.contracts import quantum_walk as qw


def _increment(qc: QuantumCircuit, pos: list[int], controls: list[int]) -> None:
    """x -> x + 1 (mod 2^n) on `pos`, controlled on every qubit in `controls` being |1>."""
    for j in range(len(pos) - 1, -1, -1):
        ctrl = controls + pos[:j]
        if ctrl:
            qc.mcx(ctrl, pos[j])
        else:
            qc.x(pos[j])


def walk_circuit(n_pos: int, ticks: int, start: str = "L", measure: bool = False) -> QuantumCircuit:
    """Hadamard walk for `ticks` steps on a cycle of 2^n_pos sites, walker starting at x = 0.

    start "L": coin |L>; "sym": (|L> + i|R>)/sqrt2, the symmetric start.
    """
    if ticks >= 2 ** (n_pos - 1):
        raise ValueError("the walk would wrap around the cycle: use more position qubits")
    coin, pos = 0, list(range(1, n_pos + 1))
    qc = QuantumCircuit(n_pos + 1, n_pos + 1 if measure else 0, name=f"hwalk_n{n_pos}_t{ticks}_{start}")
    if start == "sym":
        qc.h(coin)
        qc.s(coin)
    elif start != "L":
        raise ValueError("start must be 'L' or 'sym'")
    for _ in range(ticks):
        qc.h(coin)
        _increment(qc, pos, [coin])            # coin |1> = R moves right
        qc.x(coin)
        for p in pos:                          # decrement = NOT, increment, NOT
            qc.x(p)
        _increment(qc, pos, [coin])            # coin |0> = L moves left
        for p in pos:
            qc.x(p)
        qc.x(coin)
    if measure:
        qc.measure(range(n_pos + 1), range(n_pos + 1))
    return qc


def steps_register_size(ticks: int) -> int:
    return max(1, (ticks).bit_length())


def walk_circuit_steps(ticks: int, start: str = "L", measure: bool = False, grow: bool = False) -> QuantumCircuit:
    """Cheaper encoding: store y = number of right moves so far, so x = 2y - t.

    Every tick is y -> y + c (one increment controlled on the coin), on only
    ceil(log2(t + 1)) qubits, with no decrement and no wrap. Same physics, far fewer gates.

    grow=True: before tick k (1-based) y <= k - 1, so after it y <= k and no carry can reach a bit
    above bit_length(k) - 1. The increment then acts only on the low bit_length(k) bits; the higher
    bits are still |0> and are left alone. Exactly the same unitary on the reachable states, fewer
    gates (tick 1 is a single CNOT).
    """
    m = steps_register_size(ticks)
    coin, reg = 0, list(range(1, m + 1))
    qc = QuantumCircuit(m + 1, m + 1 if measure else 0, name=f"hwalk_steps_t{ticks}_{start}{'_grow' if grow else ''}")
    if start == "sym":
        qc.h(coin)
        qc.s(coin)
    elif start != "L":
        raise ValueError("start must be 'L' or 'sym'")
    for k in range(1, ticks + 1):
        qc.h(coin)
        _increment(qc, reg[: k.bit_length()] if grow else reg, [coin])
    if measure:
        qc.measure(range(m + 1), range(m + 1))
    return qc


def steps_to_position(y: int, ticks: int) -> int:
    return 2 * y - ticks


def reference_amplitudes_steps(ticks: int, start: str = "L") -> dict[int, complex]:
    """Exact amplitudes for walk_circuit_steps, indexed like a qiskit statevector."""
    left, right = ((1, 0), (0, 0)) if start == "L" else ((1, 0), (0, 1))
    w = qw.run(ticks, left, right)
    scale = 1 / math.sqrt((2 ** ticks) * w.n0)
    out = {}
    for x, (l, r) in w.cells.items():
        y = (x + ticks) // 2
        if l != qw.ZERO:
            out[(y << 1) | 0] = complex(*l) * scale
        if r != qw.ZERO:
            out[(y << 1) | 1] = complex(*r) * scale
    return out


def reference_amplitudes(n_pos: int, ticks: int, start: str = "L") -> dict[int, complex]:
    """Exact amplitudes from the integer contract, indexed like a qiskit statevector."""
    left, right = ((1, 0), (0, 0)) if start == "L" else ((1, 0), (0, 1))
    w = qw.run(ticks, left, right)
    scale = 1 / math.sqrt((2 ** ticks) * w.n0)
    out = {}
    size = 2 ** n_pos
    for x, (l, r) in w.cells.items():
        base = (x % size) << 1
        if l != qw.ZERO:
            out[base | 0] = complex(*l) * scale
        if r != qw.ZERO:
            out[base | 1] = complex(*r) * scale
    return out


def reference_distribution(n_pos: int, ticks: int, start: str = "L") -> dict[int, float]:
    """Exact position distribution keyed by the measured position register value (x mod 2^n)."""
    left, right = ((1, 0), (0, 0)) if start == "L" else ((1, 0), (0, 1))
    w = qw.run(ticks, left, right)
    size = 2 ** n_pos
    return {x % size: float(p) for x, p in w.distribution().items()}


def total_variation(p: dict[int, float], q: dict[int, float]) -> float:
    keys = set(p) | set(q)
    return 0.5 * sum(abs(p.get(k, 0.0) - q.get(k, 0.0)) for k in keys)
