"""The frozen Registration A circuits compute the contract's reference distribution.

Written by Claude as an independent check of the circuit files Grok delivered: each
frozen physics circuit, simulated exactly, must give the same two-tick distribution
that `qblock.reference_weights` derives from the integer Schwinger contract, and the
committed manifest must equal a fresh regeneration byte for byte.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pytest

pytest.importorskip("qiskit")

from qiskit.quantum_info import Statevector  # noqa: E402

from simtheory.quantum import qblock as qb  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments"))
import qblock_freeze_circuits as freeze  # noqa: E402

FROZEN = ROOT / "experiments" / "frozen_circuits_regA"


def test_committed_manifest_equals_regeneration(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    committed = json.loads((FROZEN / "manifest.json").read_text())
    monkeypatch.setattr(freeze, "OUTDIR", tmp_path)
    monkeypatch.setattr(freeze, "MANIFEST", tmp_path / "manifest.json")
    assert freeze.write_all() == committed["circuits"]
    for name, digest in committed["circuits"].items():
        assert hashlib.sha256((FROZEN / name).read_bytes()).hexdigest() == digest


@pytest.mark.parametrize("basis", qb.NEUTRAL)
def test_frozen_circuit_matches_reference_weights(basis: int) -> None:
    # The OpenQASM 3 importer is not in the locked environment, so the circuit object that
    # the freezer serialises is simulated; the manifest test above ties the files to it.
    circuit = freeze.schwinger_prepared(basis)
    circuit.remove_final_measurements()
    probs = Statevector(circuit).probabilities_dict()
    got = {int(bits, 2): p for bits, p in probs.items() if p > 1e-12}
    assert set(got) <= set(qb.NEUTRAL)
    want = qb.reference_weights(basis)
    for b in qb.NEUTRAL:
        assert abs(got.get(b, 0.0) - want[b] / qb.DENOMINATOR) < 2 / qb.DENOMINATOR, (basis, b)


def test_control_circuit_is_the_vacuum() -> None:
    circuit = freeze.control_circuit()
    circuit.remove_final_measurements()
    probs = Statevector(circuit).probabilities_dict()
    assert {int(bits, 2) for bits, p in probs.items() if p > 1e-12} == {qb.VACUUM}
