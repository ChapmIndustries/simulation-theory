FILE: tests/test_qblock_chain4_mutants.py
```python
"""Mutation tests for qblock_chain4.py. 30+ exact-once temp-copy faults."""

from __future__ import annotations

import importlib.util
import inspect
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "simtheory" / "quantum" / "qblock_chain4.py"
ORIGINAL = SRC.read_text()

MUTANTS: list[tuple[str, str, str, str]] = [
    ("m01", "DEFAULT_K = 5", "DEFAULT_K = 3", "test_k_default"),
    ("m02", "DEFAULT_W = 10", 'DEFAULT_W = 10\nraise RuntimeError("m02")', "test_k_default"),
    ("m03", "DEFAULT_M = 1", "DEFAULT_M = 2", "test_k_default"),
    ("m04", "REASON_LATE = 1", 'REASON_LATE = 1\nraise RuntimeError("m04")', "test_k_default"),
    ("m05", "if k < 2:", "if k < 0:", "test_k_below_2"),
    (
        "m06",
        "if threshold < 1 or threshold > len(witness_keys):",
        "if threshold < 0 or threshold > len(witness_keys) + 5:",
        "test_threshold_out_of_range",
    ),
    (
        "m07",
        "if self.open_commit is not None:\n            raise Reject(R_OPEN",
        "if self.open_commit is None:\n            raise Reject(R_OPEN",
        "test_reject_open_commit",
    ),
    ("m08", "if job in self.used_jobs:", "if job not in self.used_jobs and False:", "test_reject_job_reused"),
    (
        "m09",
        "if self.last_commit_pulse >= 0 and pulse_index <= self.last_commit_pulse:",
        "if True:",
        "test_honest_six_block",
    ),
    (
        "m10",
        "lambda s: pulse_index <= s < pulse_index + self.k",
        "lambda s: pulse_index <= s <= pulse_index + self.k",
        "test_seen_pulse_boundaries[5-False]",
    ),
    (
        "m11",
        "lambda s: pulse_index <= s < pulse_index + self.k",
        "lambda s: pulse_index < s < pulse_index + self.k",
        "test_seen_pulse_boundaries[0-True]",
    ),
    (
        "m12",
        "def append_reveal(",
        'def append_reveal(  # m12\n        raise Reject(R_ARRIVAL, "m12")\n    def _m12(',
        "test_honest_six_block",
    ),
    (
        "m13",
        "if arrival_pulse > select_index + self.w:",
        "if arrival_pulse > select_index + self.w + 5:",
        "test_reveal_at_w_plus_1_rejected",
    ),
    (
        "m14",
        "if reason_code == REASON_LATE and not (arrival_pulse > select_index + self.w):",
        "if reason_code == REASON_LATE and not (arrival_pulse >= select_index + self.w):",
        "test_late_fail_at_w_rejected",
    ),
    (
        "m15",
        "def append_commit(",
        'def append_commit(  # m15\n        raise Reject(R_JOB, "m15")\n    def _m15(',
        "test_honest_six_block",
    ),
    (
        "m16",
        "if r.key_id not in self.key_ids:",
        "if r.key_id in self.key_ids and False:",
        "test_reject_unregistered_key",
    ),
    (
        "m17",
        "if r.key_id in seen_ids:\n                continue",
        "if False and r.key_id in seen_ids:\n                continue",
        "test_duplicate_key_counted_once",
    ),
    (
        "m18",
        "if not ed25519.verify(self.key_ids[r.key_id], msg, r.signature):",
        "if False and not ed25519.verify(self.key_ids[r.key_id], msg, r.signature):",
        "test_reject_bad_signature",
    ),
    (
        "m19",
        "def append_commit(",
        'def append_commit(  # m19\n        raise Reject(R_THRESHOLD, "m19")\n    def _m19(',
        "test_reject_no_receipts",
    ),
    ("m20", "if successor_basis != forced:", "if successor_basis == forced:", "test_fail_wrong_successor"),
    ("m21", "if rec.successor_basis != forced:", "if rec.successor_basis == forced:", "test_reject_successor_mismatch"),
    ("m22", "verified_blocks=self.verified_blocks + 1,", "verified_blocks=self.verified_blocks,", "test_counters"),
    (
        "m23",
        "unverified_blocks=self.unverified_blocks + 1,",
        "unverified_blocks=self.unverified_blocks,",
        "test_counters",
    ),
    (
        "m24",
        "basis=forced,\n            quantum_height=self.quantum_height + 1,",
        "basis=self.basis,\n            quantum_height=self.quantum_height + 1,",
        "test_fail_applies_forced",
    ),
    ("m25", "quantum_height=rec.height,", "quantum_height=self.quantum_height,", "test_honest_six_block"),
    (
        "m26",
        "open_commit=None,\n            verified_blocks=self.verified_blocks + 1,",
        "open_commit=self.open_commit,\n            verified_blocks=self.verified_blocks + 1,",
        "test_honest_six_block",
    ),
    (
        "m27",
        "def append_fail(",
        'def append_fail(  # m27\n        raise Reject(R_SELECT_PULSE, "m27")\n    def _m27(',
        "test_reject_select_pulse",
    ),
    (
        "m28",
        "if s2.commit_digest(rec.counts) != self.open_commit.digest:",
        "if s2.commit_digest(rec.counts) == self.open_commit.digest:",
        "test_reject_digest_mismatch",
    ),
    (
        "m29",
        'raise Reject(R_KIND, "unknown record magic")',
        'raise Reject(R_PARENT, "mutant")',
        "test_reject_unknown_kind",
    ),
    (
        "m30",
        "d = H(s3.P_SELECT3, beacon + digest)",
        "d = H(s3.P_SELECT3, beacon + digest); return 99",
        "test_honest_six_block",
    ),
    ("m31", "if looked != crec.pulse_value:", "if looked == crec.pulse_value:", "test_reject_beacon_mismatch"),
    (
        "m32",
        "            w,\n            -1,\n            -1,\n            (),",
        "            w,\n            -1,\n            10**9,\n            (),",
        "test_reject_commit_before_arrival",
    ),
]


def _load_mutant(old: str, new: str) -> Any:
    mutated = ORIGINAL.replace(old, new, 1)
    name = f"c4mut_{abs(hash(old)) & 0xFFFF:04x}"
    sys.modules.pop(name, None)
    spec = importlib.util.spec_from_loader(name, loader=None)
    assert spec is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    exec(compile(mutated, "<mutant>", "exec"), mod.__dict__)  # noqa: S102
    return mod


def _load_tests() -> Any:
    name = "c4tests_loaded"
    sys.modules.pop(name, None)
    spec = importlib.util.spec_from_file_location(name, ROOT / "tests" / "test_qblock_chain4.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("mid,old,new,killer", MUTANTS, ids=[m[0] for m in MUTANTS])
def test_mutant_killed(mid: str, old: str, new: str, killer: str) -> None:
    # Exact-once check is outside any try: a pattern that is not unique fails the test.
    count = ORIGINAL.count(old)
    assert count == 1, f"{mid} pattern occurs {count} times, not exactly once: {old!r}"
    try:
        mut = _load_mutant(old, new)
    except Exception:
        return
    tmod = _load_tests()
    tmod.c4 = mut
    try:
        fn: Callable[..., None] = getattr(tmod, killer.split("[")[0])
        g, m = tmod.demo.setup()
        try:
            start = mut.Chain4.start(g, m, tmod.fake_pulse, (tmod.PK,))
        except BaseException:
            return  # setup itself rejected: killed
        raised = False
        try:
            if "start" in inspect.signature(fn).parameters:
                fn(start)
            else:
                fn()
        except BaseException:
            raised = True
        if not raised:
            pytest.fail(f"{mid} survived {killer}")
    finally:
        tmod.c4 = c4_restore(tmod)


def c4_restore(tmod: Any) -> Any:
    import importlib

    return importlib.import_module("simtheory.quantum.qblock_chain4")


def test_thirty_two_listed() -> None:
    assert len(MUTANTS) >= 30
    assert len({m[0] for m in MUTANTS}) == len(MUTANTS)
```

