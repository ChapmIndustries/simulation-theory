"""Conformance tests Q01 to Q17 and Q19 of CONTRACT_QuantumBlock_v0.1 (Q18 and Q20 need a second
implementation and a hardware run). All histograms here are synthetic."""

from __future__ import annotations

import importlib.util
import json
import sys
from dataclasses import fields, replace
from fractions import Fraction
from pathlib import Path

import pytest

from simtheory.contracts import schwinger as sw
from simtheory.quantum import qblock as qb

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("quantum_block_demo", ROOT / "experiments" / "quantum_block_demo.py")
assert _spec and _spec.loader
demo = importlib.util.module_from_spec(_spec)
sys.modules["quantum_block_demo"] = demo
_spec.loader.exec_module(demo)


@pytest.fixture(scope="module")
def start() -> qb.Chain:
    genesis, manifest = demo.setup()
    return qb.Chain.start(genesis, manifest)


@pytest.fixture(scope="module")
def honest(start: qb.Chain) -> qb.Record:
    return start.build(qb.synthetic_counts(5, demo.SEED + b"\x00", demo.NOISE), "synthetic", "job-0", 5, demo.side(5))


def refused(chain: qb.Chain, rec: qb.Record | bytes, side: qb.Sidecars | None = None, match: str = "") -> None:
    data = rec if isinstance(rec, bytes) else rec.to_bytes()
    with pytest.raises(qb.Reject, match=match):
        chain.advance(data, demo.side(5) if side is None else side)


def test_q01_states_round_trip_and_worked_example() -> None:
    assert qb.NEUTRAL == (3, 5, 6, 9, 10, 12)
    table = {3: ([0, -1, 1, 0], [0, -1, 0], 2, 1), 5: ([0, 0, 0, 0], [0, 0, 0], 0, 0),
             6: ([1, -1, 0, 0], [1, 0, 0], 2, 1), 9: ([0, 0, 1, -1], [0, 0, 1], 2, 1),
             10: ([1, -1, 1, -1], [1, 0, 1], 4, 2), 12: ([1, 0, 0, -1], [1, 1, 1], 2, 3)}  # contract section 12
    for b, (q, lk, p, e) in table.items():
        assert (qb.charges(b), qb.links(b), sw.particles(b, 4), sw.field_energy(b, 4)) == (q, lk, p, e)
        sb = qb.state_bytes(b)
        assert sb[0] == b and [x - 2 for x in sb[1:4]] == lk and sb[4] == 0 and sum(q) == 0
    assert qb.state_bytes(6) == bytes.fromhex("0603020200")
    assert len({qb.state_root(demo.REGION, b) for b in qb.NEUTRAL}) == 6


def test_q02_non_neutral_states_refused() -> None:
    for b in set(range(16)) - set(qb.NEUTRAL):
        with pytest.raises(qb.Reject):
            qb.state_bytes(b)
        with pytest.raises(qb.Reject):
            qb.reference_weights(b)


def test_q03_q04_reference_weights_match_the_exact_model() -> None:
    for b in qb.NEUTRAL:
        exact = sw.run(2, sw.Params(), b).distribution()
        w = qb.reference_weights(b)
        assert sum(w.values()) == qb.DENOMINATOR and set(w) == set(qb.NEUTRAL)
        for k in qb.NEUTRAL:
            assert abs(Fraction(w[k], qb.DENOMINATOR) - exact.get(k, Fraction(0))) < Fraction(1, qb.DENOMINATOR)
        # largest remainder: every state rounded up has a remainder at least as large as every state rounded down
        rem = {k: exact.get(k, Fraction(0)) * qb.DENOMINATOR - (exact.get(k, Fraction(0)) * qb.DENOMINATOR).__floor__()
               for k in qb.NEUTRAL}
        up = [k for k in qb.NEUTRAL if w[k] > (exact.get(k, Fraction(0)) * qb.DENOMINATOR).__floor__()]
        down = [k for k in qb.NEUTRAL if k not in up]
        assert all(rem[u] >= rem[d] for u in up for d in down)
    # mirror symmetry of the model (site n <-> 3 - n with charge conjugation) maps 6 <-> 9 and fixes 5
    assert qb.reference_weights(5)[6] == qb.reference_weights(5)[9]


