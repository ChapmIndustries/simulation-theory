"""Abort-and-retry steering of the rule-2 quantum chain (qblock_chain2).

Finding (2026-12-15, 8 AM run): in qblock_chain2 a FAIL record closes an open
COMMIT, uses up its job label and leaves the quantum state where it was. Job
labels are free, so a producer who dislikes the successor that the selecting
pulse picked can decline to reveal, issue a FAIL and commit again from the same
state with a fresh label and a fresh pulse. Every retry is a new draw. With r
retries allowed, a target of honest probability p is reached with probability
1 - (1 - p)^(r + 1). The histogram itself is honest in every attempt, so the
acceptance test and the commit-then-reveal sandwich do not see anything wrong;
only the FAIL records on the chain show it.

This script measures that through the real chain code, with honest synthetic
histograms and a deterministic stand-in for the beacon, and compares it with
the formula. It makes no hardware call.

Run: python experiments/qblock_abort_retry.py [trials]
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

from simtheory.ledger import H
from simtheory.quantum import qblock as qb
from simtheory.quantum import qblock_chain2 as c2
from simtheory.quantum import qblock_select2 as s2

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs" / "2026-12-15_qblock_abort_retry.json"
RETRIES = (0, 1, 3, 10)


def _demo():  # type: ignore[no-untyped-def]
    name = "quantum_block_demo"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "experiments" / f"{name}.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def pulse(trial: int, index: int) -> bytes:
    """Deterministic 64-byte stand-in for a beacon pulse, different per trial."""
    return hashlib.blake2b(trial.to_bytes(8, "little") + index.to_bytes(8, "little"),
                           digest_size=64, person=b"abort-retry").digest()


def _record(chain: c2.Chain2, counts: tuple[int, ...], job: str, succ: int) -> qb.Record:
    demo = _demo()
    st = qb.statistics(counts, qb.reference_weights(chain.basis))
    side = demo.side(chain.basis)
    return qb.Record(
        chain.quantum_tip, chain.quantum_height + 1, chain.genesis.region_id,
        qb.state_root(chain.genesis.region_id, chain.basis),
        chain.genesis.model_digest, chain.genesis.manifest_digest,
        H(qb.P_LOGICAL, side.logical), H(qb.P_EXECUTED, side.executed),
        H(qb.P_CALIB, side.calibration), "synthetic", job, chain.basis, st.shots,
        tuple(counts), st.neutral, st.particles, st.energy, st.tv, qb.DENOMINATOR, succ,
        qb.state_root(chain.genesis.region_id, succ), 1 if st.passed else 0, chain.basis)


def one_block(trial: int, target: int, retries: int) -> tuple[int, int]:
    """Advance one block from genesis. Returns (successor, FAIL records used).

    The producer reveals only if the selected successor is the target, or if
    no retries are left. Every histogram is an honest synthetic one.
    """
    demo = _demo()
    genesis, manifest = demo.setup()
    chain = c2.Chain2.start(genesis, manifest, lambda i: pulse(trial, i))
    fails = 0
    p = 1
    while True:
        job = f"t{trial}-a{fails}"
        counts = qb.synthetic_counts(chain.basis, demo.SEED + job.encode(), demo.NOISE)
        digest = s2.commit_digest(counts)
        open_chain = chain.append_commit(job, digest, p)
        succ = s2.select2(pulse(trial, p + c2.K), digest, counts)
        if succ == target or fails >= retries:
            rec = _record(chain, counts, job, succ)
            done = open_chain.append_reveal(rec.to_bytes(), p + c2.K, demo.side(chain.basis))
            assert done.basis == succ and done.quantum_height == 1
            return succ, fails
        chain = open_chain.append_fail(1)
        assert chain.quantum_height == 0 and chain.basis == qb.VACUUM
        fails += 1
        p += c2.K + 1


def measure(trials: int) -> dict[str, object]:
    honest = [one_block(t, -1, 0)[0] for t in range(trials)]
    shares = {b: honest.count(b) / trials for b in sorted(set(honest))}
    target = max(shares, key=lambda b: (shares[b] < 0.5, shares[b]))  # likeliest minority state
    p = shares[target]
    rows = []
    for r in RETRIES:
        got = [one_block(t, target, r) for t in range(trials)]
        share = sum(1 for s, _ in got if s == target) / trials
        rows.append({"retries_allowed": r, "target_share": round(share, 4),
                     "formula": round(1 - (1 - p) ** (r + 1), 4),
                     "mean_fail_records": round(sum(f for _, f in got) / trials, 3)})
    return {"trials": trials, "start_basis": qb.VACUUM, "target": target,
            "honest_shares": {str(b): round(v, 4) for b, v in shares.items()}, "rows": rows}


def main() -> None:
    trials = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    res = measure(trials)
    OUT.write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    print(f"start basis {res['start_basis']}, target {res['target']}, trials {trials}")
    print("honest shares:", res["honest_shares"])
    for row in res["rows"]:  # type: ignore[attr-defined]
        print(row)


if __name__ == "__main__":
    main()
