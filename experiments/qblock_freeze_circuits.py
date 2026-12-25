"""FILE: experiments/qblock_freeze_circuits.py
Write the OpenQASM 3 text of every circuit Registration A needs, deterministic byte for byte,
together with a manifest of sha256 digests.

Registration A (quantum-block-schwinger-four-site-v1) needs the four-site two-tick Schwinger
circuits prepared in each of the six neutral basis states, plus one control circuit
(vacuum preparation with no evolution, readout control).

qiskit version used: 2.6.3
We avoid calls whose output depends on the version where possible: circuit construction uses
only the public QuantumCircuit API and fixed angles; qasm3.dumps is called with default
settings that are stable for this version. The test regenerates the files and compares digests.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import TYPE_CHECKING

from simtheory.contracts import schwinger as sw
from simtheory.quantum import qblock as qb

if TYPE_CHECKING:
    from qiskit import QuantumCircuit

OUTDIR = Path(__file__).resolve().parents[1] / "experiments" / "frozen_circuits_regA"
MANIFEST = OUTDIR / "manifest.json"


def _prepare_basis(qc: QuantumCircuit, basis: int) -> None:
    """Prepare the computational basis state whose bits are set in `basis` (qubit 0 = LSB)."""
    for q in range(4):
        if basis & (1 << q):
            qc.x(q)


def schwinger_prepared(basis: int, ticks: int = 2) -> QuantumCircuit:
    """Four-site two-tick Schwinger circuit starting from a prepared basis state (not the vacuum)."""
    from qiskit import QuantumCircuit
    from qiskit.circuit.library import XXPlusYYGate

    from simtheory.quantum import schwinger_circuit as sc

    p = sw.Params()
    al = sc.alpha(p)
    qc = QuantumCircuit(4, 4, name=f"schwinger_n4_t{ticks}_basis{basis}")
    _prepare_basis(qc, basis)
    one, two = sw.diagonal_coefficients(p)
    bonds = [0, 2, 1]  # even then odd
    for k in range(ticks):
        for b in bonds:
            qc.append(XXPlusYYGate(2 * p.hop * al), [b, b + 1])
        if k < ticks - 1:  # no final diagonal (does not affect Z probabilities)
            for q, c in one.items():
                qc.rz(2 * al * float(c), q)
            for (q0, q1), c in two.items():
                qc.rzz(2 * al * float(c), q0, q1)
    qc.measure(range(4), range(4))
    return qc


def control_circuit() -> QuantumCircuit:
    """Readout control: prepare the vacuum (basis 5) and measure with no evolution."""
    from qiskit import QuantumCircuit

    qc = QuantumCircuit(4, 4, name="control_vacuum_readout")
    _prepare_basis(qc, qb.VACUUM)
    qc.measure(range(4), range(4))
    return qc


def write_all() -> dict[str, str]:
    """Write every circuit as OpenQASM 3 and return the name -> sha256 map."""
    from qiskit import qasm3

    OUTDIR.mkdir(parents=True, exist_ok=True)
    digests: dict[str, str] = {}
    # six prepared-basis physics circuits
    for basis in qb.NEUTRAL:
        qc = schwinger_prepared(basis)
        qasm = qasm3.dumps(qc)
        # ensure deterministic trailing newline
        if not qasm.endswith("\n"):
            qasm += "\n"
        path = OUTDIR / f"physics_basis_{basis}.qasm"
        path.write_text(qasm)
        digests[path.name] = hashlib.sha256(qasm.encode()).hexdigest()
    # control
    qc = control_circuit()
    qasm = qasm3.dumps(qc)
    if not qasm.endswith("\n"):
        qasm += "\n"
    path = OUTDIR / "control_vacuum.qasm"
    path.write_text(qasm)
    digests[path.name] = hashlib.sha256(qasm.encode()).hexdigest()
    # manifest
    manifest = {
        "registration": "quantum-block-schwinger-four-site-v1",
        "qiskit_version": "2.6.3",
        "circuits": digests,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    return digests


def main() -> None:
    digests = write_all()
    print(f"Wrote {len(digests)} circuits to {OUTDIR}")
    for name, d in sorted(digests.items()):
        print(f"  {name}: {d}")


if __name__ == "__main__":
    main()
