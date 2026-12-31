"""WE-AB-4 Fez screen and one-shot CE calibration.

--fake-fez and --live retain BC's read-only semantics.
--calibration is an offline preview. Only --calibration --submit REVIEW SHA
can send anything. --calibration --collect JOB SHA only reads. See the CE
run note for the review, journal and recovery protocol. Never sends hw4.
"""

from __future__ import annotations

import json
import logging
import math
import os
import re
import sys
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from dataclasses import asdict, dataclass, replace
from datetime import UTC, datetime, timedelta
from fractions import Fraction
from pathlib import Path
from typing import Any

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from simtheory.quantum import gauge_walk_hw4 as hw
from simtheory.quantum.gauge_packet import JOB, OPTIONS
from simtheory.quantum.ibm_readonly import digest, encode, parse
from simtheory.quantum.schwinger_hw import sync_directory

DEVICE = "ibm_fez"
PS = 10**12
EXECUTIONS = hw.N * len(hw.NAMES)


class Hold(Exception):
    """Only locally constructed diagnostics may reach the terminal."""


@dataclass(frozen=True)
class Estimate:
    """All times in integer picoseconds. No rounded display value votes."""

    longest: int
    serial: int
    quick: int
    worst4: int
    plan: int
    calibration: str = ""

    @property
    def passes(self) -> bool:
        return (max(self.serial, self.quick) <= 15 * PS
                and self.worst4 <= self.plan <= hw.LIMIT * PS < 20 * PS)


def estimate(inclusive_ps: list[int]) -> Estimate:
    budget = hw.budget(inclusive_ps)  # count, integer type, (0,400 us] per row
    longest = max(inclusive_ps)
    # AA uses the unrounded total, not the packet's whole-us upper bound.
    return Estimate(longest, 2 * PS + hw.N * sum(inclusive_ps),
                    budget["baseline_us"] * 10**6, 4 * PS + EXECUTIONS * longest,
                    budget["upper_us"] * 10**6)


def live_backend() -> Any:
    from qiskit_ibm_runtime import QiskitRuntimeService

    token = os.environ.get("QISKIT_IBM_TOKEN")
    service = (QiskitRuntimeService(channel="ibm_quantum_platform", token=token, verify=True)
               if token else QiskitRuntimeService(verify=True))
    backend = service.backend(DEVICE)
    if backend.name != DEVICE or backend.is_mock is not False:
        raise Hold("wrong or mock backend")
    old = backend.configuration()
    backend.refresh()  # IBMBackend refreshes configuration, properties AND target.
    conf = backend.configuration()
    if conf is old or conf.backend_name != DEVICE or conf.simulator is not False:
        raise Hold("unrefreshed or simulated backend")
    for limit, minimum in ((backend.max_circuits, len(hw.NAMES)),
                           (getattr(conf, "max_experiments", None), len(hw.NAMES)),
                           (getattr(conf, "max_shots", None), hw.N)):
        if limit is not None and (type(limit) is not int or limit < minimum):
            raise Hold("backend batch limit")
    return backend


def check_backend(backend: Any, live: bool) -> Any:
    expected = DEVICE if live else "fake_fez"
    status = backend.status()
    if (backend.name != expected or status.backend_name != expected
            or status.operational is not True or status.status_msg != "active"):
        raise Hold("wrong or inactive backend")
    props = backend.properties()
    if props is None or backend.target is None:
        raise Hold("missing properties or target")
    if live:
        stamp = props.last_update_date
        if (props.backend_name != DEVICE or not isinstance(stamp, datetime)
                or stamp.utcoffset() is None or stamp > datetime.now(UTC)):
            raise Hold("invalid calibration identity or date")
    if any(props.is_qubit_operational(q) is not True for q in hw.LAYOUT):
        raise Hold("faulty layout qubit")
    return props


