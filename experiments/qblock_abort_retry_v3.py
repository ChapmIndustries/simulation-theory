#!/usr/bin/env python3
"""Abort-and-retry, histogram-shaping and commit-timing attacks against chain 3.

Chain 3 applies the forced successor on both REVEAL and FAIL, so declining to
reveal cannot redraw the same block. Histogram shape does not enter the draw.
Commit timing cannot see the selecting pulse (it is K pulses in the future).

Writes runs/2026-12-15_qblock_abort_retry_v3.json.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from simtheory.quantum import qblock as qb  # noqa: E402
from simtheory.quantum import qblock_chain3 as c3  # noqa: E402
from simtheory.quantum import qblock_select2 as s2  # noqa: E402

_spec = importlib.util.spec_from_file_location("demo", ROOT / "experiments" / "quantum_block_demo.py")
assert _spec and _spec.loader
demo = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(demo)

OUT = ROOT / "runs" / "2026-12-15_qblock_abort_retry_v3.json"
TRIALS = 500
RETRIES = 10


def pulse_for(trial: int, index: int) -> bytes:
    return hashlib.blake2b(
        trial.to_bytes(4, "little") + index.to_bytes(8, "little"), digest_size=64, person=b"fake-nist"
    ).digest()


def honest_successor(trial: int) -> int:
    def lookup(i: int) -> bytes:
        return pulse_for(trial, i)

    genesis, manifest = demo.setup()
    chain = c3.Chain3.start(genesis, manifest, lookup)
    counts = qb.synthetic_counts(qb.VACUUM, demo.SEED + f"h{trial}".encode(), demo.NOISE)
    digest = s2.commit_digest(counts)
    chain = chain.append_commit(f"h{trial}", digest, 1)
    sel = 1 + chain.k
    return c3.forced_successor(lookup(sel), digest, qb.VACUUM)


def abort_retry(trial: int, target: int, retries: int) -> int:
    """Producer FAILs when the forced successor is not the target, up to `retries` times.

    Because FAIL applies the successor, the first draw is the block outcome.
    Returns the successor of the first block (the one that cannot be redrawn).
    """

    def lookup(i: int) -> bytes:
        return pulse_for(trial, i)

    genesis, manifest = demo.setup()
    chain = c3.Chain3.start(genesis, manifest, lookup)
    first = None
    for attempt in range(retries + 1):
        counts = qb.synthetic_counts(chain.basis, demo.SEED + f"a{trial}-{attempt}".encode(), demo.NOISE)
        digest = s2.commit_digest(counts)
        p = 1 + attempt * (chain.k + 1)
        chain = chain.append_commit(f"a{trial}-{attempt}", digest, p)
        sel = p + chain.k
        succ = c3.forced_successor(lookup(sel), digest, chain.basis)
        if first is None:
            first = succ
        if succ == target or attempt == retries:
            chain = chain.append_fail(1, sel, succ)
            break
        chain = chain.append_fail(1, sel, succ)
    assert first is not None
    return first


def histogram_shaping(trial: int, target: int) -> int:
    """Commit an extreme histogram that maximises the target under rule 2.

    Under chain 3 the draw ignores the counts, so the gain must be ~0.
    """

    def lookup(i: int) -> bytes:
        return pulse_for(trial + 100_000, i)

    counts = [0] * 16
    for b, c in {3: 267, 5: 670, 6: 908, 9: 1317, 10: 672, 12: 262}.items():
        counts[b] = c
    counts_t = tuple(counts)
    digest = s2.commit_digest(counts_t)
    genesis, manifest = demo.setup()
    chain = c3.Chain3.start(genesis, manifest, lookup)
    chain = chain.append_commit(f"shape{trial}", digest, 1)
    sel = 1 + chain.k
    return c3.forced_successor(lookup(sel), digest, qb.VACUUM)


def commit_timing(trial: int, target: int) -> int:
    """Producer sees pulses 0..N and chooses the commit pulse that looks best.

    The selecting pulse is K ahead and not yet known, so choosing among past
    pulses cannot improve the draw.
    """

    def lookup(i: int) -> bytes:
        return pulse_for(trial + 200_000, i)

    genesis, manifest = demo.setup()
    chain = c3.Chain3.start(genesis, manifest, lookup)
    best_p = 1
    best_score = -1
    for p in range(1, 21):
        val = lookup(p)
        score = int.from_bytes(val[:2], "little")
        if score > best_score:
            best_score = score
            best_p = p
    counts = qb.synthetic_counts(qb.VACUUM, demo.SEED + f"t{trial}".encode(), demo.NOISE)
    digest = s2.commit_digest(counts)
    chain = chain.append_commit(f"t{trial}", digest, best_p)
    sel = best_p + chain.k
    return c3.forced_successor(lookup(sel), digest, qb.VACUUM)


def main() -> None:
    trials = int(sys.argv[1]) if len(sys.argv) > 1 else TRIALS
    honest = [honest_successor(t) for t in range(trials)]
    shares = Counter(honest)
    target = max(shares, key=lambda b: (shares[b] < trials // 2, shares[b]))
    p = shares[target] / trials

    retry_hits = sum(1 for t in range(trials) if abort_retry(t, target, RETRIES) == target)
    shape_hits = sum(1 for t in range(trials) if histogram_shaping(t, target) == target)
    timing_hits = sum(1 for t in range(trials) if commit_timing(t, target) == target)

    result = {
        "trials": trials,
        "target": target,
        "honest_share": round(p, 4),
        "abort_retry": {
            "retries": RETRIES,
            "share": round(retry_hits / trials, 4),
            "gain": round(retry_hits / trials - p, 4),
        },
        "histogram_shaping": {
            "share": round(shape_hits / trials, 4),
            "gain": round(shape_hits / trials - p, 4),
        },
        "commit_timing": {
            "share": round(timing_hits / trials, 4),
            "gain": round(timing_hits / trials - p, 4),
        },
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
