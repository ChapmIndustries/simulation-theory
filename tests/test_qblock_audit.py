"""Tests for the experimental auditor of amendment QB-06.

Shows that the P1-QB65-01 self-consistent sidecar substitution succeeds against
verify_record and fails against the auditor, that a reused job label is rejected,
and that the six golden blocks are accepted when the frozen directory matches.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from simtheory.quantum import qblock as qb
from simtheory.quantum import qblock_audit as audit

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "tests" / "golden" / "quantum_block_v0_1.json"


def _setup_frozen(tmp_path: Path) -> Path:
    """Create a frozen directory containing the exact sidecars of the six golden blocks."""
    golden = json.loads(GOLDEN.read_text())
    frozen = tmp_path / "frozen"
    frozen.mkdir()
    index = []
    for _i, block in enumerate(golden["blocks"]):
        executed = bytes.fromhex(block["executed"])
        calib = bytes.fromhex(block["calibration"])
        (frozen / f"circuit_{block['input_basis']}_executed.bin").write_bytes(executed)
        (frozen / f"circuit_{block['input_basis']}_calib.bin").write_bytes(calib)
        index.append({
            "circuit_index": block["input_basis"],
            "executed": f"circuit_{block['input_basis']}_executed.bin",
            "calibration": f"circuit_{block['input_basis']}_calib.bin",
        })
    (frozen / "index.json").write_text(json.dumps(index))
    return frozen


def test_accepts_six_golden_blocks(tmp_path: Path) -> None:
    frozen = _setup_frozen(tmp_path)
    accepted = audit.audit_golden(GOLDEN, frozen)
    assert len(accepted) == 6
    assert all(r.verdict == 1 for r in accepted)


def test_rejects_self_consistent_sidecar_substitution(tmp_path: Path) -> None:
    """P1-QB65-01: substitution that verify_record accepts is rejected by the auditor."""
    golden = json.loads(GOLDEN.read_text())
    block = golden["blocks"][0]
    data = bytes.fromhex(block["record"])
    original_side = qb.Sidecars(
        bytes.fromhex(block["logical"]),
        bytes.fromhex(block["executed"]),
        bytes.fromhex(block["calibration"]),
    )
    # build a substituted executed circuit whose digest we recompute and write into the record
    substituted_executed = b"substituted executed circuit bytes that are self-consistent"
    rec = qb.Record.from_bytes(data)
    # create a new record with the new digest (self-consistent with the new sidecar)
    new_rec = qb.Record(
        rec.parent_hash, rec.height, rec.region_id, rec.parent_state_root,
        rec.model_digest, rec.manifest_digest, rec.logical_circuit_digest,
        qb.H(qb.P_EXECUTED, substituted_executed),  # new digest
        rec.calibration_digest, rec.backend_name, rec.job_id, rec.input_basis,
        rec.shots, rec.counts, rec.neutral_shots, rec.particle_sum, rec.field_energy_sum,
        rec.tv_numerator, rec.reference_denominator, rec.successor_basis,
        rec.successor_state_root, rec.verdict, rec.circuit_index,
    )
    new_data = new_rec.to_bytes()
    new_side = qb.Sidecars(original_side.logical, substituted_executed, original_side.calibration)
    # verify_record accepts the self-consistent substitution (it only checks digest match)
    # We need a chain that can verify it; use the genesis from golden via demo
    import importlib.util
    import sys
    _spec = importlib.util.spec_from_file_location("quantum_block_demo", ROOT / "experiments" / "quantum_block_demo.py")
    demo = importlib.util.module_from_spec(_spec)
    sys.modules["quantum_block_demo"] = demo
    _spec.loader.exec_module(demo)
    genesis, manifest = demo.setup()
    chain = qb.Chain.start(genesis, manifest)
    # the original record verifies
    chain.verify_record(data, original_side)
    # the substituted one also verifies (self-consistent)
    chain.verify_record(new_data, new_side)
    # the auditor rejects it
    frozen = _setup_frozen(tmp_path)
    frozen_map = audit.load_frozen(frozen)
    seen: set = set()
    with pytest.raises(audit.AuditReject, match="differs from the bytes fixed in advance"):
        audit.audit_record(new_data, new_side, frozen_map, seen)


def test_rejects_reused_job_label(tmp_path: Path) -> None:
    frozen = _setup_frozen(tmp_path)
    frozen_map = audit.load_frozen(frozen)
    golden = json.loads(GOLDEN.read_text())
    block = golden["blocks"][0]
    data = bytes.fromhex(block["record"])
    side = qb.Sidecars(
        bytes.fromhex(block["logical"]),
        bytes.fromhex(block["executed"]),
        bytes.fromhex(block["calibration"]),
    )
    seen: set = set()
    audit.audit_record(data, side, frozen_map, seen)
    # second time with same job is rejected
    with pytest.raises(audit.AuditReject, match="reused"):
        audit.audit_record(data, side, frozen_map, seen)
