"""Hadamard walk measured in the momentum basis: the circuit of the phase-sensitive witness.

The pre-registered hardware test of the walk (simtheory.quantum.record) reads the register y (number
of right moves) in the computational basis. That reading cannot tell the walk's final state from the
same state with every phase between different y erased. This circuit can: after t ticks of the
"steps-grow" walk it applies a quantum Fourier transform to the y register and then measures, so the
counts are the joint distribution of (momentum k, coin c). Its exact prediction comes from the same
integer contract (simtheory.quantum.momentum_record.momentum_target).

Qubit order as in walk_circuit: qubit 0 is the coin, qubits 1..m hold y, little-endian. The Fourier
transform is written out gate by gate and leaves out the final swaps: the measured register, read with
its bits reversed, is k, and

    amplitude(k, c) = (1 / sqrt N) * sum over y of a_c(y) * exp(+2 pi i k y / N),    N = 2^m.

Requires the optional dependency qiskit (pip install simtheory[quantum]).
"""

from __future__ import annotations

import math

from qiskit import QuantumCircuit

from simtheory.quantum import walk_circuit as wc


def fourier_no_swaps(qc: QuantumCircuit, reg: list[int]) -> None:
    """Quantum Fourier transform on `reg` (little-endian) without the final swaps."""
    for j in range(len(reg) - 1, -1, -1):
        qc.h(reg[j])
        for k in range(j - 1, -1, -1):
            qc.cp(math.pi / 2 ** (j - k), reg[k], reg[j])


def momentum_circuit(ticks: int, start: str = "L", measure: bool = False) -> QuantumCircuit:
    """t ticks of the steps-grow walk, then the Fourier transform of the y register."""
    walk = wc.walk_circuit_steps(ticks, start=start, measure=False, grow=True)
    m = walk.num_qubits - 1
    qc = QuantumCircuit(m + 1, m + 1 if measure else 0, name=f"hwalk_momentum_t{ticks}_{start}")
    qc.compose(walk, inplace=True)
    fourier_no_swaps(qc, list(range(1, m + 1)))
    if measure:
        qc.measure(range(m + 1), range(m + 1))
    return qc
