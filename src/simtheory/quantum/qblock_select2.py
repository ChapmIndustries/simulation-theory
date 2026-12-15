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
