"""Offline, synthetic CC records. Only the native circuit texts come from the old rehearsal.

The bootstrap is stubbed in these parser and decision tests. The registered dry
run exercises the full resampler. No SDK, account, provider, or sampling here.
"""

import json
from fractions import Fraction

import pytest

from simtheory.quantum import gauge_packet as p
from simtheory.quantum import gauge_walk_hw as g
from simtheory.quantum.ibm_readonly import Reject, digest, encode, parse

JOB = "a" * 20  # Synthetic ID for exercising claims, never sent anywhere.
N = 8192
SW = {**p.PINS, "python": "3.12.16"}


@pytest.fixture(autouse=True)
def zero_upper(monkeypatch):
    monkeypatch.setattr(g, "_upper", lambda *args: Fraction(0))


@pytest.fixture
def rows():
    path = p.ROOT / "runs/quantum/2026-12-25_walk_gauge_fake_fez.jsonl"
    old = [json.loads(line) for line in path.read_text(encoding="utf8").splitlines()]
    texts = [r["circuit"]["transpiled_qasm3"] for r in old]
    texts.extend(old[0]["readout"][name + "_qasm3"] for name in ("all0", "all1"))
    assert tuple(digest(text.encode()) for text in texts) == p.HASHES
    bits = ["0" * N, "1" * N, "01" * (N // 2), "0" * N, "1" * N]
    return [p.result_row(*item) for item in zip(p.NAMES, texts, bits, strict=True)]


@pytest.fixture
def local(rows):
    plan = p.local_intent("fake_fez", SW)
    return parse(encode(p.seal(plan, p.receipt(plan, "aer-local"), p.returned(plan, "aer-local", 0, rows))))


@pytest.fixture
def claim(rows):
    queues = {"ibm_kingston": [2, 4], "ibm_fez": [2, 4]}
    cal = {"backend_name": "ibm_fez", "gates": [{"gate": "sx"}], "last_update_date": "2026-12-25T00:00:00Z",
           "qubits": [[{"name": "readout_error", "value": 0.01}]]}
    plan = p.live_intent(dict(SW, repo_commit="1" * 40), queues, cal, 20_000_000, "a" * 64)
    assert plan["device"] == "ibm_fez"
    return parse(encode(p.seal(plan, p.receipt(plan, JOB), p.returned(plan, JOB, 20, rows))))


def reseal(packet):
    return p.seal(packet["intent"], packet["receipt"], packet["return"])


def test_registration_and_line_endings(tmp_path, monkeypatch):
    p.registration()
    assert p.baseline_ms() == 16336 and p.LIMIT == 20
    original = p.REG_FILE.read_bytes().replace(b"\r\n", b"\n")
    path = tmp_path / "copy.md"
    monkeypatch.setattr(p, "REG_FILE", path)
    path.write_bytes(original.replace(b"\n", b"\r\n"))
    p.registration()
    path.write_bytes(original + b" ")
    with pytest.raises(Reject, match="registration hash"):
        p.registration()


def test_read_and_report(local, tmp_path, capsys):
    path = tmp_path / "synthetic.json"
    path.write_bytes(encode(local))
    result = p.verify(p.read(path))
    assert result["zeros"] == [N, 0, N // 2, N, 0]
    assert result["pattern"] == "PPP" and result["contrast"] == "1/1"
    assert p.report(result) == 0 and "LOCAL SIMULATION" in capsys.readouterr().out
    with pytest.raises(Reject, match="simulation identity"):
        p.verify(local, job=JOB, witness=local["receipt"]["intent_sha256"])


@pytest.mark.parametrize("raw", [b'{"a": {"k":1,"k":1}}', b'{"x":NaN}', b'{"x":1e500}', b"[]", b"{}" + b" " * 7_999_999],
                         ids=["nested-duplicate", "NaN", "infinity", "array", "oversize"])
def test_file_rejected(raw, tmp_path):
    path = tmp_path / "bad.json"
    path.write_bytes(raw)
    with pytest.raises(Reject):
        p.read(path)


def test_recompute_and_report_valid_science_failure(local, capsys):
    rows = local["return"]["rows"]
    # Even completely inverted readout diagnostics do not gate a valid run.
    for i, bit in ((3, "1"), (4, "0")):
        rows[i] = p.result_row(p.NAMES[i], rows[i]["qasm3"], bit * N)
    assert p.verify(reseal(local))["verdict"] == "PASS"
    for i, bit in ((0, "1"), (1, "0"), (2, "1")):
        rows[i] = p.result_row(p.NAMES[i], rows[i]["qasm3"], bit * N)
    result = p.verify(reseal(local))
    assert result["pattern"] == "FFF" and result["contrast"] == "-1/1"
    assert result["scores"][2]["guarded"] == "13/25"  # max(T=1/2, U=0) + 1/50
    assert p.report(result) == 1 and "science=FAIL" in capsys.readouterr().out


@pytest.mark.parametrize("delta,expected", [(Fraction(0), "FP"), (Fraction(1, 10**30), "PP")])
def test_strict_upper_limit(monkeypatch, local, delta, expected):
    calls = []

    def upper(n0, n1, q, draws, quantile, seed):
        assert n0 + n1 == N and draws == 1000 and quantile == Fraction(995, 1000)
        calls.append((q, seed))
        return Fraction(2, 25) - delta if len(calls) == 2 else Fraction(0)

    monkeypatch.setattr(g, "_upper", upper)
    result = p.verify(local)
    assert calls == [(1, 20261226), (0, 20261227), (Fraction(1, 2), 20261228)]
    assert result["pattern"] == "P" + expected
    assert Fraction(result["scores"][1]["guarded"]) == Fraction(1, 10) - delta


@pytest.mark.parametrize("bad", [{}, {"fake_fez": [2, 0]}, {"ibm_torino": [1, 0]}, {"ibm_fez": [2, -1]},
                                 {"ibm_fez": [2, True]}, {"ibm_fez": [2.0, 1]}, {"ibm_fez": [2]}])
def test_queue_validation(bad):
    assert p.winner({"ibm_fez": [2, 2], "ibm_kingston": [2, 1]}) == "ibm_kingston"
    with pytest.raises(Reject):
        p.winner(bad)


def test_receipt_is_external(claim, capsys):
    witness = digest(encode(claim["intent"]))
    assert p.report(p.verify(claim, job=JOB, witness=witness)) == 0
    assert "ORIGIN UNVERIFIED" in capsys.readouterr().out
    for job, pin in ((None, None), ("b" * 20, witness), (JOB, "0" * 64)):
        with pytest.raises(Reject, match="external receipt"):
            p.verify(claim, job=job, witness=pin)
    # A new internally consistent queue history disagrees with the original witness.
    claim["intent"]["queues"]["ibm_kingston"][1] += 1
    claim["receipt"] = p.receipt(claim["intent"], JOB)
    with pytest.raises(Reject, match="external receipt"):
        p.verify(reseal(claim), job=JOB, witness=witness)


@pytest.mark.parametrize("path,value", [
    (("shots",), 8191), (("wire",), False), (("planned_ms",), 1), (("kind",), "hardware"),
    (("registration",), "0" * 64), (("native_sha256", 1), p.HASHES[3]), (("manifest",), "0" * 64),
    (("software", "qiskit"), "2.7.0"), (("software", "python"), "3.11.0"),
    (("seed",), 42), (("snapshot_sha256", 1), "0" * 64), (("device",), "ibm_fez"),
])
def test_rebound_local_plan(local, path, value):
    plan = local["intent"]
    (plan if len(path) == 1 else plan[path[0]])[path[-1]] = value
    local["receipt"] = p.receipt(plan, "aer-local")
    with pytest.raises((Reject, KeyError)):
        p.verify(reseal(local))


@pytest.mark.parametrize("path,value", [
    (("max_execution_time",), 21), (("estimate_us",), 20_000_001), (("estimate_us",), 16_335_999),
    (("private",), True), (("attempt",), 2), (("software", "repo_commit"), "0" * 40),
    (("software", "repo_commit"), "1" * 40 + "+dirty"), (("queues", "ibm_kingston"), [2, 3]),
    (("options", "twirling"), {"enable_measure": True, "enable_gates": False}),
    (("calibration", "last_update_date"), ""), (("calibration", "backend_name"), "ibm_kingston"),
    (("calibration_sha256",), "a" * 64),
])
def test_rebound_claim(claim, path, value):
    plan = claim["intent"]
    (plan if len(path) == 1 else plan[path[0]])[path[-1]] = value
    claim["receipt"] = p.receipt(plan, JOB)
    with pytest.raises(Reject):
        p.verify(reseal(claim), job=JOB, witness=digest(encode(plan)))


@pytest.mark.parametrize("key,value", [
    ("seconds", 20.00001), ("seconds", 0), ("seconds", True), ("seconds", -1),
    ("backend", "ibm_kingston"), ("job", "b" * 20), ("status", "ERROR"), ("primitive", "aer"),
])
def test_rehashed_provider_mismatch(claim, key, value):
    claim["return"][key] = value
    with pytest.raises(Reject):
        p.verify(reseal(claim), job=JOB, witness=digest(encode(claim["intent"])))


@pytest.mark.parametrize("attack", ["short", "extra", "swapped", "renamed", "wire", "shortcut", "diagnostic",
                                    "truncated", "nonbinary", "tally", "boolean", "forged-pass", "wrong-checksum"])
def test_changed_evidence(local, attack):
    rows = local["return"]["rows"]
    if attack == "short":
        rows.pop()
    elif attack == "extra":
        rows.append(rows[4])
    elif attack == "swapped":
        rows[0], rows[1] = rows[1], rows[0]
    elif attack == "renamed":
        rows[0]["name"] = "X_pi"
    elif attack == "wire":
        rows[0]["qasm3"] = rows[0]["qasm3"].replace("$0", "$1")
    elif attack == "shortcut":
        rows[0]["qasm3"] = rows[3]["qasm3"]
    elif attack == "diagnostic":
        rows[4]["counts"] = {"0": N}
    elif attack in ("truncated", "nonbinary"):
        bits = "0" * (N - 1) + ("" if attack == "truncated" else "2")
        rows[0] = p.result_row(p.NAMES[0], rows[0]["qasm3"], bits)
    elif attack == "tally":
        rows[2]["counts"] = {"0": N // 2 + 1, "1": N // 2 - 1}
    elif attack == "boolean":
        rows[0] = p.result_row(p.NAMES[0], rows[0]["qasm3"], "1" + "0" * (N - 1))
        rows[0]["counts"]["1"] = True
    elif attack == "forged-pass":
        rows[0]["pass"] = True
    else:
        local["sha256"] = "0" * 64
    with pytest.raises(Reject):
        p.verify(local if attack == "wrong-checksum" else reseal(local))
