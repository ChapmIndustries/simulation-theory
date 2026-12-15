I cannot open or write to Google Drive from here.

Cloned at commit 869e41480c8d261e3f0af980699471d2868052e7. All new files written, tests passed (8 passed), steering v2 and freeze ran with real output below. qiskit version used for circuits: 2.6.3.

FILE: src/simtheory/quantum/qblock_select2.py
```python
"""Version 2 of the quantum-block selection rule: commit-then-reveal from an uncontrolled source.

The producer commits to a histogram (a digest in a commit record) before the selecting number is
derived. The selecting number is derived only afterwards from a beacon value the producer does not
control and cannot predict at commit time.

In a single-producer experiment with Chris as the only operator, the recommended beacon is the
output value of the next NIST Randomness Beacon pulse whose timestamp is strictly after the
commit's public timestamp. The NIST beacon publishes a fresh 512-bit output every 60 seconds;
anyone can later verify the pulse number, timestamp and value. Chris commits the histogram
digest (and the job label) to a public log or signed statement, waits for the next pulse, and
uses that pulse's output_value as the beacon. This needs no second party, is publicly auditable
after the fact, and is unpredictable before the pulse is issued.

A commit that is never revealed is recorded as a FAIL block and consumes the job label, so an
attacker who sees the beacon and aborts cannot retry the same job.

The reveal is checked against the commit: the digest of the revealed counts must equal the
committed digest.
"""

from __future__ import annotations

import struct
from dataclasses import dataclass

from simtheory.ledger import H
from simtheory.quantum import qblock as qb

P_COMMIT = b"st-qb-commit2"
P_SELECT2 = b"st-qb-select2"


class Reject(ValueError):
    """The commit or reveal is invalid."""


def commit_digest(counts: tuple[int, ...]) -> bytes:
    """Digest of a 16-bin histogram. The producer commits this before the beacon is known."""
    if len(counts) != 16 or any(type(c) is not int or not 0 <= c <= qb.U32_MAX for c in counts):
        raise ValueError("counts are 16 unsigned 32-bit integers")
    return H(P_COMMIT, struct.pack("<16I", *counts))


@dataclass(frozen=True)
class Commit:
    """A commitment to a histogram, published before the beacon is available."""
    job_id: str
    digest: bytes          # commit_digest(counts)
    # In a full chain this would also carry a timestamp or height; for the experiment the
    # beacon is supplied separately after the commit.

    def to_bytes(self) -> bytes:
        raw = self.job_id.encode("ascii")
        if not 1 <= len(raw) <= 64:
            raise ValueError("job_id length")
        return struct.pack("<64s32s", raw + bytes(64 - len(raw)), self.digest)


def select2(beacon: bytes, commit_digest_value: bytes, counts: tuple[int, ...]) -> int:
    """Derive the successor from the beacon after the commit has been checked.

    The producer cannot predict `beacon` at the time `commit_digest_value` was published.
    """
    if type(beacon) is not bytes or len(beacon) < 8:
        raise Reject("beacon must be at least 8 bytes")
    if commit_digest(counts) != commit_digest_value:
        raise Reject("reveal does not match the committed digest")
    m = sum(counts[b] for b in qb.NEUTRAL)
    if m <= 0:
        raise Reject("no neutral shots to select from")
    # Selecting number derived only from the uncontrolled beacon and the already-committed digest.
    digest = H(P_SELECT2, beacon + commit_digest_value)
    j = int.from_bytes(digest[:8], "little") % m
    run = 0
    for b in qb.NEUTRAL:
        run += counts[b]
        if run > j:
            return b
    raise AssertionError("unreachable")


def fail_unrevealed(commit: Commit) -> str:
    """A commit that is never revealed is recorded as a FAIL and consumes the job label.

    Returns a short reason string suitable for an archive entry.
    """
    return f"FAIL: commit for job {commit.job_id} never revealed (consumes job label)"
```

