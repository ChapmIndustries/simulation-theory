"""Shared synthetic quantum-block fixtures and Registration A circuit builders.

The synthetic records are independent of Qiskit. Only building a quantum
circuit requires the optional SDK, and no builder contacts a provider.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from simtheory.contracts import schwinger as sw
from simtheory.quantum import qblock as qb

if TYPE_CHECKING:
    from qiskit import QuantumCircuit

SEED = bytes.fromhex("00" * 31 + "2a")
REGION = bytes.fromhex("51" * 32)
BLOCKS = 6
NOISE = 60  # per mille of shots replaced by a uniform word: a stand-in for device noise


def side(basis: int) -> qb.Sidecars:
    return qb.Sidecars(b"synthetic logical circuit, input %d" % basis, b"synthetic executed circuit, input %d" % basis,
                       b"synthetic calibration")


def setup() -> tuple[qb.Genesis, qb.Manifest]:
    manifest = qb.Manifest(tuple((b, b, qb.H(qb.P_LOGICAL, side(b).logical)) for b in qb.NEUTRAL))
    return qb.Genesis(SEED, manifest.digest(), REGION), manifest


def build() -> dict[str, object]:
    genesis, manifest = setup()
    chain = qb.Chain.start(genesis, manifest)
    blocks: list[dict[str, object]] = []
    for n in range(BLOCKS):
        counts = qb.synthetic_counts(chain.basis, SEED + bytes([n]), NOISE)
        rec = chain.build(counts, "synthetic", f"job-{n}", chain.basis, side(chain.basis))
        data = rec.to_bytes()
        nxt = chain.advance(data, side(chain.basis))
        blocks.append({"height": rec.height, "input_basis": rec.input_basis, "counts": list(counts),
                       "neutral_shots": rec.neutral_shots, "tv_numerator": rec.tv_numerator,
                       "successor_basis": rec.successor_basis, "record": data.hex(), "hash": rec.hash().hex(),
                       "logical": side(rec.input_basis).logical.hex(), "executed": side(rec.input_basis).executed.hex(),
                       "calibration": side(rec.input_basis).calibration.hex()})
        chain = nxt
    # records a validator must refuse as block 1 (each differs from the honest block 1 in one way)
    c0 = qb.Chain.start(genesis, manifest)
    honest = qb.Record.from_bytes(bytes.fromhex(str(blocks[0]["record"])))
    other = next(b for b in qb.NEUTRAL if b != honest.successor_basis and honest.counts[b] > 0)
    bad = {
        "wrong-successor": replace(honest, successor_basis=other, successor_state_root=qb.state_root(REGION, other)),
        "wrong-successor-root": replace(honest, successor_state_root=bytes(32)),
        "false-verdict": replace(honest, verdict=0),
        "false-tv": replace(honest, tv_numerator=honest.tv_numerator - 1),
        "false-neutral-shots": replace(honest, neutral_shots=honest.neutral_shots + 1),
        "wrong-parent": replace(honest, parent_hash=bytes(32)),
        "wrong-height": replace(honest, height=2),
        "wrong-input": replace(honest, input_basis=6),
        "wrong-denominator": replace(honest, reference_denominator=999_999),
        "one-count-moved": replace(honest, counts=tuple(c + (1 if i == 3 else -1 if i == 5 else 0)
                                                           for i, c in enumerate(honest.counts))),
    }
    rejects: list[dict[str, str]] = []
    for name, rec in bad.items():
        try:
            c0.advance(rec.to_bytes(), side(5))
        except qb.Reject as e:
            rejects.append({"id": name, "record": rec.to_bytes().hex(), "reason": str(e)})
        else:
            raise SystemExit(f"forged record {name} was accepted")
    return {"contract": "CONTRACT_QuantumBlock_v0.1", "note": "synthetic histograms, not hardware data",
            "genesis": genesis.to_bytes().hex(), "genesis_hash": genesis.hash().hex(),
            "manifest": manifest.to_bytes().hex(), "model": qb.model_bytes().hex(),
            "reference_weights": {str(b): [qb.reference_weights(b)[k] for k in qb.NEUTRAL] for b in qb.NEUTRAL},
            "state_roots": {str(b): qb.state_root(REGION, b).hex() for b in qb.NEUTRAL},
            "blocks": blocks, "tip": chain.tip.hex(), "final_basis": chain.basis, "rejected_as_block_1": rejects}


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