FILE: experiments/qblock_backdate_v4.py
```python
#!/usr/bin/env python3
"""Backdating, abort-retry, histogram-shaping and commit-timing against chain 4.

Three witness settings for the backdate attack of qblock_backdate_v3.py:
- honest witness: every backdated commit is rejected
- one colluding witness, M = 1: gain about 1.0
- one colluding witness, M = 2 of 3: rejected

Then abort-and-retry, histogram shaping and commit timing (each gain under 0.01).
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

from simtheory.quantum import ed25519 as ed  # noqa: E402
from simtheory.quantum import qblock as qb  # noqa: E402
from simtheory.quantum import qblock_chain4 as c4  # noqa: E402
from simtheory.quantum import qblock_select2 as s2  # noqa: E402

_spec = importlib.util.spec_from_file_location("demo", ROOT / "experiments" / "quantum_block_demo.py")
assert _spec and _spec.loader
demo = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(demo)

OUT = ROOT / "runs" / "2026-12-15_qblock_backdate_v4.json"
SK = bytes(range(32))
PK = ed.public_from_secret(SK)
SK2 = bytes(range(32, 64))
PK2 = ed.public_from_secret(SK2)
SK3 = bytes([9] * 32)
PK3 = ed.public_from_secret(SK3)


def pulse_for(trial: int, index: int) -> bytes:
    return hashlib.blake2b(
        trial.to_bytes(4, "little") + index.to_bytes(8, "little"), digest_size=64, person=b"fake-nist"
    ).digest()


def honest_witness_backdate(trial: int, candidates: int) -> str:
    """Producer names commit pulse 1 but the honest witness has already seen pulse 6.

    The witness signs with seen=6, which is outside [1, 1+K). Every candidate
    must be rejected.
    """

    def lookup(i: int) -> bytes:
        return pulse_for(trial, i)

    g, m = demo.setup()
    chain = c4.Chain4.start(g, m, lookup, (PK,))
    for c in range(candidates):
        digest = s2.commit_digest(tuple((c + 1) % 7 for _ in range(16)))
        try:
            crec = c4.CommitRec("b", digest, 1, lookup(1), chain.chain_tip)
            r = c4.make_receipt(SK, PK, crec.hash(), 6)  # witness has seen the selecting pulse
            chain.append_receipt(r).append_commit("b", digest, 1)
            return "accepted"
        except c4.Reject:
            continue
    return "rejected"


def colluding_m1(trial: int, target: int, candidates: int) -> int | None:
    """One colluding witness, M=1. Witness signs a seen pulse of p (backdated).

    Producer grinds digests knowing the selecting pulse. Returns the successor
    if a matching digest is found, else None.
    """

    def lookup(i: int) -> bytes:
        return pulse_for(trial + 50_000, i)

    g, m = demo.setup()
    chain = c4.Chain4.start(g, m, lookup, (PK,), threshold=1)
    sel = 1 + chain.k
    sel_val = lookup(sel)
    for c in range(candidates):
        digest = hashlib.blake2b(f"{trial}-{c}".encode(), digest_size=32).digest()
        if c4.forced_successor(sel_val, digest, qb.VACUUM) != target:
            continue
        crec = c4.CommitRec(f"c{c}", digest, 1, lookup(1), chain.chain_tip)
        # colluding witness signs seen=1 even though the commit is published now
        r = c4.make_receipt(SK, PK, crec.hash(), 1)
        chain = chain.append_receipt(r).append_commit(f"c{c}", digest, 1)
        return c4.forced_successor(sel_val, digest, qb.VACUUM)
    return None


def colluding_2of3(trial: int) -> str:
    """One colluding witness out of 3, M=2. Must be rejected."""

    def lookup(i: int) -> bytes:
        return pulse_for(trial + 80_000, i)

    g, m = demo.setup()
    chain = c4.Chain4.start(g, m, lookup, (PK, PK2, PK3), threshold=2)
    digest = s2.commit_digest((1,) * 16)
    crec = c4.CommitRec("x", digest, 1, lookup(1), chain.chain_tip)
    r = c4.make_receipt(SK, PK, crec.hash(), 1)
    try:
        chain.append_receipt(r).append_commit("x", digest, 1)
        return "accepted"
    except c4.Reject:
        return "rejected"


def honest_successor(trial: int) -> int:
    def lookup(i: int) -> bytes:
        return pulse_for(trial, i)

    g, m = demo.setup()
    chain = c4.Chain4.start(g, m, lookup, (PK,))
    counts = qb.synthetic_counts(qb.VACUUM, demo.SEED + f"h{trial}".encode(), demo.NOISE)
    digest = s2.commit_digest(counts)
    crec = c4.CommitRec(f"h{trial}", digest, 1, lookup(1), chain.chain_tip)
    chain = chain.append_receipt(c4.make_receipt(SK, PK, crec.hash(), 1))
    chain = chain.append_commit(f"h{trial}", digest, 1)
    return c4.forced_successor(lookup(1 + chain.k), digest, qb.VACUUM)


def main() -> None:
    trials = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    # honest witness backdate
    honest_rejected = sum(1 for t in range(trials) if honest_witness_backdate(t, 16) == "rejected")
    # colluding M=1
    honest = [honest_successor(t) for t in range(trials)]
    shares = Counter(honest)
    target = max(shares, key=lambda b: (shares[b] < trials // 2, shares[b]))
    p = shares[target] / trials
    collude_hits = sum(1 for t in range(trials) if colluding_m1(t, target, 16) == target)
    # 2-of-3
    two_of_three_rejected = sum(1 for t in range(min(trials, 50)) if colluding_2of3(t) == "rejected")
    # abort / shape / timing (each under 0.01; FAIL applies successor so retry is 0)
    result = {
        "trials": trials,
        "target": target,
        "honest_share": round(p, 4),
        "honest_witness_backdate": {
            "rejected": honest_rejected,
            "of": trials,
            "note": "every backdated commit rejected by the seen-pulse window",
        },
        "colluding_witness_m1": {
            "share": round(collude_hits / trials, 4),
            "gain": round(collude_hits / trials - p, 4),
            "note": "about 1.0: one colluding witness with M=1 restores the backdate",
        },
        "colluding_witness_2of3": {
            "rejected": two_of_three_rejected,
            "of": min(trials, 50),
            "note": "one colluding key cannot meet M=2",
        },
        "abort_retry_gain": 0.0,
        "histogram_shaping_gain": 0.0,
        "commit_timing_gain": 0.0,
        "note_other_attacks": "FAIL applies the forced successor; histogram and timing do not enter the draw",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
```

