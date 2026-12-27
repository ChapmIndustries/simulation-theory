"""WE-AB-2 one-shot hardware path. The verifier never opens an account or decodes SDK objects."""

from __future__ import annotations

import json
import logging
import math
import os
import re
import subprocess
import sys
import tempfile
import warnings
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from copy import deepcopy
from datetime import UTC, datetime, timedelta
from itertools import pairwise
from pathlib import Path
from typing import Any

from simtheory.quantum import gauge_packet as prior
from simtheory.quantum import gauge_walk_hw2 as g
from simtheory.quantum import hardware, weab2_batch, weab2_raw
from simtheory.quantum.ibm_readonly import digest, encode, need, parse
from simtheory.quantum.schwinger_hw import sync_directory
from simtheory.quantum.weab2_batch import DEVICE, FEZ, MANIFEST, check_manifest, prepare, save, software, timing

Data = dict[str, Any]
JOURNAL = Path.home() / ".simtheory" / "WE-AB-2"
LIMIT = 40
SCHEMA = "WE-AB-2/hardware/1"
EDGES = tuple(edge for a, b in pairwise(FEZ) for edge in ((a, b), (b, a)))


def checked_source(commit: str) -> None:
    g.registration()
    need(bool(prior.COMMIT.fullmatch(commit)) and hardware._source_commit() == commit, "reviewed source")
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}

    def git(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=prior.ROOT, env=env, check=True,
                              capture_output=True, encoding="utf-8").stdout

    files = [g.REG_FILE, prior.ROOT / "experiments/walk_gauge_hardware2.py",
             *(Path(str(m.__file__)).resolve() for m in (prior, g, hardware, weab2_batch, weab2_raw)), Path(__file__).resolve()]
    for path in files:
        rel = path.relative_to(prior.ROOT).as_posix()
        need(git("ls-files", "-v", "--", rel).strip() == "H " + rel, "untracked or hidden input")
    need(not git("status", "--porcelain", "--untracked-files=all") and
         git("rev-parse", "HEAD").strip() == commit, "dirty or changed checkout")


def credential(key_file: Path | None) -> str:
    """Explicit IBM Cloud JSON file takes precedence. No saved accounts or token command line."""
    if key_file is None:
        token = os.environ.get("QISKIT_IBM_TOKEN", "")
    else:
        with key_file.open("rb") as f:
            data = f.read(65537)
        need(len(data) <= 65536, "key file too large")
        obj = parse(data.removeprefix(b"\xef\xbb\xbf"))
        keys = [k for k in ("apikey", "api_key", "token", "QISKIT_IBM_TOKEN") if k in obj]
        need(len(keys) == 1, "expected one key in JSON")
        token = obj[keys[0]]
    need(isinstance(token, str) and bool(re.fullmatch(r"[!-~]+", token.strip())), "missing or invalid credential")
    return token.strip()


@contextmanager
def quiet_provider():
    """Credentials and provider exception bodies must never reach a transcript."""
    before = logging.root.manager.disable
    logging.disable(sys.maxsize)
    try:
        with open(os.devnull, "w") as sink, redirect_stdout(sink), redirect_stderr(sink), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            yield
    finally:
        logging.disable(before)


def connect(token: str):
    from qiskit_ibm_runtime import QiskitRuntimeService

    kw = {"instance": os.environ["QISKIT_IBM_INSTANCE"]} if os.environ.get("QISKIT_IBM_INSTANCE") else {}
    return QiskitRuntimeService(channel="ibm_quantum_platform", token=token, **kw)


def number(x: Any) -> bool:
    return type(x) in (int, float) and math.isfinite(x) and x >= 0


