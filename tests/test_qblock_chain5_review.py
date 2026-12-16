"""Regression tests for ChatGPT's code review of chain 5 (2026-12-16, findings P0-C5-02 to P2-C5-11).

Each test names the finding it closes. The review is saved under
handoff/raw/RAW_QuantumBlock_CodeReview_Chain5_ChatGPT_2026-12-16.md.
"""

from __future__ import annotations

import dataclasses

import pytest
from test_qblock_chain5 import (
    START,
    STRIDE,
    demo,
    fail_bytes,
    fake_pulse,
    flip,
    make_record,
    reveal_bytes,
)

from simtheory.quantum import qblock as qb
from simtheory.quantum import qblock_chain5 as c5


@pytest.fixture
def start() -> c5.Chain5:
    g, m = demo.setup()
    return c5.Chain5.start(g, m, fake_pulse, START, STRIDE)


class Changing:
    """A lookup that answers honestly once, then returns a different value every later time."""

    def __init__(self) -> None:
        self.calls: list[int] = []

    def __call__(self, index: int) -> bytes:
        self.calls.append(index)
        return fake_pulse(index) if len(self.calls) == 1 else fake_pulse(index + 10**6)


def on(lookup: object) -> c5.Chain5:
    g, m = demo.setup()
    return c5.Chain5.start(g, m, lookup, START, STRIDE)  # type: ignore[arg-type]


# ----- P0-C5-02: one lookup per admission, the tip commits to the original bytes -----


def test_fail_bytes_one_lookup_and_original_bytes_committed(start: c5.Chain5) -> None:
    data = fail_bytes(start)
    lookup = Changing()
    after = on(lookup).append(data)
    assert lookup.calls == [start.sel(1)]
    assert after.chain_tip == c5.H(c5.P_FAIL5, data) == start.append(data).chain_tip
    assert after.basis == c5.FailRec.from_bytes(data).successor_basis


def test_reveal_bytes_one_lookup_and_original_bytes_committed(start: c5.Chain5) -> None:
    data, side = reveal_bytes(start)
    lookup = Changing()
    after = on(lookup).append(data, side)
    assert lookup.calls == [start.sel(1)]
    assert after.chain_tip == c5.H(c5.P_REVEAL5, data) == start.append(data, side).chain_tip


def test_typed_builders_look_up_once() -> None:
    lookup = Changing()
    after = on(lookup).append_fail()
    assert lookup.calls == [START + STRIDE]
    assert after.basis == c5.forced_successor5(fake_pulse(START + STRIDE), qb.VACUUM, 1)
    assert after.chain_tip == on(fake_pulse).append_fail().chain_tip


def test_typed_and_byte_paths_give_the_same_state(start: c5.Chain5) -> None:
    data, side = reveal_bytes(start)
    inner = c5.RevealRec.from_bytes(data).record
    assert start.append(data, side) == start.append_reveal(inner, side)
    assert start.append(fail_bytes(start)) == start.append_fail()


# ----- P0-C5-03: one identifier per rule, first failure wins -----


def test_wrong_parent_wins_over_wrong_select_index(start: c5.Chain5) -> None:
    good = c5.FailRec.from_bytes(fail_bytes(start))
    both = dataclasses.replace(good, prev_head=bytes(32), select_index=good.select_index + 1)
    with pytest.raises(c5.Reject) as ei:
        start.append(both.to_bytes())
    assert ei.value.code == c5.R_PARENT


def test_wrong_parent_wins_over_missing_pulse() -> None:
    def nothing(index: int) -> bytes:
        raise c5.PulseMissing(str(index))

    chain = on(nothing)
    bad = c5.FailRec(bytes(32), 1, chain.sel(1), bytes(64), 0, qb.VACUUM)
    with pytest.raises(c5.Reject) as ei:
        chain.append(bad.to_bytes())
    assert ei.value.code == c5.R_PARENT


def test_passing_histogram_with_stored_verdict_zero_is_verdict(start: c5.Chain5) -> None:
    counts = qb.synthetic_counts(start.basis, demo.SEED + bytes([0]), demo.NOISE)
    forced = c5.forced_successor5(fake_pulse(start.sel(1)), start.basis, 1)
    rec = dataclasses.replace(make_record(start, counts, "job-0", forced), verdict=0)
    with pytest.raises(c5.Reject) as ei:
        start.append_reveal(rec.to_bytes(), demo.side(start.basis))
    assert ei.value.code == c5.R_VERDICT


def test_malformed_embedded_record_is_record(start: c5.Chain5) -> None:
    data, side = reveal_bytes(start)
    with pytest.raises(c5.Reject) as ei:
        start.append(flip(data, 121), side)  # first byte of the embedded magic
    assert ei.value.code == c5.R_RECORD


