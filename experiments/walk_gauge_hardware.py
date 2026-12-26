"""WE-AB-1. Run the CC packet, verify it offline or replay the historical Fez draft."""

from __future__ import annotations

import argparse
import gzip
import json
import math
import os
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

from simtheory.quantum import gauge_packet as p
from simtheory.quantum import gauge_walk_hw as gauge
from simtheory.quantum import hardware as hw
from simtheory.quantum import record as R
from simtheory.quantum.ibm_readonly import Reject, digest, encode, need
from simtheory.quantum.schwinger_hw import sync_directory
from simtheory.quantum.snapshot import preflight_snapshot, write_snapshot


def load(path: str, calibration: str | None = None) -> tuple[list[gauge.Data], bytes]:
    """Accept the project's sorted JSONL writer, rejecting duplicate keys and extra rows."""
    with Path(path).open("rb") as stream:
        data = stream.read(1_000_001)
    if len(data) > 1_000_000:
        raise ValueError("oversized records")
    lines = data.decode("utf-8").splitlines()
    if len(lines) != 3:
        raise ValueError("expected three JSON lines")
    rows = [json.loads(line) for line in lines]
    if lines != [json.dumps(row, sort_keys=True, allow_nan=False) for row in rows]:
        raise ValueError("expected sorted record.dump JSONL without duplicate keys")
    with gzip.open(calibration or R.calibration_path(path), "rb") as stream:
        blob = stream.read(1_000_001)
    if len(blob) > 1_000_000:
        raise ValueError("oversized calibration")
    return rows, blob


def report(rows: list[gauge.Data], blob: bytes) -> int:
    verdict, errors = gauge.accept(rows, blob)
    if errors:
        print("INVALID", *errors, sep="\n")
        return 2
    print("WE-AB-1 DRAFT | fake_fez | Aer local | no hardware verdict")
    for row in rows:
        score, circuit = row["result"], row["circuit"]
        print(circuit["name"], "weights", score["weights"], "raw", row["raw_counts"],
              "depth", circuit["depth"], "TV", score["tv"], "U995", score["upper"],
              "guarded", score["guarded"], "PASS" if score["pass"] else "FAIL")
    ro = rows[0]["readout"]
    print("shared all0", ro["all0"], "all1", ro["all1"])
    n = gauge.PREREG["shots"]
    contrast = Fraction(rows[0]["raw_counts"].get("0", 0) - rows[1]["raw_counts"].get("0", 0), n)
    print("signed contrast", contrast, "proposed QPU seconds", f"{2 + .00035 * 5 * n:.3f}", "used 0")
    print("manifest", rows[0]["backend"]["manifest_blake2b"], "tip", rows[-1]["record_hash"])
    print("audit OK | local verdict", verdict)
    return 0 if verdict == "PASS" else 1


def write_new(path: Path, obj: dict) -> None:
    raw = encode(obj)
    with path.open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    sync_directory(path.parent)
    need(path.read_bytes() == raw, "disk readback")


def rehearse_one(name: str, path: Path) -> dict:
    """One local, seeded batch. This branch cannot construct a Runtime service."""
    from qiskit_aer import AerSimulator
    from qiskit_ibm_runtime.fake_provider import FakeFez, FakeKingston, FakeTorino

    sw = p.software()
    backend = {"fake_fez": FakeFez, "fake_kingston": FakeKingston, "fake_torino": FakeTorino}[name]()
    need(backend.name == name, "snapshot identity")
    pins = [digest((Path(backend.dirname) / f).read_bytes())
            for f in (backend.conf_filename, backend.props_filename)]
    need(pins == p.SNAPSHOTS[name], "snapshot bytes")
    plan = p.local_intent(name, sw)
    need(p.validate_intent(plan), "expected simulation")
    circuits, texts = p.compile_batch(backend)
    sim = AerSimulator.from_backend(backend, seed_simulator=p.SEED, max_parallel_threads=1)
    data = sim.run(circuits, shots=p.N, memory=True).result()
    need(data.success and len(data.results) == 5, "Aer results")
    rows = []
    for i, label in enumerate(p.NAMES):
        row = p.result_row(label, texts[i], "".join(data.get_memory(i)))
        need(encode(row["counts"]) == encode(data.get_counts(i)), "Aer histogram")
        rows.append(row)
    job = "aer-local"
    packet = p.seal(plan, p.receipt(plan, job), p.returned(plan, job, 0, rows))
    write_new(path, packet)
    return p.verify(p.read(path))


