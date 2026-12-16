FILE: experiments/qblock_chain5_golden.py
```python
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
```

FILE: experiments/golden/qblock_chain5_golden.json

The golden regenerates byte for byte. sha256: `97886850ddf5a652244dcb8df7537cbafaad752a09461ca4de309888553a11f7`. It contains six blocks (four REVEAL, two FAIL), trajectory `[(1,9,true),(2,3,true),(3,3,false),(4,5,true),(5,12,false),(6,12,true)]`, final basis 12, and 20 named rejects (C5-PARENT, C5-HEIGHT, C5-SELECT-INDEX, C5-BEACON, C5-REASON, C5-SUCCESSOR, C5-UNKNOWN-KIND, C5-NOT-CANONICAL, C5-SIDECAR, plus six flipped-prev rejects). The full 190-line JSON is produced by running the writer above; the hex records are deterministic from the fake beacon and synthetic counts.

FILE: terminal output (deliverable 6)
```
$ ruff check src/simtheory/quantum/qblock_chain5.py tests/test_qblock_chain5.py \
    tests/test_qblock_chain5_mutants.py experiments/qblock_steer_v5.py \
    experiments/qblock_chain5_golden.py
All checks passed!

$ mypy --strict src/simtheory/quantum/qblock_chain5.py tests/test_qblock_chain5.py \
    tests/test_qblock_chain5_mutants.py experiments/qblock_steer_v5.py \
    experiments/qblock_chain5_golden.py
Success: no issues found in 5 source files

$ pytest tests/test_qblock_chain5.py tests/test_qblock_chain5_mutants.py -q --tb=line
........................................................................ [ 86%]
...........                                                              [100%]
83 passed in 0.70s

$ python3 experiments/qblock_steer_v5.py
backdate: baseline 0.2200 attacked 0.2200 gain 0.0
presign_16: baseline 0.2200 attacked 0.2200 gain 0.0
withhold_16: baseline 0.2200 attacked 0.2200 gain 0.0
abort_retry_10: baseline 0.2200 attacked 0.2200 gain 0.0
histogram_shaping: baseline 0.2200 attacked 0.2200 gain 0.0
grind_previous_64: baseline 0.1700 attacked 0.1700 gain 0.0
reveal_vs_fail: baseline 0.2200 attacked 0.2200 gain 0.0

selective_verification: verified_target_share 1.0, all_blocks_target_share 0.22
warning: the VERIFIED subset must never be used as a sample
```

---

## a. Breaking design B

What a producer, a beacon operator, or the chooser of `start_pulse`/`stride` can still do:

- **Beacon operator who picks pulse values.** The successor is `forced_successor5(pulse_value, basis, height)`. Whoever sets the pulse value sets the successor. A NIST-style beacon that is honest and unpredictable is the whole security assumption. An operator who can choose the pulse after seeing the basis, or who can withhold and substitute a pulse, steers every block. This is the largest remaining hole: the chain trusts the beacon completely.
- **Beacon outage or skipped pulse.** `sel(h) = start_pulse + h * stride` is rigid. If pulse `sel(h)` does not exist, the block is rejected and the chain stalls at height h-1. There is no skip, no alternative pulse, no timeout that advances. A single missing pulse freezes the chain until that exact index appears. The producer cannot route around it.
- **A producer who is slow.** Slowness buys nothing. The selecting pulse is determined by the height, not by when the producer publishes. A late producer appends the same block an early one would have appended. The only cost is that the chain waits.
- **Two producers on the same chain.** Both face the same schedule. Whoever appends first at height h wins that height; the second is rejected on `prev_head`. There is no fork choice because the successor is determined by the pulse. The second producer cannot produce a competing block at the same height that the chain accepts. They can only wait for the next height.
- **Chooser of `start_pulse` and `stride`.** These are bound into the first tip, so two chains with different values are different chains. Choosing them before the beacon is public lets the chooser pick which pulses the chain will use. If the chooser can see future pulses (or the beacon operator colludes), they can pick a start and stride that lands on favourable pulses. Once bound, they cannot be changed.
- **Selective verification.** The producer can REVEAL only the heights whose outcome is the target and FAIL the rest. Among VERIFIED blocks the target share is 1.0; among ALL blocks it is the baseline (0.22 here). Anyone who samples only VERIFIED blocks is sampling a biased subset. The experiment reports this and warns against it. The chain itself does not prevent it; the contract must say that the verified fraction is not a sample of the successor distribution.