def test_wrong_embedded_height_is_height(start: c5.Chain5) -> None:
    counts = qb.synthetic_counts(start.basis, demo.SEED + bytes([0]), demo.NOISE)
    forced = c5.forced_successor5(fake_pulse(start.sel(1)), start.basis, 1)
    rec = dataclasses.replace(make_record(start, counts, "job-0", forced), height=2)
    with pytest.raises(c5.Reject) as ei:
        start.append_reveal(rec.to_bytes(), demo.side(start.basis))
    assert ei.value.code == c5.R_HEIGHT


def test_failing_histogram_is_acceptance_before_verdict(start: c5.Chain5) -> None:
    counts = tuple([qb.SHOTS] + [0] * 15)  # every shot on a state that is not charge neutral
    forced = c5.forced_successor5(fake_pulse(start.sel(1)), start.basis, 1)
    rec = make_record(start, counts, "job-0", forced)
    assert rec.verdict == 0
    with pytest.raises(c5.Reject) as ei:
        start.append_reveal(rec.to_bytes(), demo.side(start.basis))
    assert ei.value.code == c5.R_ACCEPTANCE


def test_wrong_successor_is_successor_before_root(start: c5.Chain5) -> None:
    counts = qb.synthetic_counts(start.basis, demo.SEED + bytes([0]), demo.NOISE)
    forced = c5.forced_successor5(fake_pulse(start.sel(1)), start.basis, 1)
    other = next(b for b in qb.NEUTRAL if b != forced)
    rec = make_record(start, counts, "job-0", other)  # its root matches `other`, so only the basis is wrong
    with pytest.raises(c5.Reject) as ei:
        start.append_reveal(rec.to_bytes(), demo.side(start.basis))
    assert ei.value.code == c5.R_SUCCESSOR


def test_skipped_height_is_height_even_with_a_self_consistent_record(start: c5.Chain5) -> None:
    pulse = fake_pulse(start.sel(1))
    skip = c5.FailRec(start.chain_tip, 2, start.sel(1), pulse, 0, c5.forced_successor5(pulse, start.basis, 2))
    with pytest.raises(c5.Reject) as ei:
        start.append(skip.to_bytes())
    assert ei.value.code == c5.R_HEIGHT


def test_wrong_sidecar_content_is_quantum(start: c5.Chain5) -> None:
    data, side = reveal_bytes(start)
    with pytest.raises(c5.Reject) as ei:
        start.append(data, dataclasses.replace(side, calibration=side.calibration + b"x"))
    assert ei.value.code == c5.R_QUANTUM


# ----- P2-C5-10: receipt reuse, deterministic, and FAIL leaves the consumed set alone -----


def test_reused_receipt_is_job_reused_even_after_a_fail(start: c5.Chain5) -> None:
    data, side = reveal_bytes(start)
    one = start.append(data, side)
    first = c5.RevealRec.from_bytes(data)
    receipt = next(iter(one.used))
    two = one.append_fail()
    assert two.used == one.used == frozenset({receipt})
    # a fresh, otherwise valid record at the new height that names the SAME receipt
    chain = two
    while chain.basis != start.basis:  # the circuit index is part of the receipt: return to the first basis
        chain = chain.append_fail()
        assert chain.quantum_height < 400
    assert chain.used == frozenset({receipt})
    height = chain.quantum_height + 1
    counts = qb.synthetic_counts(chain.basis, demo.SEED + bytes([0]), demo.NOISE)
    forced = c5.forced_successor5(fake_pulse(chain.sel(height)), chain.basis, height)
    again = make_record(chain, counts, "job-0", forced)
    assert (again.backend_name, again.job_id, again.circuit_index) == receipt
    assert qb.Record.from_bytes(first.record).job_id == again.job_id
    with pytest.raises(c5.Reject) as ei:
        chain.append_reveal(again.to_bytes(), demo.side(chain.basis))
    assert ei.value.code == c5.R_JOB_REUSED


# ----- P1-C5-04: beacon outcomes are typed -----


@pytest.mark.parametrize(
    ("error", "code"),
    [
        ("KeyError", "C5-PULSE-MISSING"),
        ("PulseMissing", "C5-PULSE-MISSING"),
        ("BeaconConflict", "C5-BEACON-CONFLICT"),
        ("BeaconAuthError", "C5-BEACON-AUTH"),
        ("RuntimeError", "C5-BEACON-ERROR"),
        ("TypeError", "C5-BEACON-ERROR"),
        ("IndexError", "C5-BEACON-ERROR"),
    ],
)
def test_beacon_outcomes_are_not_collapsed_into_missing(error: str, code: str) -> None:
    # The error class is looked up when the test runs, so the test also works on a mutated copy of the module.
    kind = getattr(c5, error, None) or {
        "KeyError": KeyError, "RuntimeError": RuntimeError, "TypeError": TypeError, "IndexError": IndexError,
    }[error]

    def lookup(index: int) -> bytes:
        raise kind("adapter says so")

    with pytest.raises(c5.Reject) as ei:
        on(lookup).append_fail()
    assert ei.value.code == code


