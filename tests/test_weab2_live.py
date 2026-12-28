"""Offline release and evidence tests. All service calls terminate in this file."""

import base64
import json
import logging
import socket
import sys
import zlib
from copy import deepcopy
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

from experiments import walk_gauge_hardware2 as cli
from simtheory.quantum import gauge_walk_hw2 as g
from simtheory.quantum import weab2_batch as batch
from simtheory.quantum import weab2_live as live
from simtheory.quantum import weab2_raw
from simtheory.quantum.ibm_readonly import Reject, digest, encode

JOB = "b" * 20
COMMIT = "1" * 40
MARKER = "synthetic-credential-must-never-appear"


def forbidden(*args, **kwargs):
    pytest.fail("unexpected connection or provider")


@pytest.fixture(autouse=True)
def guard(tmp_path, monkeypatch):
    monkeypatch.setattr(socket.socket, "connect", forbidden)
    monkeypatch.setattr(socket.socket, "connect_ex", forbidden)
    monkeypatch.setattr(socket, "getaddrinfo", forbidden)
    monkeypatch.setattr(socket, "create_connection", forbidden)
    monkeypatch.delenv("QISKIT_IBM_TOKEN", raising=False)
    monkeypatch.delenv("QISKIT_IBM_INSTANCE", raising=False)
    monkeypatch.setattr(live, "JOURNAL", tmp_path / "home" / "WE-AB-2")
    monkeypatch.setattr(live, "connect", forbidden)


def test_refuse_missing_or_ambiguous_credentials(tmp_path, monkeypatch, capsys):
    for value in (None, "", "  "):
        if value is not None:
            monkeypatch.setenv("QISKIT_IBM_TOKEN", value)
        assert cli.main(["--live", COMMIT]) == 2
        assert "missing or invalid credential" in capsys.readouterr().err
    key = tmp_path / "key.json"
    monkeypatch.setenv("QISKIT_IBM_TOKEN", MARKER)
    assert live.credential(None) == MARKER
    for data in (b"{}", b'{"apikey":"a","apikey":"b"}', b'{"apikey":"a","token":"b"}', b'{"apikey":false}'):
        key.write_bytes(data)
        assert cli.main(["--live", COMMIT, "--key-file", str(key)]) == 2
    key.write_bytes(b'\xef\xbb\xbf{"apikey":"file-value"}')
    assert live.credential(key) == "file-value"
    monkeypatch.setattr(sys, "stdin", NS(isatty=lambda: False))
    assert cli.main(["--live", COMMIT]) == 2
    assert not live.JOURNAL.exists()


def test_no_mixed_modes_or_argv_echo(capsys):
    for args in (["--live", COMMIT, "--dry-run", "d"], ["--collect"], ["--verify", "j", "--job", JOB],
                 ["--verify", "j", "--key-file", "x"], ["--live", COMMIT, "--token", MARKER],
                 ["--live", COMMIT, "--job", JOB], ["--live", COMMIT, "--out", "file"]):
        with pytest.raises(SystemExit) as e:
            cli.main(args)
        assert e.value.code == 2
    assert MARKER not in capsys.readouterr().err


def test_token_redaction_on_provider_error(monkeypatch, capsys, caplog):
    def broken(value):
        assert value == MARKER
        print(value)
        print(value, file=sys.stderr)
        logging.critical(value)
        raise RuntimeError(value)
    monkeypatch.setattr(live, "connect", broken)
    monkeypatch.setenv("QISKIT_IBM_TOKEN", MARKER)
    monkeypatch.setattr(live, "software", dict)
    monkeypatch.setattr(live, "checked_source", lambda c: None)
    tty = NS(isatty=lambda: True)
    monkeypatch.setattr(live, "sys", NS(stdin=tty, stdout=tty, maxsize=sys.maxsize))
    monkeypatch.setattr("builtins.input", lambda _: "REVIEWED WE-AB-2")
    assert cli.main(["--live", COMMIT]) == 2
    out, err = capsys.readouterr()
    assert "HOLD" in err and MARKER not in out + err + caplog.text


def result(rows):
    from qiskit.primitives.containers import BitArray, DataBin, PrimitiveResult, SamplerPubResult

    pubs = [SamplerPubResult(DataBin(c=BitArray.from_samples(words, num_bits=6))) for words in rows]
    return PrimitiveResult(pubs, metadata={"version": 2})


@pytest.fixture(scope="module")
def sdk():
    pytest.importorskip("qiskit_ibm_runtime")
    pytest.importorskip("qiskit_aer")
    pytest.importorskip("qiskit_qasm3_import")
    if sys.version_info[:2] != (3, 12):
        pytest.skip("pinned release uses CPython 3.12")
    batch.software()
    return batch.device("fake_fez")[0]


