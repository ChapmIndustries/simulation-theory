"""The momentum circuit reproduces the exact momentum prediction (statevector, no noise)."""

import pytest

pytest.importorskip("qiskit")
from qiskit.quantum_info import Statevector  # noqa: E402

from simtheory.quantum import momentum_circuit as mc  # noqa: E402
from simtheory.quantum import momentum_record as MR  # noqa: E402


@pytest.mark.parametrize("t", range(1, 8))
def test_statevector_probabilities_equal_the_exact_target(t):
    probs = Statevector(mc.momentum_circuit(t)).probabilities()
    m = MR.register_bits(t)
    raw = {format(z, f"0{m + 1}b"): p for z, p in enumerate(probs)}
    got: dict[tuple[int, int], float] = {}
    for bits, p in raw.items():
        (o,) = MR.kc_counts({bits: 1}, t)
        got[o] = got.get(o, 0.0) + p
    q = MR.momentum_target(t)
    assert set(got) == set(q)
    assert all(abs(got[o] - float(q[o])) < 1e-10 for o in q)


def test_measured_circuit_has_one_clbit_per_qubit():
    qc = mc.momentum_circuit(5, measure=True)
    assert qc.num_qubits == qc.num_clbits == 4


@pytest.mark.parametrize("t", range(2, 7))
def test_phase_check_gives_its_momentum_with_certainty(t):
    m = MR.register_bits(t)
    for k in range(2 ** m):
        probs = Statevector(mc.phase_check_circuit(t, k)).probabilities()
        z = max(range(len(probs)), key=lambda i: probs[i])
        assert probs[z] > 1 - 1e-9
        assert MR.phase_result({format(z, f"0{m + 1}b"): 1}, t, k)["ideal_outcome"] == 1
