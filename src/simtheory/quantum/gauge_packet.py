"""WE-AB-1 frozen packet. Offline verification uses no SDK, provider, token or sampler."""

from __future__ import annotations

import math
import re
from collections import Counter
from copy import deepcopy
from fractions import Fraction
from importlib.metadata import version
from pathlib import Path
from typing import Any

from simtheory.quantum import gauge_walk_hw as g
from simtheory.quantum import record as R
from simtheory.quantum.ibm_readonly import digest, encode, need, parse

Data = dict[str, Any]
ROOT = Path(__file__).resolve().parents[3]
REG_FILE = ROOT / "runs/2026-12-26_gauge_walk_hw_REGISTRATION.md"
REG = "7a9226aa12cbef7fc8bbe69fc0a2e35621c6d1cf91e5d731d709147a8237dc41"
MANIFEST = "67b40681ee452afdaf9eddd587fdca05330f450551b1252cd9afc0e6bc32982c"
N = 8192
LIMIT = 20
NAMES = ("X_0", "X_pi", "single_0", "all0", "all1")
HASHES = (
    "d231d7e3c670299172906da34090d6cecf1576b83770aea4fd43c744f40ecdb8",
    "95f61f7fc9b47818297d3b4eb5b80c42be69aa50d801dfdf00fcfbcd6410aabf",
    "4573becc0e35257df6ce426091c1b5b49309258d8d13250cd4555396785a5bc7",
    "0929bbb9cb951acd74d19af54dd98bddd39c5464bfc23eda1752aedf6d22aba2",
    "300f683f65f188d5a0445760a713a45853bf113768418cf269e8af42ece47af1",
)
# Wheel resources, not time-zone-dependent property reprs. No refresh.
SNAPSHOTS = {
    "fake_fez": ["74e356537d86a2d6ca057a954556e5d140f2aeeca6c447a71a5710af6d45093f",
                 "7657d388bba0530c0c3cb7ebbb55d4f66c7cf5d21f81e55b4f97aaaf804b8693"],
    "fake_kingston": ["9947a3cf6902267afae47341b101029945d731b342ca88a1411c9ad11bfe8361",
                      "0ab157926fb5002a58ef1f5a240ffbe1adaf7facbebfb0f184f86d289785efa5"],
    "fake_torino": ["5ee2380a9ac055523b80cde987725216a1b63c1089b6e208bc08db5d2be626f8",
                    "116c5692ad5669219571ce4c13132fdd68394aa543537b5ccf14a6bd2df10b11"],
}
EXPECTED = {"fake_fez": "PPP", "fake_kingston": "PPP", "fake_torino": "FFP"}
PINS = {**g.PREREG["software"], "numpy": "2.3.5"}
OPTIONS = {
    "dynamical_decoupling": {"enable": False},
    "twirling": {"enable_gates": False, "enable_measure": False},
    "execution": {"init_qubits": True, "meas_type": "classified"},
}
JOB = re.compile("[a-z0-9]{20}")
COMMIT = re.compile("[0-9a-f]{40}")
SEED = 2026


def baseline_ms() -> int:
    return 2000 + 350 * N * len(NAMES) // 1000


def registration() -> None:
    # On Windows accept Git's text checkout conversion only.
    body = REG_FILE.read_bytes().replace(b"\r\n", b"\n")
    need(digest(body) == REG, "registration hash")
    need(R.blake(R.canonical(g.PREREG)) == g.DRAFT_HASH and g.PREREG["shots"] == N, "draft settings")
    rows = [[n, h, N] for n, h in zip(NAMES, HASHES, strict=True)]
    need(digest(encode(rows)) == MANIFEST and MANIFEST.encode() in body, "manifest")
    need(all(h.encode() in body for h in HASHES), "unregistered QASM")
    need(LIMIT == 20 and baseline_ms() == 16336 <= LIMIT * 1000, "budget")


def software() -> Data:
    import platform

    found = {k: version(k) for k in PINS}
    need(found == PINS and platform.python_version_tuple()[:2] == ("3", "12"), "software versions")
    return {**found, "python": platform.python_version()}