def compile_frozen(backend: Any, props: Any, rows: list[hw.Data]) -> list[Any]:
    """Apply the ZD recipe to the actual target. hw.compile_rows is fake-only."""
    from qiskit import qasm3, transpile

    circuits: list[Any] = []
    faults = {(g.gate, tuple(g.qubits)) for g in props.faulty_gates()}
    used = {("reset", (q,)) for q in hw.LAYOUT}
    for i, (name, row) in enumerate(zip(hw.NAMES, rows, strict=True)):
        qc, counts, root = hw.build(i)
        if (name, counts, root, qasm3.dumps(qc)) != (row["case"], row["ideal"], row["em_root"], row["qasm3"][0]):
            raise Hold(f"logical drift {name}")
        try:
            tc = transpile(qc, backend, initial_layout=list(hw.LAYOUT), optimization_level=0,
                           routing_method="none", seed_transpiler=11)
            if tc.layout is None or tc.layout.final_index_layout() != list(hw.LAYOUT):
                raise Hold(f"layout drift {name}")
            if qasm3.dumps(tc) != row["qasm3"][1]:
                raise Hold(f"native QASM drift {name}")
            for native, obj in enumerate((qc, tc)):
                hw.audit(obj, i, counts, bool(native))
                hw.audit(qasm3.loads(row["qasm3"][native]), i, counts, bool(native))
            backend.check_faulty(tc)
        except Hold:
            raise
        except Exception:
            raise Hold(f"transpilation, wiring or device fault {name}") from None
        for inst in tc.data:
            if inst.operation.name != "barrier":
                used.add((inst.operation.name, tuple(tc.find_bit(q).index for q in inst.qubits)))
        circuits.append(tc)
    if faults & used or any(not backend.target.instruction_supported(op, qs) for op, qs in used):
        raise Hold("faulty or unsupported instruction")
    return circuits


@dataclass(frozen=True)
class Checked:
    result: Estimate
    backend: Any
    circuits: list[Any]
    snapshot: str


def checked(live: bool) -> Checked:
    stage = "ZD software pins or optional SDK missing"
    try:
        hw.software()
        stage = "invalid frozen registration, manifest or scores"
        packet = hw.frozen()
        if any(trial["score"]["verdict"] != "PASS" for trial in packet["trials"].values()):
            raise Hold("frozen gate failure")
        stage = "Fez access or refresh failed" if live else "FakeFez snapshot unavailable"
        backend = live_backend() if live else hw.device("fake_fez")[0]
        stage = "invalid backend status, properties or target"
        props = check_backend(backend, live)
        stage = "circuit or layout drift"
        circuits = compile_frozen(backend, props, packet["targets"]["fake_fez"]["circuits"])
        stage = "missing or invalid duration, shot >400us or budget failure"
        result = estimate(hw.timing(backend, circuits)["inclusive_ps"])
        if live:
            # A failed refresh can leave old properties cached. Require a
            # successful second read of the same calibration after timing.
            stage = "calibration snapshot unavailable or changed during preflight"
            fresh = backend.properties(refresh=True)
            if fresh is None or fresh.to_dict() != props.to_dict():
                raise Hold(stage)
            result = replace(result, calibration=props.last_update_date.astimezone(UTC).isoformat())
        snapshot = digest(json.dumps(props.to_dict(), sort_keys=True, default=str,
                                     allow_nan=False).encode()) if live else ""
        return Checked(result, backend, circuits, snapshot)
    except Hold:
        raise
    except (Exception, SystemExit):
        # SDK errors can include account details. Never echo an exception.
        raise Hold(stage) from None


def screen(live: bool) -> Estimate:
    return checked(live).result


def seconds(ps: int) -> str:
    return f"{ps // PS}.{ps % PS:012d}".rstrip("0").rstrip(".") + "s"


# CE never infers a subjob count or a billing resolution from an SDK default.
CE_REG = "45b524194c1c7bb5d6c9d2f3fd487cbc9a4a31641dc5ff9381178d71983ef3ef"
CE_FILE = hw.ROOT / "runs/2026-12-30_hw4_ce_REGISTRATION.md"
JOURNAL = Path.home() / ".simtheory" / "hw4-ce"
HEX = re.compile("[0-9a-f]{64}")
BELL_FIXED = 2 * PS - 100 * 350_000_000
N_PUBS = len(hw.NAMES)


def require(ok: bool, message: str) -> None:
    if not ok:
        raise Hold(message)


def natural(value: Any) -> bool:
    return type(value) is int and value >= 0


def number(value: Any) -> Fraction:
    require(type(value) in (int, float) and math.isfinite(value) and value >= 0, "invalid usage")
    return Fraction(str(value))


def payload(result: Estimate) -> int:
    """One shot per PUB, excluding fixed overhead."""
    return (max(result.serial, result.quick) - 2 * PS + hw.N - 1) // hw.N


