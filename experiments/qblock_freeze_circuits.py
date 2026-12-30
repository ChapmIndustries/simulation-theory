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

from simtheory.quantum import qblock as qb
from simtheory.quantum.qblock_fixtures import _prepare_basis as _prepare_basis, control_circuit, schwinger_prepared

OUTDIR = Path(__file__).resolve().parents[1] / "experiments" / "frozen_circuits_regA"
MANIFEST = OUTDIR / "manifest.json"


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
