"""WE-AB-3. A signed TC-AB-1 fringe. Import and scoring are provider-free."""

from __future__ import annotations

import argparse
import math
import os
import platform
import re
import subprocess
import sys
import tempfile
from copy import deepcopy
from datetime import UTC, datetime, timedelta
from fractions import Fraction as F
from importlib.metadata import version
from pathlib import Path
from typing import Any, NoReturn

from simtheory.contracts.lattice_em import EMState
from simtheory.contracts.quantum_walk import ZERO
from simtheory.contracts.quantum_walk_gauge import Coin, GaugeWalk, Layer, Links
from simtheory.quantum import gauge_packet as prior
from simtheory.quantum import gauge_walk_hw as draft
from simtheory.quantum import hardware, weab2_live
from simtheory.quantum.ibm_readonly import Reject, digest, encode, need, parse
from simtheory.quantum.schwinger_hw import distance, sync_directory
from simtheory.quantum.weab2_batch import device, save

Data = dict[str, Any]
ROOT = Path(__file__).resolve().parents[3]
REG_FILE = ROOT / "runs/2026-12-30_gauge_walk_hw3_REGISTRATION.md"
REG = "d00c957f287a341e5f11735e0eef7c7ccf1dd7e5fd5d2ee445b881cecd3a1208"
MANIFEST = "c56e9a4cfa84ce11f2638b92bb4056a5e7c94b8dc8535c22ad8e96a423cc57a8"
JOURNAL = Path.home() / ".simtheory" / "WE-AB-3"
DEVICE = "ibm_fez"
PINS = dict(prior.PINS, qiskit_ibm_runtime="0.53.0")
N, SEED, LIMIT, GRID = 3072, 20261230, 19, 10**9
NAMES = ("X0", "Xpi", "single0", "Outside", "Y1", "Y3", "K0", "K1", "K2", "K3", "all0", "all1")
IDEAL = (3072, 0, 1536, 3072, 3072, 0, 2048, 2560, 1024, 512, 3072, 0)
SOURCES = ("X", "X", "single", "X", "Y", "Y", "K", "K", "K", "K")
FLUX = (0, 2, 0, 2, 1, 3, 0, 1, 2, 3)
COINS: dict[str, Coin] = {
    "X": ((1, 0), ZERO, ZERO, ZERO),
    "single": ((1, 0), (1, 0), ZERO, ZERO),
    "K": ((1, 1), (0, -1), ZERO, ZERO),
    "Y": ((1, 0), (0, -1), ZERO, ZERO),
}
CHI = tuple(tuple((x*y + 2*x + y + 1) % 4 for x in range(12)) for y in range(10))
PLUS, MINUS = (7, 6), (6, 7)


def registration() -> None:
    body = REG_FILE.read_bytes().replace(b"\r\n", b"\n")
    need(digest(body) == REG, "registration hash")
    need((N, SEED, LIMIT, GRID) == (3072, 20261230, 19, 10**9), "execution constants")
    need(all(pin.encode() in body for pin in prior.SNAPSHOTS["fake_fez"]), "snapshot pins")
    table = [line.split("|") for line in body.decode().splitlines()
             if line.startswith("| ") and not line.startswith("| Case ")]
    need([(row[1].strip(), int(row[4])) for row in table] == list(zip(NAMES, IDEAL, strict=True)),
         "registered targets")


def software() -> Data:
    need(platform.python_implementation() == "CPython" and sys.version_info[:2] == (3, 12)
         and {k: version(k) for k in PINS} == PINS, "software pins")
    return dict(PINS, python=platform.python_version())


