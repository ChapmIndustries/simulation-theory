"""Offline guards, including the pinned SDK's real wire serializer with a fake backend."""

import json
import socket
import sys
from copy import deepcopy
from fractions import Fraction
from types import SimpleNamespace as NS

import pytest

from experiments import walk_gauge_hardware as cli
from simtheory.quantum import gauge_packet as p
from simtheory.quantum import gauge_walk_hw as g
from simtheory.quantum.ibm_readonly import Reject, digest, encode

JOB = "b" * 20
COMMIT = "1" * 40


def forbidden(*args, **kw):
    pytest.fail("unexpected provider, connection or second send")


@pytest.fixture(autouse=True)
def guard(tmp_path, monkeypatch):
    monkeypatch.setattr(socket.socket, "connect", forbidden)
    monkeypatch.setattr(socket, "getaddrinfo", forbidden)
    monkeypatch.setattr(cli, "JOURNAL", tmp_path / "home" / "WE-AB-1")
    monkeypatch.setattr(cli, "connect", forbidden)
    monkeypatch.setattr(g, "_upper", lambda *a: Fraction(0))


def test_no_unattended_or_mixed_modes(monkeypatch, tmp_path):
    monkeypatch.setattr(sys, "stdin", NS(isatty=lambda: False))
    assert cli.main(["--submit", COMMIT]) == 2
    bad = tmp_path / "bad.json"
    bad.write_text('{"intent":{},"intent":{}}')
    assert cli.main(["--verify", str(bad)]) == 2
    for argv in (["--submit", COMMIT, "--out", "x"], ["--collect"], ["--submit", COMMIT, "--collect"],
                 ["--submit", COMMIT, "--job", JOB], ["--dry-run", "x", "--calibration", "x"]):
        with pytest.raises(SystemExit):
            cli.main(argv)
    assert not cli.JOURNAL.exists()


def device(name, n, revision="2"):
    session = NS(get=lambda *a, **k: NS(json=lambda: {"state": True, "length_queue": n}))
    api = NS(backend=lambda _: NS(session=session, get_url=lambda s: s, _HEADER_JSON_ACCEPT={}))
    return NS(name=name, processor_type={"family": "Heron", "revision": revision},
              _api_client=NS(_api=api), configuration=lambda: NS(simulator=False))


def test_selection():
    a, b = device("ibm_fez", 5), device("ibm_kingston", 5)
    backends = [b, a, device("ibm_torino", 0, "1")]
    service = NS(backends=lambda **k: backends)
    assert cli.select(service) == (a, {"ibm_fez": [2, 5], "ibm_kingston": [2, 5]})
    backends.append(a)
    with pytest.raises(Reject):
        cli.select(service)


@pytest.fixture(scope="module")
def template():
    fake = pytest.importorskip("qiskit_ibm_runtime.fake_provider")
    pytest.importorskip("qiskit_qasm3_import")
    return p.compile_batch(fake.FakeFez())


@pytest.fixture
def plan():
    sw = {**p.PINS, "python": "3.12.16", "repo_commit": COMMIT}
    return p.live_intent(sw, {"ibm_fez": [2, 1]},
                         {"backend_name": "ibm_fez", "last_update_date": "2026-12-24T01:02:03Z",
                          "gates": [{"gate": "x"}], "qubits": [[{"name": "T1", "value": 100}]]}, 16336000, digest(b"local"))


def test_guarded_cost(template):
    target = {gate: {(0,): NS(duration=1e-6)} for gate in ("measure", "reset", "rz", "sx", "x")}
    b = NS(default_rep_delay=0.00025, target=target)
    assert cli.estimate_us(b, template[0]) == 16336000
    b.default_rep_delay *= 2
    with pytest.raises(Reject, match="over budget"):
        cli.estimate_us(b, template[0])


@pytest.mark.parametrize("outcome", ["sent", "uncertain", "denied", "altered"])
def test_once_even_after_crash(outcome, plan, template):
    cs = list(template[0])
    calls = []

    def approve(witness):
        assert witness == digest(encode(p.read(cli.JOURNAL / "intent.json")))
        if outcome == "denied":
            raise Reject("stop")
        if outcome == "altered":
            cs[0] = cs[3]

    def send(circuits, shots):
        assert p.read(cli.JOURNAL / "intent.json") == plan and shots == 8192
        calls.append(1)
        if outcome == "uncertain":
            raise TimeoutError
        return NS(job_id=lambda: JOB)

    if outcome == "sent":
        assert cli.submit_once(plan, cs, NS(run=send), approve) == (JOB, digest(encode(plan)))
        assert p.read(cli.JOURNAL / "receipt.json") == p.receipt(plan, JOB)
    else:
        with pytest.raises((TimeoutError, Reject)):
            cli.submit_once(plan, cs, NS(run=send), approve)
        assert not (cli.JOURNAL / "receipt.json").exists()
    with pytest.raises(FileExistsError):
        cli.submit_once(plan, cs, NS(run=forbidden), forbidden)
    assert len(calls) == int(outcome in {"sent", "uncertain"})