def dry_run(folder: Path) -> int:
    p.registration()
    folder.mkdir(parents=True, exist_ok=False)
    print("WE-AB-1 | LOCAL ONLY | registration", p.REG)
    print("manifest", p.MANIFEST)
    print("wire=0 seed_transpiler=11 seed_simulator=2026 shots=5x8192 planned=16.336s limit=20s used=0s")
    match = True
    for device, expected in p.EXPECTED.items():
        score = rehearse_one(device, folder / (device + ".json"))
        p.report(score)
        match &= score["pattern"] == expected
    print("rehearsal predictions", "MATCH" if match else "MISMATCH", "| no hardware verdict")
    return 0 if match else 1


# Only --submit can reach the one send below. --collect fetches a witnessed ID.
# Keep the reservation independent of checkout, working directory and output name.
JOURNAL = Path.home() / ".simtheory" / "WE-AB-1"


def checked_source(commit: str) -> None:
    p.registration()
    need(bool(p.COMMIT.fullmatch(commit)) and hw._source_commit() == commit, "reviewed source required")
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}

    def git(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=p.ROOT, env=env, check=True, capture_output=True,
                              encoding="utf-8").stdout

    files = [Path(__file__).resolve(), Path(p.__file__).resolve(), p.REG_FILE, Path(gauge.__file__).resolve()]
    for file in files:
        rel = file.relative_to(p.ROOT).as_posix()
        need(git("ls-files", "-v", "--", rel).strip() == "H " + rel, "packet not tracked")
    need(not git("status", "--porcelain", "--untracked-files=all"), "dirty checkout")
    need(git("rev-parse", "HEAD").strip() == commit, "commit changed")


def connect():
    from qiskit_ibm_runtime import QiskitRuntimeService

    token = os.environ.get("QISKIT_IBM_TOKEN")
    need(bool(token and token.strip()), "QISKIT_IBM_TOKEN required")
    return QiskitRuntimeService(channel="ibm_quantum_platform", token=token)


def select(service):
    devices, queues = {}, {}
    for backend in service.backends(operational=True, simulator=False):
        proc = backend.processor_type or {}
        if proc.get("family") != "Heron":
            continue
        rev = str(proc["revision"])
        need(rev.isdecimal(), "ambiguous Heron revision")
        if int(rev) < 2:
            continue
        name = backend.name
        # The pinned SDK's status() silently maps missing or negative queues to zero.
        api = backend._api_client._api.backend(name)
        status = api.session.get(api.get_url("status"), headers=api._HEADER_JSON_ACCEPT).json()
        need(name not in devices and status["state"] is True and backend.configuration().simulator is False,
             "ambiguous device availability")
        queues[name] = [int(rev), status["length_queue"]]
        devices[name] = backend
    return devices[p.winner(queues)], queues


def allocation(backend) -> str:
    """Check the instance bound to the winning backend. Never log its raw ID."""
    client = backend._api_client
    need(bool(backend._instance) and client._instance == backend._instance, "billing instance")
    usage = client.cloud_usage()
    need(not usage.get("usage_limit_reached"), "allocation exhausted")
    spent = usage["usage_consumed_seconds"]
    limits = [usage[k] for k in ("usage_limit_seconds", "usage_allocation_seconds") if usage.get(k) is not None]
    need(bool(limits) and all(type(x) in (int, float) and math.isfinite(x) and x >= 0 for x in [spent, *limits])
         and min(limits) - spent >= p.LIMIT, "insufficient or ambiguous allocation")
    return digest(backend._instance.encode())


def estimate_us(backend, circuits) -> int:
    """Conservative maximum of IBM's one-subjob shortcut and wire-0 serial duration."""
    target = backend.target
    delay = backend.default_rep_delay
    reset = target["reset"][0,].duration
    need(delay > 0 and reset >= 0 and len(circuits) == 5, "timing")
    lengths = []
    for circuit in circuits:
        durations = [target[op.operation.name][0,].duration for op in circuit.data if op.operation.name != "barrier"]
        need(all(d >= 0 for d in durations), "duration")
        lengths.append(delay + reset + sum(durations))
    us = max(p.baseline_ms() * 1000, math.ceil(1e6 * (2 + p.N * sum(lengths))))
    need(us <= p.LIMIT * 1_000_000, "over budget")
    return us


def sampler(service, device):
    # 0.52.1 top-level SamplerV2 is the executor variant. The pinned
    # server-side version retains the five input PUBs for recovery.
    from qiskit_ibm_runtime.server_side import SamplerV2
    from requests.adapters import HTTPAdapter

    client = service._api_clients[device._instance]
    need(client is device._api_client, "Runtime client mismatch")
    session = client._session
    need(session.base_url.startswith("https://"), "Runtime transport")
    session.mount("https://", HTTPAdapter(max_retries=0))
    session.max_redirects = 0
    need(session.get_adapter(session.base_url).max_retries.total == 0, "transport retries")
    opts = dict(p.OPTIONS, max_execution_time=p.LIMIT, environment={"private": False})
    sender = SamplerV2(mode=device, options=opts)
    need(sender.mode is None and sender.options.max_execution_time == 20, "job mode or time limit")
    return sender