def allocation(backend) -> Data:
    client = backend._api_client
    instance = backend._instance
    need(isinstance(instance, str) and bool(instance.strip()) and client._instance == instance, "billing instance")
    usage = client.cloud_usage()
    need(usage.get("usage_limit_reached", False) is False, "allocation exhausted")
    spent = usage["usage_consumed_seconds"]
    limits = [usage[k] for k in ("usage_limit_seconds", "usage_allocation_seconds") if usage.get(k) is not None]
    need(bool(limits) and all(number(v) for v in [spent, *limits]) and min(limits) - spent >= LIMIT,
         "insufficient or ambiguous allocation")
    return {"instance_sha256": digest(instance.encode()), "consumed_s": spent, "limit_s": min(limits)}


def calibration(cal: Data, checked: str) -> None:
    stamp = datetime.fromisoformat(cal["last_update_date"])
    when = datetime.fromisoformat(checked)
    need(cal["backend_name"] == DEVICE and stamp.utcoffset() is not None and when.utcoffset() == timedelta(0)
         and timedelta(0) <= when - stamp <= timedelta(hours=24), "stale or future calibration")

    def valid(items, key):
        values = {entry["name"]: entry["value"] for entry in items}
        return (number(values.get(key)) and values[key] <= 1 and values.get("operational", 1) == 1)

    qubits = cal["qubits"]
    need(isinstance(qubits, list) and all(q < len(qubits) and valid(qubits[q], "readout_error") for q in FEZ),
         "qubit properties")
    links = {tuple(e["qubits"]): e["parameters"] for e in cal["gates"] if e["gate"] == "cz"}
    need(all(pair in links and valid(links[pair], "gate_error") for pair in EDGES), "CZ properties")


def refresh(backend) -> tuple[Data, str]:
    """Refresh target as well as properties. A failed refresh may leave SDK caches populated."""
    old_config = backend.configuration()
    backend.refresh()
    status, conf = backend.status(), backend.configuration()
    need(conf is not old_config and backend.is_mock is False, "mock or unrefreshed backend")
    need(backend.name == conf.backend_name == status.backend_name == DEVICE and conf.simulator is False
         and hardware.heron_r2_plus(backend) and status.operational is True and status.status_msg == "active",
         "Fez unavailable")
    for value, required in ((backend.max_circuits, 9), (getattr(conf, "max_experiments", None), 9),
                            (getattr(conf, "max_shots", None), g.SHOTS)):
        need(value is None or (type(value) is int and value >= required), "batch would split")
    cached = hardware.calibration_blob(backend)
    props = backend.properties(refresh=True)
    need(props is not None and cached == hardware.calibration_blob(backend), "calibration changed")
    cal, now = parse(cached), datetime.now(UTC).isoformat()
    calibration(cal, now)
    need(all(props.is_qubit_operational(i) is True for i in FEZ), "unavailable qubit")
    need(all(e in backend.target["cz"] and props.is_gate_operational("cz", e) is True for e in EDGES),
         "unavailable CZ edge")
    return cal, now


def sampler(service, backend):
    # Pinned server-side variant retains the input PUBs for independent recovery.
    from qiskit_ibm_runtime.server_side import SamplerV2
    from requests.adapters import HTTPAdapter

    client = service._api_clients[backend._instance]
    need(client is backend._api_client, "Runtime client mismatch")
    session = client._session
    need(session.base_url.startswith("https://"), "Runtime transport")
    session.mount("https://", HTTPAdapter(max_retries=0))
    session.max_redirects = 0
    need(session.get_adapter(session.base_url).max_retries.total == 0, "transport retries")
    opts = dict(deepcopy(prior.OPTIONS), max_execution_time=LIMIT, environment={"private": False})
    sender = SamplerV2(mode=backend, options=opts)
    need(sender.mode is None and sender.options.max_execution_time == LIMIT
         and sender.options.environment.private is False, "job mode, privacy or ceiling")
    return sender


def submission(backend, commit: str) -> tuple[Data, list[Any]]:
    cal, checked = refresh(backend)
    circuits, rows = prepare(backend)
    for circuit in circuits:
        backend.check_faulty(circuit)
    plan = intent(dict(software(), repo_commit=commit), rows, cal, checked, allocation(backend),
                  timing(backend, circuits, FEZ))
    return plan, circuits


