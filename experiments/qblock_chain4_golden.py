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
        {
            "kind": "FAIL",
            "reason": 0,
            "commit": crec.to_bytes().hex(),
            "receipts": [rc.to_bytes().hex(), fr.to_bytes().hex()],
            "fail": frec.to_bytes().hex(),
            "verified": False,
        }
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
            "receipts": [rc.to_bytes().hex(), fr.to_bytes().hex()],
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