def submit_once(plan, circuits, sender, approve):
    """A reserved directory, even empty or left by a crash, blocks every later send."""
    from qiskit import qasm3

    need(not p.validate_intent(plan), "hardware intent required")
    JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    sync_directory(JOURNAL.parent.parent)
    JOURNAL.mkdir(exist_ok=False)
    sync_directory(JOURNAL.parent)
    write_new(JOURNAL / "intent.json", plan)
    witness = digest(encode(plan))
    print("Witness and archive intent.json before authorizing", witness, flush=True)
    print("Billing instance SHA-256", plan["instance_sha256"])
    print("Selected", plan["device"], "queues", plan["queues"], "estimate us", plan["estimate_us"], flush=True)
    approve(witness)
    need(encode(p.read(JOURNAL / "intent.json")) == encode(plan), "intent changed")
    need([digest(qasm3.dumps(c).encode()) for c in circuits] == list(p.HASHES), "pre-send QASM")
    job = sender.run(circuits, shots=p.N)
    identity = job.job_id()
    need(bool(p.JOB.fullmatch(identity)), "unknown job ID, reconcile")
    write_new(JOURNAL / "receipt.json", p.receipt(plan, identity))
    print("Archive this job ID with the witness now", identity, flush=True)
    return identity, witness


def input_texts(inputs):
    from qiskit import qasm3
    from qiskit.primitives.containers.sampler_pub import SamplerPub

    need(inputs["support_qiskit"] is True and inputs["version"] == 2 and
         encode(inputs["options"]) == encode(p.OPTIONS), "Runtime input options")
    need(len(inputs["pubs"]) == 5, "input PUB count")
    texts = []
    for i, pub in enumerate(inputs["pubs"]):
        item = SamplerPub.coerce(pub)
        need(item.shape == () and item.shots == p.N and item.circuit.num_parameters == 0, "input PUB")
        text = qasm3.dumps(item.circuit)
        need(digest(text.encode()) == p.HASHES[i], "returned circuit mismatch")
        texts.append(text)
    return texts


def extract(out, texts):
    need(len(out) == 5, "partial or excess return")
    rows = []
    for pub, text, name in zip(out, texts, p.NAMES, strict=True):
        need(set(pub.data.keys()) == {"c"}, "registers")
        bits = pub.data.c
        need(bits.shape == () and bits.num_bits == 1 and bits.num_shots == p.N, "shot shape")
        row = p.result_row(name, text, "".join(bits.get_bitstrings()))
        need(encode(row["counts"]) == encode(bits.get_counts()), "inconsistent register")
        rows.append(row)
    return rows


def collect(identity: str, witness: str, service=None) -> int:
    """Retrieval only. Persist the SDK return before any science or structural decision on it."""
    from qiskit_ibm_runtime.json import RuntimeEncoder

    plan = p.read(JOURNAL / "intent.json")
    ack = p.read(JOURNAL / "receipt.json")
    need(not p.validate_intent(plan) and bool(p.JOB.fullmatch(identity)) and digest(encode(plan)) == witness
         and encode(ack) == encode(p.receipt(plan, identity)), "unknown or conflicting receipt")
    checked_source(plan["software"]["repo_commit"])
    need(p.software() == {k: v for k, v in plan["software"].items() if k != "repo_commit"}, "software drift")
    dest = JOURNAL / "job.json"
    need(not os.path.lexists(dest), "already collected, use --verify")
    if service is None:
        service = connect()
    job = service.job(identity)
    need(job.job_id() == identity and job.backend().name == plan["device"]
         and job.primitive_id == "sampler" and digest(job.instance.encode()) == plan["instance_sha256"],
         "provider identity")
    # Keep each retrieval separately, including pending usage and partial returns.
    retrieval = Path(tempfile.mkdtemp(prefix="read-", dir=JOURNAL))
    try:
        out = job.result()
        write_new(retrieval / "raw.json", json.loads(json.dumps(out, cls=RuntimeEncoder)))
    finally:
        state = job.status()
        write_new(retrieval / "status.json", {"job": identity, "state": state})
        seconds = job.usage()
        write_new(retrieval / "usage.json", {"seconds": seconds})
    need(state == "DONE", "provider status")
    need(type(seconds) in (int, float) and math.isfinite(seconds) and seconds > 0, "usage pending")
    texts = input_texts(job.inputs)
    rows = extract(out, texts)
    packet = p.seal(plan, ack, p.returned(plan, identity, seconds, rows))
    write_new(dest, packet)
    print("Saved", dest)
    return p.report(p.verify(p.read(dest), job=identity, witness=witness))