def intent(sw: Data, rows: list[Data], cal: Data, checked: str, account: Data, budget: Data) -> Data:
    """Construct the unique allowed plan from observed values. Also used on untrusted offline inputs."""
    check_manifest(rows)
    calibration(cal, checked)
    commit, py = sw["repo_commit"], sw["python"]
    need(bool(prior.COMMIT.fullmatch(commit)) and commit != "0" * 40 and bool(re.fullmatch(r"3\.12\.\d+", py)),
         "source or Python version")
    need(sw == dict(prior.PINS, python=py, repo_commit=commit), "software pins")
    spent, limit = account["consumed_s"], account["limit_s"]
    need(set(account) == {"consumed_s", "limit_s", "instance_sha256"} and number(spent) and number(limit)
         and limit - spent >= LIMIT and bool(re.fullmatch("[0-9a-f]{64}", account["instance_sha256"])),
         "billing evidence")
    serial = budget["serial_us"]
    need(type(serial) is int and 2_000_000 < serial <= LIMIT * 1_000_000, "serial estimate")
    expected = dict(serial_us=serial, baseline_us=27_804_800, estimate_us=max(serial, 27_804_800),
                    limit_us=40_000_000, used_us=0)
    need(encode(budget) == encode(expected), "timing evidence")
    exports = [dict(case=c.name, depth=[c.logical, c.native], cz=c.pairs, qasm3=row["qasm3"], sha256=row["sha256"])
               for c, row in zip(g.CASES, rows, strict=True)]
    return dict(schema=SCHEMA, registration=g.REG, manifest=MANIFEST, backend=DEVICE, layout=list(FEZ),
                shots=g.SHOTS, attempt=1, optimization_level=0, routing="none", seed_transpiler=11,
                software=sw, circuits=exports, checked_utc=checked, calibration=cal,
                calibration_sha256=digest(encode(cal)), allocation=account, timing=budget,
                primitive="sampler", private=False, options=deepcopy(prior.OPTIONS), max_execution_time=LIMIT)


def check_plan(plan: Data, witness: str) -> None:
    g.registration()
    need(digest(encode(plan)) == witness, "external intent digest")
    expected = intent(plan["software"], plan["circuits"], plan["calibration"], plan["checked_utc"],
                      plan["allocation"], plan["timing"])
    need(encode(plan) == encode(expected), "intent differs from registration")


def read(path: Path) -> Data:
    with path.open("rb") as stream:
        data = stream.read(8_000_001)
    need(len(data) <= 8_000_000, "oversized evidence")
    obj = parse(data)
    need(encode(obj) == data, "evidence encoding")
    return obj


def receipt(plan: Data, job: str, witness: str) -> Data:
    check_plan(plan, witness)
    need(bool(prior.JOB.fullmatch(job)), "job ID")
    return prior.receipt(plan, job)


def input_texts(inputs: Data) -> list[str]:
    from qiskit import qasm3
    from qiskit.primitives.containers.sampler_pub import SamplerPub

    need(inputs["support_qiskit"] is True and type(inputs["version"]) is int and inputs["version"] == 2
         and encode(inputs["options"]) == encode(prior.OPTIONS) and len(inputs["pubs"]) == 9, "input options")
    texts = []
    for pub in inputs["pubs"]:
        item = SamplerPub.coerce(pub)
        need(item.shape == () and item.shots == g.SHOTS and item.circuit.num_parameters == 0, "input PUB")
        texts.append(qasm3.dumps(item.circuit))
    return texts


def result_rows(bits: list[str]) -> list[Data]:
    return [dict(case=c.name, memory=m, counts=g.histogram(m)) for c, m in zip(g.CASES, bits, strict=True)]


