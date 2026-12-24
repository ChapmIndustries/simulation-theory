"""Killer tests for schwinger-n4-v2 freeze (Grok, 2026-12-24).

These target plausible mutants that drop the exclude check in _backend_problems,
let closed registrations through the runner, or allow a record from an excluded
device to verify. An unchanged copy passes; the mutants described fail.
Pure Python; no qiskit.
"""

from __future__ import annotations

import copy
import gzip
import json
import os

from simtheory.quantum import record as R
from simtheory.quantum import schwinger_v1 as V

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V1_RUN = os.path.join(ROOT, "runs", "quantum", "2026-12-23_schwinger_v1_ibm.jsonl")


def _v1_records():
    with open(V1_RUN) as f:
        recs = [json.loads(line) for line in f]
    cal = gzip.open(V1_RUN.replace(".jsonl", ".calibration.json.gz")).read()
    return recs, cal


def test_exclude_in_eligible_list_is_rejected():
    """Mutant that drops the exclude check in _backend_problems fails this."""
    recs, _ = _v1_records()
    b = copy.deepcopy(recs[0]["backend"])
    sw = recs[0]["software"]
    frozen_v2 = dict(V.PREREG_V2, status="FROZEN for test")
    b["name"] = "ibm_fez"
    b["pending_jobs"] = 1
    b["eligible"] = [["ibm_fez", 1], ["ibm_kingston", 5]]  # kingston excluded
    probs = V._backend_problems(b, sw, frozen_v2)
    assert any("exclud" in p.lower() for p in probs), probs
    b["eligible"] = [["ibm_fez", 1], ["ibm_marrakesh", 3]]
    probs2 = V._backend_problems(b, sw, frozen_v2)
    assert not any("exclud" in p.lower() for p in probs2), probs2


def test_closed_registration_is_closed_and_not_frozen_for_hardware():
    """Mutant that empties CLOSED or makes closed() always False fails this."""
    assert V.closed(V.PREREG)
    assert "schwinger-n4-v1" in V.CLOSED
    assert not V.closed({"id": "schwinger-n4-v3"})
    recs, cal = _v1_records()
    verdict, problems = V.accept(recs, V.PREREG, cal)
    assert verdict == "FAIL"
    assert problems == []


def test_v1_cannot_verify_under_v2_and_exclude_blocks_kingston_record():
    """Mutant that removes the exclude clause or copies v1 fields into v2 fails this."""
    recs, cal = _v1_records()
    problems = V.verify(recs, V.PREREG_V2, cal)
    assert problems, "v1 records must not verify under v2"
    frozen = dict(V.PREREG_V2, status="FROZEN")
    b = copy.deepcopy(recs[0]["backend"])
    b["name"] = "ibm_fez"
    b["pending_jobs"] = 2
    b["eligible"] = [["ibm_fez", 2], ["ibm_kingston", 4]]
    probs = V._backend_problems(b, recs[0]["software"], frozen)
    assert any("exclud" in p.lower() for p in probs)


def test_registration_hash_v1_stable_and_v2_frozen():
    """Mutant that alters v1 fields or unfreezes v2 fails this (updated by Claude at the freeze commit)."""
    assert (
        R.blake(R.canonical(V.PREREG))
        == "12da7e5a4300ee449580a434eff7ab2e6d9671f7ee4a8fd9978ba0b11626d2fb"
    )
    assert V.frozen(V.PREREG_V2)
    assert V.PREREG_V2["exclude"] == ["ibm_kingston"]
    assert V.PREREG_V2["id"] == "schwinger-n4-v2"
    assert V.PREREG_V2["status"].startswith("FROZEN")


def test_check_accepts_known_registrations_only():
    """Lock the known registration table; a mutant that drops v1 or v2 fails."""
    known_ids = {p["id"] for p in V.REGISTRATIONS.values()}
    assert known_ids == {"schwinger-n4-v1", "schwinger-n4-v2"}
    assert V.REGISTRATIONS["v1"]["id"] == "schwinger-n4-v1"
    assert V.REGISTRATIONS["v2"]["id"] == "schwinger-n4-v2"