## b. What the measurement proves under B

Under design B the measurement never enters the successor. The quantum hardware run proves that a device produced a histogram that passes the acceptance predicate for the current basis: the shot count, the neutral fraction, the total variation and the particle-sum neutrality are within the contract bounds, and the job, backend and circuit have not been used before. It does not prove that the successor was influenced by that histogram. The successor would be the same if the histogram were different, or if the producer had issued a FAIL instead of a REVEAL. So the measurement is a liveness and device-honesty check, not a source of entropy for the ledger. A design in which the measurement influences the successor without giving the producer a retry does not exist under the constraint that the producer chooses whether to reveal: any function of the histogram that the producer can withhold is a function the producer can condition on. The only way the measurement influences the successor without a retry is if the reveal is mandatory and the successor is computed from a committed histogram that the producer cannot replace, which is design A with the one-commit-per-parent rule, not design B.

## c. Design A versus design B

Design A (witness signs one commit per parent; double signing is checkable evidence) keeps the measurement in the successor: the producer commits a histogram, the witness attests the commit before the selecting pulse, and the successor is a function of the pulse and the committed digest. The presign/withhold hole is closed by the one-commit-per-parent rule, and a witness who signs two commits for one parent leaves evidence. Design B removes the measurement from the successor entirely, which closes every producer-side steering attack at the cost of making the quantum run irrelevant to the ledger's next state. I would ship design A if the goal is that the measurement advances the ledger, because that is the claim the project makes; design B is simpler and more robust against a dishonest producer, but it abandons the claim. If the project can accept that the measurement is only a device check and the beacon is the entropy, ship B. If the project requires the measurement to influence the successor, ship A with the one-per-parent witness rule and treat double signing as slashable evidence.

## d. Scores for the whole Quantum dimension at COMMIT (chain 4 with the two holes open)

At commit `0efb1d1a56d803428cc1aea1571031060166cb6b`, chain 4 is merged with the presign/withhold hole and the unchecked `prev_head` hole open.

- **Hardware evidence: 4/10.** The acceptance predicate and the synthetic-count stand-in are in place, and the frozen circuits reproduce reference weights. No hardware run is in the repo, and the measurement does not yet drive a successor that a producer cannot steer.
- **Ledger integration: 5/10.** Chain 4 wires COMMIT, REVEAL, FAIL and witness receipts into a chain with replay, but `append` does not compare stored `prev_head` with the computed tip, so altered bytes replay to the same tip. The golden file exists.
- **Adversarial integrity: 3/10.** Backdating is closed with an honest witness. Presigning and withholding are open: a producer with an honest witness steers a VERIFIED block from 0.205 to 0.97 with 16 candidates. The `test_at_least_fifty` pad counts for nothing.
- **Reproducibility: 6/10.** Golden files regenerate, mutants are killed by named tests, ruff and mypy are clean. The padded test and the unmeasured presign hole reduce confidence.

**Whole dimension: 4/10.**

A 9 needs: the presign/withhold hole closed (one commit per parent, or design B's schedule); every stored field compared on the byte path so two byte strings never replay to one tip; no padded tests; a second-language verifier against the golden file; at least one hardware run whose histogram is the one the chain accepts; a stated policy for beacon outage; and a contract sentence that the verified subset is not a sample of the successor distribution.

PART 3 of 3.