def compile_batch(device: Any) -> tuple[list[Any], list[str]]:
    """Compile only trusted logical circuits, including both shared diagnostics."""
    from qiskit import QuantumCircuit, qasm3, transpile

    registration()
    circuits, texts = [], []
    for i, name in enumerate(NAMES):
        if i < 3:
            spec = g.PREREG["cases"][i]
            w = g.walk(spec["f"], spec["single"])
            need(g.loop(w.links) == spec["f"], "loop phase")
            qc = g.fringe(w.links, spec["single"])
            a, b, d = g.target(i + 1)
            q = {0: Fraction(a, d), 1: Fraction(b, d)}
        else:
            qc = QuantumCircuit(1, 1)
            if i == 4:
                qc.x(0)
            qc.measure(0, 0)
            q = {i - 3: Fraction(1)}
        tc = transpile(qc, device, initial_layout=[0], optimization_level=0,
                       routing_method="none", seed_transpiler=11)
        g._audit_native(tc, name)
        text = qasm3.dumps(tc)
        need(digest(text.encode()) == HASHES[i], "native QASM " + name)
        need(tc.depth() == (8, 9, 11, 1, 2)[i], "depth")
        for obj in (qc, tc, qasm3.loads(qasm3.dumps(qc)), qasm3.loads(text)):
            need(g.distance(obj, q) <= 1e-9, "ideal " + name)
        circuits.append(tc)
        texts.append(text)
    return circuits, texts


def winner(queues: Data) -> str:
    """Validate the full recorded eligible set, then break ties by name."""
    need(isinstance(queues, dict) and bool(queues), "no eligible backend")
    for name, row in queues.items():
        need(bool(re.fullmatch("ibm_[a-z0-9_]+", name)), "backend name")
        need(isinstance(row, list) and len(row) == 2, "queue")
        rev, pending = row
        need(type(rev) is int and rev >= 2 and type(pending) is int and pending >= 0, "revision/queue")
    return min(queues, key=lambda k: (queues[k][1], k))


def intent(device: str, sw: Data, **details: Any) -> Data:
    return {"schema": "WE-AB-1/CC-1", "registration": REG, "manifest": MANIFEST,
            "names": list(NAMES), "native_sha256": list(HASHES), "shots": N, "wire": 0,
            "planned_ms": baseline_ms(), "device": device, "software": sw, **details}


def local_intent(device: str, sw: Data) -> Data:
    return intent(device, sw, kind="fake", snapshot_sha256=list(SNAPSHOTS[device]), seed=SEED)


def live_intent(sw: Data, queues: Data, calibration: Data, estimate_us: int, account: str) -> Data:
    return intent(winner(queues), sw, kind="hardware", queues=queues, calibration=calibration,
                  instance_sha256=account,
                  calibration_sha256=digest(encode(calibration)), estimate_us=estimate_us,
                  options=deepcopy(OPTIONS), max_execution_time=LIMIT, private=False, attempt=1)


def validate_intent(plan: Data) -> bool:
    registration()
    sw, device = plan["software"], plan["device"]
    py = sw["python"]
    need(bool(re.fullmatch(r"3\.12\.[0-9]+", py)), "python version")
    pins = {**PINS, "python": py}
    local = plan["kind"] == "fake"
    if local:
        need(device in SNAPSHOTS, "unknown snapshot")
        expected = local_intent(device, pins)
    else:
        commit = sw["repo_commit"]
        need(bool(COMMIT.fullmatch(commit)) and commit != "0" * 40, "source")
        cal = plan["calibration"]
        need(cal["backend_name"] == device and bool(cal["last_update_date"])
             and isinstance(cal["qubits"], list) and bool(cal["qubits"]) and bool(cal["qubits"][0])
             and isinstance(cal["gates"], list) and bool(cal["gates"]), "calibration")
        us = plan["estimate_us"]
        need(type(us) is int and baseline_ms() * 1000 <= us <= LIMIT * 1_000_000, "time estimate")
        account = plan["instance_sha256"]
        need(bool(re.fullmatch("[0-9a-f]{64}", account)), "instance")
        expected = live_intent(dict(pins, repo_commit=commit), plan["queues"], cal, us, account)
    need(encode(plan) == encode(expected), "intent differs from registration")
    return local