def test_q05_q06_acceptance_boundaries() -> None:
    # the contract's worked arithmetic (section 12), synthetic weights. Contract v0.1 prints V = 86400000 and a
    # particle gate of 12800000; exact arithmetic gives 72800000 and 27200000 (correction C1 in the run note).
    counts = [0] * 16
    for b, c in {3: 600, 5: 1200, 6: 800, 9: 500, 10: 496, 12: 300, 0: 200}.items():
        counts[b] = c
    w = {3: 150000, 5: 310000, 6: 200000, 9: 130000, 10: 130000, 12: 80000}
    st = qb.statistics(tuple(counts), w)
    assert (st.shots, st.neutral, st.particles, st.energy, st.tv, st.passed) == (4096, 3896, 6384, 3792, 72800000, True)
    assert 5 * abs(qb.DENOMINATOR * 6384 - 3896 * 1640000) == 27200000
    # total variation and particle gates exactly at their limits: equality passes, one unit beyond fails
    two = [0] * 16
    two[3] = two[5] = 2048
    edge = {3: 600000, 5: 400000, 6: 0, 9: 0, 10: 0, 12: 0}
    st = qb.statistics(tuple(two), edge)
    assert 5 * st.tv == st.neutral * qb.DENOMINATOR and st.passed
    assert not qb.statistics(tuple(two), {**edge, 3: 600001, 5: 399999}).passed
    # neutrality gate: 5 M >= 4 S. M = 3277 passes, 3276 fails (the other gates held at zero distance)
    for m, ok in ((3277, True), (3276, False)):
        c = [0] * 16
        c[5], c[0] = m, 4096 - m
        assert qb.statistics(tuple(c), {**dict.fromkeys(qb.NEUTRAL, 0), 5: qb.DENOMINATOR}).passed is ok
    # wrong shot total, and no neutral shot at all
    c = [0] * 16
    c[5] = 4095
    assert not qb.statistics(tuple(c), {**dict.fromkeys(qb.NEUTRAL, 0), 5: qb.DENOMINATOR}).passed
    c = [0] * 16
    c[0] = 4096
    assert not qb.statistics(tuple(c), qb.reference_weights(5)).passed


def test_q07_every_record_field_is_bound(start: qb.Chain, honest: qb.Record) -> None:
    assert start.advance(honest.to_bytes(), demo.side(5)).height == 1
    data = honest.to_bytes()
    assert len(data) == 543 and qb.Record.from_bytes(data) == honest
    # one bit flipped in every byte of the record: never accepted
    for i in range(len(data)):
        forged = data[:i] + bytes([data[i] ^ 1]) + data[i + 1:]
        if 272 <= i < 400:
            # backend name and job identifier: provenance labels no classical check can confirm (contract
            # section 11). A changed label is either malformed or a different block with a different hash.
            try:
                assert start.advance(forged, demo.side(5)).tip != honest.hash()
            except qb.Reject:
                pass
            continue
        with pytest.raises(qb.Reject):
            start.advance(forged, demo.side(5))
    assert len(fields(honest)) == 23


def test_q08_to_q12_forged_records(start: qb.Chain, honest: qb.Record) -> None:
    other = next(b for b in qb.NEUTRAL if b != honest.successor_basis and honest.counts[b] > 0)
    refused(start, replace(honest, tv_numerator=honest.tv_numerator + 1), match="statistic")           # Q08
    refused(start, replace(honest, particle_sum=honest.particle_sum + 1), match="statistic")
    refused(start, replace(honest, field_energy_sum=honest.field_energy_sum + 1), match="statistic")
    refused(start, replace(honest, verdict=0), match="verdict")                                        # Q09
    refused(start, replace(honest, verdict=2), match="verdict")
    refused(start, replace(honest, successor_basis=other,
                           successor_state_root=qb.state_root(demo.REGION, other)), match="selects")   # Q10
    refused(start, replace(honest, successor_state_root=qb.state_root(demo.REGION, other)), match="root")  # Q11
    refused(start, replace(honest, parent_hash=bytes(32)), match="parent")                             # Q12
    refused(start, replace(honest, height=0), match="parent")
    refused(start, replace(honest, region_id=bytes(32)), match="region")
    refused(start, replace(honest, input_basis=6), match="input")
    refused(start, replace(honest, circuit_index=6), match="registered")
    refused(start, replace(honest, model_digest=bytes(32)), match="model")


def test_failed_measurement_does_not_advance(start: qb.Chain) -> None:
    noisy = qb.synthetic_counts(5, b"noisy", 400)  # 40% of shots replaced by uniform words
    rec = start.build(noisy, "synthetic", "job-noisy", 5, demo.side(5))
    assert rec.verdict == 0
    assert start.verify_record(rec.to_bytes(), demo.side(5)) == rec  # an honest FAIL record verifies as a record
    refused(start, rec, match="FAIL")
    refused(start, replace(rec, verdict=1), match="verdict")  # and cannot be relabelled PASS


