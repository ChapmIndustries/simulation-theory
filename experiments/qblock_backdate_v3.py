#!/usr/bin/env python3
"""Backdated-commit attack against chain 3 (measured by Claude, 2026-12-15).

Chain 3 checks that a COMMIT's pulse value matches the beacon and that the
selecting pulse is the commit pulse plus K. It does NOT check that the commit
existed before the selecting pulse was published: that is left to an outside
timestamp witness whose attestation is not part of the checked bytes.

So a producer who names a commit pulse whose selecting pulse is already public
can try many digests offline and keep the one whose forced successor is the
target. Two variants are measured, each against the honest share:

- unverified: the digest is any 32 bytes and the block is closed with a FAIL
  (a FAIL needs no histogram at all);
- verified: each candidate is a real passing histogram (here synthetic counts
  with a fresh seed, on hardware a fresh batch of shots), closed with a REVEAL.

Every block produced passes Chain3's own checks. Writes
runs/2026-12-15_qblock_backdate_v3.json.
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

from simtheory.quantum import qblock as qb  # noqa: E402
from simtheory.quantum import qblock_chain3 as c3  # noqa: E402
from simtheory.quantum import qblock_select2 as s2  # noqa: E402


def _load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, ROOT / "experiments" / f"{name}.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


demo = _load("quantum_block_demo")
golden = _load("qblock_chain3_golden")

OUT = ROOT / "runs" / "2026-12-15_qblock_backdate_v3.json"
TRIALS = 400
TRIES = (1, 4, 16, 64)
COMMIT_PULSE = 1


def pulse_for(trial: int, index: int) -> bytes:
    return hashlib.blake2b(
        trial.to_bytes(4, "little") + index.to_bytes(8, "little"), digest_size=64, person=b"fake-nist"
    ).digest()


def start(trial: int) -> c3.Chain3:
    genesis, manifest = demo.setup()
    return c3.Chain3.start(genesis, manifest, lambda i: pulse_for(trial, i))


def honest(trial: int) -> int:
    """Commit before the selecting pulse is known: one draw, no choice."""
    chain = start(trial)
    counts = qb.synthetic_counts(chain.basis, demo.SEED + f"h{trial}".encode(), demo.NOISE)
    digest = s2.commit_digest(counts)
    sel = pulse_for(trial, COMMIT_PULSE + chain.k)
    return c3.forced_successor(sel, digest, chain.basis)


def backdated_fail(trial: int, target: int, tries: int) -> tuple[int, c3.Chain3]:
    """Selecting pulse already public; grind arbitrary digests; close with FAIL."""
    chain = start(trial)
    sel_index = COMMIT_PULSE + chain.k
    sel = pulse_for(trial, sel_index)
    digest = b""
    succ = -1
    for n in range(tries):
        digest = hashlib.sha256(f"grind-{trial}-{n}".encode()).digest()
        succ = c3.forced_successor(sel, digest, chain.basis)
        if succ == target:
            break
    chain = chain.append_commit(f"b{trial}", digest, COMMIT_PULSE)
    chain = chain.append_fail(1, sel_index, succ)
    return succ, chain


def backdated_reveal(trial: int, target: int, tries: int) -> tuple[int, c3.Chain3]:
    """Same, but every candidate is a passing histogram and the block is a REVEAL."""
    chain = start(trial)
    sel_index = COMMIT_PULSE + chain.k
    sel = pulse_for(trial, sel_index)
    counts: tuple[int, ...] = ()
    digest = b""
    succ = -1
    for n in range(tries):
        counts = qb.synthetic_counts(chain.basis, demo.SEED + f"r{trial}-{n}".encode(), demo.NOISE)
        digest = s2.commit_digest(counts)
        succ = c3.forced_successor(sel, digest, chain.basis)
        if succ == target:
            break
    job = f"r{trial}"
    rec = golden.make_record(chain, counts, job, succ)
    opened = chain.append_commit(job, digest, COMMIT_PULSE)
    chain = opened.append_reveal(rec.to_bytes(), sel_index, demo.side(chain.basis))
    return succ, chain


def run(trials: int = TRIALS, tries: tuple[int, ...] = TRIES) -> dict[str, object]:
    first = [honest(t) for t in range(trials)]
    target = max(set(first), key=first.count)
    p = first.count(target) / trials
    rows = []
    for r in tries:
        f_hits = v_hits = 0
        for t in range(trials):
            succ, chain = backdated_fail(t, target, r)
            assert chain.basis == succ and chain.unverified_blocks == 1
            f_hits += succ == target
            succ, chain = backdated_reveal(t, target, r)
            assert chain.basis == succ and chain.verified_blocks == 1
            v_hits += succ == target
        rows.append(
            {
                "digests_tried": r,
                "share_unverified_fail": f_hits / trials,
                "share_verified_reveal": v_hits / trials,
                "predicted": round(1 - (1 - p) ** r, 4),
            }
        )
    return {
        "note": "synthetic histograms, deterministic fake beacon, not hardware",
        "trials": trials,
        "target": target,
        "honest_share": p,
        "rows": rows,
    }


def main() -> None:
    data = run()
    OUT.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
