"""The Schwinger gate circuit reproduces the exact rational automaton (statevector, no noise)."""

import numpy as np
import pytest

pytest.importorskip("qiskit")
from qiskit.quantum_info import Statevector  # noqa: E402

from simtheory.contracts import schwinger as sw  # noqa: E402
from simtheory.quantum import schwinger_circuit as sc  # noqa: E402


@pytest.mark.parametrize("params", [sw.Params(4), sw.Params(6), sw.Params(4).free(), sw.Params(2),
                                    sw.Params(4, (4, 3, 5), 1, 2, 1)])
@pytest.mark.parametrize("final_diagonal", [False, True])
def test_statevector_equals_exact_reference_up_to_a_global_phase(params, final_diagonal):
    for ticks in (1, 2, 5):
        sv = Statevector(sc.schwinger_circuit(ticks, params, final_diagonal=final_diagonal)).data
        ref = np.zeros_like(sv)
        for z, a in sc.reference_amplitudes(ticks, params, final_diagonal).items():
            ref[z] = a
        assert abs(abs(np.vdot(ref, sv)) - 1) < 1e-10


def test_measured_circuit_shape_and_gate_budget():
    qc = sc.schwinger_circuit(3, measure=True)
    ops = qc.count_ops()
    assert qc.num_qubits == 4 and qc.num_clbits == 4 and ops["measure"] == 4
    assert ops["xx_plus_yy"] == 9 and ops["rzz"] == 6      # 3 bonds x 3 ticks; 3 pairs x 2 diagonals (last dropped)
    assert sc.schwinger_circuit(3, final_diagonal=True).count_ops()["rzz"] == 9
