"""schwinger-n4-v2 (draft) and the closing of schwinger-n4-v1. Pure Python: no qiskit needed."""

from __future__ import annotations

import gzip
import json
import os

from simtheory.quantum import record as R
from simtheory.quantum import schwinger_v1 as V

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V1_RUN = os.path.join(ROOT, "runs", "quantum", "2026-12-23_schwinger_v1_ibm.jsonl")
V1_HASH = "12da7e5a4300ee449580a434eff7ab2e6d9671f7ee4a8fd9978ba0b11626d2fb"
V2_FROZEN_HASH = "e45a386b57857a19437794deab5428db894f5c2c273769b59ee014b7d6dcfbc2"
CHANGED = {"id", "status", "selection", "exclude", "prior", "reading"}


def _v1_records():
    with open(V1_RUN) as f:
        recs = [json.loads(line) for line in f]
    cal = gzip.open(V1_RUN.replace(".jsonl", ".calibration.json.gz")).read()
    return recs, cal


def test_v1_registration_untouched_and_closed():
    assert R.blake(R.canonical(V.PREREG)) == V1_HASH
    assert V.closed(V.PREREG) and V.frozen(V.PREREG)
    assert not V.closed({"id": "schwinger-n4-v3"})


def test_v1_hardware_run_still_fails_and_tampering_is_invalid():
    recs, cal = _v1_records()
    assert V.accept(recs, calibration=cal) == ("FAIL", [])
    assert V.accept(recs, calibration=cal + b" ")[0] == "INVALID"
    passes = [r["result"]["pass"] for r in recs]
    assert passes.count(False) == 1 and recs[passes.index(False)]["ticks"] == 4


def test_v2_changes_nothing_but_id_status_and_device_rule():
    assert set(V.PREREG) | {"exclude", "prior", "reading"} == set(V.PREREG_V2)
    same = {k for k in V.PREREG if V.PREREG[k] == V.PREREG_V2[k]}
    assert set(V.PREREG) - same == CHANGED & set(V.PREREG)
    for k in ("margin", "ceiling", "ratio", "ln_a", "ln_b", "alpha", "shots", "ticks", "field_ticks",
              "max_discard", "triple", "hop", "mass", "field", "compile", "runtime", "software"):
        assert V.PREREG_V2[k] == V.PREREG[k], k
    assert V.PREREG_V2["exclude"] == ["ibm_kingston"]


def test_v2_is_frozen_and_its_hash_is_pinned():
    assert V.frozen(V.PREREG_V2) and V.closed(V.PREREG_V2)  # run once on 2026-12-24, then closed
    assert R.blake(R.canonical(V.PREREG_V2)) == V2_FROZEN_HASH


def test_v1_records_do_not_verify_under_v2():
    recs, cal = _v1_records()
    assert V.verify(recs, V.PREREG_V2, cal)


def test_excluded_device_in_eligible_list_is_a_problem():
    recs, _ = _v1_records()
    b, sw = recs[0]["backend"], recs[0]["software"]
    frozen_v2 = dict(V.PREREG_V2, status="FROZEN test")
    assert b["name"] == "ibm_kingston"
    probs = V._backend_problems(b, sw, frozen_v2)
    assert any("excludes" in p for p in probs)
    other = dict(b, name="ibm_fez", eligible=[["ibm_fez", 3], ["ibm_marrakesh", 5]], pending_jobs=3)
    assert not any("excludes" in p for p in V._backend_problems(other, sw, frozen_v2))
    assert any("excludes" in p for p in V._backend_problems(dict(other, eligible=other["eligible"] + [["ibm_kingston", 9]]), sw, frozen_v2))


def test_one_registration_per_id():
    ids = [p["id"] for p in V.REGISTRATIONS.values()]
    assert len(ids) == len(set(ids))
    assert R.blake(R.canonical(V.PREREG_V2)) != V1_HASH


V2_RUN = os.path.join(ROOT, "runs", "quantum", "2026-12-24_schwinger_v2_ibm.jsonl")


def test_v2_hardware_run_fails_once_at_tick_6_distance_and_is_closed():
    with open(V2_RUN) as f:
        recs = [json.loads(line) for line in f]
    cal = gzip.open(V2_RUN.replace(".jsonl", ".calibration.json.gz")).read()
    assert V.accept(recs, V.PREREG_V2, cal) == ("FAIL", [])
    assert V.accept(recs, V.PREREG_V2, cal + b" ")[0] == "INVALID"
    assert recs[0]["backend"]["name"] == "ibm_fez" and recs[0]["backend"]["job"] == "dcmi4me3bgfs73dtg670"
    failed = [(r["ticks"], k) for r in recs for k in ("pass_agreement", "pass_field", "pass_distance")
              if r["result"][k] is False]
    assert failed == [(6, "pass_distance")]
    assert V.closed(V.PREREG_V2) and "schwinger-n4-v2" in V.CLOSED