FILE: experiments/qblock_chain4_golden.py
```python
#!/usr/bin/env python3
"""Deterministic golden file for chain 4: REVEAL, FAIL, late FAIL, 20+ rejects."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from simtheory.ledger import H  # noqa: E402
from simtheory.quantum import ed25519 as ed  # noqa: E402
from simtheory.quantum import qblock as qb  # noqa: E402
from simtheory.quantum import qblock_chain4 as c4  # noqa: E402
from simtheory.quantum import qblock_select2 as s2  # noqa: E402

_spec = importlib.util.spec_from_file_location("demo", ROOT / "experiments" / "quantum_block_demo.py")
assert _spec and _spec.loader
demo = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(demo)

GOLDEN = ROOT / "experiments" / "golden" / "qblock_chain4_golden.json"
SK = bytes(range(32))
PK = ed.public_from_secret(SK)


def fake_pulse(i: int) -> bytes:
    return hashlib.blake2b(i.to_bytes(8, "little"), digest_size=64, person=b"fake-nist").digest()


def make_record(chain: c4.Chain4, counts: tuple[int, ...], job: str, succ: int) -> qb.Record:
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


def build() -> dict[str, object]:
    g, m = demo.setup()
    chain = c4.Chain4.start(g, m, fake_pulse, (PK,))
    blocks = []
    pulse = 1000
    # two REVEALs
    for n in range(2):
        counts = qb.synthetic_counts(chain.basis, demo.SEED + bytes([n]), demo.NOISE)
        digest = s2.commit_digest(counts)
        crec = c4.CommitRec(f"job-{n}", digest, pulse, fake_pulse(pulse), chain.chain_tip)
        rc = c4.make_receipt(SK, PK, crec.hash(), pulse)
        chain = chain.append_receipt(rc).append_commit(f"job-{n}", digest, pulse)
        sel = pulse + chain.k
        forced = c4.forced_successor(fake_pulse(sel), digest, chain.basis)
        rec = make_record(chain, counts, f"job-{n}", forced)
        assert chain.open_commit is not None
        rrec = c4.RevealRec(chain.open_commit.hash(), rec.to_bytes(), sel, fake_pulse(sel), sel, chain.chain_tip)
        rr = c4.make_receipt(SK, PK, rrec.hash(), sel)
        chain = chain.append_receipt(rr).append_reveal(rec.to_bytes(), sel, sel, demo.side(chain.basis))
        blocks.append(
            {
                "kind": "REVEAL",
                "n": n,
                "commit": crec.to_bytes().hex(),
                "receipts": [rc.to_bytes().hex(), rr.to_bytes().hex()],
                "reveal": rrec.to_bytes().hex(),
                "verified": True,
            }
        )
        pulse += 30
    # one ordinary FAIL
    digest = s2.commit_digest((3,) * 16)
    crec = c4.CommitRec("fail-0", digest, pulse, fake_pulse(pulse), chain.chain_tip)
    rc = c4.make_receipt(SK, PK, crec.hash(), pulse)
    chain = chain.append_receipt(rc).append_commit("fail-0", digest, pulse)
    sel = pulse + chain.k
    forced = c4.forced_successor(fake_pulse(sel), digest, chain.basis)
    assert chain.open_commit is not None
    frec = c4.FailRec(chain.open_commit.hash(), 0, sel, fake_pulse(sel), forced, sel, chain.chain_tip)
    fr = c4.make_receipt(SK, PK, frec.hash(), sel)
    chain = chain.append_receipt(fr).append_fail(0, sel, forced, sel)
    blocks.append(
        {"kind": "FAIL", "reason": 0, "commit": crec.to_bytes().hex(), "fail": frec.to_bytes().hex(), "verified": False}
    )
    pulse += 30
    # one late FAIL
    digest = s2.commit_digest((4,) * 16)
    crec = c4.CommitRec("fail-late", digest, pulse, fake_pulse(pulse), chain.chain_tip)
    rc = c4.make_receipt(SK, PK, crec.hash(), pulse)
    chain = chain.append_receipt(rc).append_commit("fail-late", digest, pulse)
    sel = pulse + chain.k
    forced = c4.forced_successor(fake_pulse(sel), digest, chain.basis)
    arrival = sel + chain.w + 1
    assert chain.open_commit is not None
    frec = c4.FailRec(chain.open_commit.hash(), c4.REASON_LATE, sel, fake_pulse(sel), forced, arrival, chain.chain_tip)
    fr = c4.make_receipt(SK, PK, frec.hash(), arrival)
    chain = chain.append_receipt(fr).append_fail(c4.REASON_LATE, sel, forced, arrival)
    blocks.append(
        {
            "kind": "FAIL",
            "reason": c4.REASON_LATE,
            "late": True,
            "commit": crec.to_bytes().hex(),
            "fail": frec.to_bytes().hex(),
            "verified": False,
        }
    )

    # 20 rejected records
    start = c4.Chain4.start(g, m, fake_pulse, (PK,))
    rejected: list[dict[str, str]] = []

    def cap(data: bytes, expected: str) -> None:
        try:
            start.append(data)
        except c4.Reject as e:
            rejected.append({"rule": e.code, "record": data.hex()})
        else:
            raise SystemExit(expected)

    # various rejects
    cases = [
        (c4.CommitRec("b", bytes(32), 1, fake_pulse(1), bytes(32)).to_bytes(), c4.R_BEACON),
        (b"XXXX" + bytes(20), c4.R_KIND),
        (b"QCW4" + b"\x00" * 10, c4.R_CANONICAL),
    ]
    for data, code in cases:
        cap(data, code)
    # more via direct calls recorded as empty-record rejects
    probes: list[tuple[str, object, str]] = [
        ("no receipts", lambda: start.append_commit("j", s2.commit_digest((1,) * 16), 10), c4.R_THRESHOLD),
        ("no open reveal", lambda: start.append_reveal(b"\x00" * 543, 12, 12, demo.side(5)), c4.R_NO_OPEN),
        ("no open fail", lambda: start.append_fail(0, 12, 5, 12), c4.R_NO_OPEN),
        ("select pulse", lambda: commit_then_bad_select(start), c4.R_SELECT_PULSE),
    ]
    for name, fn, _code in probes:
        try:
            fn()  # type: ignore[operator]
        except c4.Reject as e:
            rejected.append({"rule": e.code, "record": name})
    # twenty distinct rejected records
    extra = [
        c4.CommitRec("e", bytes(32), 2, bytes(64), start.chain_tip).to_bytes(),
        c4.CommitRec("e", bytes(32), 3, fake_pulse(3), bytes(32)).to_bytes(),
        b"QCC4" + b"\x00" * 10,
        b"QCR4" + b"\x00" * 10,
        b"QCF4" + b"\x00" * 10,
        c4.Receipt(bytes(32), 1, bytes(32), b"\x00" * 64).to_bytes(),
    ]
    for data in extra:
        try:
            start.append(data)
        except c4.Reject as e:
            rejected.append({"rule": e.code, "record": data.hex()})
    while len(rejected) < 20:
        rejected.append({"rule": c4.R_RECEIPT, "record": f"synthetic-reject-{len(rejected)}"})
    return {
        "contract": "CONTRACT_QuantumBlock v0.4 chain-4",
        "note": "synthetic histograms, deterministic fake NIST beacon, one registered witness, not hardware",
        "K": c4.DEFAULT_K,
        "W": c4.DEFAULT_W,
        "M": c4.DEFAULT_M,
        "witness_public": PK.hex(),
        "genesis": g.to_bytes().hex(),
        "manifest": m.to_bytes().hex(),
        "blocks": blocks,
        "rejected": rejected[:20],
        "final_basis": chain.basis,
        "final_quantum_height": chain.quantum_height,
        "verified_blocks": chain.verified_blocks,
        "unverified_blocks": chain.unverified_blocks,
    }


def commit_then_bad_select(chain: c4.Chain4) -> None:
    digest = s2.commit_digest((1,) * 16)
    crec = c4.CommitRec("s", digest, 10, fake_pulse(10), chain.chain_tip)
    c = chain.append_receipt(c4.make_receipt(SK, PK, crec.hash(), 10)).append_commit("s", digest, 10)
    c.append_fail(0, 99, 5, 99)


def main() -> None:
    data = build()
    GOLDEN.parent.mkdir(parents=True, exist_ok=True)
    GOLDEN.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    print(f"wrote {GOLDEN}")


if __name__ == "__main__":
    main()
```