@pytest.fixture(scope="module")
def wire(template):
    """Intercept server-side SamplerV2 on FakeFez at its *local* service before transport."""
    from qiskit_ibm_runtime.fake_provider import FakeFez
    from qiskit_ibm_runtime.json import RuntimeDecoder, RuntimeEncoder
    from requests import Session

    session = Session()
    session.base_url = "https://example.invalid"
    b = FakeFez()
    b._instance = "local"
    b._api_client = NS(_session=session)
    service = NS(_api_clients={"local": b._api_client})
    sampler = cli.sampler(service, b)
    assert session.get_adapter(session.base_url).max_retries.total == 0 and session.max_redirects == 0
    result = {}

    def intercept(**kw):
        assert kw["program_id"] == "sampler" and kw["options"]["max_execution_time"] == 20
        assert kw["options"]["private"] is False
        result.update(json.loads(json.dumps(kw["inputs"], cls=RuntimeEncoder), cls=RuntimeDecoder))

    sampler._service._run = intercept
    sampler.run(template[0], shots=p.N)
    return result


def test_runtime_wire_roundtrip(template, wire):
    assert cli.input_texts(wire) == template[1]
    for mutation in ("swapped", "shots", "twirling", "missing"):
        wrong = deepcopy(wire)
        if mutation == "swapped":
            wrong["pubs"].reverse()
        elif mutation == "shots":
            wrong["pubs"][1][2] -= 1
        elif mutation == "twirling":
            wrong["options"]["twirling"]["enable_gates"] = True
        else:
            wrong["pubs"].pop()
        with pytest.raises(Reject):
            cli.input_texts(wrong)


def sample(input_bits):
    from qiskit.primitives.containers import BitArray, DataBin, PrimitiveResult, SamplerPubResult

    return PrimitiveResult([SamplerPubResult(DataBin(c=BitArray.from_samples(words, num_bits=1)))
                            for words in input_bits])


