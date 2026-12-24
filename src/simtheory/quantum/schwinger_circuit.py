"""Gate-model circuit for the exact rational Schwinger automaton (simtheory.contracts.schwinger).

Qubit n is site n. One tick is an XX+YY rotation on the even bonds, then on the odd bonds, then the
diagonal phase as RZ and RZZ rotations whose angles come from the contract's own polynomial
(schwinger.diagonal_coefficients). The circuit's statevector must equal the contract's exact
amplitudes up to one global phase; tests/test_schwinger_circuit.py checks that in CI.

final_diagonal=False drops the last tick's diagonal phase: it cannot change any Z-basis outcome
probability, and on hardware it would cost (N - 1)(N - 2) / 2 two-qubit rotations for nothing.
Requires the optional dependency qiskit (pip install simtheory[quantum]).
"""

from __future__ import annotations

import math

from qiskit import QuantumCircuit
from qiskit.circuit.library import XXPlusYYGate

from simtheory.contracts import schwinger as sw


def alpha(params: sw.Params) -> float:
    a, b, _ = params.triple
    return math.atan2(b, a)


def schwinger_circuit(ticks: int, params: sw.Params | None = None, measure: bool = False,
                      final_diagonal: bool = False) -> QuantumCircuit:
    p = params or sw.Params()
    n, al = p.sites, alpha(p)
    qc = QuantumCircuit(n, n if measure else 0, name=f"schwinger_n{n}_t{ticks}")
    for q in range(0, n, 2):                       # the vacuum: bit 1 on even sites
        qc.x(q)
    one, two = sw.diagonal_coefficients(p)
    bonds = list(range(0, n - 1, 2)) + list(range(1, n - 1, 2))
    for k in range(ticks):
        for b in bonds:
            # qiskit: XXPlusYYGate(t) = exp(-i (t / 2) (XX + YY) / 2); the contract's hop angle is hop * alpha
            qc.append(XXPlusYYGate(2 * p.hop * al), [b, b + 1])
        if final_diagonal or k < ticks - 1:
            for q, c in one.items():
                qc.rz(2 * al * float(c), q)
            for (q0, q1), c in two.items():
                qc.rzz(2 * al * float(c), q0, q1)
    if measure:
        qc.measure(range(n), range(n))
    return qc


def reference_amplitudes(ticks: int, params: sw.Params | None = None,
                         final_diagonal: bool = False) -> dict[int, complex]:
    """The contract's exact amplitudes as floats, indexed like a qiskit statevector."""
    s = sw.run(ticks, params, final_diagonal=final_diagonal)
    return {z: complex(re / s.den, im / s.den) for z, (re, im) in s.amps.items()}


def circuit_from_gates(gates: list[list[object]], sites: int, triple: tuple[int, int, int]) -> QuantumCircuit:
    """Build the measured circuit from a registered gate list (simtheory.quantum.schwinger_v1.logical_gates).

    The gate list is what the record checker regenerates without qiskit, so a circuit built here is tied to
    the registration by construction. Angles are exact rational multiples of alpha, as strings.
    """
    from fractions import Fraction

    al = math.atan2(triple[1], triple[0])
    qc = QuantumCircuit(sites, sites, name="schwinger_registered")
    for name, qubits, angle in gates:
        qs = [int(q) for q in qubits]  # type: ignore[attr-defined]
        th = al * float(Fraction(str(angle)))
        if name == "x":
            qc.x(qs[0])
        elif name == "hop":
            qc.append(XXPlusYYGate(2 * th), qs)
        elif name == "rz":
            qc.rz(th, qs[0])
        elif name == "rzz":
            qc.rzz(th, qs[0], qs[1])
        else:
            raise ValueError(f"unknown registered gate {name!r}")
    qc.measure(range(sites), range(sites))
    return qc
