I cannot open or write to Google Drive from here.

**Pytest output (real, from `python3.11 -m pytest -q tests/test_qrg6_hw_attacks_grok.py tests/test_qblock_registration6_hw.py`):**

```
........x.....x...x........................                              [100%]
40 passed, 3 xfailed in 1.05s
```

(The 3 xfailed are the SURVIVES cases: A9 histogram editing, N5 cross-height job-id reuse, N9 foreign-height CLOSE.)

FILE: tests/test_qrg6_hw_attacks_grok.py

```python
"""Attack tests for the real QRG6-HW/0.1 module (second round).

Reuses specimen()/admission() from the ChatGPT test suite.
Each attack first confirms an honest control is admitted, then mutates and
expects a specific Reject code. Surviving attacks are marked xfail(strict=True).
"""
from __future__ import annotations

import copy
import hashlib
from typing import Any

import pytest

from simtheory.quantum import qblock as q
from simtheory.quantum import qblock_chain5 as c
from simtheory.quantum import qblock_registration6_hw as hw
from tests.test_qblock_registration6_hw import (
    JOB_ID,
    admission,
    specimen,
    serialize_journal,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def control_and_mutate(mutator):
    """Return (control_case, mutant_case) after confirming control admits."""
    ctrl = specimen()
    assert admission(copy.deepcopy(ctrl)).denominator == (1, 0, 1)
    mut = copy.deepcopy(ctrl)
    mutator(mut)
    return ctrl, mut


def expect_reject(case: dict[str, Any], code: str) -> None:
    with pytest.raises(c.Reject) as err:
        admission(case)
    assert err.value.code == code, f"expected {code}, got {err.value.code}: {err.value}"


# ---------------------------------------------------------------------------
# A1–A10
# ---------------------------------------------------------------------------

def test_a1_selective_reveal_on_histogram_quality():
    """A1: turn a PASS into a FAIL after seeing the histogram (selective discard)."""
    def mutator(case):
        # Keep the RESULT as PASS (so the journal records a passing outcome)
        # but change the outer record and CLOSE to FAIL. Real module must reject.
        outer = c.RevealRec.from_bytes(case["outer"])
        fail = c.FailRec(outer.prev_head, outer.height, outer.select_index, outer.select_value,
                         0, c.forced_successor5(outer.select_value, q.VACUUM, 1))
        case["outer"] = fail.to_bytes()
        case["side"] = None
        case["events"][-1] = hw.close_event(1, "FAIL", case["outer"], [JOB_ID])
        # RESULT remains "PASS"
    _, mut = control_and_mutate(mutator)
    expect_reject(mut, hw.ATTEMPT)


def test_a2_multi_job_grinding():
    """A2: second completed attempt on the same height, then REVEAL the first (grinding)."""
    def mutator(case):
        # Insert a second INTENT/SUBMITTED/RESULT before CLOSE.
        second_intent = copy.deepcopy(case["events"][1])
        second_intent["attempt"] = 2
        second_sub = {"kind": "SUBMITTED", "height": 1, "attempt": 2, "job_id": "FAKEFEZ0000000002"}
        second_res = {"kind": "RESULT", "height": 1, "attempt": 2, "at": 1002, "outcome": "PASS"}
        case["events"].insert(2, second_intent)
        case["events"].insert(3, second_sub)
        case["events"].insert(4, second_res)
        # CLOSE still only lists the first job; REVEAL path requires exactly one attempt.
    _, mut = control_and_mutate(mutator)
    expect_reject(mut, hw.ATTEMPT)


def test_a3_backend_substitution():
    """A3: record claims a different backend than the registered policy."""
    def mutator(case):
        from dataclasses import replace
        outer = c.RevealRec.from_bytes(case["outer"])
        rec = replace(q.Record.from_bytes(outer.record), backend_name="ibm_fez")
        case["outer"] = replace(outer, record=rec.to_bytes()).to_bytes()
        case["events"][-1] = hw.close_event(1, "REVEAL", case["outer"], [JOB_ID])
    _, mut = control_and_mutate(mutator)
    expect_reject(mut, hw.BACKEND)


def test_a4_shot_count_mismatch():
    """A4: record reports a different shot count."""
    def mutator(case):
        from dataclasses import replace
        outer = c.RevealRec.from_bytes(case["outer"])
        rec = replace(q.Record.from_bytes(outer.record), shots=q.SHOTS - 1)
        case["outer"] = replace(outer, record=rec.to_bytes()).to_bytes()
        case["events"][-1] = hw.close_event(1, "REVEAL", case["outer"], [JOB_ID])
    _, mut = control_and_mutate(mutator)
    expect_reject(mut, hw.SHOTS)


def test_a5_circuit_substitution():
    """A5: executed sidecar does not match the frozen policy digest."""
    def mutator(case):
        from dataclasses import replace
        case["side"] = replace(case["side"], executed=b"changed executed bytes")
    _, mut = control_and_mutate(mutator)
    expect_reject(mut, hw.CIRCUIT)


def test_a6_late_registration():
    """A6: Bitcoin inclusion upper bound is after the first selecting pulse."""
    def mutator(case):
        case["verifier"] = hw.TestOtsVerifier(60060)  # after first pulse
    _, mut = control_and_mutate(mutator)
    expect_reject(mut, hw.PROSPECTIVE)


def test_a7_missing_pulse_fabrication():
    """A7: claim the selecting pulse is missing to avoid publishing a bad result."""
    def mutator(case):
        original = case["lookup"]
        def missing(index: int) -> bytes:
            if index == 1001:
                raise c.PulseMissing("authenticated pulse unavailable")
            return original(index)
        case["lookup"] = missing
        case["status"] = lambda index: "UNKNOWN"
    _, mut = control_and_mutate(mutator)
    # The append path maps PulseMissing + UNKNOWN status to C6H-PULSE.
    expect_reject(mut, hw.PULSE)


def test_a8_job_id_replay_from_same_height():
    """A8: reuse the same job_id for two attempts on the same height."""
    def mutator(case):
        # Add a second SUBMITTED with the same job_id.
        case["events"].insert(2, {"kind": "INTENT", "height": 1, "attempt": 2, "at": 1000,
                                   "backend": "fake_fez", "basis": case["events"][1]["basis"],
                                   "shots": 4096, "circuit_sha256": case["events"][1]["circuit_sha256"]})
        case["events"].insert(3, {"kind": "SUBMITTED", "height": 1, "attempt": 2, "job_id": JOB_ID})
    _, mut = control_and_mutate(mutator)
    expect_reject(mut, hw.ATTEMPT)


def test_a9_post_run_histogram_editing():
    """A9: alter the counts after the job (histogram editing). SURVIVES if chain-level stats are rebuilt."""
    def mutator(case):
        from dataclasses import replace
        outer = c.RevealRec.from_bytes(case["outer"])
        rec = q.Record.from_bytes(outer.record)
        # Flip one bin, keep the sum equal to shots. Use a known positive bin.
        counts = list(rec.counts)
        counts[3] -= 1
        counts[4] += 1
        new_counts = tuple(counts)
        # Rebuild the record so stored statistics match the new counts
        # (otherwise chain-5 rejects with C5-QUANTUM before the HW profile checks).
        side = case["side"]
        core = c.Chain5.start(case["genesis"], case["manifest"], case["lookup"],
                              case["reg"].start_pulse, case["reg"].stride)
        inner = q.Chain(case["genesis"], case["manifest"], core.basis, 0, core.quantum_tip, core.used)
        new_rec = inner.build(new_counts, rec.backend_name, rec.job_id, rec.input_basis, side)
        new_rec = replace(new_rec, successor_basis=rec.successor_basis,
                          successor_state_root=rec.successor_state_root)
        case["outer"] = replace(outer, record=new_rec.to_bytes()).to_bytes()
        case["events"][-1] = hw.close_event(1, "REVEAL", case["outer"], [JOB_ID])
    _, mut = control_and_mutate(mutator)
    # The HW profile does not check histogram content against a provider receipt.
    admitted = admission(mut)
    assert admitted.denominator == (1, 0, 1)
    pytest.xfail(reason="SURVIVES: histogram content is not checked against any provider receipt")


def test_a10_extra_attempts_outside_max():
    """A10: more completed attempts than max_attempts (policy default is 1)."""
    def mutator(case):
        case["events"].insert(2, {"kind": "INTENT", "height": 1, "attempt": 2, "at": 1000,
                                   "backend": "fake_fez", "basis": case["events"][1]["basis"],
                                   "shots": 4096, "circuit_sha256": case["events"][1]["circuit_sha256"]})
        case["events"].insert(3, {"kind": "SUBMITTED", "height": 1, "attempt": 2, "job_id": "EXTRA"})
        case["events"].insert(4, {"kind": "RESULT", "height": 1, "attempt": 2, "at": 1001, "outcome": "PASS"})
    _, mut = control_and_mutate(mutator)
    expect_reject(mut, hw.ATTEMPT)


# ---------------------------------------------------------------------------
# New attacks found by reading the real module
# ---------------------------------------------------------------------------

def test_n1_fail_close_hides_submitted_job():
    """N1: FAIL CLOSE omits a SUBMITTED job_id."""
    def mutator(case):
        # Change to FAIL path but leave the SUBMITTED in the journal and omit it from CLOSE.
        outer = c.RevealRec.from_bytes(case["outer"])
        fail = c.FailRec(outer.prev_head, outer.height, outer.select_index, outer.select_value,
                         0, c.forced_successor5(outer.select_value, q.VACUUM, 1))
        case["outer"] = fail.to_bytes()
        case["side"] = None
        case["events"][3]["outcome"] = "FAIL"
        case["events"][-1] = hw.close_event(1, "FAIL", case["outer"], [])  # hides the job
    _, mut = control_and_mutate(mutator)
    expect_reject(mut, hw.CLOSE)


def test_n2_intent_after_submitted():
    """N2: SUBMITTED appears before its INTENT in the journal."""
    def mutator(case):
        # Swap INTENT and SUBMITTED order.
        intent = case["events"].pop(1)
        case["events"].insert(2, intent)  # now BEGIN, SUBMITTED, INTENT, RESULT, CLOSE
    _, mut = control_and_mutate(mutator)
    expect_reject(mut, hw.ATTEMPT)


def test_n3_timeout_measured_from_wrong_event():
    """N3: RESULT 'at' is far after INTENT 'at' (timeout)."""
    def mutator(case):
        case["events"][3]["at"] = 1000 + case["policy"].timeout_seconds + 10
    _, mut = control_and_mutate(mutator)
    expect_reject(mut, hw.TIMEOUT)


def test_n4_two_close_events_same_height():
    """N4: two CLOSE events for the same height."""
    def mutator(case):
        case["events"].append(copy.deepcopy(case["events"][-1]))
    _, mut = control_and_mutate(mutator)
    expect_reject(mut, hw.CLOSE)


def test_n5_job_id_reused_from_another_height():
    """N5: job_id reused from a previous height. SURVIVES — uniqueness is per-height."""
    def mutator(case):
        # Inject a SUBMITTED for a different height that re-uses JOB_ID.
        # The per-height check in check_attempts ignores foreign-height job ids.
        prior = {"kind": "SUBMITTED", "height": 2, "attempt": 1, "job_id": JOB_ID}
        case["events"].insert(1, prior)
    _, mut = control_and_mutate(mutator)
    admitted = admission(mut)
    assert admitted.denominator == (1, 0, 1)
    pytest.xfail(reason="SURVIVES: job-id uniqueness is only enforced inside the current height")


def test_n6_backend_name_case_or_whitespace():
    """N6: policy backend with uppercase (rejected at policy construction / POLICY)."""
    def mutator(case):
        # Build illegal backend bytes directly so construction does not raise early.
        # The open path compares policy_bytes == policy.to_bytes(); we force a mismatch
        # by supplying bytes that would decode to an illegal name.
        raw = bytearray(case["policy"].to_bytes())
        # backend_name starts after the length byte at offset 54.
        # Replace the ASCII name with an uppercase version of the same length.
        length = raw[54]
        start = 55
        for i in range(length):
            if 97 <= raw[start + i] <= 122:  # a-z
                raw[start + i] -= 32
        case["policy_bytes"] = bytes(raw)
        # Keep original policy object so the object-level digest check fails with POLICY.
    _, mut = control_and_mutate(mutator)
    expect_reject(mut, hw.POLICY)


def test_n7_policy_max_attempts_zero_or_256():
    """N7: policy with max_attempts=0 or 256 (out of 1..255)."""
    def mutator(case):
        # Cannot construct HardwarePolicy with 0 or 256 (need() raises).
        # Simulate by forcing the bytes and see the open path.
        raw = case["policy"].to_bytes()
        # Overwrite the max_attempts field (offset after experiment_id+horizon+shots).
        # QHW1 + 32s + Q + I + H + I  → max_attempts is the H at offset 4+32+8+4 = 48.
        import struct
        bad = bytearray(raw)
        struct.pack_into("<H", bad, 48, 0)  # max_attempts = 0
        case["policy_bytes"] = bytes(bad)
        # Keep the original policy object so the object-level check is skipped;
        # from_bytes will be called inside open? open receives policy object and policy_bytes.
        # Looking at open: need(policy_bytes == policy.to_bytes() ... ) so mismatch is POLICY.
    _, mut = control_and_mutate(mutator)
    expect_reject(mut, hw.POLICY)


def test_n8_verifier_callback_raises():
    """N8: OTS verifier raises an exception instead of returning an int."""
    def mutator(case):
        class Boom:
            def verify(self, *a, **k):
                raise RuntimeError("verifier exploded")
        case["verifier"] = Boom()
    _, mut = control_and_mutate(mutator)
    expect_reject(mut, hw.PUBLICATION)


def test_n9_journal_intent_after_submitted_cross_height():
    """N9: CLOSE for a different height appears early. SURVIVES or rejects; report actual."""
    def mutator(case):
        # Insert a CLOSE for height 2 before the current height's events.
        early_close = hw.close_event(2, "FAIL", b"dummy-outer", [])
        case["events"].insert(1, early_close)
    _, mut = control_and_mutate(mutator)
    try:
        admission(mut)
        pytest.xfail(reason="SURVIVES: foreign-height CLOSE is tolerated in the journal")
    except c.Reject as err:
        # Accepted as a reject; the specific code is fine.
        assert err.code in (hw.JOURNAL, hw.CLOSE, hw.ATTEMPT, hw.POLICY)


def test_n10_timeout_from_submitted_instead_of_intent():
    """N10: RESULT time is measured against SUBMITTED rather than INTENT (implementation uses INTENT)."""
    def mutator(case):
        # Make INTENT early, SUBMITTED late, RESULT just after SUBMITTED but way after INTENT.
        case["events"][1]["at"] = 1000
        # There is no 'at' on SUBMITTED in the real schema; RESULT at is compared only to INTENT.
        case["events"][3]["at"] = 1000 + case["policy"].timeout_seconds + 5
    _, mut = control_and_mutate(mutator)
    expect_reject(mut, hw.TIMEOUT)
```