@pytest.mark.parametrize("value", ["x" * 64, bytearray(64), bytes(63), bytes(65), None])
def test_beacon_value_must_be_64_immutable_bytes(value: object) -> None:
    with pytest.raises(c5.Reject) as ei:
        on(lambda index: value).append_fail()
    assert ei.value.code == c5.R_BEACON_FORMAT


# ----- P1-C5-05: integer bounds, booleans, and no lookup of an index that cannot exist -----


@pytest.mark.parametrize(("a", "s"), [(True, 1), (0, True), (2**64, 1), (0, 2**64), (-1, 1), (0, 0), (1.0, 1), (0, "1")])
def test_schedule_fields_are_real_unsigned_integers(a: object, s: object) -> None:
    g, m = demo.setup()
    with pytest.raises(c5.Reject) as ei:
        c5.Chain5.start(g, m, fake_pulse, a, s)  # type: ignore[arg-type]
    assert ei.value.code == c5.R_SCHEDULE


def test_schedule_that_runs_out_is_overflow_without_a_lookup() -> None:
    calls: list[int] = []

    def counting(index: int) -> bytes:
        calls.append(index)
        return fake_pulse(index % 2**32)

    g, m = demo.setup()
    chain = c5.Chain5.start(g, m, counting, 2**64 - 3, 2)
    chain = chain.append_fail()  # index 2**64 - 1 is the last one that exists
    assert calls == [2**64 - 1]
    with pytest.raises(c5.Reject) as ei:
        chain.append_fail()
    assert ei.value.code == c5.R_OVERFLOW
    assert calls == [2**64 - 1]


def test_forced_successor_refuses_bad_inputs() -> None:
    for pulse in (bytes(8), bytes(63), "x" * 64, bytearray(64)):
        with pytest.raises(c5.Reject) as ei:
            c5.forced_successor5(pulse, qb.VACUUM, 1)  # type: ignore[arg-type]
        assert ei.value.code == c5.R_BEACON_FORMAT
    for height in (0, True, 2**64):
        with pytest.raises(c5.Reject) as ei:
            c5.forced_successor5(bytes(64), qb.VACUUM, height)
        assert ei.value.code == c5.R_HEIGHT


# ----- P1-C5-06 and P1-C5-07: FAIL framing and reasons -----


def test_fail_with_sidecars_is_rejected(start: c5.Chain5) -> None:
    with pytest.raises(c5.Reject) as ei:
        start.append(fail_bytes(start), demo.side(start.basis))
    assert ei.value.code == c5.R_SIDECAR


def test_any_32_bit_reason_is_admitted_and_changes_only_the_evidence(start: c5.Chain5) -> None:
    good = c5.FailRec.from_bytes(fail_bytes(start))
    seen = set()
    for reason in (0, 1, 7, 2**32 - 1):
        after = start.append(dataclasses.replace(good, reason_code=reason).to_bytes())
        assert after.basis == good.successor_basis and after.unverified_blocks == 1
        seen.add(after.chain_tip)
    assert len(seen) == 4


# ----- P1-C5-08 (state part) and P2-C5-11: frozen state, strict typed records -----


def test_admitted_state_cannot_be_edited(start: c5.Chain5) -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        start.stride = 99  # type: ignore[misc]


@pytest.mark.parametrize("field", ["height", "select_index", "reason_code", "successor_basis"])
def test_typed_fail_refuses_booleans_and_out_of_range(start: c5.Chain5, field: str) -> None:
    good = c5.FailRec.from_bytes(fail_bytes(start))
    for bad in (True, -1, 2**64):
        with pytest.raises(c5.Reject) as ei:
            dataclasses.replace(good, **{field: bad}).to_bytes()
        assert ei.value.code == c5.R_FORMAT


def test_typed_reveal_refuses_wrong_types(start: c5.Chain5) -> None:
    data, _ = reveal_bytes(start)
    good = c5.RevealRec.from_bytes(data)
    for change in ({"height": True}, {"select_value": bytearray(64)}, {"prev_head": bytes(31)}, {"record": bytes(542)}):
        with pytest.raises(c5.Reject) as ei:
            dataclasses.replace(good, **change).to_bytes()  # type: ignore[arg-type]
        assert ei.value.code == c5.R_FORMAT


