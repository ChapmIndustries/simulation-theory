#!/usr/bin/env python3
"""Deterministic golden file for chain 5 (contract v0.6 admission order).

Six honest blocks (two FAIL), one named reject for each rejection identifier
that a byte record can reach, and successor test vectors. The file is
self-contained: it carries every pulse value and every sidecar it needs, so a
verifier in another language can replay it without this repository's helpers
(asked for by Grok's Go attempt of 2026-12-16, which had to guess them).
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from simtheory.ledger import H  # noqa: E402
from simtheory.quantum import qblock as qb  # noqa: E402
from simtheory.quantum import qblock_chain5 as c5  # noqa: E402

_spec = importlib.util.spec_from_file_location("demo", ROOT / "experiments" / "quantum_block_demo.py")
assert _spec and _spec.loader
demo = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(demo)

GOLDEN = ROOT / "experiments" / "golden" / "qblock_chain5_golden.json"
START = 1000
STRIDE = 1


def fake_pulse(i: int) -> bytes:
    return hashlib.blake2b(i.to_bytes(8, "little"), digest_size=64, person=b"fake-nist").digest()


def make_record(chain: c5.Chain5, counts: tuple[int, ...], job: str, succ: int) -> qb.Record:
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


def side_hex(side: qb.Sidecars | None) -> dict[str, str] | None:
    if side is None:
        return None
    return {"logical": side.logical.hex(), "executed": side.executed.hex(), "calibration": side.calibration.hex()}


def build() -> dict[str, object]:
    g, m = demo.setup()
    pulses: dict[int, bytes] = {}

    def lookup(i: int) -> bytes:
        if i >= 5000:
            raise c5.PulseMissing(str(i))
        pulses[i] = fake_pulse(i)
        return pulses[i]

    chain = c5.Chain5.start(g, m, lookup, START, STRIDE)
    start_tip = chain.chain_tip
    blocks: list[dict[str, object]] = []
    plan = ["REVEAL", "REVEAL", "FAIL", "REVEAL", "FAIL", "REVEAL"]
    for n, kind in enumerate(plan):
        height = chain.quantum_height + 1
        sel = chain.sel(height)
        forced = c5.forced_successor5(lookup(sel), chain.basis, height)
        side: qb.Sidecars | None = None
        if kind == "REVEAL":
            counts = qb.synthetic_counts(chain.basis, demo.SEED + bytes([n]), demo.NOISE)
            rec = make_record(chain, counts, f"job-{n}", forced)
            side = demo.side(chain.basis)
            data = c5.RevealRec(chain.chain_tip, height, sel, lookup(sel), rec.to_bytes()).to_bytes()
        else:
            data = c5.FailRec(chain.chain_tip, height, sel, lookup(sel), n, forced).to_bytes()  # reason = n: opaque
        chain = chain.append(data, side)
        blocks.append(
            {
                "kind": kind,
                "record": data.hex(),
                "sidecars": side_hex(side),
                "verified": kind == "REVEAL",
                "basis_after": chain.basis,
                "quantum_tip_after": chain.quantum_tip.hex(),
                "chain_tip_after": chain.chain_tip.hex(),
            }
        )

    # Named rejects, each against the state after block 1 (height 1, one receipt consumed).
    base = c5.Chain5.start(g, m, lookup, START, STRIDE).append(
        bytes.fromhex(str(blocks[0]["record"])), demo.side(qb.VACUUM)
    )
    height = 2
    sel = base.sel(height)
    pulse = lookup(sel)
    forced = c5.forced_successor5(pulse, base.basis, height)
    side = demo.side(base.basis)
    counts = qb.synthetic_counts(base.basis, demo.SEED + b"\x09", demo.NOISE)
    rec = make_record(base, counts, "job-r", forced)
    other = next(x for x in qb.NEUTRAL if x != forced)
    bad_counts = tuple([qb.SHOTS] + [0] * 15)

    def reveal(record: qb.Record, **outer: object) -> bytes:
        f: dict[str, object] = {"prev_head": base.chain_tip, "height": height, "select_index": sel, "select_value": pulse}
        f.update(outer)
        return c5.RevealRec(record=record.to_bytes(), **f).to_bytes()  # type: ignore[arg-type]

    def fail(**outer: object) -> bytes:
        f: dict[str, object] = {
            "prev_head": base.chain_tip,
            "height": height,
            "select_index": sel,
            "select_value": pulse,
            "reason_code": 0,
            "successor_basis": forced,
        }
        f.update(outer)
        return c5.FailRec(**f).to_bytes()  # type: ignore[arg-type]

    good_fail = fail()
    good_reveal = reveal(rec)
    first = qb.Record.from_bytes(c5.RevealRec.from_bytes(bytes.fromhex(str(blocks[0]["record"]))).record)
    reused = replace(rec, backend_name=first.backend_name, job_id=first.job_id, circuit_index=first.circuit_index)
    cases: list[tuple[str, str, bytes, qb.Sidecars | None]] = [
        ("C5-FORMAT", "fail-truncated", good_fail[:-1], None),
        ("C5-FORMAT", "fail-trailing-byte", good_fail + b"\x00", None),
        ("C5-FORMAT", "fail-version-2", good_fail[:4] + b"\x02" + good_fail[5:], None),
        ("C5-FORMAT", "fail-kind-byte-1", good_fail[:8] + b"\x01" + good_fail[9:], None),
        ("C5-FORMAT", "reveal-truncated", good_reveal[:-1], side),
        ("C5-FORMAT", "reveal-kind-byte-2", good_reveal[:8] + b"\x02" + good_reveal[9:], side),
        ("C5-KIND", "unknown-magic", b"XXXX" + good_fail[4:], None),
        ("C5-KIND", "chain-4-commit-magic", b"QCC4" + good_fail[4:], None),
        ("C5-HEIGHT", "fail-repeated-height", fail(height=1), None),
        ("C5-HEIGHT", "fail-skipped-height", fail(height=3), None),
        ("C5-HEIGHT", "reveal-embedded-height", reveal(replace(rec, height=3)), side),
        ("C5-PARENT", "fail-wrong-prev-head", fail(prev_head=start_tip), None),
        ("C5-PARENT", "reveal-wrong-prev-head", reveal(rec, prev_head=start_tip), side),
        ("C5-PARENT", "reveal-embedded-parent", reveal(replace(rec, parent_hash=bytes(32))), side),
        ("C5-PARENT", "fail-wrong-parent-and-wrong-index", fail(prev_head=start_tip, select_index=sel + 1), None),
        ("C5-SELECT-INDEX", "fail-next-index", fail(select_index=sel + 1, select_value=lookup(sel + 1)), None),
        ("C5-SELECT-INDEX", "reveal-earlier-index", reveal(rec, select_index=sel - 1, select_value=lookup(sel - 1)), side),
        ("C5-BEACON-MISMATCH", "fail-zero-pulse", fail(select_value=bytes(64)), None),
        ("C5-BEACON-MISMATCH", "reveal-neighbour-pulse", reveal(rec, select_value=lookup(sel + 1)), side),
        ("C5-SIDECAR", "reveal-without-sidecars", good_reveal, None),
        ("C5-SIDECAR", "fail-with-sidecars", good_fail, side),
        ("C5-RECORD", "reveal-embedded-magic", good_reveal[:121] + b"X" + good_reveal[122:], side),
        ("C5-JOB-REUSED", "reveal-receipt-of-block-1", reveal(reused), side),
        ("C5-ACCEPTANCE", "reveal-failing-histogram", reveal(make_record(base, bad_counts, "job-r", forced)), side),
        ("C5-VERDICT", "reveal-verdict-0-on-passing-histogram", reveal(replace(rec, verdict=0)), side),
        ("C5-SUCCESSOR", "fail-other-successor", fail(successor_basis=other), None),
        ("C5-SUCCESSOR", "reveal-other-successor", reveal(make_record(base, counts, "job-r", other)), side),
        ("C5-SUCCESSOR-ROOT", "reveal-zero-successor-root", reveal(replace(rec, successor_state_root=bytes(32))), side),
        ("C5-QUANTUM", "reveal-wrong-calibration-sidecar", good_reveal, replace(side, calibration=b"other")),
        ("C5-QUANTUM", "reveal-wrong-shot-count-field", reveal(replace(rec, shots=rec.shots + 1)), side),
    ]
    rejected: list[dict[str, object]] = []
    for rule, name, data, case_side in cases:
        try:
            base.append(data, case_side)
        except c5.Reject as e:
            if e.code != rule:
                raise SystemExit(f"{name}: expected {rule}, got {e.code}") from e
            rejected.append({"rule": rule, "name": name, "record": data.hex(), "sidecars": side_hex(case_side)})
        else:
            raise SystemExit(f"{name} was accepted")
    # both good records must be accepted from the same state, or the rejects above prove nothing
    assert base.append(good_fail).basis == base.append(good_reveal, side).basis == forced

    vectors = [
        {"pulse_index": i, "basis": basis, "height": h, "successor": c5.forced_successor5(lookup(i), basis, h)}
        for i in (START + 1, START + 2, START + 3, START + 4)
        for basis in qb.NEUTRAL
        for h in (1, 2, 2**64 - 1)
    ]
    return {
        "contract": "CONTRACT_QuantumBlock v0.6 chain-5 core admission (unregistered replay)",
        "note": "synthetic histograms and a deterministic fake beacon table; not hardware, not an authenticated beacon",
        "start_pulse": START,
        "stride": STRIDE,
        "genesis": g.to_bytes().hex(),
        "manifest": m.to_bytes().hex(),
        "start_chain_tip": start_tip.hex(),
        "pulses": {str(i): v.hex() for i, v in sorted(pulses.items())},
        "pulses_missing_from": 5000,
        "blocks": blocks,
        "rejects_apply_after_block": 1,
        "rejected": rejected,
        "accepted_alternatives_after_block_1": {"fail": good_fail.hex(), "reveal": good_reveal.hex(), "sidecars": side_hex(side)},
        "successor_vectors": vectors,
        "final_basis": chain.basis,
        "final_quantum_height": chain.quantum_height,
        "verified_blocks": chain.verified_blocks,
        "unverified_blocks": chain.unverified_blocks,
        "trajectory": [list(t) for t in chain.trajectory()],
    }


def main() -> None:
    data = build()
    GOLDEN.parent.mkdir(parents=True, exist_ok=True)
    GOLDEN.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    print(f"wrote {GOLDEN}")


if __name__ == "__main__":
    main()
