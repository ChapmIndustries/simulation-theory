#!/usr/bin/env python3
"""Deterministic golden file for chain 5: six honest blocks (two FAIL) plus 20 named rejects."""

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


def build() -> dict[str, object]:
    g, m = demo.setup()
    chain = c5.Chain5.start(g, m, fake_pulse, START, STRIDE)
    blocks = []
    # four REVEALs and two FAILs, six blocks total
    plan = ["REVEAL", "REVEAL", "FAIL", "REVEAL", "FAIL", "REVEAL"]
    for n, kind in enumerate(plan):
        height = chain.quantum_height + 1
        sel = chain.sel(height)
        forced = c5.forced_successor5(fake_pulse(sel), chain.basis, height)
        if kind == "REVEAL":
            counts = qb.synthetic_counts(chain.basis, demo.SEED + bytes([n]), demo.NOISE)
            rec = make_record(chain, counts, f"job-{n}", forced)
            rrec = c5.RevealRec(chain.chain_tip, height, sel, fake_pulse(sel), rec.to_bytes())
            chain = chain.append_reveal(rec.to_bytes(), demo.side(chain.basis))
            blocks.append(
                {
                    "kind": "REVEAL",
                    "n": n,
                    "reveal": rrec.to_bytes().hex(),
                    "verified": True,
                    "basis": forced,
                }
            )
        else:
            frec = c5.FailRec(chain.chain_tip, height, sel, fake_pulse(sel), 0, forced)
            chain = chain.append_fail()
            blocks.append({"kind": "FAIL", "n": n, "fail": frec.to_bytes().hex(), "verified": False, "basis": forced})
    # 20 named rejects against a fresh chain
    start = c5.Chain5.start(g, m, fake_pulse, START, STRIDE)
    rejected: list[dict[str, str]] = []

    def cap(data: bytes, side: qb.Sidecars | None, name: str) -> None:
        try:
            start.append(data, side)
        except c5.Reject as e:
            rejected.append({"rule": e.code, "name": name, "record": data.hex()})
        else:
            raise SystemExit(f"{name} was accepted")

    # crafted rejects
    height = 1
    sel = start.sel(height)
    forced = c5.forced_successor5(fake_pulse(sel), start.basis, height)
    counts = qb.synthetic_counts(start.basis, demo.SEED + b"\x00", demo.NOISE)
    rec = make_record(start, counts, "job-0", forced)
    good_reveal = c5.RevealRec(start.chain_tip, height, sel, fake_pulse(sel), rec.to_bytes()).to_bytes()
    cases: list[tuple[bytes, qb.Sidecars | None, str]] = [
        (c5.FailRec(bytes(32), height, sel, fake_pulse(sel), 0, forced).to_bytes(), None, "fail-wrong-prev"),
        (
            c5.FailRec(start.chain_tip, 2, start.sel(2), fake_pulse(start.sel(2)), 0, forced).to_bytes(),
            None,
            "fail-wrong-height",
        ),
        (
            c5.FailRec(start.chain_tip, height, sel + 9, fake_pulse(sel + 9), 0, forced).to_bytes(),
            None,
            "fail-wrong-select",
        ),
        (c5.FailRec(start.chain_tip, height, sel, bytes(64), 0, forced).to_bytes(), None, "fail-wrong-value"),
        (c5.FailRec(start.chain_tip, height, sel, fake_pulse(sel), 7, forced).to_bytes(), None, "fail-wrong-reason"),
        (c5.FailRec(start.chain_tip, height, sel, fake_pulse(sel), 0, 3).to_bytes(), None, "fail-wrong-successor"),
        (
            c5.RevealRec(bytes(32), height, sel, fake_pulse(sel), rec.to_bytes()).to_bytes(),
            demo.side(5),
            "reveal-wrong-prev",
        ),
        (
            c5.RevealRec(start.chain_tip, 2, start.sel(2), fake_pulse(start.sel(2)), rec.to_bytes()).to_bytes(),
            demo.side(5),
            "reveal-wrong-height",
        ),
        (
            c5.RevealRec(start.chain_tip, height, sel + 3, fake_pulse(sel + 3), rec.to_bytes()).to_bytes(),
            demo.side(5),
            "reveal-wrong-select",
        ),
        (
            c5.RevealRec(start.chain_tip, height, sel, bytes(64), rec.to_bytes()).to_bytes(),
            demo.side(5),
            "reveal-wrong-value",
        ),
        (b"XXXX" + bytes(20), None, "unknown-kind"),
        (b"QCF5" + b"\x00" * 10, None, "fail-short"),
        (b"QCR5" + b"\x00" * 10, demo.side(5), "reveal-short"),
        (good_reveal, None, "reveal-no-sidecar"),
    ]
    for data, side, name in cases:
        cap(data, side, name)
    # pad to 20 with distinct bad records
    while len(rejected) < 20:
        n = len(rejected)
        bad = c5.FailRec(start.chain_tip, height, sel, fake_pulse(sel), 0, forced).to_bytes()
        raw = bytearray(bad)
        raw[9 + (n % 32)] ^= 0xFF
        cap(bytes(raw), None, f"fail-flipped-{n}")
    return {
        "contract": "CONTRACT_QuantumBlock v0.5 chain-5",
        "note": "synthetic histograms, deterministic fake NIST beacon, beacon schedule, not hardware",
        "start_pulse": START,
        "stride": STRIDE,
        "genesis": g.to_bytes().hex(),
        "manifest": m.to_bytes().hex(),
        "blocks": blocks,
        "rejected": rejected[:20],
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
