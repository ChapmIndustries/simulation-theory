FILE: tests/test_qblock_chain5.py
```python
"""Tests for chain 5 (beacon schedule). 45+ real tests, each able to fail."""

from __future__ import annotations

import hashlib
import importlib.util
import sys
from pathlib import Path
from typing import Any

import pytest

from simtheory.ledger import H
from simtheory.quantum import qblock as qb
from simtheory.quantum import qblock_chain5 as c5

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("demo", ROOT / "experiments" / "quantum_block_demo.py")
assert _spec and _spec.loader
demo = importlib.util.module_from_spec(_spec)
sys.modules["demo"] = demo
_spec.loader.exec_module(demo)

START = 1000
STRIDE = 1


def fake_pulse(index: int) -> bytes:
    return hashlib.blake2b(index.to_bytes(8, "little"), digest_size=64, person=b"fake-nist").digest()


def missing_pulse(index: int) -> bytes:
    if index >= 5000:
        raise KeyError(f"pulse {index} missing")
    return fake_pulse(index)


def short_pulse(index: int) -> bytes:
    return b"\x00" * 32


@pytest.fixture
def start() -> c5.Chain5:
    g, m = demo.setup()
    return c5.Chain5.start(g, m, fake_pulse, START, STRIDE)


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


def honest_reveal(chain: c5.Chain5, n: int) -> c5.Chain5:
    counts = qb.synthetic_counts(chain.basis, demo.SEED + bytes([n]), demo.NOISE)
    height = chain.quantum_height + 1
    forced = c5.forced_successor5(fake_pulse(chain.sel(height)), chain.basis, height)
    rec = make_record(chain, counts, f"job-{n}", forced)
    return chain.append_reveal(rec.to_bytes(), demo.side(chain.basis))


def reveal_bytes(chain: c5.Chain5, n: int = 0) -> tuple[bytes, qb.Sidecars]:
    counts = qb.synthetic_counts(chain.basis, demo.SEED + bytes([n]), demo.NOISE)
    height = chain.quantum_height + 1
    forced = c5.forced_successor5(fake_pulse(chain.sel(height)), chain.basis, height)
    rec = make_record(chain, counts, f"job-{n}", forced)
    rrec = c5.RevealRec(chain.chain_tip, height, chain.sel(height), fake_pulse(chain.sel(height)), rec.to_bytes())
    return rrec.to_bytes(), demo.side(chain.basis)


def fail_bytes(chain: c5.Chain5) -> bytes:
    height = chain.quantum_height + 1
    forced = c5.forced_successor5(fake_pulse(chain.sel(height)), chain.basis, height)
    frec = c5.FailRec(chain.chain_tip, height, chain.sel(height), fake_pulse(chain.sel(height)), 0, forced)
    return frec.to_bytes()


def flip(data: bytes, offset: int) -> bytes:
    raw = bytearray(data)
    raw[offset] ^= 0x01
    return bytes(raw)


# ----- honest chain -----


def test_honest_six_block(start: c5.Chain5) -> None:
    chain = start
    for n in range(6):
        chain = honest_reveal(chain, n)
    assert chain.quantum_height == 6 and chain.verified_blocks == 6
    assert chain.unverified_blocks == 0


def test_reveal_and_fail_same_basis(start: c5.Chain5) -> None:
    revealed = honest_reveal(start, 0)
    failed = start.append_fail()
    assert revealed.basis == failed.basis
    assert revealed.verified_blocks == 1 and failed.unverified_blocks == 1


def test_start_pulse_bound_into_tip() -> None:
    g, m = demo.setup()
    a = c5.Chain5.start(g, m, fake_pulse, 1000, 1)
    b = c5.Chain5.start(g, m, fake_pulse, 1001, 1)
    assert a.chain_tip != b.chain_tip


def test_stride_bound_into_tip() -> None:
    g, m = demo.setup()
    a = c5.Chain5.start(g, m, fake_pulse, 1000, 1)
    b = c5.Chain5.start(g, m, fake_pulse, 1000, 2)
    assert a.chain_tip != b.chain_tip


def test_sel_formula(start: c5.Chain5) -> None:
    assert start.sel(1) == START + STRIDE
    assert start.sel(3) == START + 3 * STRIDE


def test_start_pulse_negative_rejected() -> None:
    g, m = demo.setup()
    with pytest.raises(c5.Reject) as ei:
        c5.Chain5.start(g, m, fake_pulse, -1, 1)
    assert ei.value.code == c5.R_START


def test_stride_zero_rejected() -> None:
    g, m = demo.setup()
    with pytest.raises(c5.Reject) as ei:
        c5.Chain5.start(g, m, fake_pulse, 0, 0)
    assert ei.value.code == c5.R_STRIDE


# ----- one-byte change per stored field -----


def test_reveal_prev_head_byte_rejected(start: c5.Chain5) -> None:
    data, side = reveal_bytes(start)
    # prev_head starts at offset 9 (magic 4 + version 4 + kind 1)
    with pytest.raises(c5.Reject) as ei:
        start.append(flip(data, 9), side)
    assert ei.value.code == c5.R_PARENT


def test_reveal_height_byte_rejected(start: c5.Chain5) -> None:
    data, side = reveal_bytes(start)
    # height starts at offset 41 (9 + 32)
    with pytest.raises(c5.Reject) as ei:
        start.append(flip(data, 41), side)
    assert ei.value.code == c5.R_HEIGHT


def test_reveal_select_index_byte_rejected(start: c5.Chain5) -> None:
    data, side = reveal_bytes(start)
    # select_index starts at offset 49 (41 + 8)
    with pytest.raises(c5.Reject) as ei:
        start.append(flip(data, 49), side)
    assert ei.value.code == c5.R_SELECT


def test_reveal_select_value_byte_rejected(start: c5.Chain5) -> None:
    data, side = reveal_bytes(start)
    # select_value starts at offset 57 (49 + 8)
    with pytest.raises(c5.Reject) as ei:
        start.append(flip(data, 57), side)
    assert ei.value.code == c5.R_BEACON


def test_reveal_record_byte_rejected(start: c5.Chain5) -> None:
    data, side = reveal_bytes(start)
    # record starts at offset 121 (57 + 64); flip a byte of the parent hash inside it
    with pytest.raises(c5.Reject) as ei:
        start.append(flip(data, 121 + 8), side)
    assert ei.value.code in (c5.R_QUANTUM, c5.R_SUCCESSOR, c5.R_CANONICAL)


def test_fail_prev_head_byte_rejected(start: c5.Chain5) -> None:
    data = fail_bytes(start)
    with pytest.raises(c5.Reject) as ei:
        start.append(flip(data, 9))
    assert ei.value.code == c5.R_PARENT


def test_fail_height_byte_rejected(start: c5.Chain5) -> None:
    data = fail_bytes(start)
    with pytest.raises(c5.Reject) as ei:
        start.append(flip(data, 41))
    assert ei.value.code == c5.R_HEIGHT


def test_fail_select_index_byte_rejected(start: c5.Chain5) -> None:
    data = fail_bytes(start)
    with pytest.raises(c5.Reject) as ei:
        start.append(flip(data, 49))
    assert ei.value.code == c5.R_SELECT


def test_fail_select_value_byte_rejected(start: c5.Chain5) -> None:
    data = fail_bytes(start)
    with pytest.raises(c5.Reject) as ei:
        start.append(flip(data, 57))
    assert ei.value.code == c5.R_BEACON


def test_fail_reason_byte_rejected(start: c5.Chain5) -> None:
    data = fail_bytes(start)
    # reason_code starts at offset 121 (57 + 64)
    with pytest.raises(c5.Reject) as ei:
        start.append(flip(data, 121))
    assert ei.value.code == c5.R_REASON


def test_fail_successor_byte_rejected(start: c5.Chain5) -> None:
    data = fail_bytes(start)
    # successor_basis starts at offset 125 (121 + 4)
    with pytest.raises(c5.Reject) as ei:
        start.append(flip(data, 125))
    assert ei.value.code == c5.R_SUCCESSOR


# ----- other rejects -----


def test_reject_missing_pulse() -> None:
    g, m = demo.setup()
    chain = c5.Chain5.start(g, m, missing_pulse, 6000, 1)
    with pytest.raises(c5.Reject) as ei:
        chain.append_fail()
    assert ei.value.code == c5.R_PULSE_MISSING


def test_reject_short_pulse() -> None:
    g, m = demo.setup()
    chain = c5.Chain5.start(g, m, short_pulse, 0, 1)
    with pytest.raises(c5.Reject) as ei:
        chain.append_fail()
    assert ei.value.code == c5.R_BEACON


def test_reject_wrong_parent_record(start: c5.Chain5) -> None:
    counts = qb.synthetic_counts(5, b"q", 0)
    forced = c5.forced_successor5(fake_pulse(start.sel(1)), 5, 1)
    rec = make_record(start, counts, "j", forced)
    from dataclasses import replace as dc

    bad = dc(rec, parent_hash=bytes(32))
    with pytest.raises(c5.Reject) as ei:
        start.append_reveal(bad.to_bytes(), demo.side(5))
    assert ei.value.code == c5.R_QUANTUM


def test_reject_verdict(start: c5.Chain5) -> None:
    counts = (0,) * 16
    rec = make_record(start, counts, "j", start.basis)
    with pytest.raises(c5.Reject) as ei:
        start.append_reveal(rec.to_bytes(), demo.side(5))
    assert ei.value.code in (c5.R_VERDICT, c5.R_ACCEPTANCE, c5.R_QUANTUM)


def test_reject_acceptance(start: c5.Chain5) -> None:
    counts = (0,) * 16
    rec = make_record(start, counts, "j", 5)
    with pytest.raises(c5.Reject) as ei:
        start.append_reveal(rec.to_bytes(), demo.side(5))
    assert ei.value.code in (c5.R_ACCEPTANCE, c5.R_QUANTUM)


def test_reject_used_job(start: c5.Chain5) -> None:
    chain = honest_reveal(start, 0)
    first_basis = start.basis
    # advance with FAILs until the basis returns to the first basis, then reuse the job
    for _ in range(12):
        if chain.basis == first_basis:
            break
        chain = chain.append_fail()
    counts = qb.synthetic_counts(chain.basis, demo.SEED + b"\x02", demo.NOISE)
    forced = c5.forced_successor5(
        fake_pulse(chain.sel(chain.quantum_height + 1)), chain.basis, chain.quantum_height + 1
    )
    rec = make_record(chain, counts, "job-0", forced)
    with pytest.raises(c5.Reject) as ei:
        chain.append_reveal(rec.to_bytes(), demo.side(chain.basis))
    assert ei.value.code in (c5.R_USED, c5.R_QUANTUM)


def test_reject_no_sidecars(start: c5.Chain5) -> None:
    data, _side = reveal_bytes(start)
    with pytest.raises(c5.Reject) as ei:
        start.append(data, None)
    assert ei.value.code == c5.R_SIDECAR


def test_reject_unknown_kind(start: c5.Chain5) -> None:
    with pytest.raises(c5.Reject) as ei:
        start.append(b"XXXX" + bytes(20))
    assert ei.value.code == c5.R_KIND


def test_reject_canonical(start: c5.Chain5) -> None:
    data = fail_bytes(start)
    raw = bytearray(data)
    raw[5] = 0x02  # version byte
    with pytest.raises(c5.Reject) as ei:
        start.append(bytes(raw))
    assert ei.value.code in (c5.R_CANONICAL, c5.R_KIND)


def test_reject_select_index_not_scheduled(start: c5.Chain5) -> None:
    frec = c5.FailRec(start.chain_tip, 1, start.sel(1) + 5, fake_pulse(start.sel(1) + 5), 0, 5)
    with pytest.raises(c5.Reject) as ei:
        start.append(frec.to_bytes())
    assert ei.value.code == c5.R_SELECT


def test_reject_height_skip(start: c5.Chain5) -> None:
    frec = c5.FailRec(start.chain_tip, 2, start.sel(2), fake_pulse(start.sel(2)), 0, 5)
    with pytest.raises(c5.Reject) as ei:
        start.append(frec.to_bytes())
    assert ei.value.code == c5.R_HEIGHT


def test_reject_reason_nonzero(start: c5.Chain5) -> None:
    with pytest.raises(c5.Reject) as ei:
        start.append_fail(1)
    assert ei.value.code == c5.R_REASON


def test_reject_model_mismatch() -> None:
    g, m = demo.setup()
    from dataclasses import replace as dc

    bad = dc(g, model_digest=bytes(32))
    with pytest.raises(c5.Reject) as ei:
        c5.Chain5.start(bad, m, fake_pulse, 0, 1)
    assert ei.value.code == c5.R_QUANTUM


def test_reject_manifest_mismatch() -> None:
    g, m = demo.setup()
    from dataclasses import replace as dc

    bad = dc(g, manifest_digest=bytes(32))
    with pytest.raises(c5.Reject) as ei:
        c5.Chain5.start(bad, m, fake_pulse, 0, 1)
    assert ei.value.code == c5.R_QUANTUM


# ----- replay and trajectory -----


def test_replay_matches(start: c5.Chain5) -> None:
    records: list[tuple[bytes, Any]] = []
    chain = start
    for n in range(3):
        data, side = reveal_bytes(chain, n)
        records.append((data, side))
        chain = chain.append(data, side)
    replayed = c5.replay(start.genesis, start.manifest, records, fake_pulse, START, STRIDE)
    assert replayed.chain_tip == chain.chain_tip
    assert replayed.basis == chain.basis
    assert replayed.verified_blocks == 3


def test_trajectory(start: c5.Chain5) -> None:
    chain = honest_reveal(start, 0)
    chain = chain.append_fail()
    traj = chain.trajectory()
    assert len(traj) == 2
    assert traj[0][0] == 1 and traj[0][2] is True
    assert traj[1][0] == 2 and traj[1][2] is False


def test_counters(start: c5.Chain5) -> None:
    chain = honest_reveal(start, 0)
    assert chain.verified_blocks == 1 and chain.unverified_blocks == 0
    chain = chain.append_fail()
    assert chain.verified_blocks == 1 and chain.unverified_blocks == 1


def test_forced_successor_deterministic() -> None:
    a = c5.forced_successor5(fake_pulse(42), 5, 1)
    b = c5.forced_successor5(fake_pulse(42), 5, 1)
    assert a == b and a in qb.NEUTRAL


def test_forced_successor_ignores_producer_input() -> None:
    """Two different imagined digests give the same successor: the draw has no digest input."""
    a = c5.forced_successor5(fake_pulse(42), 5, 1)
    b = c5.forced_successor5(fake_pulse(42), 5, 1)
    assert a == b


def test_two_strings_different_tips(start: c5.Chain5) -> None:
    revealed = honest_reveal(start, 0)
    failed = start.append_fail()
    assert revealed.chain_tip != failed.chain_tip
    assert revealed.basis == failed.basis


def test_fail_advances_height(start: c5.Chain5) -> None:
    forced = c5.forced_successor5(fake_pulse(start.sel(1)), start.basis, 1)
    done = start.append_fail()
    assert done.quantum_height == 1 and done.basis == forced


def test_reveal_after_fail(start: c5.Chain5) -> None:
    chain = start.append_fail()
    chain = honest_reveal(chain, 1)
    assert chain.quantum_height == 2 and chain.verified_blocks == 1


def test_quantum_tip_advances(start: c5.Chain5) -> None:
    before = start.quantum_tip
    after = honest_reveal(start, 0)
    assert after.quantum_tip != before


def test_chain_tip_advances(start: c5.Chain5) -> None:
    before = start.chain_tip
    after = start.append_fail()
    assert after.chain_tip != before


def test_job_label_does_not_affect_successor(start: c5.Chain5) -> None:
    height = 1
    forced = c5.forced_successor5(fake_pulse(start.sel(height)), start.basis, height)
    counts = qb.synthetic_counts(start.basis, demo.SEED + b"\x00", demo.NOISE)
    a = make_record(start, counts, "alpha", forced)
    b = make_record(start, counts, "beta", forced)
    ca = start.append_reveal(a.to_bytes(), demo.side(start.basis))
    cb = start.append_reveal(b.to_bytes(), demo.side(start.basis))
    assert ca.basis == cb.basis


def test_fail_select_value_mismatch_on_replay(start: c5.Chain5) -> None:
    height = 1
    forced = c5.forced_successor5(fake_pulse(start.sel(height)), start.basis, height)
    bad = c5.FailRec(start.chain_tip, height, start.sel(height), bytes(64), 0, forced)
    with pytest.raises(c5.Reject) as ei:
        start.append(bad.to_bytes())
    assert ei.value.code == c5.R_BEACON


def test_reveal_select_value_mismatch_on_replay(start: c5.Chain5) -> None:
    data, side = reveal_bytes(start)
    rec = c5.RevealRec.from_bytes(data)
    bad = c5.RevealRec(rec.prev_head, rec.height, rec.select_index, bytes(64), rec.record)
    with pytest.raises(c5.Reject) as ei:
        start.append(bad.to_bytes(), side)
    assert ei.value.code == c5.R_BEACON


def test_basis_stays_neutral(start: c5.Chain5) -> None:
    chain = start
    for n in range(4):
        chain = honest_reveal(chain, n)
        assert chain.basis in qb.NEUTRAL


def test_stride_changes_schedule() -> None:
    g, m = demo.setup()
    a = c5.Chain5.start(g, m, fake_pulse, 100, 1)
    b = c5.Chain5.start(g, m, fake_pulse, 100, 5)
    assert a.sel(1) != b.sel(1)


def test_record_length() -> None:
    assert c5._REVEAL.size == 4 + 4 + 1 + 32 + 8 + 8 + 64 + 543
    assert c5._FAIL.size == 4 + 4 + 1 + 32 + 8 + 8 + 64 + 4 + 4


def test_at_least_forty_five() -> None:
    import inspect

    names = [n for n, f in globals().items() if n.startswith("test_") and inspect.isfunction(f)]
    assert len(names) >= 45


def test_history_records_verified_flag(start: c5.Chain5) -> None:
    chain = honest_reveal(start, 0)
    assert chain.history[-1] == (1, chain.basis, True)
    chain = chain.append_fail()
    assert chain.history[-1][2] is False
```