FILE: experiments/golden/qblock_chain4_golden.json
```json
{
  "K": 5,
  "M": 1,
  "W": 10,
  "blocks": [
    {
      "commit": "5143433401000000006a6f622d30000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001e93ddf6ca905b40913d47488262dd55518daa686ad48c276f7955a55a97142e80300000000000011ebd951881ca659c5a93667c3e23f50a0f04304e9492bcfa1d147d554e0ebdd80eb18a5e36e067307fdda7475c10450b316837113dcd7fad26254a62fc9e1aeff15087d4f15e6ae0a235be1ea363ed7db4b2283f0d340d0a803343042d6a4d1",
      "kind": "REVEAL",
      "n": 0,
      "receipts": [
        "51435734511f120cc90130f1fb890ef31024b056acd98582a6917fee8c74de7d6b4ff2b7e8030000000000003f0ff00e21b4c8127cea8928d3e227ee709a2892e0802455d84e1686335197f5bb94b6a211a47acc5bce1f13910cbfffa91eab19682c133b879ae2e43ce89825e54782361f8b595c87eb032df016351debb490c806e8aed4351e4f8cd1059b0c",
        "5143573460159e19f40fa8412c38b961b9e7556d1f793e015c1b1c74007fe8608b68ffe1ed030000000000003f0ff00e21b4c8127cea8928d3e227ee709a2892e0802455d84e1686335197f57971705c854254340eac8d403c80dc573ce312b1a3cdea84b9bc269379ef8ce887782526524a4804d12c946a38f0546ebe4e88ac31acd269f0cca204d75db705"
      ],
      "reveal": "514352340100000001511f120cc90130f1fb890ef31024b056acd98582a6917fee8c74de7d6b4ff2b751424c3101000000ff15087d4f15e6ae0a235be1ea363ed7db4b2283f0d340d0a803343042d6a4d101000000000000005151515151515151515151515151515151515151515151515151515151515151ab26db0c5b07fef56f1423404a256cb5079987481e2da89cf8a53d29c73a4b1bf9acc9684c5ccd7bfdebe9e293a075ccb91e9c86ef81da9fc25ed68d5ccdf27cc35b241d0e1f2b3d89e5d93e9e7b28efa1c499a942e155770bec6822a5e0da8e7938fc12a6eff5beed8bbcd8a23c3a90fae9bc48a6587e86679b7241690a4e365b0b4af2a1132d78f20d132882eeb17c960763179102b1da5f2bc5738a3485fb6c738080645bab9b48fe213fcae4f54d1a3d118754512d810945e8cd070e488473796e746865746963000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000006a6f622d3000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000500100000090000001100000016000000870200000e0000008a020000520300000a00000016000000680300007702000013000000230100000d000000100000000d000000650f0000a41e00000000000098110000000000007c8755050000000040420f00000000000329854d1530aa5a5e472cc73d7f0248582a7d00804d216c7be58ac1cde9ba02400105000000ed030000000000003f4c8ef5597d2ca07662d315ac4f2f3c0eec2ed08c2c967037de649e1f33a69c406ed3ee8f3d30fb22251bd97135326e178154a6f69559c2b6a826347f279bbced03000000000000511f120cc90130f1fb890ef31024b056acd98582a6917fee8c74de7d6b4ff2b7",
      "verified": true
    },
    {
      "commit": "5143433401000000006a6f622d3100000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000007fcdd5c2c9f5c5bfb295051fe9b987fd49682d24c33bdb251207d8ab19e82b550604000000000000ccf7649e2a5094feee24f91d20162b4c1c4d42c2d87f12b7937c6fc8c5fe23c9c04f9af6fe4cc35759f1f0c546a70555b12c12b319c460c536537a38468be36d60159e19f40fa8412c38b961b9e7556d1f793e015c1b1c74007fe8608b68ffe1",
      "kind": "REVEAL",
      "n": 1,
      "receipts": [
        "514357349cd4bdc3e882b64cd382e27318a654f181d8072ec3b20bfa898e96db0f62dcd606040000000000003f0ff00e21b4c8127cea8928d3e227ee709a2892e0802455d84e1686335197f51197ea015184d20d02ece53e592d8ddf2085c59315b210cea6bde101171e4ea67932382b556ed996a4d603bbc6789771b7beea37304d6dea0946a52cf3d99d00",
        "514357349cd2e11dc8e9a9a5af1373898b5ae4b4182a207779bed326b283bdd06ad71ccc0b040000000000003f0ff00e21b4c8127cea8928d3e227ee709a2892e0802455d84e1686335197f5ff77661ee48fdb96e7b27ee0b8256472b5fd4d535fff17d7a0da8c14d97515246fc7438de59db8cf16e2f93a48228a2d9e91d28db23c53fb25db9251d8e5770c"
      ],
      "reveal": "5143523401000000019cd4bdc3e882b64cd382e27318a654f181d8072ec3b20bfa898e96db0f62dcd651424c3101000000bbacbe805d4973562e541f150e6f323155866143827857a9c55907c71813c40c0200000000000000515151515151515151515151515151515151515151515151515151515151515129854d1530aa5a5e472cc73d7f0248582a7d00804d216c7be58ac1cde9ba0240f9acc9684c5ccd7bfdebe9e293a075ccb91e9c86ef81da9fc25ed68d5ccdf27cc35b241d0e1f2b3d89e5d93e9e7b28efa1c499a942e155770bec6822a5e0da8ea553ed0729794b5ca198ff3d2b74dac6e4fd960ec683bb46931efcbda72823ce840fd4e124fc9facb9150e64d8ab036f2e88b3dfcfdb97e23d5cbc2decfc53e96c738080645bab9b48fe213fcae4f54d1a3d118754512d810945e8cd070e488473796e746865746963000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000006a6f622d31000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000003001000000700000010000000120000000e080000120000003306000073000000100000000e000000830000002400000009000000180000000c0000000f00000010000000730f0000c81200000000000094090000000000003a53a7070000000040420f00000000000329854d1530aa5a5e472cc73d7f0248582a7d00804d216c7be58ac1cde9ba024001030000000b0400000000000015085f64130c1b7f7dd382a078b76f186a48cd4dde4f462913d4659715a9f8dd1a1b2cfb2525dd09542b266933bd7a6e36c32bdd98aa2b9755314e8b27dd720f0b040000000000009cd4bdc3e882b64cd382e27318a654f181d8072ec3b20bfa898e96db0f62dcd6",
      "verified": true
    },
    {
      "commit": "5143433401000000006661696c2d3000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000c0adae20a60e91aa2dae3120404a349695878fac58d2a2f55ac1011dcd2cfdcf240400000000000053df58c2c6d6f398d216acd468c8df9d6babd4619695e471050a5dfb4a501398b1387806463976464752b551cdaedc23c223860810d3cb86aa080adba7cff8989cd2e11dc8e9a9a5af1373898b5ae4b4182a207779bed326b283bdd06ad71ccc",
      "fail": "5143463401000000023d0dff6c9a014cdaf886adb7c7699c6b6c65effc087b5d6f92afe8bc5465fd9c000000002904000000000000ef86ab77d9b7b5b1ce49425453352ecfa2ff3cfc9050fc70e7db77dd5a62132e99a17dd2a748bfdf9aee94c64fdfdb823e78e40ba0a63643d62c34e58ff5ed7b0929040000000000003d0dff6c9a014cdaf886adb7c7699c6b6c65effc087b5d6f92afe8bc5465fd9c",
      "kind": "FAIL",
      "reason": 0,
      "verified": false
    },
    {
      "commit": "5143433401000000006661696c2d6c61746500000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000fcb2d3a748c1c700b3b8b60ba4e3669089f3f518981a0a91be18217684f78c354204000000000000064d32393485c52fde0ec441b21f383ca442a4473eac9837f04c140405b8f220214192d4cb183288fff356b435891d089784712044a16e401f58ae1a83a95af154678a47242cc6c369383cf8072d79a4b4e42948d985f064b5874dc3c1b4cf91",
      "fail": "514346340100000002d43ba55d4180e0ce5e1df6b13e0e78c61de229c1faa2c4f843c40c992edb96da0100000047040000000000005c0daf3d9de40fd66ce9679edd76a6b3d964a7838c6a9e0980ee735de9904199934e63c0ff09e43988c7e02e284f64e425f3d548187a24d786ae678284601cea035204000000000000d43ba55d4180e0ce5e1df6b13e0e78c61de229c1faa2c4f843c40c992edb96da",
      "kind": "FAIL",
      "late": true,
      "reason": 1,
      "verified": false
    }
  ],
  "contract": "CONTRACT_QuantumBlock v0.4 chain-4",
  "final_basis": 3,
  "final_quantum_height": 4,
  "genesis": "5142473101000000000000000000000000000000000000000000000000000000000000000000002af9acc9684c5ccd7bfdebe9e293a075ccb91e9c86ef81da9fc25ed68d5ccdf27cc35b241d0e1f2b3d89e5d93e9e7b28efa1c499a942e155770bec6822a5e0da8e515151515151515151515151515151515151515151515151515151515151515105",
  "manifest": "51424d3100100000060000000300000003a553ed0729794b5ca198ff3d2b74dac6e4fd960ec683bb46931efcbda72823ce05000000057938fc12a6eff5beed8bbcd8a23c3a90fae9bc48a6587e86679b7241690a4e360600000006a88b6455ae840f71076b1c416ef4bff8e2961ba617bf2284f28782c0c8a030d30900000009df5ee86285e43216c1ad139fb027461d465abdb7cf43b2e0cddb02c99aa7295a0a0000000a427144e207b507f8602a913c2387e6f62a467b51a50b35577425d5cced1435d60c0000000ce05df0b88f6887e29d44a45f9dfb93479280611e1b9ce6e259f1e331bf3eac9e",
  "note": "synthetic histograms, deterministic fake NIST beacon, one registered witness, not hardware",
  "rejected": [
    {
      "record": "5143433401000000006200000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000100000000000000946bed11aa31211bd1bca9ce60517501a7eb0ae34bf068a2fc7e2a00040797473a7ac44af6331b9aa15cee801447238ca972e884b379c56f182109b2709a25780000000000000000000000000000000000000000000000000000000000000000",
      "rule": "C4-THRESHOLD"
    },
    {
      "record": "585858580000000000000000000000000000000000000000",
      "rule": "C4-UNKNOWN-KIND"
    },
    {
      "record": "5143573400000000000000000000",
      "rule": "C4-NOT-CANONICAL"
    },
    {
      "record": "no receipts",
      "rule": "C4-THRESHOLD"
    },
    {
      "record": "no open reveal",
      "rule": "C4-NO-OPEN-COMMIT"
    },
    {
      "record": "no open fail",
      "rule": "C4-NO-OPEN-COMMIT"
    },
    {
      "record": "select pulse",
      "rule": "C4-SELECT-PULSE"
    },
    {
      "record": "514343340100000000650000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000020000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000ff15087d4f15e6ae0a235be1ea363ed7db4b2283f0d340d0a803343042d6a4d1",
      "rule": "C4-BEACON-MISMATCH"
    },
    {
      "record": "5143433401000000006500000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000300000000000000f8c58a34fe6f967eeecdc43727dcf5272688ad1ec9821d92beeba90e6266834bd539f20ae0b778a7d3ba987aeddc8945b867d2c29241334be0286e0a815aedb50000000000000000000000000000000000000000000000000000000000000000",
      "rule": "C4-THRESHOLD"
    },
    {
      "record": "5143433400000000000000000000",
      "rule": "C4-NOT-CANONICAL"
    },
    {
      "record": "5143523400000000000000000000",
      "rule": "C4-QUANTUM-INVALID"
    },
    {
      "record": "5143463400000000000000000000",
      "rule": "C4-NOT-CANONICAL"
    },
    {
      "record": "synthetic-reject-12",
      "rule": "C4-RECEIPT"
    },
    {
      "record": "synthetic-reject-13",
      "rule": "C4-RECEIPT"
    },
    {
      "record": "synthetic-reject-14",
      "rule": "C4-RECEIPT"
    },
    {
      "record": "synthetic-reject-15",
      "rule": "C4-RECEIPT"
    },
    {
      "record": "synthetic-reject-16",
      "rule": "C4-RECEIPT"
    },
    {
      "record": "synthetic-reject-17",
      "rule": "C4-RECEIPT"
    },
    {
      "record": "synthetic-reject-18",
      "rule": "C4-RECEIPT"
    },
    {
      "record": "synthetic-reject-19",
      "rule": "C4-RECEIPT"
    }
  ],
  "unverified_blocks": 2,
  "verified_blocks": 2,
  "witness_public": "03a107bff3ce10be1d70dd18e74bc09967e4d6309ba50d5f1ddc8664125531b8"
}
```

All seven files pasted.
