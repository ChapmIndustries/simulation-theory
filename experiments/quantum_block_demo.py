#!/usr/bin/env python3
"""Quantum block demo and golden file (CONTRACT_QuantumBlock_v0.1). SYNTHETIC histograms, no hardware.

Builds a chain of quantum-region blocks from hash-derived histograms, replays it, shows that another
admitted histogram gives another successor (Q16) and that no record means no transition (Q17), and
writes or checks tests/golden/quantum_block_v0_1.json for a second implementation (Q18).

    PYTHONPATH=src python experiments/quantum_block_demo.py [--write | --check]
"""

from __future__ import annotations

import json
import sys
from dataclasses import replace
from pathlib import Path

from simtheory.quantum import qblock as qb

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "tests" / "golden" / "quantum_block_v0_1.json"
SEED = bytes.fromhex("00" * 31 + "2a")
REGION = bytes.fromhex("51" * 32)
BLOCKS = 6
NOISE = 60  # per mille of shots replaced by a uniform word: a stand-in for device noise


def side(basis: int) -> qb.Sidecars:
    return qb.Sidecars(b"synthetic logical circuit, input %d" % basis, b"synthetic executed circuit, input %d" % basis,
                       b"synthetic calibration")


def setup() -> tuple[qb.Genesis, qb.Manifest]:
    manifest = qb.Manifest(tuple((b, b, qb.H(qb.P_LOGICAL, side(b).logical)) for b in qb.NEUTRAL))
    return qb.Genesis(SEED, manifest.digest(), REGION), manifest


def build() -> dict[str, object]:
    genesis, manifest = setup()
    chain = qb.Chain.start(genesis, manifest)
    blocks = []
    for n in range(BLOCKS):
        counts = qb.synthetic_counts(chain.basis, SEED + bytes([n]), NOISE)
        rec = chain.build(counts, "synthetic", f"job-{n}", chain.basis, side(chain.basis))
        data = rec.to_bytes()
        nxt = chain.advance(data, side(chain.basis))
        blocks.append({"height": rec.height, "input_basis": rec.input_basis, "counts": list(counts),
                       "neutral_shots": rec.neutral_shots, "tv_numerator": rec.tv_numerator,
                       "successor_basis": rec.successor_basis, "record": data.hex(), "hash": rec.hash().hex(),
                       "logical": side(rec.input_basis).logical.hex(), "executed": side(rec.input_basis).executed.hex(),
                       "calibration": side(rec.input_basis).calibration.hex()})
        chain = nxt
    # records a validator must refuse as block 1 (each differs from the honest block 1 in one way)
    c0 = qb.Chain.start(genesis, manifest)
    honest = qb.Record.from_bytes(bytes.fromhex(str(blocks[0]["record"])))
    other = next(b for b in qb.NEUTRAL if b != honest.successor_basis and honest.counts[b] > 0)
    bad = {
        "wrong-successor": replace(honest, successor_basis=other, successor_state_root=qb.state_root(REGION, other)),
        "wrong-successor-root": replace(honest, successor_state_root=bytes(32)),
        "false-verdict": replace(honest, verdict=0),
        "false-tv": replace(honest, tv_numerator=honest.tv_numerator - 1),
        "false-neutral-shots": replace(honest, neutral_shots=honest.neutral_shots + 1),
        "wrong-parent": replace(honest, parent_hash=bytes(32)),
        "wrong-height": replace(honest, height=2),
        "wrong-input": replace(honest, input_basis=6),
        "wrong-denominator": replace(honest, reference_denominator=999_999),
        "one-count-moved": replace(honest, counts=tuple(c + (1 if i == 3 else -1 if i == 5 else 0)
                                                           for i, c in enumerate(honest.counts))),
    }
    rejects = []
    for name, rec in bad.items():
        try:
            c0.advance(rec.to_bytes(), side(5))
        except qb.Reject as e:
            rejects.append({"id": name, "record": rec.to_bytes().hex(), "reason": str(e)})
        else:
            raise SystemExit(f"forged record {name} was accepted")
    return {"contract": "CONTRACT_QuantumBlock_v0.1", "note": "synthetic histograms, not hardware data",
            "genesis": genesis.to_bytes().hex(), "genesis_hash": genesis.hash().hex(),
            "manifest": manifest.to_bytes().hex(), "model": qb.model_bytes().hex(),
            "reference_weights": {str(b): [qb.reference_weights(b)[k] for k in qb.NEUTRAL] for b in qb.NEUTRAL},
            "state_roots": {str(b): qb.state_root(REGION, b).hex() for b in qb.NEUTRAL},
            "blocks": blocks, "tip": chain.tip.hex(), "final_basis": chain.basis, "rejected_as_block_1": rejects}


def main() -> int:
    doc = build()
    text = json.dumps(doc, indent=1, sort_keys=True) + "\n"
    if "--write" in sys.argv:
        GOLDEN.write_text(text)
    if "--check" in sys.argv and GOLDEN.read_text() != text:
        print("golden file differs")
        return 1
    genesis, manifest = setup()
    c0 = qb.Chain.start(genesis, manifest)
    print("| Block | Input state | Neutral shots of 4096 | TV distance | Successor | Charges after | Links after |")
    print("|---:|---:|---:|---:|---:|---|---|")
    for b in doc["blocks"]:  # type: ignore[attr-defined]
        tv = b["tv_numerator"] / (2 * b["neutral_shots"] * qb.DENOMINATOR)
        s = b["successor_basis"]
        print(f"| {b['height']} | {b['input_basis']} | {b['neutral_shots']} | {tv:.4f} | {s} | {qb.charges(s)} | {qb.links(s)} |")
    succ = set()
    for k in range(40):
        counts = qb.synthetic_counts(5, b"q16" + bytes([k]), NOISE)
        rec = c0.build(counts, "synthetic", f"alt-{k}", 5, side(5))
        if rec.verdict == 1:
            succ.add(c0.advance(rec.to_bytes(), side(5)).basis)
    print(f"\nQ16: 40 admitted histograms for the same parent select successors {sorted(succ)}")
    print(f"Q17: with no record the region stays at state {c0.basis}, height {c0.height}; there is no other way to advance it")
    print(f"tip {doc['tip']}  final state {doc['final_basis']}  refused forgeries {len(doc['rejected_as_block_1'])}")  # type: ignore[arg-type]
    return 0


if __name__ == "__main__":
    sys.exit(main())