def timing_vote(result: Estimate, charge: int, review: hw.Data) -> tuple[bool, int]:
    """Conditional timing screen only. No subtraction from the measured charge."""
    extra, drift = review["meter_ps"], review["drift_ps"]
    require(natural(extra) and natural(drift) and natural(charge) and charge > 0,
            "unknown precision, transfer or usage")
    require(type(review["full_subjobs"]) is int and review["full_subjobs"] == 1,
            "full partition unverified")
    overhead = max(2 * PS, charge + extra + drift)
    total = max(result.quick, result.serial) - 2 * PS + overhead
    return (result.passes and charge <= 2 * PS and overhead <= 4 * PS and total <= 15 * PS), total


def allocation(backend: Any, reserve: int) -> str:
    """Fail closed on missing, ambiguous or insufficient Open Plan capacity."""
    service = backend.service
    instance = backend._instance
    require(isinstance(instance, str) and bool(instance.strip())
            and instance == backend._api_client._instance == service.active_instance()
            and service._api_clients[instance] is backend._api_client
            and [v["plan"] for v in service.instances() if v["crn"] == instance] == ["open"],
            "Open instance unverified")
    usage = backend._api_client.cloud_usage()
    require(usage.get("usage_limit_reached", False) is False, "account limit")
    available: list[Fraction] = []
    for unit, factor in (("seconds", 1), ("ru", 60)):
        consumed = usage.get("usage_consumed_" + unit)
        limits = [usage.get("usage_" + k + "_" + unit) for k in ("limit", "allocation")]
        remaining = usage.get("usage_remaining_" + unit)
        if remaining is not None:
            available.append(number(remaining) * factor)
        for cap in limits:
            if cap is not None:
                available.append((number(cap) - number(consumed)) * factor)
    require(bool(available) and min(available) >= reserve, "account reserve")
    return digest(instance.encode())


def source_id() -> str:
    """Bind all project Python sources used in the reviewed checkout."""
    root = hw.ROOT / "src" / "simtheory"
    files = {p.relative_to(root).as_posix(): digest(p.read_bytes()) for p in root.rglob("*.py")}
    return digest(encode([digest(Path(__file__).read_bytes()), files]))


def plan_id(check: Checked, reserve: int) -> str:
    backend, result = check.backend, check.result
    proc = backend.processor_type
    require(proc.get("family") == "Heron" and str(proc.get("revision")) in {"2", "2.0"},
            "Heron r2 required")
    age = datetime.now(UTC) - datetime.fromisoformat(result.calibration)
    require(timedelta(0) <= age <= timedelta(hours=24), "stale calibration")
    require(result.passes and BELL_FIXED + payload(result) <= 2 * PS, "probe or AA forecast")
    return digest(encode(dict(registration=CE_REG, manifest=hw.MANIFEST["fake_fez"],
                              packet=hw.LOCAL_SHA, device=DEVICE, instance=allocation(backend, reserve),
                              source=source_id(), software=hw.software(),
                              sampler=OPTIONS, shots=1, limit=2, delay=backend.default_rep_delay,
                              calibration=check.snapshot, timing=asdict(result))))


def review_for(raw: bytes, witness: str, plan: str, result: Estimate) -> hw.Data:
    require(digest(raw) == witness, "review digest")
    r = parse(raw)
    require(set(r) == {"plan", "evidence", "probe_subjobs", "probe_overhead_ps", "full_subjobs",
                       "meter_ps", "drift_ps", "project_s", "physical_ok", "witnessed", "approved"}
            and r["plan"] == plan and HEX.fullmatch(r["evidence"]) is not None and r["evidence"] != "0"*64
            and r["approved"] is True and r["witnessed"] is True and r["physical_ok"] is True
            and natural(r["project_s"]) and r["project_s"] >= 22, "unreviewed plan or budget")
    h = r["probe_overhead_ps"]
    require(natural(r["probe_subjobs"]) and r["probe_subjobs"] == 1 and natural(h)
            and 0 < h and max(BELL_FIXED, h) + payload(result) <= 2 * PS, "probe partition or overhead")
    for k in ("full_subjobs", "meter_ps", "drift_ps"):
        require(r[k] is None or natural(r[k]), "invalid full-job evidence")
    return r


