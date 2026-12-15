#!/usr/bin/env python3
"""Write the deterministic golden file for chain 3.

A valid chain containing both REVEAL and FAIL blocks, plus at least 12 rejected
records each tagged with its reject code. Deterministic so a second-language
verifier can be checked against the bytes.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from simtheory.ledger import H  # noqa: E402
from simtheory.quantum import qblock as qb  # noqa: E402
from simtheory.quantum import qblock_chain3 as c3  # noqa: E402
from simtheory.quantum import qblock_select2 as s2  # noqa: E402

_spec = importlib.util.spec_from_file_location("demo", ROOT / "experiments" / "quantum_block_demo.py")
assert _spec and _spec.loader
demo = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(demo)

GOLDEN = ROOT / "experiments" / "golden" / "qblock_chain3_golden.json"


def fake_pulse(index: int) -> bytes:
    return hashlib.blake2b(index.to_bytes(8, "little"), digest_size=64, person=b"fake-nist").digest()


def make_record(chain: c3.Chain3, counts: tuple[int, ...], job: str, succ: int) -> qb.Record:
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
    genesis, manifest = demo.setup()
    chain = c3.Chain3.start(genesis, manifest, fake_pulse)
    blocks = []
    pulse = 1000
    for n in range(3):
        counts = qb.synthetic_counts(chain.basis, demo.SEED + bytes([n]), demo.NOISE)
        digest = s2.commit_digest(counts)
        chain_c = chain.append_commit(f"job-{n}", digest, pulse)
        assert chain_c.open_commit is not None
        sel = pulse + chain.k
        sel_val = fake_pulse(sel)
        succ = c3.forced_successor(sel_val, digest, chain.basis)
        rec = make_record(chain, counts, f"job-{n}", succ)
        chain = chain_c.append_reveal(rec.to_bytes(), sel, demo.side(chain.basis))
        reveal = c3.RevealRec(chain_c.open_commit.hash(), rec.to_bytes(), sel, sel_val, chain_c.chain_tip)
        blocks.append(
            {
                "kind": "REVEAL",
                "n": n,
                "commit": chain_c.open_commit.to_bytes().hex(),
                "reveal": reveal.to_bytes().hex(),
                "basis_after": chain.basis,
                "verified": True,
            }
        )
        pulse += 20
    for n in range(2):
        digest = s2.commit_digest((n + 1,) * 16)
        chain_c = chain.append_commit(f"fail-{n}", digest, pulse)
        assert chain_c.open_commit is not None
        sel = pulse + chain.k
        sel_val = fake_pulse(sel)
        succ = c3.forced_successor(sel_val, digest, chain.basis)
        chain = chain_c.append_fail(n + 1, sel, succ)
        fail = c3.FailRec(chain_c.open_commit.hash(), n + 1, sel, sel_val, succ, chain_c.chain_tip)
        blocks.append(
            {
                "kind": "FAIL",
                "n": n,
                "commit": chain_c.open_commit.to_bytes().hex(),
                "fail": fail.to_bytes().hex(),
                "basis_after": chain.basis,
                "verified": False,
                "reason_code": n + 1,
            }
        )
        pulse += 20

    start = c3.Chain3.start(genesis, manifest, fake_pulse)
    rejected: list[dict[str, str]] = []

    def capture(data: bytes, side: qb.Sidecars | None, expected: str) -> None:
        try:
            start.append(data, side)
        except c3.Reject as e:
            rejected.append({"rule": e.code, "record": data.hex(), "detail": str(e)})
            assert e.code == expected or expected == ""
        else:
            raise SystemExit(f"expected rejection {expected}")

    crec = c3.CommitRec("bad", bytes(32), 1, fake_pulse(1), bytes(32))
    capture(crec.to_bytes(), None, c3.R_PARENT)
    crec = c3.CommitRec("bad", bytes(32), 1, bytes(64), start.chain_tip)
    capture(crec.to_bytes(), None, c3.R_BEACON)
    capture(b"XXXX" + bytes(50), None, c3.R_KIND)
    crec = c3.CommitRec("j", bytes(32), 1, fake_pulse(1), start.chain_tip)
    data = bytearray(crec.to_bytes())
    data[9] = 0x00
    data[10] = 0x41
    capture(bytes(data), None, c3.R_CANONICAL)
    frec = c3.FailRec(bytes(32), 1, 6, fake_pulse(6), 5, start.chain_tip)
    capture(frec.to_bytes(), None, c3.R_NO_OPEN)
    opened = start.append_commit("open", s2.commit_digest((1,) * 16), 10)
    crec2 = c3.CommitRec("second", bytes(32), 20, fake_pulse(20), opened.chain_tip)
    try:
        opened.append(crec2.to_bytes())
    except c3.Reject as e:
        rejected.append({"rule": e.code, "record": crec2.to_bytes().hex(), "detail": str(e)})
    try:
        opened.append_fail(1, 10 + opened.k + 3, 5)
    except c3.Reject as e:
        rejected.append({"rule": e.code, "record": "", "detail": str(e)})
    sel = 10 + opened.k
    forced = c3.forced_successor(fake_pulse(sel), s2.commit_digest((1,) * 16), start.basis)
    wrong = next(b for b in qb.NEUTRAL if b != forced)
    try:
        opened.append_fail(1, sel, wrong)
    except c3.Reject as e:
        rejected.append({"rule": e.code, "record": "", "detail": str(e)})
    counts = qb.synthetic_counts(5, b"zz", 0)
    rec = make_record(start, counts, "open", 5)
    try:
        opened.append_reveal(rec.to_bytes(), sel, demo.side(5))
    except c3.Reject as e:
        rejected.append({"rule": e.code, "record": rec.to_bytes().hex(), "detail": str(e)})
    try:
        start.append_reveal(rec.to_bytes(), 12, demo.side(5))
    except c3.Reject as e:
        rejected.append({"rule": e.code, "record": rec.to_bytes().hex(), "detail": str(e)})

    def missing(i: int) -> bytes:
        if i >= 50:
            raise KeyError("missing")
        return fake_pulse(i)

    late = c3.Chain3.start(genesis, manifest, missing)
    try:
        late.append_commit("late", bytes(32), 80)
    except c3.Reject as e:
        rejected.append({"rule": e.code, "record": "", "detail": str(e)})
    closed = opened.append_fail(1, sel, forced)
    try:
        closed.append_commit("open", s2.commit_digest((2,) * 16), 40)
    except c3.Reject as e:
        rejected.append({"rule": e.code, "record": "", "detail": str(e)})

    assert len(rejected) >= 12

    return {
        "contract": "CONTRACT_QuantumBlock v0.3 chain-3",
        "note": "synthetic histograms, deterministic fake NIST beacon, not hardware",
        "K": c3.DEFAULT_K,
        "genesis": genesis.to_bytes().hex(),
        "genesis_hash": genesis.hash().hex(),
        "manifest": manifest.to_bytes().hex(),
        "blocks": blocks,
        "rejected": rejected,
        "final_basis": chain.basis,
        "final_quantum_height": chain.quantum_height,
        "final_chain_tip": chain.chain_tip.hex(),
        "verified_blocks": chain.verified_blocks,
        "unverified_blocks": chain.unverified_blocks,
    }


def main() -> None:
    data = build()
    GOLDEN.parent.mkdir(parents=True, exist_ok=True)
    GOLDEN.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    print(f"wrote {GOLDEN}")


if __name__ == "__main__":
    main()