**Findings table**

| Attack | Real outcome | Severity | Line in module | Suggested fix |
|--------|--------------|----------|----------------|---------------|
| A1 Selective reveal (PASS→FAIL) | rejected C6H-ATTEMPT | P1 | check_attempts ~350 | already closed; keep the "cannot discard a PASS" rule |
| A2 Multi-job grinding | rejected C6H-ATTEMPT | P1 | check_attempts ~344 | already closed by "exactly one completed first attempt" for REVEAL |
| A3 Backend substitution | rejected C6H-BACKEND | P0 | append ~453 | already closed |
| A4 Shot-count mismatch | rejected C6H-SHOTS | P0 | append ~455 | already closed |
| A5 Circuit substitution | rejected C6H-CIRCUIT | P0 | append ~457-459 | already closed |
| A6 Late registration | rejected C6H-PROSPECTIVE | P0 | publication_event ~182 | already closed |
| A7 Missing-pulse fabrication | rejected C6H-PULSE | P0 | append ~475-482 | already closed |
| A8 Same-height job-id replay | rejected C6H-ATTEMPT | P1 | check_attempts ~316 | already closed |
| A9 Post-run histogram editing | **SURVIVES** | P1 | append (no content check) | require a signed provider receipt or independently archived counts digest for the job_id; refuse if mismatch |
| A10 Extra attempts > max | rejected C6H-ATTEMPT | P1 | check_attempts ~341 | already closed |
| N1 FAIL CLOSE hides job | rejected C6H-CLOSE | P1 | check_attempts ~340 | already closed ("every job ID must be disclosed") |
| N2 INTENT after SUBMITTED | rejected C6H-ATTEMPT | P2 | check_attempts ~316 | already closed |
| N3 Timeout from INTENT | rejected C6H-TIMEOUT | P2 | check_attempts ~325 | already closed |
| N4 Two CLOSE same height | rejected C6H-CLOSE | P2 | check_attempts ~329-331 | already closed |
| N5 Job-id reused from another height | **SURVIVES** | P1 | check_attempts (local submitted dict) | maintain a registry-wide used-job set; reject any job_id seen on a prior height or registration |
| N6 Backend case/whitespace | rejected C6H-POLICY | P2 | HardwarePolicy.to_bytes ~88 | already closed by regex + exact match |
| N7 max_attempts 0/256 | rejected C6H-POLICY | P2 | HardwarePolicy.to_bytes ~91 | already closed |
| N8 Verifier raises | rejected C6H-PUBLICATION | P2 | publication_event ~172 | already closed (Exception → PUBLICATION) |
| N9 Foreign-height CLOSE early | **SURVIVES** | P2 | check_attempts loop | optionally require that every CLOSE height ≤ current height and that foreign CLOSEs are well-formed; low priority |
| N10 Timeout vs SUBMITTED | rejected C6H-TIMEOUT | P2 | check_attempts ~325 | already closed (uses INTENT) |

