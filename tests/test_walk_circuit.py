"""The walk circuit reproduces the exact integer quantum walk (statevector, no noise)."""

import numpy as np
import pytest

pytest.importorskip("qiskit")
from qiskit.quantum_info import Statevector  # noqa: E402

from simtheory.quantum import walk_circuit as wc  # noqa: E402


@pytest.mark.parametrize("n_pos,ticks,start", [(2, 1, "L"), (3, 3, "L"), (3, 3, "sym"),
                                               (4, 7, "L"), (5, 12, "sym")])
def test_statevector_equals_exact_reference(n_pos, ticks, start):
    sv = Statevector(wc.walk_circuit(n_pos, ticks, start)).data
    ref = np.zeros_like(sv)
    for i, a in wc.reference_amplitudes(n_pos, ticks, start).items():
        ref[i] = a
    assert np.allclose(sv, ref, atol=1e-10, rtol=0.0)


def test_position_distribution_and_tv():
    n, t = 4, 6
    sv = Statevector(wc.walk_circuit(n, t, "sym"))
    probs = sv.probabilities_dict()
    dist: dict[int, float] = {}
    for bits, p in probs.items():
        x = int(bits, 2) >> 1
        dist[x] = dist.get(x, 0.0) + p
    assert wc.total_variation(dist, wc.reference_distribution(n, t, "sym")) < 1e-10


def test_wrap_guard():
    with pytest.raises(ValueError):
        wc.walk_circuit(3, 4)


@pytest.mark.parametrize("ticks,start", [(1, "L"), (3, "sym"), (4, "L"), (7, "sym"), (8, "sym"), (15, "L"), (16, "sym")])
@pytest.mark.parametrize("grow", [False, True])
def test_steps_encoding_equals_exact_reference(ticks, start, grow):
    sv = Statevector(wc.walk_circuit_steps(ticks, start, grow=grow)).data
    ref = np.zeros_like(sv)
    for i, a in wc.reference_amplitudes_steps(ticks, start).items():
        ref[i] = a
    assert np.allclose(sv, ref, atol=1e-10, rtol=0.0)


def test_grow_saves_gates():
    from qiskit import transpile
    for t in (4, 7):
        full = transpile(wc.walk_circuit_steps(t, "sym"), basis_gates=["cz", "sx", "rz", "x"], optimization_level=1)
        grow = transpile(wc.walk_circuit_steps(t, "sym", grow=True), basis_gates=["cz", "sx", "rz", "x"],
                         optimization_level=1)
        assert grow.count_ops()["cz"] < full.count_ops()["cz"]