def wilson(k: int) -> tuple[F, F]:
    """Floor lower, ceil upper exactly. Integer square root of the scaled discriminant."""
    need(type(k) is int and 0 <= k <= N, "zero count")
    # Roots (8k+49 +/- 7 sqrt(49+16k(n-k)/n))/(8n+98).
    a, d = (8*k + 49)*GRID, 8*N + 98
    rad = 49*GRID**2 * (49*N + 16*k*(N-k))
    s = math.isqrt(rad // N)
    s += int(s*s*N < rad)
    return F((a-s)//d, GRID), F((a+s+d-1)//d, GRID)


def score(counts: list[dict[str, int]]) -> Data:
    """One strict intersection rule. A valid failure is distinct from invalid evidence."""
    need(len(counts) == len(NAMES), "batch length")
    lo: dict[str, F] = {}
    hi: dict[str, F] = {}
    slack: dict[str, F] = {}
    rows: list[Data] = []
    error = F(47, 4096)
    for name, expected, pair in zip(NAMES, IDEAL, counts, strict=True):
        need(type(pair) is dict and set(pair) == {"0", "1"} and
             all(type(v) is int and v >= 0 for v in pair.values()) and sum(pair.values()) == N, "binary shots")
        k = pair["0"]
        lo[name], hi[name] = wilson(k)
        target = F(expected, N)
        forecast = expected + (N - 2*expected)*error
        slack[name] = min(lo[name] - target, target - hi[name]) + F(1, 10)
        rows.append(dict(case=name, counts=pair, L=str(lo[name]), U=str(hi[name]),
                         mean=str(forecast), deviation=str(k-forecast)))
    contrasts: Data = {}
    for a, b, margin in (("X0", "Xpi", 80), ("Y1", "Y3", 80), ("K1", "K0", 5), ("K0", "K2", 5),
                         ("K2", "K3", 5), ("K1", "K3", 50), ("K0", "K2", 20)):
        key = f"{a}-{b}>{margin}%"
        contrasts[key] = str(lo[a] - hi[b])
        slack[key] = lo[a] - hi[b] - F(margin, 100)
    repeat = max(hi["X0"] - lo["Outside"], hi["Outside"] - lo["X0"])
    slack["repeat"] = F(1, 10) - repeat
    return dict(rows=rows, lower_contrasts=contrasts, repeat_upper=str(repeat),
                max_abs_error=str(max(abs(F(r["deviation"])) for r in rows)),
                slack={k: str(x) for k, x in slack.items()}, verdict="PASS" if min(slack.values()) > 0 else "FAIL")


def observe(em: EMState, coin: Coin) -> tuple[Links, F]:
    """Audit two gauges. No table entry is an input to the lattice dynamics."""
    root = em.state_root()
    need((em.width, em.height, em.tick) == (12, 10, 0), "snapshot geometry")
    path = {PLUS, MINUS}
    for t in range(9):
        x, y = 2 + min(4, t), 2 + max(0, t-4)
        path.update(((x, y), (y, x)))
    for x, y in path:
        need(not any(em.outward(x, y)) and not any(em.bz[j][i] for j in (y-1, y) for i in (x-1, x)),
             "field touches path")
    links = Links.from_em(em)
    w = GaugeWalk.start(links, {(2, 2): coin})
    other = w.gauge(CHI)
    enclosed = sum(em.bz[y][x] for x in range(2, 6) for y in range(2, 6))
    for connection in (links, other.links):
        need(all(connection.curl(x, y) == v % 4 for y, row in enumerate(em.bz)
                 for x, v in enumerate(row)), "curl")
        need(draft.loop(connection) == enclosed % 4, "holonomy")
    turn = Layer(routes={(6, 2): (1, 0, 2, 3), (2, 6): (1, 0, 2, 3)})
    for tick in range(10):
        if tick:
            layer = turn if tick == 5 else Layer(mix=tick in (1, 9))
            w, other = w.step(layer), other.step(layer)
        need(w.t == tick and w.weight() == w.denominator and set(w.cells) <= path and
             other == w.gauge(CHI) and other.weight() == other.denominator, "clock, support, norm or gauge")
    need(set(w.cells) <= {PLUS, MINUS} and em.state_root() == root, "output or EM root")
    return links, w.probability(PLUS)


def build(i: int) -> tuple[Any, F, str | None]:
    from qiskit import QuantumCircuit

    qc = QuantumCircuit(1, 1)
    if i in (10, 11):
        if i == 11:
            qc.x(0)
        qc.measure(0, 0)
        return qc, F(11-i), None
    source, flux = SOURCES[i], FLUX[i]
    em = EMState.vacuum(12, 10)
    em.bz[4][9 if NAMES[i] == "Outside" else 4], em.bz[4][8] = flux, -flux
    links, p = observe(em, COINS[source])
    if source == "K":
        qc.ry(2 * math.atan(1 / math.sqrt(2)), 0)
        qc.rz(-3 * math.pi / 4, 0)
    elif source == "Y":
        qc.h(0)
        qc.sdg(0)
    elif source == "single":
        qc.h(0)
    if source != "X":
        qc.barrier()
    qc.compose(draft.fringe(links, False), inplace=True)
    return qc, p, em.state_root().hex()


def manifest(rows: list[Data]) -> str:
    entries: list[list[Any]] = []
    for name, row in zip(NAMES, rows, strict=True):
        hashes = [digest(s.encode()) for s in row["qasm3"]]
        need(name == row["case"] and len(hashes) == 2 and row["sha256"] == hashes, "circuit hashes")
        entries.append([name, *hashes, N])
    return digest(encode(entries))


def compile_rows(backend: Any) -> tuple[list[Any], list[Data]]:
    from qiskit import qasm3, transpile

    registration()
    need(backend.name in ("fake_fez", DEVICE), "wrong backend")
    circuits: list[Any] = []
    rows: list[Data] = []
    for i, name in enumerate(NAMES):
        qc, p, root = build(i)
        need(p == F(IDEAL[i], N), "integer prediction")
        tc = transpile(qc, backend, initial_layout=[0], optimization_level=0, routing_method="none", seed_transpiler=11)
        need(tc.layout.final_index_layout() == [0] and tc.num_clbits == 1 and
             [(r.name, len(r)) for r in tc.cregs] == [("c", 1)], "layout")
        need(all([tc.find_bit(q).index for q in inst.qubits] == [0] for inst in tc.data)
             and [inst.operation.name for inst in tc.data if inst.clbits] == ["measure"]
             and tc.data[-1].operation.name == "measure", "wire or measurement")
        if i in (0, 1, 2, 3, 10, 11):
            draft._audit_native(tc, {0: "X_0", 1: "X_pi", 2: "single_0", 3: "X_0", 10: "all0", 11: "all1"}[i])
        texts = [qasm3.dumps(o) for o in (qc, tc)]
        for obj in (qc, tc, *(qasm3.loads(s) for s in texts)):
            need(distance(obj, {0: p, 1: 1-p}) <= 1e-9, "ideal probability")
        rows.append(dict(case=name, em_root=root, ideal=str(p), qasm3=texts, depth=[qc.depth(), tc.depth()],
                         sha256=[digest(s.encode()) for s in texts]))
        circuits.append(tc)
    need(rows[0]["qasm3"] == rows[3]["qasm3"] and rows[0]["em_root"] != rows[3]["em_root"], "outside control")
    return circuits, rows


def budget(inclusive_ps: list[int]) -> Data:
    need(len(inclusive_ps) == len(NAMES) and all(type(t) is int and 0 < t <= 400_000_000 for t in inclusive_ps),
         "inclusive duration above 400 us or invalid")
    shots = len(NAMES)*N
    baseline = 2_000_000 + shots*350
    upper = 4_000_000 + shots*400
    serial = 2_000_000 + (sum(inclusive_ps)*N + 999_999)//1_000_000
    need(max(baseline, serial) <= upper <= LIMIT*10**6 < 20_000_000, "QPU bound")
    return dict(inclusive_ps=inclusive_ps, baseline_us=baseline, serial_us=serial, upper_us=upper)


def timing(backend: Any, circuits: list[Any]) -> Data:
    """Ceil serial seconds to ps. Use decimal strings to avoid binary timing drift."""
    def seconds(x: Any, *, virtual: bool = False) -> F:
        need(weab2_live.number(x) and (virtual or x > 0), "invalid duration")
        return F(str(x))

    target = backend.target
    init = seconds(backend.default_rep_delay) + seconds(target["reset"][(0,)].duration)
    durations: list[int] = []
    for tc in circuits:
        total = init
        for inst in tc.data:
            op = inst.operation.name
            if op != "barrier":
                total += seconds(target[op][(0,)].duration, virtual=op == "rz")
        durations.append(math.ceil(total * 10**12))
    return budget(durations)


def prepare(backend: Any) -> tuple[list[Any], list[Data], Data]:
    circuits, rows = compile_rows(backend)
    need(manifest(rows) == MANIFEST, "unregistered QASM")
    return circuits, rows, timing(backend, circuits)


def evaluate(words: list[str]) -> Data:
    need(type(words) is list and all(type(s) is str and len(s) == N and set(s) <= {"0", "1"} for s in words),
         "shot memory")
    return score([{"0": s.count("0"), "1": s.count("1")} for s in words])


def sample(sim: Any, circuits: list[Any]) -> Data:
    result = sim.run(circuits, shots=N, seed_simulator=SEED, memory=True, max_parallel_threads=1).result()
    need(result.success is True and len(result.results) == len(NAMES), "incomplete Aer batch")
    words: list[str] = []
    for i in range(len(NAMES)):
        bits = result.get_memory(i)
        need(len(bits) == N and all(b in ("0", "1") for b in bits), "Aer word")
        text = "".join(bits)
        need(encode(result.get_counts(i)) == encode({b: text.count(b) for b in set(text)}), "Aer counts")
        words.append(text)
    return {"bits": words, "score": evaluate(words)}


def rehearse() -> Data:
    from qiskit_aer import AerSimulator

    registration()
    sw = software()
    backend, pins = device("fake_fez")
    circuits, rows, times = prepare(backend)
    ideal = sample(AerSimulator(method="density_matrix"), circuits)
    noisy = sample(AerSimulator.from_backend(backend, method="density_matrix"), circuits)
    return dict(kind="local", registration=REG, software=sw, manifest=MANIFEST, shots=N, seed=SEED,
                snapshot=pins, circuits=rows, timing=times, qpu_seconds=0, ideal=ideal, fake_fez=noisy)


def replayable(data: Data) -> Data:
    """Everything a seeded rehearsal must reproduce: drop only the CPython patch release (software() pins 3.12)."""
    out = deepcopy(data)
    out["software"].pop("python", None)
    return out


def report(data: Data) -> int:
    local = data.get("kind") == "local"
    if local:
        print("LOCAL", REG, MANIFEST, "QPU s 0", data["timing"])
    else:
        print("HARDWARE CLAIM, ORIGIN UNVERIFIED", data["receipt"], "QPU s", data["return"]["seconds"])
    failed = False
    for key in (("ideal", "fake_fez") if local else ("return",)):
        result = data[key]["score"]
        print(key, result["verdict"], "max count discrepancy", result["max_abs_error"])
        print("case  n0  n1  Wilson_L  Wilson_U  band_slack")
        for r in result["rows"]:
            print(r["case"], r["counts"]["0"], r["counts"]["1"], f"{float(F(r['L'])):.9f}",
                  f"{float(F(r['U'])):.9f}", f"{float(F(result['slack'][r['case']])):.9f}")
        print("lower contrasts", result["lower_contrasts"], "repeat upper", result["repeat_upper"])
        print("all slacks", result["slack"])
        failed |= result["verdict"] != "PASS"
    return int(failed)


EVIDENCE = ROOT / "runs/quantum/2026-12-30_gauge_walk_hw3.json"
LOCAL_SHA = "ae0e51b59410b123289cb80864fece00d463eef392313e5a08d656bf3318e0cc"


def local_pass() -> Data:
    """Require the exact, reviewed local release artifact, never counts supplied by a caller."""
    registration()
    raw = EVIDENCE.read_bytes().replace(b"\r\n", b"\n")
    need(digest(raw) == LOCAL_SHA, "local evidence pin")
    saved = parse(raw)
    need(saved["registration"] == REG and manifest(saved["circuits"]) == MANIFEST, "local plan")
    for model in ("ideal", "fake_fez"):
        result = evaluate(saved[model]["bits"])
        need(encode(saved[model]["score"]) == encode(result) and result["verdict"] == "PASS", "local qualification")
    return saved


def check_source(commit: str) -> None:
    need(bool(prior.COMMIT.fullmatch(commit)) and commit != "0"*40 and hardware._source_commit() == commit,
         "reviewed source")
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k != "QISKIT_IBM_TOKEN"}

    def git(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=ROOT, env=env, check=True, capture_output=True,
                              encoding="utf-8").stdout.strip()

    for path in (REG_FILE, EVIDENCE, Path(__file__).resolve()):
        rel = path.relative_to(ROOT).as_posix()
        need(git("ls-files", "-v", "--", rel) == "H " + rel, "untracked or hidden input")
    need(not git("status", "--porcelain", "--untracked-files=all") and git("rev-parse", "HEAD") == commit,
         "dirty or changed checkout")
    local_pass()
    software()


def account_check(account: Data) -> None:
    spent, limit = account["consumed_s"], account["limit_s"]
    need(set(account) == {"instance_sha256", "consumed_s", "limit_s"} and
         bool(re.fullmatch("[a-f0-9]{64}", account["instance_sha256"])) and
         weab2_live.number(spent) and weab2_live.number(limit) and limit-spent >= 20, "allocation")


def allocation(backend: Any) -> Data:
    client, instance = backend._api_client, backend._instance
    need(isinstance(instance, str) and bool(instance.strip()) and client._instance == instance, "billing instance")
    usage = client.cloud_usage()
    limits = [usage[k] for k in ("usage_limit_seconds", "usage_allocation_seconds") if usage.get(k) is not None]
    left = usage.get("usage_remaining_seconds")
    need(usage.get("usage_limit_reached", False) is False and limits != [] and all(map(weab2_live.number, limits))
         and (left is None or (weab2_live.number(left) and left >= 20)), "exhausted or ambiguous budget")
    account = dict(instance_sha256=digest(instance.encode()), consumed_s=usage["usage_consumed_seconds"],
                   limit_s=min(limits))
    account_check(account)
    return account


def calibration(cal: Data, checked: str) -> None:
    when, stamp = datetime.fromisoformat(checked), datetime.fromisoformat(cal["last_update_date"])
    need(cal["backend_name"] == DEVICE and when.utcoffset() == timedelta(0) and stamp.utcoffset() is not None
         and timedelta(0) <= when-stamp <= timedelta(hours=24), "stale or future calibration")
    props = {e["name"]: e["value"] for e in cal["qubits"][0]}
    need(props.get("operational", 1) == 1 and weab2_live.number(props["readout_error"])
         and props["readout_error"] <= 1, "qubit zero properties")


def plan_for(commit: str, rows: list[Data], times: Data, cal: Data, checked: str, account: Data, sw: Data) -> Data:
    approved = local_pass()
    need(bool(prior.COMMIT.fullmatch(commit)) and commit != "0"*40 and
         bool(re.fullmatch(r"3\.12\.\d+", sw["python"])) and sw == dict(PINS, python=sw["python"]), "release")
    need(encode(rows) == encode(approved["circuits"]) and manifest(rows) == MANIFEST, "compiled plan")
    need(encode(times) == encode(budget(times["inclusive_ps"])), "timing evidence")
    calibration(cal, checked)
    account_check(account)
    return dict(schema="WE-AB-3/hardware/1", registration=REG, manifest=MANIFEST, local=LOCAL_SHA,
                software=sw, commit=commit, device=DEVICE, layout=[0], shots=N, circuits=rows,
                timing=times, calibration=cal, checked_utc=checked, allocation=account, attempt=1,
                primitive="sampler", options=deepcopy(prior.OPTIONS), max_execution_time=LIMIT, private=False)


def check_plan(plan: Data, witness: str) -> None:
    need(digest(encode(plan)) == witness, "intent digest")
    rebuilt = plan_for(plan["commit"], plan["circuits"], plan["timing"], plan["calibration"],
                       plan["checked_utc"], plan["allocation"], plan["software"])
    need(encode(plan) == encode(rebuilt), "intent contents")


def submission(backend: Any, commit: str) -> tuple[Data, list[Any]]:
    old = backend.configuration()
    backend.refresh()
    conf, status = backend.configuration(), backend.status()
    need(conf is not old and backend.is_mock is False and conf.simulator is False and
         backend.name == conf.backend_name == status.backend_name == DEVICE and hardware.heron_r2_plus(backend)
         and status.operational is True and status.status_msg == "active", "unavailable backend")
    for value, required in ((backend.max_circuits, len(NAMES)), (getattr(conf, "max_experiments", None), len(NAMES)),
                            (getattr(conf, "max_shots", None), N)):
        need(value is None or (type(value) is int and value >= required), "batch limit")
    blob = hardware.calibration_blob(backend)
    props = backend.properties(refresh=True)
    need(props is not None and props.is_qubit_operational(0) is True and hardware.calibration_blob(backend) == blob,
         "fault or calibration drift")
    circuits, rows, times = prepare(backend)
    for qc in circuits:
        backend.check_faulty(qc)
    return plan_for(commit, rows, times, parse(blob), datetime.now(UTC).isoformat(), allocation(backend),
                    software()), circuits


def sampler(service: Any, backend: Any) -> Any:
    from qiskit_ibm_runtime.server_side import SamplerV2
    from requests.adapters import HTTPAdapter

    client = service._api_clients[backend._instance]
    need(client is backend._api_client and backend.service is service, "client binding")
    session = client._session
    need(session.base_url.startswith("https://") and bool(session.verify), "verified transport")
    session.mount("https://", HTTPAdapter(max_retries=0))
    session.max_redirects = 0
    need(session.get_adapter(session.base_url).max_retries.total == 0, "transport retries")
    options = dict(deepcopy(prior.OPTIONS), max_execution_time=LIMIT, environment={"private": False})
    sender: Any = SamplerV2(mode=backend, options=options)
    need(sender.mode is None and sender.options.max_execution_time == LIMIT and
         sender.options.environment.private is False, "mode, ceiling or privacy")
    return sender


def input_texts(inputs: Data) -> list[str]:
    from qiskit import qasm3
    from qiskit.primitives.containers.sampler_pub import SamplerPub

    need(inputs["support_qiskit"] is True and type(inputs["version"]) is int and inputs["version"] == 2
         and encode(inputs["options"]) == encode(prior.OPTIONS) and len(inputs["pubs"]) == len(NAMES), "input options")
    texts: list[str] = []
    for item in inputs["pubs"]:
        pub = SamplerPub.coerce(item)
        need(pub.shape == () and pub.shots == N and pub.circuit.num_parameters == 0, "input shape or shots")
        texts.append(qasm3.dumps(pub.circuit))
    return texts


def raw_words(out: Any) -> list[str]:
    need(len(out) == len(NAMES), "return length")
    words: list[str] = []
    for pub in out:
        need(set(pub.data.keys()) == {"c"}, "register")
        bits = pub.data.c
        need(bits.shape == () and bits.num_bits == 1 and bits.num_shots == N, "register shape")
        row = bits.get_bitstrings()
        need(len(row) == N and all(b in ("0", "1") for b in row), "return words")
        text = "".join(row)
        need(encode({b: text.count(b) for b in set(text)}) == encode(bits.get_counts()), "histogram mismatch")
        words.append(text)
    return words


def packet(plan: Data, job: str, witness: str, seconds: Any, bits: list[str]) -> Data:
    check_plan(plan, witness)
    need(bool(prior.JOB.fullmatch(job)), "job ID")
    need(weab2_live.number(seconds) and 0 < seconds <= LIMIT, "usage pending or over ceiling")
    result = dict(job=job, status="DONE", seconds=seconds, backend=DEVICE, primitive="sampler", private=False,
                  instance_sha256=plan["allocation"]["instance_sha256"],
                  native=[r["qasm3"][1] for r in plan["circuits"]], bits=bits, score=evaluate(bits))
    return prior.seal(plan, prior.receipt(plan, job), result)


def verify(data: Data, job: str, witness: str) -> Data:
    """Verify arithmetic and internal identity. Provider origin requires independent corroboration."""
    out = data["return"]
    rebuilt = packet(data["intent"], job, witness, out["seconds"], out["bits"])
    need(encode(data) == encode(rebuilt), "hardware packet mismatch")
    return rebuilt


def collect(job_id: str, witness: str, service: Any = None) -> Data:
    """Recover only the witnessed job. No sampler or submission method in this path."""
    read = weab2_live.read
    plan = read(JOURNAL / "intent.json")
    check_plan(plan, witness)
    need(bool(prior.JOB.fullmatch(job_id)) and read(JOURNAL / "receipt.json") == prior.receipt(plan, job_id),
         "job receipt")
    dest = JOURNAL / "job.json"
    need(not os.path.lexists(dest), "already collected, use --verify")
    check_source(plan["commit"])
    need(plan["software"] == software(), "software changed")
    folder = Path(tempfile.mkdtemp(prefix="read-", dir=JOURNAL))
    with weab2_live.quiet_provider():
        if service is None:
            service = weab2_live.connect(weab2_live.credential(None))
        job = service.job(job_id)
        need(job.job_id() == job_id and job.backend().name == DEVICE and job.private is False and
             job.primitive_id == "sampler" and digest(job.instance.encode()) == plan["allocation"]["instance_sha256"],
             "provider receipt")
        try:
            out = job.result()
            bits = raw_words(out)
            save(folder / "raw.json", {"bits": bits})
        finally:
            state = job.status()
            save(folder / "status.json", {"job": job_id, "state": state})
            seconds = job.usage()
            save(folder / "usage.json", {"seconds": seconds})
        need(state == "DONE", "job not DONE")
        native = input_texts(job.inputs)
        save(folder / "inputs.json", {"native": native})
        need(native == [r["qasm3"][1] for r in plan["circuits"]], "returned input mismatch")
    for previous in JOURNAL.glob("read-*"):
        for key, expected in (("raw", {"bits": bits}), ("inputs", {"native": native})):
            path = previous / f"{key}.json"
            if path.exists():
                need(read(path) == expected, "conflicting reads")
        if (previous / "status.json").exists():
            earlier = read(previous / "status.json")
            need(earlier["job"] == job_id and earlier["state"] in weab2_live.PENDING | {"DONE"}, "conflicting status")
        if (previous / "usage.json").exists():
            charged = read(previous / "usage.json")["seconds"]
            need(charged is None or (weab2_live.number(charged) and charged in (0, seconds)), "conflicting usage")
    data = packet(plan, job_id, witness, seconds, bits)
    save(dest, data)
    return verify(read(dest), job_id, witness)


def reserve(plan: Data) -> str:
    witness = digest(encode(plan))
    check_plan(plan, witness)
    JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    sync_directory(JOURNAL.parent.parent)
    JOURNAL.mkdir(mode=0o700, exist_ok=False)
    sync_directory(JOURNAL.parent)
    save(JOURNAL / "intent.json", plan)
    return witness


def launch(commit: str) -> Data:
    """Single submission site. Never clear a reservation, even on local failure."""
    need(not os.path.lexists(JOURNAL), "prior reservation")
    need(sys.stdin.isatty() and sys.stdout.isatty(), "interactive approval required")
    check_source(commit)
    print("Reviewed release", commit, "registration", REG, "local evidence", LOCAL_SHA)
    print("Confirm independent review, witnessed local PASS, 20 s available, one subjob, overhead <=4 s,")
    print("and independent assurance of <20 s total. Service timeout can lag. Stop if uncertain.")
    need(input("Type REVIEWED WE-AB-3 to preflight: ") == "REVIEWED WE-AB-3", "review absent")
    with weab2_live.quiet_provider():
        service = weab2_live.connect(weab2_live.credential(None))
        backend = service.backend(DEVICE)
        plan, _ = submission(backend, commit)
    witness = reserve(plan)
    print("Witness", JOURNAL / "intent.json", witness, "instance SHA-256", plan["allocation"]["instance_sha256"])
    print(DEVICE, "wire 0, shots", N*len(NAMES), "timing", plan["timing"])
    phrase = "APPROVE WE-AB-3 19s " + witness
    print("Only with Chris's explicit approval and witnessed intent, type", phrase, flush=True)
    need(input() == phrase, "approval absent")
    check_source(commit)
    with weab2_live.quiet_provider():
        from qiskit import qasm3

        current, circuits = submission(backend, commit)
        need(encode(dict(current, checked_utc=plan["checked_utc"])) == encode(plan), "pre-send drift")
        sender = sampler(service, backend)
        check_plan(weab2_live.read(JOURNAL / "intent.json"), witness)
        need([qasm3.dumps(c) for c in circuits] == [r["qasm3"][1] for r in plan["circuits"]], "pre-send QASM")
        calibration(plan["calibration"], datetime.now(UTC).isoformat())
        save(JOURNAL / "attempt.json", {"intent_sha256": witness})
        job = sender.run(circuits, shots=N)
        identity = job.job_id()
        need(isinstance(identity, str) and bool(prior.JOB.fullmatch(identity)), "unknown job ID")
    save(JOURNAL / "receipt.json", prior.receipt(plan, identity))
    print("Witness this job ID immediately", identity, flush=True)
    return collect(identity, witness, service)


class _Parser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        # Never echo an accidentally provided credential.
        self.exit(2, "Invalid arguments. Use --help. Credentials belong only in QISKIT_IBM_TOKEN.\n")


def main() -> int:
    parser = _Parser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--rehearse", type=Path, metavar="NEW_JSON")
    mode.add_argument("--live", metavar="REVIEWED_GIT_SHA")
    mode.add_argument("--collect", action="store_true")
    mode.add_argument("--verify", type=Path, metavar="HARDWARE_JSON")
    parser.add_argument("--job")
    parser.add_argument("--intent")
    args = parser.parse_args()
    try:
        if args.collect or args.verify is not None:
            need(bool(args.job and args.intent), "witnessed job and intent required")
            if args.collect:
                return report(collect(args.job, args.intent))
            return report(verify(weab2_live.read(args.verify), args.job, args.intent))
        need(args.job is None and args.intent is None, "unexpected receipt")
        if args.rehearse is not None:
            need(not os.path.lexists(args.rehearse), "use fresh output")
            local = rehearse()
            save(args.rehearse, local)
            code = report(local)
            need(encode(replayable(local)) == encode(replayable(local_pass())), "seeded replay differs")
            return code
        return report(launch(args.live))
    except Reject as exc:
        print("INVALID/HOLD", exc.code, file=sys.stderr)
    except (Exception, KeyboardInterrupt) as exc:
        print("INVALID/HOLD", type(exc).__name__, file=sys.stderr)
    print("Preserve evidence. Never resubmit. Reconcile any pending return read-only.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