def receipt(plan: Data, job: str) -> Data:
    return {"intent_sha256": digest(encode(plan)), "job": job}


def result_row(name: str, text: str, bits: str) -> Data:
    return {"name": name, "qasm3": text, "bits": bits, "counts": dict(Counter(bits)), "shots": len(bits)}


def returned(plan: Data, job: str, seconds: float, rows: list[Data]) -> Data:
    return {"job": job, "backend": plan["device"], "status": "DONE", "seconds": seconds,
            "primitive": "aer" if plan["kind"] == "fake" else "sampler", "rows": rows}


def seal(plan: Data, ack: Data, result: Data) -> Data:
    payload = {"intent": plan, "receipt": ack, "return": result}
    return {**payload, "sha256": digest(encode(payload))}


def read(path: Path) -> Data:
    with path.open("rb") as f:
        raw = f.read(8_000_001)
    need(len(raw) <= 8_000_000, "oversized file")
    return parse(raw)


def verify(packet: Data, *, job: str | None = None, witness: str | None = None) -> Data:
    """Use independent receipt pins for hardware. No reliance on supplied scores or QASM execution."""
    plan, ack, result = packet["intent"], packet["receipt"], packet["return"]
    local = validate_intent(plan)
    seconds = result["seconds"]
    identity = ack["job"]
    if local:
        need(job is None and witness is None and identity == "aer-local"
             and type(seconds) is int and seconds == 0, "simulation identity")
    else:
        need(isinstance(job, str) and bool(JOB.fullmatch(job)) and identity == job
             and ack["intent_sha256"] == witness, "external receipt")
        need(type(seconds) in (int, float) and math.isfinite(seconds) and 0 < seconds <= LIMIT, "usage")
    need(encode(ack) == encode(receipt(plan, identity)), "job binding")
    rows = result["rows"]
    need(type(rows) is list and len(rows) == 5, "expected five results")
    for i, row in enumerate(rows):
        text, bits = row["qasm3"], row["bits"]
        need(digest(text.encode()) == HASHES[i], "submitted QASM")
        need(isinstance(bits, str) and len(bits) == N and set(bits) <= {"0", "1"}, "one-bit shots")
        need(encode(row) == encode(result_row(NAMES[i], text, bits)), "row order or histogram")
    expected = seal(plan, ack, returned(plan, identity, seconds, rows))
    need(encode(packet) == encode(expected), "file checksum, job or metadata")
    scores = [g.score(row["counts"], i, g.PREREG) for i, row in enumerate(rows[:3], 1)]
    pattern = "".join("P" if s["pass"] else "F" for s in scores)
    zeros = [row["counts"].get("0", 0) for row in rows]
    return {"device": plan["device"], "kind": plan["kind"], "job": identity, "seconds": seconds,
            "zeros": zeros, "scores": scores, "pattern": pattern, "contrast": R.frac(Fraction(zeros[0] - zeros[1], N)),
            "verdict": "PASS" if pattern == "PPP" else "FAIL"}


def report(score: Data) -> int:
    origin = "LOCAL SIMULATION" if score["kind"] == "fake" else "HARDWARE CLAIM / ORIGIN UNVERIFIED"
    print(f"{score['device']} | {origin} | {score['job']} | QPU s {score['seconds']}")
    for i, (name, zeros) in enumerate(zip(NAMES, score["zeros"], strict=True)):
        line = f"  {name} n0={zeros} n1={N-zeros}"
        if i < 3:
            s = score["scores"][i]
            line += f" T={s['tv']} U={s['upper']} B={s['guarded']} " + ("PASS" if s["pass"] else "FAIL")
        print(line)
    print(f"  contrast={score['contrast']} pattern={score['pattern']} science={score['verdict']}")
    return 0 if score["verdict"] == "PASS" else 1