def test_non_bytes_input_is_format(start: c5.Chain5) -> None:
    for data in (bytearray(fail_bytes(start)), "QCF5", b"QC", None):
        with pytest.raises(c5.Reject) as ei:
            start.append(data)  # type: ignore[arg-type]
        assert ei.value.code == c5.R_FORMAT


# ----- Second review (ChatGPT, 2026-12-16b): P0-C5R-02, P1-C5R-03, P1-C5R-04, P1-C5R-07 -----

def test_manifest_changed_by_the_caller_after_start_changes_nothing() -> None:
    # P0-C5R-02: a Manifest built on a list could be edited after the start, admitting an uncommitted circuit.
    g, m = demo.setup()
    held = list(m.circuits)
    loose = qb.Manifest(held)  # type: ignore[arg-type]
    chain = c5.Chain5.start(dataclasses.replace(g, manifest_digest=loose.digest()), loose, fake_pulse, START, STRIDE)
    committed = chain.manifest.to_bytes()
    held[:] = [(5, 5, c5.H(qb.P_LOGICAL, b"not the committed circuit"))]
    assert type(chain.manifest.circuits) is tuple
    assert chain.manifest.to_bytes() == committed
    assert chain.manifest.digest() == chain.genesis.manifest_digest


@pytest.mark.parametrize("bad", ["bytearray-digest", "bool-index", "list-entry", "duplicate-index", "bool-shots"])
def test_malformed_manifest_is_genesis(bad: str) -> None:
    g, m = demo.setup()
    first = m.circuits[0]
    circuits: object = {
        "bytearray-digest": ((first[0], first[1], bytearray(first[2])),) + m.circuits[1:],
        "bool-index": ((True, first[1], first[2]),) + m.circuits[2:],
        "list-entry": (list(first),) + m.circuits[1:],
        "duplicate-index": (first, first),
        "bool-shots": m.circuits,
    }[bad]
    shots: object = True if bad == "bool-shots" else m.shots
    broken = qb.Manifest(circuits, shots)  # type: ignore[arg-type]
    with pytest.raises(c5.Reject) as ei:
        c5.Chain5.start(g, broken, fake_pulse, START, STRIDE)
    assert ei.value.code == "C5-GENESIS"


@pytest.mark.parametrize("field", ["seed", "manifest_digest", "region_id", "model_digest"])
@pytest.mark.parametrize("kind", ["short", "bytearray"])
def test_malformed_genesis_is_genesis(field: str, kind: str) -> None:
    # P1-C5R-07: these used to escape as ValueError, or keep a value the caller could still edit.
    g, m = demo.setup()
    value = b"x" if kind == "short" else bytearray(getattr(g, field))
    with pytest.raises(c5.Reject) as ei:
        c5.Chain5.start(dataclasses.replace(g, **{field: value}), m, fake_pulse, START, STRIDE)
    assert ei.value.code == "C5-GENESIS"


@pytest.mark.parametrize("member", ["logical", "executed", "calibration"])
@pytest.mark.parametrize("kind", ["str", "bytearray"])
def test_sidecar_members_are_exact_bytes(start: c5.Chain5, member: str, kind: str) -> None:
    # P1-C5R-03: a str member raised TypeError and a bytearray member was admitted.
    data, side = reveal_bytes(start)
    value: object = "x" if kind == "str" else bytearray(getattr(side, member))
    with pytest.raises(c5.Reject) as ei:
        start.append(data, dataclasses.replace(side, **{member: value}))
    assert ei.value.code == "C5-SIDECAR"


def test_malformed_sidecar_wins_over_a_wrong_verdict(start: c5.Chain5) -> None:
    data, side = reveal_bytes(start)
    outer = c5.RevealRec.from_bytes(data)
    rec = dataclasses.replace(qb.Record.from_bytes(outer.record), verdict=0)
    data = dataclasses.replace(outer, record=rec.to_bytes()).to_bytes()
    with pytest.raises(c5.Reject) as ei:
        start.append(data, dataclasses.replace(side, logical="x"))  # type: ignore[arg-type]
    assert ei.value.code == "C5-SIDECAR"


def test_typed_reveal_checks_its_argument_before_any_lookup() -> None:
    # P1-C5R-04: an empty record used to cost a beacon lookup (and reported a missing pulse first).
    calls: list[int] = []

    def lookup(index: int) -> bytes:
        calls.append(index)
        raise c5.PulseMissing("not yet")

    g, m = demo.setup()
    with pytest.raises(c5.Reject) as ei:
        on(lookup).append_reveal(b"", demo.side(qb.VACUUM))
    assert ei.value.code == "C5-RECORD"
    assert calls == []