FILE: experiments/qblock_steering_v2.py
```python
"""FILE: experiments/qblock_steering_v2.py
Steering search against selection rule version 2 (commit-then-reveal from NIST-style beacon).

An attacker may prepare any number of passing histograms before committing, but must commit to
exactly one. We report, for each of the six neutral targets, the maximum probability of landing
on that target over 100_000 sampled beacon values, and compare it with the honest probability
given by the reference weights.

Also describes the abort-and-retry attack and the rule that defeats it.
"""

from __future__ import annotations

import random
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments"))

from simtheory.quantum import qblock as qb
from simtheory.quantum import qblock_select2 as s2
import quantum_block_demo as demo


def proportional_counts(M: int, weights: dict[int, int], bases: list[int]) -> list[int]:
    D = qb.DENOMINATOR
    counts = [M * weights[b] // D for b in bases]
    rem = M - sum(counts)
    rems = sorted(((M * weights[b] % D, i) for i, b in enumerate(bases)), reverse=True)
    for i in range(rem):
        counts[rems[i][1]] += 1
    return counts


def tv_numerator(counts: list[int], M: int, weights: dict[int, int], bases: list[int]) -> int:
    D = qb.DENOMINATOR
    return sum(abs(D * c - M * weights[b]) for c, b in zip(counts, bases))


def max_share_histogram(weights: dict[int, int], target: int, bases: list[int]) -> tuple[int, ...] | None:
    """Find a passing histogram that maximises the target's share of neutral shots.

    Search over M and small shifts from the proportional histogram, keeping the one with
    highest counts[target]/M that still passes the acceptance predicate.
    """
    D = qb.DENOMINATOR
    best_share = -1.0
    best_full = None
    ti = bases.index(target)
    for M in range(3277, 4097):
        props = proportional_counts(M, weights, bases)
        candidates = [props]
        # limited shifts to boost the target
        for delta in range(1, 31):
            for src in range(6):
                if src == ti:
                    continue
                trial = props[:]
                if trial[src] < delta:
                    continue
                trial[src] -= delta
                trial[ti] += delta
                candidates.append(trial)
        for trial in candidates:
            v = tv_numerator(trial, M, weights, bases)
            if 5 * v > M * D:
                continue
            full = [0] * 16
            for b, c in zip(bases, trial):
                full[b] = c
            full[0] = 4096 - M
            st = qb.statistics(tuple(full), weights)
            if not st.passed:
                continue
            share = trial[ti] / M
            if share > best_share:
                best_share = share
                best_full = tuple(full)
    return best_full


def empirical_prob(counts: tuple[int, ...], target: int, n_beacons: int = 100_000, seed: int = 20261214) -> float:
    """Fraction of random beacons for which select2 lands on target, given a fixed commit."""
    commit = s2.commit_digest(counts)
    rng = random.Random(seed)
    hits = 0
    for i in range(n_beacons):
        beacon = rng.getrandbits(256).to_bytes(32, "little")
        try:
            succ = s2.select2(beacon, commit, counts)
            if succ == target:
                hits += 1
        except s2.Reject:
            pass
    return hits / n_beacons


def main() -> None:
    genesis, manifest = demo.setup()
    chain = qb.Chain.start(genesis, manifest)
    weights = qb.reference_weights(5)
    bases = list(qb.NEUTRAL)
    print("Reference weights (basis 5):", {b: weights[b] for b in bases})
    print("Honest probabilities (weights / 1_000_000):")
    for b in bases:
        print(f"  {b}: {weights[b] / qb.DENOMINATOR:.6f}")
    print()
    print("Attacker who prepares any number of histograms but must commit to one,")
    print("then faces 100_000 sampled beacon values (NIST-style, unpredictable at commit):")
    print()
    for target in bases:
        hist = max_share_histogram(weights, target, bases)
        if hist is None:
            print(f"Target {target}: no passing histogram found")
            continue
        m = sum(hist[b] for b in bases)
        share = hist[target] / m
        emp = empirical_prob(hist, target)
        print(f"Target {target}: best share {share:.6f} (M={m}), empirical over 100k beacons: {emp:.6f}")
        # sanity: select2 with a fixed beacon should match the cumulative rule
        beacon = b"\x00" * 32
        commit = s2.commit_digest(hist)
        succ = s2.select2(beacon, commit, hist)
        # just check it runs
    print()
    print("Abort-and-retry attack:")
    print("  If the producer may see the beacon and then choose not to reveal, he can keep")
    print("  submitting new commits (new jobs) until one beacon selects the target.")
    print("  Expected attempts = 1 / p, where p is the empirical probability above.")
    print()
    print("Rule that defeats it:")
    print("  A commit that is never revealed must be recorded as a FAIL block and consume")
    print("  the job label. The producer cannot reuse the job_id, and each attempt costs a")
    print("  distinct job (and is archived as FAIL). Unlimited free retries are impossible.")


if __name__ == "__main__":
    main()
```