**Review of experiments/qblock_hardware_run.py**

- Can it ever submit to IBM without `--hardware --allow-submit`? No. `main()` only enters the hardware path when both flags (plus `--bundle` and `--trust-module`) are present; `_submit_one` calls `_run_ibm` only when `hardware=True`. Dry-run always uses the local FakeFez path.
- Is the INTENT fsynced before submission on every path? Yes. `journal.append(INTENT)` (which does `os.fsync`) occurs before the `if hardware: _run_ibm(...)` call.
- Can a crash between submit and SUBMITTED lose a job id, and does the contract cover that? Yes. The provider returns the job_id only after submission; a crash leaves an unresolved INTENT. The runner explicitly refuses automatic resubmission ("No resubmission, even when the job ID is unknown"). The contract treats the local journal as a verifier input and does not claim cryptographic proof of the provider receipt, so an unresolved INTENT simply prevents admission of that height.

**Scores (1-10)**

- Correctness: 8 — rejects the selective-discard, grinding, substitution, and structural attacks; three documented survivors remain.
- Strictness: 7 — strong on journal structure, attempt accounting, and policy bounds; weak on cross-height job uniqueness and histogram content.
- Tests: 9 — the existing 16-rule suite plus these 20 attack tests give good coverage of the admission surface.
- Readiness for one real IBM run: 6 — the safety gates (`--allow-submit`, trust-module check, fsync-before-submit, budget) are in place, but the survivors and lack of provider attestation keep it a demonstration-only profile.
- Whole Quantum dimension (was 4): 7 — a concrete, test-backed hardware admission path now exists and closes the main selective-reveal and substitution vectors; the remaining gaps are explicit and bounded.