def extract(out) -> list[Data]:
    need(len(out) == 9, "partial or excess return")
    memories = []
    for pub in out:
        need(set(pub.data.keys()) == {"c"}, "registers")
        bits = pub.data.c
        need(bits.shape == () and bits.num_bits == 6 and bits.num_shots == g.SHOTS, "shot shape")
        memory = "".join(bits.get_bitstrings())
        need(encode({k: v for k, v in g.histogram(memory).items() if v}) == encode(bits.get_counts()), "SDK counts")
        memories.append(memory)
    return result_rows(memories)


def packet(plan: Data, job: str, witness: str, seconds: float, raw: Data) -> Data:
    """Derive the entire saved result from the witnessed plan and raw SDK samples."""
    ack = receipt(plan, job, witness)
    need(number(seconds) and 0 < seconds <= LIMIT, "usage pending or over ceiling")
    rows = result_rows(weab2_raw.memories(raw))
    result = dict(job=job, status="DONE", seconds=seconds, primitive="sampler", backend=DEVICE,
                  instance_sha256=plan["allocation"]["instance_sha256"], private=False,
                  input_qasm3=[r["qasm3"][1] for r in plan["circuits"]], raw=raw,
                  raw_sha256=digest(encode(raw)), rows=rows, score=g.decision("fake_fez", [r["counts"] for r in rows]))
    return prior.seal(plan, ack, result)


def verify(path: Path, job: str, witness: str) -> Data:
    """No service, account, SDK decoder, transpilation, sampling or execution of input QASM."""
    saved = read(path)
    out = saved["return"]
    expected = packet(saved["intent"], job, witness, out["seconds"], out["raw"])
    need(encode(saved) == encode(expected), "receipt, metadata or result disagreement")
    return expected


# A read may time out before the job ends; a later read of the same job may then reach DONE.
# Terminal failures (ERROR, CANCELLED) recorded earlier still block collection.
PENDING = frozenset({"INITIALIZING", "QUEUED", "VALIDATING", "RUNNING"})


def collect(job_id: str, witness: str, key_file: Path | None, service=None) -> Data:
    """Read the same externally witnessed job only. Keep each retrieval, including pending usage."""
    plan = read(JOURNAL / "intent.json")
    ack = receipt(plan, job_id, witness)
    need(read(JOURNAL / "receipt.json") == ack and
         encode(read(JOURNAL / "properties.json")) == encode(plan["calibration"]), "journal mismatch")
    dest = JOURNAL / "job.json"
    need(not os.path.lexists(dest), "already collected, use --verify")
    commit = plan["software"]["repo_commit"]
    checked_source(commit)
    need(dict(software(), repo_commit=commit) == plan["software"], "software drift")
    with quiet_provider():
        from qiskit_ibm_runtime.json import RuntimeEncoder

        if service is None:
            service = connect(credential(key_file))
        job = service.job(job_id)
        need(job.job_id() == job_id and job.backend().name == DEVICE and job.primitive_id == "sampler"
             and job.private is False and digest(job.instance.encode()) == plan["allocation"]["instance_sha256"],
             "provider identity")
        folder = Path(tempfile.mkdtemp(prefix="read-", dir=JOURNAL))
        try:
            out = job.result()
            raw = parse(json.dumps(out, cls=RuntimeEncoder, allow_nan=False).encode())
            save(folder / "raw.json", raw)
        finally:
            state = job.status()
            save(folder / "status.json", {"job": job_id, "state": state})
            seconds = job.usage()
            save(folder / "usage.json", {"seconds": seconds})
        need(state == "DONE", "provider status")
        need(number(seconds) and seconds > 0, "usage pending")
        need(seconds <= LIMIT, "reported usage exceeds 40 s")
        texts = input_texts(job.inputs)
        save(folder / "inputs.json", {"job": job_id, "qasm3": texts})
        need(texts == [r["qasm3"][1] for r in plan["circuits"]], "returned input mismatch")
        rows = extract(out)
    for previous in JOURNAL.glob("read-*"):
        if (previous / "raw.json").exists():
            need(weab2_raw.memories(read(previous / "raw.json")) == [r["memory"] for r in rows],
                 "conflicting raw reads")
        if (previous / "status.json").exists():
            earlier = read(previous / "status.json")
            need(earlier.get("job") == job_id and earlier.get("state") in PENDING | {"DONE"}, "conflicting status")
        if (previous / "usage.json").exists():
            reported = read(previous / "usage.json")["seconds"]
            need(reported is None or (number(reported) and reported in (0, seconds)), "conflicting usage")
        if (previous / "inputs.json").exists():
            need(read(previous / "inputs.json") == {"job": job_id, "qasm3": texts}, "conflicting inputs")
    saved = packet(plan, job_id, witness, seconds, raw)
    need(encode(rows) == encode(saved["return"]["rows"]), "SDK and raw disagree")
    save(dest, saved)
    print("Saved", dest)
    return verify(dest, job_id, witness)