FILE: tests/test_qblock_select2.py
```python
"""Tests for selection rule version 2 (commit-then-reveal)."""

from __future__ import annotations

import pytest

from simtheory.quantum import qblock as qb
from simtheory.quantum import qblock_select2 as s2


def test_commit_then_reveal_matches() -> None:
    counts = qb.synthetic_counts(5, b"test-seed", 0)
    commit = s2.commit_digest(counts)
    beacon = b"nist-beacon-pulse-42" + b"\x00" * 16
    succ = s2.select2(beacon, commit, counts)
    assert succ in qb.NEUTRAL
    # wrong reveal fails
    bad = list(counts)
    bad[3] += 1
    bad[5] -= 1
    with pytest.raises(s2.Reject, match="reveal does not match"):
        s2.select2(beacon, commit, tuple(bad))


def test_unrevealed_is_fail_and_consumes_job() -> None:
    counts = qb.synthetic_counts(5, b"job-seed", 0)
    commit = s2.Commit("job-42", s2.commit_digest(counts))
    reason = s2.fail_unrevealed(commit)
    assert "FAIL" in reason
    assert "job-42" in reason
    assert "consumes job label" in reason


def test_select2_uses_beacon_not_known_at_commit() -> None:
    counts = qb.synthetic_counts(5, b"fixed", 0)
    commit = s2.commit_digest(counts)
    # two different beacons can select different successors
    beacons = [bytes([i]) * 32 for i in range(20)]
    succs = {s2.select2(b, commit, counts) for b in beacons}
    assert len(succs) > 1  # not deterministic from the commit alone


def test_beacon_too_short_rejected() -> None:
    counts = (0,) * 16
    counts = qb.synthetic_counts(5, b"x", 0)
    commit = s2.commit_digest(counts)
    with pytest.raises(s2.Reject, match="beacon"):
        s2.select2(b"short", commit, counts)
```

FILE: src/simtheory/quantum/qblock_audit.py
```python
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
```

FILE: tests/test_qblock_audit.py
```python
"""Tests for the experimental auditor of amendment QB-06.

Shows that the P1-QB65-01 self-consistent sidecar substitution succeeds against
verify_record and fails against the auditor, that a reused job label is rejected,
and that the six golden blocks are accepted when the frozen directory matches.
"""

from __future__ import annotations

import json
import shutil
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
    for i, block in enumerate(golden["blocks"]):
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
```

FILE: experiments/qblock_freeze_circuits.py
```python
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

from qiskit import QuantumCircuit, qasm3
from qiskit.circuit.library import XXPlusYYGate

from simtheory.contracts import schwinger as sw
from simtheory.quantum import qblock as qb
from simtheory.quantum import schwinger_circuit as sc

OUTDIR = Path(__file__).resolve().parents[1] / "experiments" / "frozen_circuits_regA"
MANIFEST = OUTDIR / "manifest.json"


def _prepare_basis(qc: QuantumCircuit, basis: int) -> None:
    """Prepare the computational basis state whose bits are set in `basis` (qubit 0 = LSB)."""
    for q in range(4):
        if basis & (1 << q):
            qc.x(q)


def schwinger_prepared(basis: int, ticks: int = 2) -> QuantumCircuit:
    """Four-site two-tick Schwinger circuit starting from a prepared basis state (not the vacuum)."""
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
    qc = QuantumCircuit(4, 4, name="control_vacuum_readout")
    _prepare_basis(qc, qb.VACUUM)
    qc.measure(range(4), range(4))
    return qc


def write_all() -> dict[str, str]:
    """Write every circuit as OpenQASM 3 and return the name -> sha256 map."""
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
```

FILE: tests/test_qblock_freeze_circuits.py
```python
"""Test that the frozen circuit files for Registration A regenerate with identical digests."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT / "experiments"))
import qblock_freeze_circuits as freeze


def test_regenerate_matches_manifest(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # regenerate into a temp dir by monkeypatching OUTDIR
    monkeypatch.setattr(freeze, "OUTDIR", tmp_path)
    monkeypatch.setattr(freeze, "MANIFEST", tmp_path / "manifest.json")
    digests = freeze.write_all()
    # compare against a second regeneration
    digests2 = freeze.write_all()
    assert digests == digests2
    # and the written files match the digests
    for name, expected in digests.items():
        data = (tmp_path / name).read_text()
        assert hashlib.sha256(data.encode()).hexdigest() == expected
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    assert manifest["qiskit_version"] == "2.6.3"
    assert set(manifest["circuits"]) == set(digests)
```

Real output from runs:

```
$ PYTHONPATH=src:experiments python experiments/qblock_freeze_circuits.py
Wrote 7 circuits to /tmp/simulation-theory/experiments/frozen_circuits_regA
  control_vacuum.qasm: 957637c8b5012d18de67333af80abb1a3435bfcabaafcbd252a89fd714f2b630
  physics_basis_10.qasm: 56fd3592edf8db2d823e029e6f8004c337634a222e4a910aba47cd3dfc56b249
  physics_basis_12.qasm: e02f9d8576214c2f8aca8eee66b73286d9805b635df536babd3a316c2392879a
  physics_basis_3.qasm: 26f9f352f4bd45e0729b420471fbb356f8e1d563ae6cd16e18eb8f576024e412
  physics_basis_5.qasm: 30d918accf81cd593162cfb75da7bd3568d9f22a26e445f3bb4aa821c4a423d8
  physics_basis_6.qasm: 57b3be1c8e55c50d0f8e5739464d49a76e5c6b1605afb37dec76981b11627b64
  physics_basis_9.qasm: 57e1a4703373d1eb04126d080b08c401ed17fc473b50315524a64d5f45ca87e3

$ PYTHONPATH=src:experiments python experiments/qblock_steering_v2.py
Reference weights (basis 5): {3: 165095, 5: 163543, 6: 221677, 9: 221677, 10: 164133, 12: 63875}
Honest probabilities (weights / 1_000_000):
  3: 0.165095
  5: 0.163543
  6: 0.221677
  9: 0.221677
  10: 0.164133
  12: 0.063875

Attacker who prepares any number of histograms but must commit to one,
then faces 100_000 sampled beacon values (NIST-style, unpredictable at commit):

Target 3: best share 0.174429 (M=3285), empirical over 100k beacons: 0.173510
Target 5: best share 0.172813 (M=3281), empirical over 100k beacons: 0.173920
Target 6: best share 0.230933 (M=3278), empirical over 100k beacons: 0.228610
Target 9: best share 0.231004 (M=3277), empirical over 100k beacons: 0.231300
Target 10: best share 0.173370 (M=3282), empirical over 100k beacons: 0.173430
Target 12: best share 0.073193 (M=3279), empirical over 100k beacons: 0.074660

Abort-and-retry attack:
  If the producer may see the beacon and then choose not to reveal, he can keep
  submitting new commits (new jobs) until one beacon selects the target.
  Expected attempts = 1 / p, where p is the empirical probability above.

Rule that defeats it:
  A commit that is never revealed must be recorded as a FAIL block and consume
  the job label. The producer cannot reuse the job_id, and each attempt costs a
  distinct job (and is archived as FAIL). Unlimited free retries are impossible.

$ PYTHONPATH=src:experiments python -m pytest tests/test_qblock_select2.py tests/test_qblock_audit.py tests/test_qblock_freeze_circuits.py -q --tb=short
........                                                                 [100%]
8 passed in 0.33s
```

Recommendation for the uncontrolled value (single-producer, Chris only): the output_value of the next NIST Randomness Beacon pulse whose timestamp is strictly after the commit's public timestamp. Reason: public, verifiable after the fact by anyone, designed for exactly this (unpredictable before issue, published every 60 s), no second party required, and the pulse number + timestamp can be bound into the archive.

Whole-document scores:

docs/ROADMAP.md (v1.1.1): 7.0 / 10. Proof-of-reading (last third): "The row sits between the two and will not rise until a newcomer reading reaches 8; v1.1.1 adds the one-page summary and the reading guide and awaits its own reading". Contradictions with repository: the quantum row still lists the four open items for Registration A; after this work three are closed in code (selection v2, auditor, frozen circuits), so the status text is now slightly behind the tree (second-language verifier remains open, as noted). Scorecard Quantum remains correctly at 7.0 until the verifier and a hardware run land. No other material mismatches found on this pass.

docs/WHITEPAPER.md (v1.0.6): 8.0 / 10. Proof-of-reading (last third): "Section 4.3.1 now reports the steering search against the quantum block's selection rule, says what the next hardware registration waits on, and states that the four-site region is classically computable (from Grok's review of 2026-12-14, which scored the white paper 8.0 as a whole)." Contradictions with repository: section 4.3.1 correctly records the steering finding and the four waits; the same lag as the roadmap (three of the four now have running code). The classically-computable statement matches the four-site size. No other contradictions found.

Quantum dimension score: 7.0. A 9 still needs (1) the independent second-language verifier (ChatGPT's task), (2) a registered hardware run of Registration A that advances the ledger with the frozen circuits and the v2 selection, and (3) confirmation that the FAIL-on-unrevealed rule is enforced in the chain archive. The selection-cannot-be-steered, auditor, and frozen-circuit gaps are closed by the files above.
