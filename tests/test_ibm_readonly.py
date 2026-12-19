import json
import random
from collections import Counter
from dataclasses import replace
from unittest.mock import Mock

import pytest

from experiments import ibm_readonly_rehearsal as cli
from simtheory.quantum import ibm_readonly as ib

CRN = "crn:fixture"
T = [f"2026-12-19T10:00:0{i}Z" for i in range(3)]
P = ib.Plan("j1", "ibm_test", 64, "c", 9, T[0], T[2], ib.digest(CRN.encode()))


@pytest.fixture(params=["samples", "array"])
def pair(request):
    rng = random.Random(20261219)
    values = [1, 256, 511] + [rng.randrange(512) for _ in range(61)]
    key = request.param
    rows = [f"0x{x:04x}" if key == "samples" else [x // 256, x % 256] for x in values]
    reg = {"num_bits": 9, key: rows}
    data = {
        "job": {"id": P.job, "backend": P.backend, "private": False, "program": {"id": "sampler"},
                "status": "Completed", "service_crn": CRN},
        "metrics": {"timestamps": dict(zip(("created", "running", "finished"), T, strict=True))},
        "properties": {"backend_name": P.backend},
        "results": {"results": [{"data": {"c": reg}}], "metadata": {}},
    }
    a = {k: ib.encode(v) for k, v in data.items()}
    b = {k: json.dumps(v, indent=2).encode() for k, v in data.items()}
    a["crn"] = b["crn"] = P.crn_sha256.encode()
    expected = Counter(format(x, "09b") for x in values)
    assert ib.compare(a, b, P).counts == expected
    return a, b, key


def test_controls(pair):
    a, b, key = pair
    v = ib.compare(a, b, P)
    assert v.status == "PASS" and not v.raw_equal
    assert ib.compare(a, a.copy(), P) == replace(v, raw_equal=True)
    assert ib.canonical_hash(a["results"]) == ib.canonical_hash(b["results"])
    renamed = replace(P, keys=replace(P.keys, pubs="pubs"))
    other = a["results"].replace(b'"results"', b'"pubs"')
    assert ib.derive_counts(other, renamed) == v.counts


@pytest.mark.parametrize("code", """
PRIVATE STATUS BACKEND JOB CRN WINDOW REGISTER BITS SHOTS SAMPLE HISTOGRAM CANONICAL
JSON MISSING PLAN
""".split())
def test_refusal(pair, code):
    a, b, key = pair
    j = ib.parse(b["job"])
    m = ib.parse(b["metrics"])
    r = ib.parse(b["results"])
    data = r["results"][0]["data"]
    reg = data["c"]
    rows = reg[key]
    p = P
    if code == "PRIVATE":
        j["private"] = True
    elif code == "STATUS":
        j["state"] = {"status": "Running"}
    elif code == "BACKEND":
        j["backend"] = "other"
    elif code == "JOB":
        j["id"] = "j2"
    elif code == "CRN":
        j["service_crn"] = "crn:other"
    elif code == "WINDOW":
        m["timestamps"]["finished"] = T[2][:-1] + ".000000001Z"
    elif code == "REGISTER":
        data["d"] = reg
    elif code == "BITS":
        reg["num_bits"] = 9.0
    elif code == "SHOTS":
        rows.pop()
    elif code == "SAMPLE":
        rows[0] = "0x0200" if key == "samples" else [2, 0]
    elif code == "HISTOGRAM":
        rows[0] = rows[1]
    elif code == "CANONICAL":
        rows[0], rows[1] = rows[1], rows[0]
    elif code == "PLAN":
        p = replace(P, job="../j1")
    b.update(job=ib.encode(j), metrics=ib.encode(m), results=ib.encode(r))
    if code == "JSON":
        b["results"] = b'{"x":1,"x":2}'
    if code == "MISSING":
        del b["metrics"]
    with pytest.raises(ib.Reject) as exc:
        ib.compare(a, b, p)
    assert exc.value.code == code


def test_strict_samples(pair):
    a, b, key = pair
    j = ib.parse(b["job"])
    for flag in ({"single_read": True}, {"private": None}):
        with pytest.raises(ib.Reject, match="PRIVATE"):
            ib.compare(a, dict(b, job=ib.encode(j | flag)), P)
    r = ib.parse(b["results"])
    rows = r["results"][0]["data"]["c"][key]
    for bad in (["0x1", "0x00AF", "000001", 1] if key == "samples" else [[True, 1], [1], [0, 256], [0, -1]]):
        rows[0] = bad
        with pytest.raises(ib.Reject, match="SAMPLE"):
            ib.compare(a, dict(b, results=ib.encode(r)), P)


@pytest.mark.parametrize("case", ["PASS", "PRIVATE", "TOKEN", "CRN", "HTTP", "IO"])
def test_cli(pair, case, monkeypatch, tmp_path, capsys):
    a, b, key = pair
    out = tmp_path / "live"
    args = ["--job", P.job, "--backend", P.backend, "--register", "c", "--width", "9",
            "--shots", "64", "--start", T[0], "--end", T[2], "--crn-sha256", P.crn_sha256]
    monkeypatch.setenv("IBM_TOKEN_A", "secretA")
    monkeypatch.setenv("IBM_TOKEN_B", "secretA" if case == "TOKEN" else "secretB")
    monkeypatch.setenv("IBM_CRN", "crn:bad" if case == "CRN" else CRN)
    if case == "PRIVATE":
        b["job"] = ib.encode(dict(ib.parse(b["job"]), private=True))
    paths = ["/api/v1/jobs/j1", "/api/v1/jobs/j1/metrics",
             "/api/v1/backends/ibm_test/properties", "/api/v1/jobs/j1/results"]
    conn = Mock()
    monkeypatch.setattr(cli, "HTTPSConnection", Mock(return_value=conn))
    res = conn.getresponse.return_value
    res.status = 302 if case == "HTTP" else 200
    res.getheader.return_value = "identity"
    res.read.side_effect = [s[k] for k in ("job", "metrics", "properties", "results") for s in (a, b)]
    if case == "IO":
        res.read.side_effect = OSError("secretA")
    assert cli.main(["--live", "--out", str(out), *args]) == int(case != "PASS")
    report = ib.parse((out / "verdict.json").read_bytes())
    assert report.get("code", report["status"]) == case
    calls = conn.request.call_args_list
    assert len(calls) == {"PASS": 8, "PRIVATE": 2, "TOKEN": 0, "CRN": 0}.get(case, 1)
    for i, call in enumerate(calls):
        assert call.args == ("GET", paths[i // 2])
        h = call.kwargs["headers"]
        assert h["Authorization"] == "Bearer secret" + "AB"[i % 2]
        assert h["Service-CRN"] == CRN and h["Accept-Encoding"] == "identity"
    assert "secret" not in str(capsys.readouterr())
    assert all(b"secret" not in f.read_bytes() for f in out.iterdir())
    if case == "PASS":
        assert (out / "results_B.raw.json").read_bytes() == b["results"]
        replay = tmp_path / "offline"
        monkeypatch.delenv("IBM_TOKEN_A")
        assert cli.main(["--offline", str(out), "--out", str(replay), *args]) == 0
        assert len(calls) == 8
        assert ib.parse((replay / "verdict.json").read_bytes())["files"] == report["files"]
        assert cli.main(["--offline", str(out), "--out", str(replay), *args]) == 2