def test_collection_and_recovery(plan, wire, monkeypatch, capsys):
    # Synthetic classified data, unchanged between initial read and same-ID recovery.
    out = sample([["0"] * p.N, ["1"] * p.N, ["0", "1"] * (p.N // 2), ["0"] * p.N, ["1"] * p.N])
    cli.JOURNAL.mkdir(parents=True)
    cli.write_new(cli.JOURNAL / "intent.json", plan)
    ack = p.receipt(plan, JOB)
    cli.write_new(cli.JOURNAL / "receipt.json", ack)
    pin = ack["intent_sha256"]
    monkeypatch.setattr(cli, "checked_source", lambda x: None)
    monkeypatch.setattr(p, "software", lambda: {**p.PINS, "python": "3.12.16"})
    job = NS(job_id=lambda: JOB, instance="local", backend=lambda: NS(name="ibm_fez"), primitive_id="sampler",
             result=lambda: out, status=lambda: "DONE", inputs=wire, usage=lambda: 0)
    calls = []

    def get(identity):
        calls.append(identity)
        return job

    service = NS(job=get, run=forbidden)
    with pytest.raises(Reject):
        cli.collect("c" * 20, pin, service)
    assert not calls
    with pytest.raises(Reject, match="usage pending"):
        cli.collect(JOB, pin, service)
    assert list(cli.JOURNAL.glob("read-*/raw.json"))
    job.usage = lambda: 16.5
    assert cli.collect(JOB, pin, service) == 0
    path = cli.JOURNAL / "job.json"
    assert cli.main(["--verify", str(path)]) == 2
    assert cli.main(["--verify", str(path), "--job", JOB, "--intent", pin]) == 0
    assert "ORIGIN UNVERIFIED" in capsys.readouterr().out
    with pytest.raises(Reject):
        cli.collect(JOB, pin, service)
    assert calls == [JOB, JOB]


def test_result_shapes(template):
    wrong = sample([["0"] * 8191] * 5)
    with pytest.raises(Reject):
        cli.extract(wrong, template[1])
    with pytest.raises(Reject):
        cli.extract([], template[1])


@pytest.mark.parametrize("spent,limit,accept", [(0, 20, True), (1, 20, False), (0, None, False),
                                               (False, 100, False), (200, 220, True), (1, float("nan"), False)])
def test_winning_instance_allocation(spent, limit, accept):
    usage = {"usage_consumed_seconds": spent, "usage_limit_seconds": limit}
    client = NS(_instance="local", cloud_usage=lambda: usage)
    backend = NS(_api_client=client, _instance="local")
    if accept:
        assert cli.allocation(backend) == digest(b"local")
    else:
        with pytest.raises(Reject):
            cli.allocation(backend)
    backend._instance = "elsewhere"
    with pytest.raises(Reject):
        cli.allocation(backend)


def test_closed_loop_fake_service(monkeypatch, template, wire, capsys):
    """All interactive decisions, write ordering, terminal transport and readback, on doubles."""
    b = device("ibm_fez", 1)
    b._instance = b._api_client._instance = "local"
    b._api_client.cloud_usage = lambda: {"usage_allocation_seconds": 100, "usage_consumed_seconds": 79}
    b.properties = lambda: NS(is_qubit_operational=lambda i: i == 0)
    b.check_faulty = lambda c: None
    b.default_rep_delay = 0.00025
    b.target = {op: {(0,): NS(duration=1e-6)} for op in ("rz", "x", "sx", "measure", "reset")}
    cal = {"backend_name": b.name, "last_update_date": "2026-12-25T12:00:00Z",
           "qubits": [[{"name": "T1"}]], "gates": [{"gate": "x"}]}
    history = []
    bad = sample([["0"] * p.N] * 5)
    job = NS(job_id=lambda: JOB, instance="local", backend=lambda: b, primitive_id="sampler",
             result=lambda: bad, status=lambda: "DONE", inputs=wire, usage=lambda: 16.336)
    service = NS(backends=lambda **kw: [b], job=lambda identity: job if identity == JOB else forbidden())

    def send(cs, shots):
        assert shots == p.N and cs is template[0]
        assert (cli.JOURNAL / "intent.json").is_file()
        history.append("send")
        return job

    def answer(prompt=""):
        if prompt:
            return "REVIEWED WE-AB-1"
        return "APPROVE WE-AB-1 20s " + digest((cli.JOURNAL / "intent.json").read_bytes())

    monkeypatch.setattr(cli, "checked_source", lambda rev: history.append(rev))
    monkeypatch.setattr(cli, "connect", lambda: service)
    monkeypatch.setattr(cli, "sampler", lambda svc, dev: NS(run=send))
    monkeypatch.setattr(cli.hw, "calibration_blob", lambda dev: encode(cal))
    monkeypatch.setattr(p, "compile_batch", lambda dev: template)
    monkeypatch.setattr(p, "software", lambda: {**p.PINS, "python": "3.12.16"})
    monkeypatch.setattr("builtins.input", answer)
    monkeypatch.setattr(sys, "stdin", NS(isatty=lambda: True))
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    assert cli.main(["--submit", COMMIT]) == 1
    assert (cli.JOURNAL / "job.json").is_file()
    assert "science=FAIL" in capsys.readouterr().out
    assert cli.main(["--submit", COMMIT]) == 2
    assert history == [COMMIT, COMMIT, "send", COMMIT]


def test_bad_queue_never_defaults_to_idle():
    for n in (None, -1, True):
        with pytest.raises(Reject):
            cli.select(NS(backends=lambda n=n, **kw: [device("ibm_fez", n)]))


def test_real_git_identity_and_dirty_source(tmp_path, monkeypatch):
    import shutil
    import subprocess

    if not shutil.which("git"):
        pytest.skip("requires Git")
    root = tmp_path / "source"
    for original in (cli.__file__, cli.hw.__file__, g.__file__, p.__file__, p.REG_FILE):
        target = root / cli.Path(original).resolve().relative_to(p.ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(original, target)
    for module in (cli, cli.hw, g, p):
        monkeypatch.setattr(module, "__file__", str(root / cli.Path(module.__file__).resolve().relative_to(p.ROOT)))
    monkeypatch.setattr(p, "REG_FILE", root / "runs" / p.REG_FILE.name)
    monkeypatch.setattr(p, "ROOT", root)

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=root, text=True).strip()

    git("init", "-q")
    git("add", ".")
    git("-c", "user.name=Fixture", "-c", "user.email=test@example.org", "-c", "commit.gpgSign=false",
        "-c", "core.hooksPath=.no-hooks", "commit", "-qm", "fixture")
    rev = git("rev-parse", "HEAD")
    cli.checked_source(rev)
    with pytest.raises(Reject):
        cli.checked_source(COMMIT)
    (root / "unreviewed.txt").touch()
    with pytest.raises(Reject):
        cli.checked_source(rev)
