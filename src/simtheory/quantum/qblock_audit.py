"""Experimental auditor for amendment QB-06.

Given a frozen manifest and a directory of frozen circuit files (executed-circuit and
calibration sidecars fixed in advance), the auditor:

- rejects a record whose executed-circuit or calibration sidecar is self-consistent
  (its digest matches the digest stored in the record) but differs from the bytes
  fixed in advance in the frozen directory;
- rejects a job label reused across records;
- accepts the six golden blocks when the frozen directory contains the matching sidecars.

This closes the P1-QB65-01 self-consistent sidecar substitution attack: verify_record
accepts a substituted sidecar whose digest was recomputed and written into the record;
the auditor rejects it because the bytes do not match the frozen files.
"""

from __future__ import annotations

import json
from pathlib import Path

from simtheory.ledger import H
from simtheory.quantum import qblock as qb

P_EXECUTED = qb.P_EXECUTED
P_CALIB = qb.P_CALIB


class AuditReject(ValueError):
    """The record fails the experimental auditor."""


def load_frozen(frozen_dir: Path) -> dict[int, tuple[bytes, bytes]]:
    """Load frozen executed-circuit and calibration bytes keyed by circuit_index.

    Expected layout: frozen_dir / f"circuit_{index}_executed.bin" and
    frozen_dir / f"circuit_{index}_calib.bin", or a manifest.json listing them.
    For the golden-block test we also accept a simple JSON index.
    """
    frozen: dict[int, tuple[bytes, bytes]] = {}
    index_path = frozen_dir / "index.json"
    if index_path.exists():
        index = json.loads(index_path.read_text())
        for entry in index:
            idx = entry["circuit_index"]
            executed = (frozen_dir / entry["executed"]).read_bytes()
            calib = (frozen_dir / entry["calibration"]).read_bytes()
            frozen[idx] = (executed, calib)
        return frozen
    # fallback: scan circuit_*_executed.bin
    for p in frozen_dir.glob("circuit_*_executed.bin"):
        idx = int(p.stem.split("_")[1])
        executed = p.read_bytes()
        calib_path = frozen_dir / f"circuit_{idx}_calib.bin"
        if not calib_path.exists():
            raise AuditReject(f"missing calibration for circuit {idx}")
        frozen[idx] = (executed, calib_path.read_bytes())
    return frozen


def audit_record(
    record_bytes: bytes,
    sidecar: qb.Sidecars,
    frozen: dict[int, tuple[bytes, bytes]],
    seen_jobs: set[tuple[str, str]],
) -> qb.Record:
    """Audit one record against the frozen circuit files.

    Checks self-consistency of the provided sidecar digests, then equality against
    the frozen bytes, and uniqueness of the job label.
    """
    rec = qb.Record.from_bytes(record_bytes)
    # self-consistency of the sidecar that was supplied with the record
    if H(P_EXECUTED, sidecar.executed) != rec.executed_circuit_digest:
        raise AuditReject("executed sidecar digest does not match the record")
    if H(P_CALIB, sidecar.calibration) != rec.calibration_digest:
        raise AuditReject("calibration sidecar digest does not match the record")
    # now the frozen-bytes check (QB-06)
    if rec.circuit_index not in frozen:
        raise AuditReject(f"no frozen circuit file for index {rec.circuit_index}")
    frozen_exec, frozen_calib = frozen[rec.circuit_index]
    if sidecar.executed != frozen_exec:
        raise AuditReject("executed circuit differs from the bytes fixed in advance")
    if sidecar.calibration != frozen_calib:
        raise AuditReject("calibration sidecar differs from the bytes fixed in advance")
    # job label uniqueness
    key = (rec.backend_name, rec.job_id)
    if key in seen_jobs:
        raise AuditReject(f"job label {rec.job_id} reused across records")
    seen_jobs.add(key)
    return rec


def audit_golden(golden_path: Path, frozen_dir: Path) -> list[qb.Record]:
    """Accept the six golden blocks when the frozen directory matches their sidecars."""
    golden = json.loads(golden_path.read_text())
    frozen = load_frozen(frozen_dir)
    seen: set[tuple[str, str]] = set()
    accepted = []
    for block in golden["blocks"]:
        data = bytes.fromhex(block["record"])
        side = qb.Sidecars(
            bytes.fromhex(block["logical"]),
            bytes.fromhex(block["executed"]),
            bytes.fromhex(block["calibration"]),
        )
        rec = audit_record(data, side, frozen, seen)
        accepted.append(rec)
    if len(accepted) != 6:
        raise AuditReject(f"expected 6 golden blocks, got {len(accepted)}")
    return accepted