@pytest.fixture(scope="module")
def nominal(sdk):
    """Use exactly the integer ideal multiplicities, independent of Aer draws."""
    draws = []
    for case in g.CASES:
        _, weights, den, _ = g.build(case)
        draws.append([i for i, weight in enumerate(weights) for _ in range(weight * g.SHOTS // den)])
    return result(draws)


@pytest.fixture
def setup(sdk, nominal, monkeypatch):
    """Real SDK backend, options, target refresh and serialization against an in-memory client."""
    from qiskit_ibm_runtime.ibm_backend import IBMBackend
    from qiskit_ibm_runtime.json import RuntimeDecoder, RuntimeEncoder
    from qiskit_ibm_runtime.utils.backend_decoder import configuration_from_server_data
    from requests import Session

    cfg = json.loads((Path(sdk.dirname) / sdk.conf_filename).read_bytes())
    cal = json.loads((Path(sdk.dirname) / sdk.props_filename).read_bytes())
    cal.update(backend_name=live.DEVICE, last_update_date=(datetime.now(UTC) - timedelta(minutes=5)).isoformat())
    state = NS(sends=0, reads=0, seconds=27.5, out=nominal, cal=cal, cfg=cfg, approve=True, uncertain=False,
               usage={"usage_consumed_seconds": 323, "usage_allocation_seconds": 600})
    session = Session()
    session.base_url = "https://example.invalid"
    client = NS(_instance="local", _session=session, cloud_usage=lambda: state.usage,
                backend_configuration=lambda *a, **kw: deepcopy(cfg), backend_properties=lambda *a, **kw: deepcopy(cal),
                backend_status=lambda name: dict(backend_name=name, backend_version="1", operational=True,
                                                 status_msg="active", pending_jobs=0))
    service = NS(_api_clients={"local": client}, _get_api_client=lambda _: client)
    b = IBMBackend(configuration_from_server_data(deepcopy(cfg)), service, client, instance="local")
    job = NS(job_id=lambda: JOB, instance="local", backend=lambda: b, primitive_id="sampler", private=False,
             result=lambda: state.out, usage=lambda: state.seconds, status=lambda: "DONE")
    state.job, state.backend, state.service = job, b, service

    def send(**kw):
        assert kw["program_id"] == "sampler" and not kw.get("dry_run")
        assert kw["options"]["max_execution_time"] == 40 and kw["options"]["private"] is False
        assert session.max_redirects == 0 and session.get_adapter(session.base_url).max_retries.total == 0
        assert (live.JOURNAL / "intent.json").exists() and (live.JOURNAL / "properties.json").exists()
        assert not (live.JOURNAL / "receipt.json").exists()
        state.sends += 1
        if state.uncertain:
            raise TimeoutError(MARKER)
        # Round-trip only our trusted, locally compiled inputs through the SDK.
        job.inputs = json.loads(json.dumps(kw["inputs"], cls=RuntimeEncoder), cls=RuntimeDecoder)
        return job

    def fetch(identity):
        assert identity == JOB and (live.JOURNAL / "receipt.json").exists()
        state.reads += 1
        return job

    def answer(prompt=""):
        if prompt:
            return "REVIEWED WE-AB-2"
        state.pin = digest((live.JOURNAL / "intent.json").read_bytes())
        return "APPROVE WE-AB-2 40s " + state.pin if state.approve else "stop"

    service.backend = lambda name: b if name == live.DEVICE else forbidden()
    service._run, service.job = send, fetch
    monkeypatch.setattr(live, "checked_source", lambda c: None if c == COMMIT else forbidden())
    monkeypatch.setattr(live, "connect", lambda t: service if t == MARKER else forbidden())
    monkeypatch.setenv("QISKIT_IBM_TOKEN", MARKER)
    monkeypatch.setattr("builtins.input", answer)
    tty = NS(isatty=lambda: True)
    monkeypatch.setattr(live, "sys", NS(stdin=tty, stdout=tty, maxsize=sys.maxsize))
    return state


def verify_args(pin):
    return ["--verify", str(live.JOURNAL / "job.json"), "--job", JOB, "--intent", pin]


def test_real_sdk_closed_loop_and_offline_score(setup, tmp_path, capsys, caplog, monkeypatch):
    key = tmp_path / "apikey.json"
    key.write_bytes(encode({"apikey": MARKER}))
    monkeypatch.delenv("QISKIT_IBM_TOKEN")
    p = live.launch(COMMIT, key)
    assert p["return"]["score"]["verdict"] == "PASS"
    assert p["intent"]["timing"]["estimate_us"] == 27_804_800
    assert (setup.sends, setup.reads) == (1, 1)
    assert cli.main(["--live", COMMIT, "--key-file", str(key)]) == 2
    assert setup.sends == 1
    for f in live.JOURNAL.rglob("*.json"):
        assert MARKER.encode() not in f.read_bytes()
    key.unlink()
    monkeypatch.setattr(live, "connect", forbidden)
    monkeypatch.setattr(cli, "rehearse", forbidden)
    monkeypatch.setattr(live, "prepare", forbidden)
    assert cli.main(verify_args(setup.pin)) == 0
    assert cli.main(verify_args(setup.pin)[:2]) == 2
    assert cli.main(verify_args("f" * 64)) == 2
    args = verify_args(setup.pin)
    args[3] = "c" * 20
    assert cli.main(args) == 2
    out, err = capsys.readouterr()
    assert "ORIGIN UNVERIFIED" in out and "hardware science PASS" in out
    assert MARKER not in out + err + caplog.text


@pytest.fixture(scope="module")
def compiled(sdk):
    return batch.prepare(sdk)


@pytest.fixture
def fast(setup, compiled, monkeypatch):
    """Reuse trusted circuits for the refusal matrix. Keep actual SDK timing and input checks."""
    monkeypatch.setattr(live, "prepare", lambda b: compiled)
    return setup


@pytest.mark.parametrize("fault", ["over", "split", "layout", "stale", "future", "denied", "lost", "mock",
                                  "wrong", "faulty", "short", "instance", "missing", "drift", "calibration"])
def test_live_refusals(fault, fast, monkeypatch, capsys):
    s = fast
    if fault == "over":
        s.cfg["default_rep_delay"] = 1000
    elif fault == "split":
        s.cfg["max_experiments"] = 8
    elif fault == "layout":
        monkeypatch.setitem(g.LAYOUT, "fake_fez", live.FEZ[::-1])
        monkeypatch.setattr(live, "prepare", batch.prepare)
    elif fault in ("stale", "future"):
        s.cal["last_update_date"] = (datetime.now(UTC) + timedelta(days=2 if fault == "future" else -2)).isoformat()
    elif fault == "denied":
        s.approve = False
    elif fault == "lost":
        s.uncertain = True
    elif fault == "mock":
        s.backend._is_mock = True
    elif fault == "wrong":
        s.backend.name = "ibm_kingston"
    elif fault == "faulty":
        s.cal["qubits"][141].append(dict(date=s.cal["last_update_date"], name="operational", unit="", value=0))
    elif fault == "short":
        s.usage["usage_limit_seconds"] = 362.99
    elif fault == "instance":
        s.backend._api_client._instance = "elsewhere"
    elif fault == "missing":
        s.backend._api_client.backend_properties = lambda *a, **kw: None
    elif fault == "drift":
        def approve(prompt=""):
            if prompt:
                return "REVIEWED WE-AB-2"
            s.usage["usage_consumed_seconds"] += 1
            return "APPROVE WE-AB-2 40s " + digest((live.JOURNAL / "intent.json").read_bytes())
        monkeypatch.setattr("builtins.input", approve)
    elif fault == "calibration":
        s.cal["backend_name"] = "ibm_kingston"
    assert cli.main(["--live", COMMIT]) == 2
    out, err = capsys.readouterr()
    assert MARKER not in out + err
    if fault in ("over", "layout", "short", "drift", "split"):
        assert {"over": "time estimate exceeds ceiling", "layout": "frozen Fez layout",
                "short": "insufficient", "drift": "pre-send drift", "split": "batch would split"}[fault] in err
    if fault in ("denied", "lost", "drift"):
        assert live.JOURNAL.exists() and cli.main(["--live", COMMIT]) == 2
        # The early journal guard (not the later mkdir) must refuse the retry, before any credential read.
        assert "prior intent" in capsys.readouterr().err
    assert (s.sends, s.reads) == (int(fault == "lost"), 0)


def test_pending_same_id_valid_miss(fast):
    fast.out = result([[0] * g.SHOTS] * 9)
    fast.seconds = 0
    with pytest.raises(Reject, match="usage pending"):
        live.launch(COMMIT, None)
    assert len(list(live.JOURNAL.glob("read-*/raw.json"))) == 1
    args = ["--collect", "--job", JOB, "--intent", fast.pin]
    assert cli.main(args[:-1] + ["a" * 64]) == 2
    fast.seconds = 40
    assert cli.main(args) == cli.main(verify_args(fast.pin)) == 1
    assert cli.main(args) == 2
    assert len(list(live.JOURNAL.glob("read-*/raw.json"))) == 2
    assert (fast.sends, fast.reads) == (1, 2)


def test_overrun_rejected_even_on_later_read(fast):
    fast.seconds = 40.01
    with pytest.raises(Reject, match="exceeds 40"):
        live.launch(COMMIT, None)
    fast.seconds = 25
    with pytest.raises(Reject, match="conflicting usage"):
        live.collect(JOB, fast.pin, None)
    assert not (live.JOURNAL / "job.json").exists() and fast.sends == 1


def test_resealed_tampering_and_input_order(fast, tmp_path):
    pristine = live.launch(COMMIT, None)
    fast.job.inputs["pubs"].reverse()
    assert live.input_texts(fast.job.inputs) != pristine["return"]["input_qasm3"]
    fast.job.inputs["pubs"][0][2] -= 1
    with pytest.raises(Reject):
        live.input_texts(fast.job.inputs)
    for field in ("score", "order", "memory", "histogram", "raw", "layout", "status", "usage", "receipt", "qasm"):
        p = deepcopy(pristine)
        ret, plan = p["return"], p["intent"]
        if field == "score":
            ret["score"]["verdict"] = "FAIL"
        elif field == "order":
            ret["rows"].reverse()
        elif field == "memory":
            r = ret["rows"][3]
            r["memory"] = r["memory"][6:] + r["memory"][:6]
        elif field == "histogram":
            ret["rows"][0]["counts"]["000000"] += 1
        elif field == "raw":
            ret["raw"]["__value__"]["pub_results"].pop()
            ret["raw_sha256"] = digest(encode(ret["raw"]))
        elif field == "layout":
            plan["layout"].reverse()
        elif field == "status":
            ret["status"] = "RUNNING"
        elif field == "usage":
            ret["seconds"] = 40.001
        elif field == "receipt":
            p["receipt"]["job"] = "d" * 20
        elif field == "qasm":
            ret["input_qasm3"].reverse()
        file = tmp_path / field
        file.write_bytes(encode(live.prior.seal(plan, p["receipt"], ret)))
        with pytest.raises(Reject):
            live.verify(file, JOB, fast.pin)


def test_raw_schema_and_bounds(nominal):
    from qiskit_ibm_runtime.json import RuntimeEncoder

    raw = json.loads(json.dumps(nominal, cls=RuntimeEncoder))
    assert weab2_raw.memories(raw) == [r["memory"] for r in live.extract(nominal)]
    data = raw["__value__"]["pub_results"][0]["__value__"]["data"]["__value__"]
    array = data["fields"]["c"]["__value__"]["array"]
    zipped = base64.b64decode(array["__value__"])
    content = zlib.decompress(zipped)
    for invalid in (zipped[:-1], zipped + b"x", zlib.compress(content[:-1]),
                    zlib.compress(content[:-1] + b"\xff"), zlib.compress(content.replace(b"|u1", b"|i1")),
                    zlib.compress(content + b"x" * 100000)):
        array["__value__"] = base64.b64encode(invalid).decode()
        with pytest.raises(Reject):
            weab2_raw.memories(raw)


def test_readout_barrier_and_manifest(compiled):
    from fractions import Fraction

    from qiskit.circuit import Barrier, CircuitInstruction

    circuits, rows = compiled
    batch.check_manifest(rows)
    altered = deepcopy(rows)
    altered[-1]["qasm3"][0] += "barrier q;\n"
    altered[-1]["sha256"][0] = digest(altered[-1]["qasm3"][0].encode())
    with pytest.raises(Reject, match="manifest"):
        batch.check_manifest(altered)
    for i in (0, 7, 8):
        qc, w, den, _ = g.build(g.CASES[i])
        if i == 0:
            qc.data.pop(-7)
        else:
            qc.data.insert(len(qc.data) - 6, CircuitInstruction(Barrier(6), tuple(qc.qubits)))
        assert qc.depth() == g.CASES[i].logical
        with pytest.raises(Reject, match="barrier rule|readout boundary"):
            batch.audit(qc, circuits[i], g.CASES[i], live.FEZ, {j: Fraction(v, den) for j, v in enumerate(w)})


def test_clean_reviewed_source_and_hidden_files(tmp_path, monkeypatch):
    import shutil
    import subprocess

    if not shutil.which("git"):
        pytest.skip("requires Git")
    root = tmp_path / "checkout"
    repo = live.prior.ROOT
    for module in (live, live.prior, g, live.hardware, batch, weab2_raw):
        src = Path(module.__file__).resolve()
        dst = root / src.relative_to(repo)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        monkeypatch.setattr(module, "__file__", str(dst))
    for src in (g.REG_FILE, repo / "experiments/walk_gauge_hardware2.py"):
        dst = root / src.relative_to(repo)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
    monkeypatch.setattr(g, "REG_FILE", root / g.REG_FILE.relative_to(repo))
    monkeypatch.setattr(live.prior, "ROOT", root)

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=root, text=True).strip()

    git("init", "-q")
    git("add", ".")
    git("-c", "user.name=Fixture", "-c", "user.email=test@example.org", "-c", "commit.gpgSign=false",
        "-c", "core.hooksPath=.no-hooks", "commit", "-qm", "offline fixture")
    rev = git("rev-parse", "HEAD")
    live.checked_source(rev)
    with pytest.raises(Reject):
        live.checked_source(COMMIT)
    (root / "extra").touch()
    with pytest.raises(Reject):
        live.checked_source(rev)
    (root / "extra").unlink()
    git("update-index", "--assume-unchanged", g.REG_FILE.relative_to(root).as_posix())
    with pytest.raises(Reject):
        live.checked_source(rev)


def test_reject_unbound_input_and_output_registers(nominal):
    for bad in (list(nominal)[:-1], [NS(data={"x": None})] * 9,
                result([[0] * (g.SHOTS - 1)] * 9)):
        with pytest.raises(Reject):
            live.extract(bad)
    with pytest.raises(Reject):
        live.input_texts({"support_qiskit": True, "version": 2, "options": {}, "pubs": []})


def test_allocation_rejects_boolean_nan_and_missing_limit():
    for usage in ({"usage_consumed_seconds": True, "usage_limit_seconds": 200},
                  {"usage_consumed_seconds": 10, "usage_allocation_seconds": float("nan")},
                  {"usage_consumed_seconds": 10},
                  {"usage_limit_reached": True, "usage_consumed_seconds": 0, "usage_limit_seconds": 200}):
        client = NS(_instance="unit", cloud_usage=lambda usage=usage: usage)
        with pytest.raises(Reject):
            live.allocation(NS(_instance="unit", _api_client=client))


def test_timed_out_read_then_done(fast):
    """A first read that times out while RUNNING must not block a later DONE read of the same job."""
    def slow():
        raise TimeoutError("read timed out")
    fast.job.result, fast.job.status = slow, lambda: "RUNNING"
    with pytest.raises(TimeoutError):
        live.launch(COMMIT, None)
    assert [live.read(p)["state"] for p in live.JOURNAL.glob("read-*/status.json")] == ["RUNNING"]
    fast.job.result, fast.job.status = (lambda: fast.out), (lambda: "DONE")
    assert cli.main(["--collect", "--job", JOB, "--intent", fast.pin]) == 0
    assert (live.JOURNAL / "job.json").exists() and (fast.sends, fast.reads) == (1, 2)


def test_earlier_terminal_failure_still_blocks(fast):
    fast.job.status = lambda: "ERROR"
    with pytest.raises(Reject, match="provider status"):
        live.launch(COMMIT, None)
    fast.job.status = lambda: "DONE"
    with pytest.raises(Reject, match="conflicting status"):
        live.collect(JOB, fast.pin, None)
    assert not (live.JOURNAL / "job.json").exists() and fast.sends == 1


def test_registered_hardware_schema(fast):
    # Check the actual intent. A writer and verifier sharing the same wrong
    # schema can still agree on a round trip.
    plan, _ = live.submission(fast.backend, COMMIT)
    assert plan["schema"] == "WE-AB-2/hardware/1"


def test_registered_simulator_seed(sdk):
    from unittest.mock import patch

    from qiskit_aer import AerSimulator

    # Check what the local simulator received as well as the evidence it produced.
    with patch.object(AerSimulator, "from_backend", wraps=AerSimulator.from_backend) as factory:
        body = cli.rehearse("fake_fez")["body"]
    factory.assert_called_once()
    assert factory.call_args.kwargs["seed_simulator"] == 2026
    assert body["seed_simulator"] == 2026


def test_registered_fez_forecast():
    # WE-AB-2 registration, "Pre-run forecasts", in circuit and exit order.
    # A one-count shift changes the diagnostic without affecting the verdict.
    rows = [g.histogram("000000" * g.SHOTS) for _ in g.CASES]
    score = g.decision("fake_fez", rows)
    assert score["forecast"] == [
        7728, 9, 9, 7728, 7728, 9, 3856, 3856, 3856, 3856, 7913, 7960, 7941, 7941,
    ]
