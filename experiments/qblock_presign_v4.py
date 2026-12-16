#!/usr/bin/env python3
"""Pre-signed competing commits against chain 4 (measured by Claude, 2026-12-15).

Chain 4 stops a BACKDATED commit: an honest witness signs the pulse it has
really seen, and a commit whose selecting pulse is already public is rejected.
ChatGPT's review of the design (2026-12-15) predicted a different attack that
needs no backdating and no dishonest witness. This script measures it.

The witness here is honest in the sense chain 4 asks for: it signs any commit
it is shown, with the pulse it has truly seen at that moment. It does not
remember what else it signed. The producer never lies about time.

- presign: before the selecting pulse, show the witness R different commits
  on the same parent and the same commit pulse (R passing histograms). When the
  selecting pulse is published, append only the commit whose forced successor
  is the target, and close it with a REVEAL. The block is VERIFIED.
- withhold: one commit per pulse, each witnessed on time, none appended. As
  each selecting pulse is published, look at the outcome; append the first
  favourable commit, drop the rest. Also VERIFIED.
- one_per_parent: the same two attacks against a witness that signs at most
  one commit per parent block (the fix proposed in the review).

Every block produced passes Chain4's own checks. Writes
runs/2026-12-15_qblock_presign_v4.json.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from simtheory.ledger import H  # noqa: E402
from simtheory.quantum import ed25519  # noqa: E402
from simtheory.quantum import qblock as qb  # noqa: E402
from simtheory.quantum import qblock_chain4 as c4  # noqa: E402
from simtheory.quantum import qblock_select2 as s2  # noqa: E402


def _load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, ROOT / "experiments" / f"{name}.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


demo = _load("quantum_block_demo")

OUT = ROOT / "runs" / "2026-12-15_qblock_presign_v4.json"
TRIALS = 200
TRIES = (1, 4, 16)
COMMIT_PULSE = 1000
SK = bytes(range(32))
PK = ed25519.public_from_secret(SK)


def pulse_for(trial: int, index: int) -> bytes:
    return hashlib.blake2b(
        trial.to_bytes(4, "little") + index.to_bytes(8, "little"), digest_size=64, person=b"fake-nist"
    ).digest()


class Witness:
    """Signs what it is shown with the pulse it has really seen. Never lies about time."""

    def __init__(self, one_per_parent: bool) -> None:
        self.one_per_parent = one_per_parent
        self.now = 0
        self.signed_parents: set[bytes] = set()

    def sign_commit(self, crec: c4.CommitRec) -> c4.Receipt | None:
        if self.one_per_parent:
            if crec.prev_head in self.signed_parents:
                return None
            self.signed_parents.add(crec.prev_head)
        return c4.make_receipt(SK, PK, crec.hash(), self.now)

    def sign_close(self, subject: bytes) -> c4.Receipt:
        return c4.make_receipt(SK, PK, subject, self.now)


def record_for(chain: c4.Chain4, counts: tuple[int, ...], job: str, succ: int) -> qb.Record:
    st = qb.statistics(counts, qb.reference_weights(chain.basis))
    side = demo.side(chain.basis)
    return qb.Record(
        chain.quantum_tip,
        chain.quantum_height + 1,
        chain.genesis.region_id,
        qb.state_root(chain.genesis.region_id, chain.basis),
        chain.genesis.model_digest,
        chain.genesis.manifest_digest,
        H(qb.P_LOGICAL, side.logical),
        H(qb.P_EXECUTED, side.executed),
        H(qb.P_CALIB, side.calibration),
        "synthetic",
        job,
        chain.basis,
        st.shots,
        tuple(counts),
        st.neutral,
        st.particles,
        st.energy,
        st.tv,
        qb.DENOMINATOR,
        succ,
        qb.state_root(chain.genesis.region_id, succ),
        1 if st.passed else 0,
        chain.basis,
    )


Candidate = tuple[c4.CommitRec, c4.Receipt, tuple[int, ...]]


def close_verified(chain: c4.Chain4, wit: Witness, cand: Candidate, trial: int) -> int:
    """Append the chosen commit and a REVEAL through Chain4's own checks. Returns the new basis."""
    crec, receipt, counts = cand
    sel = crec.pulse_index + chain.k
    wit.now = max(wit.now, sel)
    forced = c4.forced_successor(pulse_for(trial, sel), crec.digest, chain.basis)
    rec = record_for(chain, counts, crec.job, forced)
    chain = chain.append_receipt(receipt).append_commit(crec.job, crec.digest, crec.pulse_index)
    assert chain.open_commit is not None
    rrec = c4.RevealRec(chain.open_commit.hash(), rec.to_bytes(), sel, pulse_for(trial, sel), wit.now, chain.chain_tip)
    chain = chain.append_receipt(wit.sign_close(rrec.hash())).append_reveal(
        rec.to_bytes(), sel, wit.now, demo.side(chain.basis)
    )
    assert chain.verified_blocks == 1 and chain.unverified_blocks == 0
    return chain.basis