def launch(commit: str, key_file: Path | None) -> Data:
    """The only path to a send. No attempt is made to clear a prior reservation."""
    need(not os.path.lexists(JOURNAL), "prior intent")
    token = credential(key_file)
    need(sys.stdin.isatty() and sys.stdout.isatty(), "interactive approval required")
    checked_source(commit)
    software()
    print("Reviewed commit", commit, "registration", g.REG, "manifest", MANIFEST)
    print("Require a witnessed freeze, one subjob and 40 s available. A service timer can lag.")
    need(input("After review and budget confirmation, type REVIEWED WE-AB-2: ") == "REVIEWED WE-AB-2",
         "review absent")
    with quiet_provider():
        service = connect(token)
        backend = service.backend(DEVICE)
        plan, circuits = submission(backend, commit)
    witness = digest(encode(plan))
    check_plan(plan, witness)
    JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    sync_directory(JOURNAL.parent.parent)
    JOURNAL.mkdir(exist_ok=False)
    sync_directory(JOURNAL.parent)
    save(JOURNAL / "properties.json", plan["calibration"])
    save(JOURNAL / "intent.json", plan)
    print("Archive and witness intent.json", witness, "instance SHA-256", plan["allocation"]["instance_sha256"])
    print(DEVICE, "layout", *FEZ, "planned us", plan["timing"]["estimate_us"], "limit 40 s")
    phrase = "APPROVE WE-AB-2 40s " + witness
    print("After independent confirmation and Chris's authorization for one attempt, type", phrase, flush=True)
    need(input().strip() == phrase, "approval absent")
    checked_source(commit)
    with quiet_provider():
        from qiskit import qasm3

        # Rebuild from the current target. Timestamps can advance but the approved inputs cannot change.
        current, fresh = submission(backend, commit)
        need(encode(dict(current, checked_utc=plan["checked_utc"])) == encode(plan), "pre-send drift")
        need(read(JOURNAL / "intent.json") == plan and
             digest(encode(read(JOURNAL / "properties.json"))) == plan["calibration_sha256"], "journal changed")
        check_plan(read(JOURNAL / "intent.json"), witness)
        native = [r["qasm3"][1] for r in plan["circuits"]]
        for batch in (circuits, fresh):
            need([qasm3.dumps(c) for c in batch] == native, "pre-send export mismatch")
        sender = sampler(service, backend)
        calibration(plan["calibration"], datetime.now(UTC).isoformat())
        job = sender.run(fresh, shots=g.SHOTS)
        identity = job.job_id()
        need(isinstance(identity, str) and bool(prior.JOB.fullmatch(identity)), "unknown job ID")
    save(JOURNAL / "receipt.json", prior.receipt(plan, identity))
    print("Witness this job ID immediately", identity, flush=True)
    return collect(identity, witness, key_file, service)
