"""Attack tests for the IBM read-only rehearsal (Grok round, brief AR, 2026-12-19).

Reconstructed by Claude from Grok's chat reply (SHA-256 48cc2464... as delivered). Changes
from Grok's file: dropped a non-xfail test that asserted the extra-field mutant PASSES (it
would lock in the gap), and replaced a vacuous CLI check (it accepted "no calls") with a
direct test of fetch(). Every attack asserts its mutant differs from the control.
"""
from __future__ import annotations

import copy

import pytest

from simtheory.quantum import ibm_readonly as ib

CRN = "crn:fixture"
T = ["2026-12-19T10:00:00Z", "2026-12-19T10:00:01Z", "2026-12-19T10:00:02Z"]
P = ib.Plan("j1", "ibm_test", 2, "c", 2, T[0], T[2], ib.digest(CRN.encode()))


def _base() -> dict:
    return {
        "job": {"id": P.job, "backend": P.backend, "private": False,
                "program": {"id": "sampler"}, "status": "Completed", "service_crn": CRN},
        "metrics": {"timestamps": dict(zip(("created", "running", "finished"), T))},
        "properties": {"backend_name": P.backend},
        "results": {"results": [{"data": {"c": {"num_bits": 2, "samples": ["0x01", "0x02"]}}}]},
    }


def control() -> tuple[dict[str, bytes], dict[str, bytes]]:
    a = {k: ib.encode(v) for k, v in _base().items()}
    a["crn"] = P.crn_sha256.encode()
    b = dict(a)
    assert ib.compare(a, b, P).status == "PASS"
    return a, b


def _mutate(part: str, fn) -> tuple[dict[str, bytes], dict[str, bytes]]:
    a, b = control()
    mut = copy.deepcopy(a)
    body = ib.parse(mut[part])
    fn(body)
    mut[part] = ib.encode(body)
    assert mut != a
    return mut, b


def test_control_passes():
    control()


@pytest.mark.xfail(strict=True, reason="extra job fields are ignored; only raw_equal=False records "
                   "the difference. Hardware audit must compare original response bytes (ROADMAP_EVIDENCE).")
def test_extra_job_field_refused():
    mut, b = _mutate("job", lambda j: j.__setitem__("injected", "extra"))
    with pytest.raises(ib.Reject):
        ib.compare(mut, b, P)


def test_extra_job_field_is_visible_as_raw_difference():
    mut, b = _mutate("job", lambda j: j.__setitem__("injected", "extra"))
    assert ib.compare(mut, b, P).raw_equal is True  # raw_equal covers results only
    assert mut["job"] != b["job"]


def _samples(v):
    return lambda r: r["results"][0]["data"]["c"].__setitem__("samples", v)


def test_mismatched_histogram():
    mut, b = _mutate("results", _samples(["0x01", "0x03"]))
    with pytest.raises(ib.Reject, match="HISTOGRAM"):
        ib.compare(mut, b, P)


def test_window_created_before_start():
    mut, b = _mutate("metrics", lambda m: m["timestamps"].__setitem__("created", "2026-12-19T09:59:59Z"))
    with pytest.raises(ib.Reject, match="WINDOW"):
        ib.compare(mut, b, P)


def test_sample_short_hex():
    mut, b = _mutate("results", _samples(["0x1", "0x02"]))
    with pytest.raises(ib.Reject, match="SAMPLE"):
        ib.compare(mut, b, P)


def test_sample_uppercase_hex():
    mut, b = _mutate("results", _samples(["0x01", "0x0A"]))
    with pytest.raises(ib.Reject, match="SAMPLE"):
        ib.compare(mut, b, P)


def test_packed_wrong_length():
    def f(r):
        reg = r["results"][0]["data"]["c"]
        del reg["samples"]
        reg["array"] = [[1], [2, 0]]
    mut, b = _mutate("results", f)
    with pytest.raises(ib.Reject, match="SAMPLE"):
        ib.compare(mut, b, P)


def test_timestamp_lowercase_z():
    mut, b = _mutate("metrics", lambda m: m["timestamps"].__setitem__("finished", "2026-12-19T10:00:02z"))
    with pytest.raises(ib.Reject, match="WINDOW"):
        ib.compare(mut, b, P)


def test_job_created_mismatch():
    mut, b = _mutate("job", lambda j: j.__setitem__("created", "2026-12-19T10:00:01Z"))
    with pytest.raises(ib.Reject, match="WINDOW"):
        ib.compare(mut, b, P)


def test_private_missing():
    mut, b = _mutate("job", lambda j: j.pop("private"))
    with pytest.raises(ib.Reject, match="PRIVATE"):
        ib.compare(mut, b, P)


def test_status_running():
    mut, b = _mutate("job", lambda j: j.__setitem__("status", "Running"))
    with pytest.raises(ib.Reject, match="STATUS"):
        ib.compare(mut, b, P)


def test_fetch_uses_get_only(monkeypatch):
    from experiments import ibm_readonly_rehearsal as cli
    calls: list[str] = []

    class Res:
        status = 200

        def getheader(self, *_a):
            return "identity"

        def read(self):
            return b"{}"

    class FakeConn:
        def __init__(self, *_a, **_k):
            pass

        def request(self, method, path, headers=None, body=None):
            calls.append(method)
            assert body is None

        def getresponse(self):
            return Res()

        def close(self):
            pass

    monkeypatch.setattr(cli, "HTTPSConnection", FakeConn)
    assert cli.fetch("example.invalid", "jobs/j1", "tok", CRN) == b"{}"
    assert calls == ["GET"]