def candidate(chain: c4.Chain4, wit: Witness, trial: int, n: int, pulse: int) -> Candidate | None:
    counts = qb.synthetic_counts(chain.basis, demo.SEED + f"t{trial}c{n}".encode(), demo.NOISE)
    assert qb.statistics(counts, qb.reference_weights(chain.basis)).passed
    crec = c4.CommitRec(f"job-{trial}-{n}", s2.commit_digest(counts), pulse, pulse_for(trial, pulse), chain.chain_tip)
    receipt = wit.sign_commit(crec)
    return None if receipt is None else (crec, receipt, counts)


def presign(trial: int, tries: int, target: int, one_per_parent: bool) -> int:
    genesis, manifest = demo.setup()
    chain = c4.Chain4.start(genesis, manifest, lambda i: pulse_for(trial, i), (PK,))
    wit = Witness(one_per_parent)
    wit.now = COMMIT_PULSE
    cands = [c for n in range(tries) if (c := candidate(chain, wit, trial, n, COMMIT_PULSE)) is not None]
    sel = pulse_for(trial, COMMIT_PULSE + chain.k)  # published only now
    pick = next((c for c in cands if c4.forced_successor(sel, c[0].digest, chain.basis) == target), cands[0])
    return close_verified(chain, wit, pick, trial)


def withhold(trial: int, tries: int, target: int, one_per_parent: bool) -> int:
    genesis, manifest = demo.setup()
    chain = c4.Chain4.start(genesis, manifest, lambda i: pulse_for(trial, i), (PK,))
    wit = Witness(one_per_parent)
    last: Candidate | None = None
    for n in range(tries):
        pulse = COMMIT_PULSE + n * chain.k
        wit.now = pulse
        cand = candidate(chain, wit, trial, n, pulse)
        if cand is None:
            break
        last = cand
        wit.now = pulse + chain.k  # the selecting pulse is published; look before appending anything
        if c4.forced_successor(pulse_for(trial, wit.now), cand[0].digest, chain.basis) == target:
            break
    assert last is not None
    return close_verified(chain, wit, last, trial)


def main() -> None:
    weights = qb.reference_weights(qb.VACUUM)
    target = min((b for b in qb.NEUTRAL if b != qb.VACUUM), key=lambda b: abs(weights[b] / qb.DENOMINATOR - 0.25))
    p = weights[target] / qb.DENOMINATOR
    out: dict[str, object] = {"trials": TRIALS, "target": target, "exact_share": round(p, 4), "results": {}}
    results: dict[str, dict[str, float]] = {}
    for name, fn in (("presign", presign), ("withhold", withhold)):
        for policy in (False, True):
            key = f"{name}_{'one_per_parent' if policy else 'signs_everything'}"
            results[key] = {}
            for tries in TRIES:
                hits = sum(fn(t, tries, target, policy) == target for t in range(TRIALS))
                results[key][str(tries)] = round(hits / TRIALS, 4)
    out["results"] = results
    out["bound"] = {str(r): round(1 - (1 - p) ** r, 4) for r in TRIES}
    OUT.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