def sender_for(backend: Any, witness: str) -> Any:
    """Pinned server-side primitive. No session, transport replay or redirect."""
    from qiskit_ibm_runtime.server_side import SamplerV2
    from requests.adapters import HTTPAdapter

    session = backend._api_client._session
    require(session.verify is True and session.base_url.startswith("https://"), "transport")
    session.mount("https://", HTTPAdapter(max_retries=0))
    session.max_redirects = 0
    require(session.get_adapter(session.base_url).max_retries.total == 0, "transport retries")
    tags = ["ce-" + witness]
    options = dict(deepcopy(OPTIONS), max_execution_time=2, environment={"private": False, "job_tags": tags})
    sender: Any = SamplerV2(mode=backend, options=options)
    require(sender.mode is None and sender._backend is backend and sender._service is backend.service
            and sender.options.max_execution_time == 2 and sender.options.environment.job_tags == tags
            and sender.options.environment.private is False, "unexpected primitive options")
    return sender


def submit_probe(check: Checked, path: Path, witness: str) -> str:
    raw = path.read_bytes()
    plan = plan_id(check, 22)
    review = review_for(raw, witness, plan, check.result)
    evidence = path.with_name(path.name + ".evidence").read_bytes()
    require(bool(evidence.strip()) and digest(evidence) == review["evidence"], "evidence digest")
    require(len(check.circuits) == N_PUBS, "wrong payload")
    sender = sender_for(check.backend, witness)
    require(not os.path.lexists(JOURNAL), "attempt exists, reconcile only")
    JOURNAL.mkdir(mode=0o700, parents=True, exist_ok=False)
    sync_directory(JOURNAL.parent)
    intent = dict(review=raw.decode("utf8"), witness=witness, plan=plan)
    hw.save(JOURNAL / "intent.json", intent)
    try:
        job = sender.run(check.circuits, shots=1)
        job_id = job.job_id()
        require(JOB.fullmatch(job_id) is not None, "missing job ID")
    except (Exception, SystemExit, KeyboardInterrupt):
        raise Hold("send or receipt uncertain, reconcile only, never retry") from None
    try:
        hw.save(JOURNAL / "receipt.json", dict(job=job_id, intent=digest(encode(intent))))
    except (Exception, SystemExit, KeyboardInterrupt):
        raise Hold(f"receipt failed job={job_id}, reconcile only, never retry") from None
    return f"SUBMITTED probe job={job_id} review={witness} usage=pending launch=HOLD"


def final_usage(job: Any) -> int:
    require(job.status() == "DONE", "job incomplete or failed")
    info = job.metrics()["usage"]
    require(info.get("status") == "complete", "usage incomplete")
    charge = number(info["qpu_charge_time_seconds"])
    require(charge > 0 and charge == number(job.usage()), "usage pending or conflicting")
    return math.ceil(charge * PS)


def check_pub(item: Any, tc: Any) -> None:
    from qiskit import qasm3
    from qiskit.primitives.containers.sampler_pub import SamplerPub

    pub = SamplerPub.coerce(item)
    require(pub.shape == () and type(pub.shots) is int and pub.shots == 1 and pub.circuit.num_parameters == 0
            and qasm3.dumps(pub.circuit) == qasm3.dumps(tc), "input drift")


def check_samples(inputs: hw.Data, out: Any, circuits: list[Any]) -> None:
    require(inputs["support_qiskit"] is True and type(inputs["version"]) is int and inputs["version"] == 2
            and encode(inputs["options"]) == encode(OPTIONS)
            and len(out) == len(inputs["pubs"]) == len(circuits) == N_PUBS, "input or result mismatch")
    spans = out.metadata["execution"]["execution_spans"]
    require(len(spans) == 1 and spans[0].pub_idxs == list(range(N_PUBS)) and spans[0].size == N_PUBS,
            "split or incomplete span")
    for i, (item, tc, record) in enumerate(zip(inputs["pubs"], circuits, out, strict=True)):
        check_pub(item, tc)
        bits = record.data.c
        words = bits.get_bitstrings()
        require(set(record.data.keys()) == {"c"} and bits.shape == () and bits.num_bits == 3 and bits.num_shots == 1
                and spans[0].mask(i).tolist() == [True] and len(words) == 1
                and re.fullmatch("[01]{3}", words[0]) is not None, "sample mismatch")