def launch(commit: str) -> int:
    """Future operator action only. No saved accounts, command-line secrets or unattended launch."""
    need(sys.stdin.isatty() and sys.stdout.isatty(), "interactive approval required")
    need(not os.path.lexists(JOURNAL), "prior intent, never resubmit")
    checked_source(commit)
    sw = dict(p.software(), repo_commit=commit)
    print("Reviewed commit", commit, "registration", p.REG, "manifest", p.MANIFEST)
    need(input("After independent review, published freeze and 20 s available, type REVIEWED WE-AB-1: ")
         == "REVIEWED WE-AB-1", "review or allocation not confirmed")
    service = connect()
    backend, queues = select(service)
    account = allocation(backend)
    need(backend.properties().is_qubit_operational(0) is True, "wire unavailable")
    circuits, _ = p.compile_batch(backend)
    for circuit in circuits:
        backend.check_faulty(circuit)
    calibration = p.parse(hw.calibration_blob(backend))
    plan = p.live_intent(sw, queues, calibration, estimate_us(backend, circuits), account)
    sender = sampler(service, backend)

    def approve(witness):
        phrase = "APPROVE WE-AB-1 20s " + witness
        print("One live job. The timer can lag. Stop if an absolute ceiling is required.")
        print("Chris, after external witness confirms this intent, type", phrase)
        need(input().strip() == phrase, "approval absent")
        checked_source(commit)
        need(allocation(backend) == account, "billing instance changed")

    identity, witness = submit_once(plan, circuits, sender, approve)
    return collect(identity, witness, service)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--backend", choices=["fake_fez"], help="local Aer on the pinned Fez snapshot")
    action.add_argument("--check", metavar="JSONL", help="rebuild circuits and scores without sampling")
    action.add_argument("--dry-run", metavar="NEW_DIR", help="all three local snapshots, no cloud")
    action.add_argument("--verify", metavar="FILE", help="offline CC packet audit")
    action.add_argument("--submit", metavar="REVIEWED_COMMIT", help="LIVE, interactive, one attempt only")
    action.add_argument("--collect", action="store_true", help="retrieve only the witnessed ID")
    parser.add_argument("--job", help="independently recorded hardware job ID")
    parser.add_argument("--intent", help="independently recorded intent SHA-256")
    parser.add_argument("--out", metavar="NEW_JSONL", help="required with --backend")
    parser.add_argument("--calibration", metavar="GZ", help="audit with an explicit copy of the pinned sidecar")
    args = parser.parse_args(argv)
    if args.collect and not (args.job and args.intent):
        parser.error("--collect needs both --job and --intent")
    if args.verify is None and not args.collect and (args.job is not None or args.intent is not None):
        parser.error("receipt pins require --verify or --collect")
    if args.dry_run is not None or args.verify is not None or args.submit is not None or args.collect:
        if args.out is not None or args.calibration is not None:
            parser.error("CC modes do not take draft options")
        try:
            if args.submit is not None:
                return launch(args.submit)
            if args.collect:
                return collect(args.job, args.intent)
            if args.dry_run is not None:
                return dry_run(Path(args.dry_run))
            return p.report(p.verify(p.read(Path(args.verify)), job=args.job, witness=args.intent))
        except Reject as exc:
            print("INVALID", exc.code, file=sys.stderr)
        except (Exception, SystemExit) as exc:
            print("INVALID", type(exc).__name__, file=sys.stderr)
        if args.submit is not None or args.collect:
            print("HOLD. Preserve the journal and reconcile provider history. Never resubmit.", file=sys.stderr)
        return 2
    if args.backend is not None:
        if not isinstance(args.out, str) or not args.out or args.calibration is not None:
            parser.error("rehearsal requires --out and uses the local snapshot calibration")
        preflight_snapshot(args.out)
    elif args.out is not None:
        parser.error("--check is read-only")
    try:
        if args.out is not None:
            rows, blob = gauge.rehearse()
            write_snapshot(args.out, rows, blob)
            saved, side = load(args.out)
            if side != blob or R.canonical(saved) != R.canonical(rows):
                raise ValueError("readback differs from the sampled batch")
            return report(saved, side)
        return report(*load(args.check, args.calibration))
    except (Exception, SystemExit) as exc:
        print(f"INVALID {type(exc).__name__}: {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
