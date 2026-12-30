"""Check Registration A gate order in CI even without the optional Qiskit SDK."""

import sys
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest

from simtheory import quantum
from simtheory.quantum import qblock as qb
from simtheory.quantum import qblock_fixtures as fixtures


@pytest.mark.parametrize("basis", qb.NEUTRAL)
def test_prepared_gates_and_readout(basis: int, monkeypatch: pytest.MonkeyPatch) -> None:
    # Capture the public gate calls. An exact quarter-radian test unit exposes
    # every signed coefficient without depending on floating-point trig.
    circuit = Mock()
    monkeypatch.setitem(sys.modules, "qiskit", SimpleNamespace(QuantumCircuit=circuit))
    monkeypatch.setitem(sys.modules, "qiskit.circuit.library", SimpleNamespace(XXPlusYYGate=lambda theta: ("XY", theta)))
    monkeypatch.setattr(quantum, "schwinger_circuit", SimpleNamespace(alpha=lambda params: 0.25), raising=False)
    prepared = fixtures.schwinger_prepared(basis)
    circuit.assert_called_once_with(4, 4, name=f"schwinger_n4_t2_basis{basis}")
    flips = [call.x(i) for i in range(4) if (basis >> i) & 1]
    hops = [call.append(("XY", 1.0), [i, i + 1]) for i in (0, 2, 1)]
    phase = [
        call.rz(1.25, 0), call.rz(0.25, 1), call.rz(0.75, 2), call.rz(-0.25, 3),
        call.rzz(1.0, 0, 1), call.rzz(0.5, 0, 2), call.rzz(0.5, 1, 2),
    ]
    readout = call.measure(range(4), range(4))
    assert prepared.method_calls == [*flips, *hops, *phase, *hops, readout]


def test_vacuum_without_evolution(monkeypatch: pytest.MonkeyPatch) -> None:
    circuit = Mock()
    monkeypatch.setitem(sys.modules, "qiskit", SimpleNamespace(QuantumCircuit=circuit))
    control = fixtures.control_circuit()
    circuit.assert_called_once_with(4, 4, name="control_vacuum_readout")
    assert control.method_calls == [call.x(0), call.x(2), call.measure(range(4), range(4))]