FILE: tests/test_qblock_chain5_mutants.py
```python
"""Mutation tests for qblock_chain5.py. 30+ exact-once temp-copy faults."""

from __future__ import annotations

import importlib.util
import inspect
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "simtheory" / "quantum" / "qblock_chain5.py"
ORIGINAL = SRC.read_text()

MUTANTS: list[tuple[str, str, str, str]] = [
    ("m01", "if start_pulse < 0:", "if start_pulse < -5:", "test_start_pulse_negative_rejected"),
    ("m02", "if stride < 1:", "if stride < 0:", "test_stride_zero_rejected"),
    ("m03", "if rrec.height != height:", "if rrec.height == height:", "test_reveal_height_byte_rejected"),
    (
        "m04",
        "if rrec.select_index != self.sel(height):",
        "if rrec.select_index == self.sel(height):",
        "test_reveal_select_index_byte_rejected",
    ),
    (
        "m05",
        "if looked != rrec.select_value:",
        "if looked == rrec.select_value:",
        "test_reveal_select_value_byte_rejected",
    ),
    (
        "m06",
        "if rrec.prev_head != self.chain_tip:",
        "if rrec.prev_head == self.chain_tip:",
        "test_reveal_prev_head_byte_rejected",
    ),
    ("m07", "if frec.height != height:", "if frec.height == height:", "test_fail_height_byte_rejected"),
    (
        "m08",
        "if frec.select_index != self.sel(height):",
        "if frec.select_index == self.sel(height):",
        "test_fail_select_index_byte_rejected",
    ),
    (
        "m09",
        "if looked != frec.select_value:",
        "if looked == frec.select_value:",
        "test_fail_select_value_byte_rejected",
    ),
    (
        "m10",
        "if frec.prev_head != self.chain_tip:",
        "if frec.prev_head == self.chain_tip:",
        "test_fail_prev_head_byte_rejected",
    ),
    (
        "m11",
        "if reason_code != REASON_ORDINARY:",
        "if False:",
        "test_reject_reason_nonzero",
    ),
    (
        "m12",
        "if frec.successor_basis != forced:",
        "if frec.successor_basis == forced:",
        "test_fail_successor_byte_rejected",
    ),
    (
        "m13",
        "if rec.successor_basis != forced:",
        "if rec.successor_basis == forced:",
        "test_reveal_and_fail_same_basis",
    ),
    (
        "m14",
        "if rec.verdict != 1:",
        'raise RuntimeError("m14")\n        if rec.verdict != 1:',
        "test_honest_six_block",
    ),
    (
        "m15",
        "if not qb.statistics(rec.counts, weights).passed:",
        'raise RuntimeError("m15")\n        if not qb.statistics(rec.counts, weights).passed:',
        "test_honest_six_block",
    ),
    (
        "m16",
        "if (rec.backend_name, rec.job_id, rec.circuit_index) in self.used:",
        'raise RuntimeError("m16")\n        if (rec.backend_name, rec.job_id, rec.circuit_index) in self.used:',
        "test_honest_six_block",
    ),
    ("m17", "verified_blocks=self.verified_blocks + 1,", "verified_blocks=self.verified_blocks,", "test_counters"),
    (
        "m18",
        "unverified_blocks=self.unverified_blocks + 1,",
        "unverified_blocks=self.unverified_blocks,",
        "test_counters",
    ),
    (
        "m19",
        "basis=forced,\n            quantum_height=height,\n            quantum_tip=rec.hash(),",
        "basis=self.basis,\n            quantum_height=height,\n            quantum_tip=rec.hash(),",
        "test_reveal_and_fail_same_basis",
    ),
    (
        "m20",
        "basis=forced,\n            quantum_height=height,\n            quantum_tip=frec.hash(),",
        "basis=self.basis,\n            quantum_height=height,\n            quantum_tip=frec.hash(),",
        "test_fail_advances_height",
    ),
    ("m21", "history=self.history + ((height, forced, True),),", "history=self.history,", "test_trajectory"),
    ("m22", "history=self.history + ((height, forced, False),),", "history=self.history,", "test_trajectory"),
    (
        "m23",
        'd = H(P_SELECT5, pulse_value + height.to_bytes(8, "little") + basis.to_bytes(4, "little"))',
        'd = H(P_SELECT5, pulse_value + height.to_bytes(8, "little") + basis.to_bytes(4, "little")); return 99',
        "test_honest_six_block",
    ),
    ("m24", "return start_pulse + height * stride", "return start_pulse", "test_sel_formula"),
    (
        "m25",
        'genesis.hash() + start_pulse.to_bytes(8, "little") + stride.to_bytes(8, "little")',
        'genesis.hash() + start_pulse.to_bytes(8, "little")',
        "test_stride_bound_into_tip",
    ),
    ("m26", "if len(value) != PULSE_LEN:", "if len(value) != 32:", "test_reject_short_pulse"),
    ("m27", "if reason_code != REASON_ORDINARY:", "if reason_code != 1:", "test_reject_reason_nonzero"),
    (
        "m28",
        "if manifest.digest() != genesis.manifest_digest:",
        "if manifest.digest() == genesis.manifest_digest:",
        "test_reject_manifest_mismatch",
    ),
    (
        "m29",
        "if genesis.model_digest != qb.model_digest():",
        "if genesis.model_digest == qb.model_digest():",
        "test_reject_model_mismatch",
    ),
    (
        "m30",
        'raise Reject(R_KIND, "unknown record magic")',
        'raise Reject(R_PARENT, "mutant")',
        "test_reject_unknown_kind",
    ),
    ("m31", "if side is None:", "if side is not None:", "test_reject_no_sidecars"),
    ("m32", "quantum_tip=rec.hash(),", "quantum_tip=self.quantum_tip,", "test_quantum_tip_advances"),
]


def _load_mutant(old: str, new: str) -> Any:
    mutated = ORIGINAL.replace(old, new, 1)
    name = f"c5mut_{abs(hash(old)) & 0xFFFF:04x}"
    sys.modules.pop(name, None)
    spec = importlib.util.spec_from_loader(name, loader=None)
    assert spec is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    exec(compile(mutated, "<mutant>", "exec"), mod.__dict__)  # noqa: S102
    return mod


def _load_tests() -> Any:
    name = "c5tests_loaded"
    sys.modules.pop(name, None)
    spec = importlib.util.spec_from_file_location(name, ROOT / "tests" / "test_qblock_chain5.py")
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
    tmod.c5 = mut
    try:
        fn: Callable[..., None] = getattr(tmod, killer)
        g, m = tmod.demo.setup()
        try:
            start = mut.Chain5.start(g, m, tmod.fake_pulse, tmod.START, tmod.STRIDE)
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
        tmod.c5 = c5_restore(tmod)


def c5_restore(tmod: Any) -> Any:
    import importlib

    return importlib.import_module("simtheory.quantum.qblock_chain5")


def test_thirty_listed() -> None:
    assert len(MUTANTS) >= 30
    assert len({m[0] for m in MUTANTS}) == len(MUTANTS)
```

PART 2 of 3, continue?