def test_q13_receipt_reuse_and_q14_sidecars(start: qb.Chain, honest: qb.Record) -> None:
    one = start.advance(honest.to_bytes(), demo.side(5))
    again = one.build(qb.synthetic_counts(one.basis, b"x", demo.NOISE), "synthetic", "job-0", one.basis, demo.side(one.basis))
    if again.circuit_index == honest.circuit_index:
        with pytest.raises(qb.Reject, match="receipt"):
            one.advance(again.to_bytes(), demo.side(one.basis))
    two = one
    for n in range(1, 12):  # walk until the region is back in state 5, then replay job-0 there
        if two.basis == 5:
            break
        r = two.build(qb.synthetic_counts(two.basis, bytes([n]), demo.NOISE), "synthetic", f"w-{n}", two.basis, demo.side(two.basis))
        two = two.advance(r.to_bytes(), demo.side(two.basis))
    assert two.basis == 5
    r = two.build(honest.counts, "synthetic", "job-0", 5, demo.side(5))
    with pytest.raises(qb.Reject, match="receipt"):
        two.advance(r.to_bytes(), demo.side(5))
    good = demo.side(5)
    for bad in (replace(good, logical=b"x"), replace(good, executed=b"x"), replace(good, calibration=b"x")):
        refused(start, honest, side=bad, match="sidecar")
    with pytest.raises(qb.Reject, match="missing"):
        start.advance(honest.to_bytes(), None)


def test_q15_replay_matches_the_golden_file() -> None:
    doc = json.loads((ROOT / "tests" / "golden" / "quantum_block_v0_1.json").read_text())
    assert demo.build() == doc
    genesis, manifest = demo.setup()
    assert genesis.to_bytes().hex() == doc["genesis"] and len(genesis.to_bytes()) == 137
    blocks = [(bytes.fromhex(b["record"]), qb.Sidecars(bytes.fromhex(b["logical"]), bytes.fromhex(b["executed"]),
                                                      bytes.fromhex(b["calibration"]))) for b in doc["blocks"]]
    end = qb.replay(genesis, manifest, blocks)
    assert (end.tip.hex(), end.basis, end.height) == (doc["tip"], doc["final_basis"], len(blocks))
    with pytest.raises(qb.Reject):  # a block left out, or two swapped, breaks the replay
        qb.replay(genesis, manifest, blocks[1:])
    with pytest.raises(qb.Reject):
        qb.replay(genesis, manifest, [blocks[1], blocks[0]] + blocks[2:])
    c0 = qb.Chain.start(genesis, manifest)
    assert len(doc["rejected_as_block_1"]) == 10
    for case in doc["rejected_as_block_1"]:
        with pytest.raises(qb.Reject):
            c0.advance(bytes.fromhex(case["record"]), demo.side(5))


def test_q16_the_histogram_decides_the_successor(start: qb.Chain) -> None:
    seen = set()
    for k in range(40):
        rec = start.build(qb.synthetic_counts(5, b"q16" + bytes([k]), demo.NOISE), "synthetic", f"alt-{k}", 5, demo.side(5))
        if rec.verdict == 1:
            nxt = start.advance(rec.to_bytes(), demo.side(5))
            assert rec.counts[nxt.basis] > 0
            seen.add(nxt.basis)
    assert len(seen) >= 2


def test_q17_no_record_no_transition(start: qb.Chain) -> None:
    assert (start.basis, start.height) == (5, 0)
    for junk in (b"", bytes(543), bytes(542), bytes(544)):
        with pytest.raises(qb.Reject):
            start.advance(junk, demo.side(5))
    # the only constructor of a later state is advance(); the dataclass is frozen
    with pytest.raises(AttributeError):
        start.basis = 6  # type: ignore[misc]


def test_q19_encoding_edges(honest: qb.Record) -> None:
    data = honest.to_bytes()
    for bad in (data + b"\x00", data[:-1], bytearray(data)):
        with pytest.raises(qb.Reject):
            qb.Record.from_bytes(bad)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        replace(honest, shots=1 << 32).to_bytes()
    with pytest.raises(ValueError):
        replace(honest, height=-1).to_bytes()
    for name in ("", "a" * 65, "tab\there", "café"):
        with pytest.raises(ValueError):
            replace(honest, backend_name=name).to_bytes()
    off = 272  # backend_name: a zero byte followed by more text, and an all-zero name
    for forged in (data[:off] + b"a\x00b" + data[off + 3:], data[:off] + bytes(64) + data[off + 64:]):
        with pytest.raises(qb.Reject):
            qb.Record.from_bytes(forged)
    with pytest.raises(qb.Reject):
        qb.statistics((1 << 32,) + (0,) * 15, qb.reference_weights(5))
    with pytest.raises(qb.Reject):
        qb.statistics((True,) + (0,) * 15, qb.reference_weights(5))