def collect_probe(check: Checked, job_id: str, witness: str) -> tuple[str, int]:
    intent = parse((JOURNAL / "intent.json").read_bytes())
    receipt = parse((JOURNAL / "receipt.json").read_bytes())
    require(receipt == dict(job=job_id, intent=digest(encode(intent))) and intent["witness"] == witness,
            "receipt mismatch")
    backend = check.backend
    job = backend.service.job(job_id)
    require(job.job_id() == job_id and job.tags == ["ce-" + witness]
            and job.instance == backend._instance and job.backend().name == DEVICE
            and job.primitive_id == "sampler" and job.private is False, "provider identity")
    charge = final_usage(job)
    label = f"probe job={job_id} charge={seconds(charge)}"
    try:
        plan = plan_id(check, 20)
        require(intent["plan"] == plan, "plan changed")
        r = review_for(intent["review"].encode("utf8"), witness, plan, check.result)
        check_samples(job.inputs, job.result(), check.circuits)
        ok, total = timing_vote(check.result, charge, r)
    except Hold as exc:
        raise Hold(f"{label} {exc}") from None
    except (Exception, SystemExit):
        raise Hold(f"{label} incomplete evidence") from None
    vote = "GO" if ok else "HOLD"
    return (f"{vote} hw4 timing only {label} projected={seconds(total)} launch=HOLD", int(not ok))


def calibration(args: list[str]) -> tuple[str, int]:
    preview = args in ([], ["--live"])
    submit = len(args) == 3 and args[0] == "--submit"
    collect = len(args) == 3 and args[0] == "--collect" and JOB.fullmatch(args[1]) is not None
    require(preview or ((submit or collect) and HEX.fullmatch(args[2]) is not None),
            "choose --calibration [--live | --submit REVIEW SHA | --collect JOB SHA]")
    require(digest(CE_FILE.read_bytes().replace(b"\r\n", b"\n")) == CE_REG, "CE registration drift")
    if submit:
        require(not os.path.lexists(JOURNAL), "attempt exists, reconcile only")
    check = checked(bool(args))
    if submit:
        return submit_probe(check, Path(args[1]), args[2]), 0
    if collect:
        return collect_probe(check, args[1], args[2])
    work = payload(check.result)
    label = "plan=" + plan_id(check, 22) if args else "FakeFez offline"
    return (f"HOLD CE preview {label} 12x1 empirical={seconds(BELL_FIXED + work)} "
            f"baseline={seconds(2 * PS + work)} max_supported_overhead={seconds(2 * PS - work)} "
            "independent evidence required launch=HOLD", 1)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    ce = args[:1] == ["--calibration"]
    if not ce and args not in (["--live"], ["--fake-fez"]):
        print("HOLD choose --live, --fake-fez or --calibration")
        return 1
    live = args == ["--live"]
    label = "CE" if ce else DEVICE if live else "FakeFez offline"
    level = logging.root.manager.disable
    try:
        logging.disable(sys.maxsize)
        with redirect_stdout(None), redirect_stderr(None):
            if ce:
                message, status = calibration(args[1:])
            else:
                result = screen(live)
    except Hold as exc:
        print(f"HOLD {label} {exc}")
        return 1
    except (Exception, SystemExit, KeyboardInterrupt):
        print(f"HOLD {label} unavailable or invalid evidence, reconcile any attempt, never retry")
        return 1
    finally:
        logging.disable(level)
    if ce:
        print(message)
        return status
    decision = "GO" if result.passes else "HOLD"
    reason = "within 15s" if result.passes else "reserve or ceiling failed"
    stamp = f"calibration={result.calibration}, " if live else "live timing unchecked, "
    print(f"{decision} {label} AA screen only, {reason}, 12x3072 layout=[2,3,4] QASM matched, "
          f"serial={seconds(result.serial)} quick={seconds(result.quick)} longest={seconds(result.longest)} "
          f"worst4={seconds(result.worst4)} quick4={seconds(result.quick + 2 * PS)} plan={seconds(result.plan)}, "
          f"{stamp}launch=HOLD pending one subjob, overhead <=4s, physical <20s, both budgets, 19s limits, "
          "review, witness and Chris approval")
    return int(not result.passes)


if __name__ == "__main__":
    raise SystemExit(main())
