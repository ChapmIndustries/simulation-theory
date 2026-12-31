"""BC and CE checks. Every provider call uses a local stub."""

from __future__ import annotations

import json
import logging
import sys
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace as NS
from typing import Any
from unittest.mock import Mock

import pytest

from scripts import hw4_preflight as pf
from simtheory.quantum.ibm_readonly import Reject


def test_estimates_and_last_picosecond() -> None:
    times = [250_000_000 + i for i in range(12)]
    e = pf.estimate(times)
    assert e.serial == 2 * 10**12 + 3072 * sum(times)
    assert e.quick == 14_902_400_000_000
    assert e.worst4 == 4 * 10**12 + 36_864 * max(times)
    assert e.plan == 18_745_600_000_000
    assert e.passes
    # The exact 15 s boundary lies between two attainable aggregate counts.
    total = 13 * 10**12 // 3072
    edge = [total // 12] * 12
    edge[0] += total % 12
    assert pf.estimate(edge).passes
    edge[0] += 1
    assert not pf.estimate(edge).passes
    ceiling = pf.estimate([400_000_000] * 12)
    assert ceiling.worst4 == ceiling.plan and not ceiling.passes


@pytest.mark.parametrize("times", [[1]*11, [1]*13, [True]*12, [0]*12, [-1]*12, [400_000_001]+[1]*11])
def test_invalid_shots(times: list[int]) -> None:
    with pytest.raises(Reject):
        pf.estimate(times)


def test_live_durations_drive_total(monkeypatch: pytest.MonkeyPatch) -> None:
    # Independent toy target: nonuniform initialization, measurement and CZ.
    table: dict[str, dict[tuple[int, ...], Any]] = {}
    for op, ns in (("reset", 1000), ("measure", 500), ("sx", 20), ("x", 40), ("rz", 0)):
        table[op] = {(i,): NS(duration=ns / 10**9) for i in (2, 3, 4)}
    table["reset"][3,].duration = 0.000002
    table["cz"] = {(2, 3): NS(duration=0.000000075)}
    device = NS(default_rep_delay=0.00025, target=table)
    trace = [("sx", (2,)), ("x", (3,)), ("rz", (4,)), ("cz", (2, 3)), ("barrier", (2, 3, 4))]
    trace.extend(("measure", (q,)) for q in (2, 3, 4))
    circuit = NS(data=[NS(operation=NS(name=op), qubits=qs) for op, qs in trace],
                 find_bit=lambda q: NS(index=q))
    times = pf.hw.timing(device, [circuit] * 12)["inclusive_ps"]
    assert times == [255_635_000] * 12
    table["cz"][2, 3].duration = 0.0000000750001
    assert pf.hw.timing(device, [circuit] * 12)["inclusive_ps"] == [255_635_001] * 12
    # The screen must use the supplied target even when its timing disagrees
    # with the archived packet. All shots fit the cap but miss the reserve.
    monkeypatch.setattr(pf.hw, "software", lambda: {})
    monkeypatch.setattr(pf.hw, "device", lambda name: (device, []))
    monkeypatch.setattr(pf, "check_backend", lambda *args: None)
    monkeypatch.setattr(pf, "compile_frozen", lambda *args: [circuit] * 12)
    device.default_rep_delay = 0.00035
    result = pf.screen(False)
    assert result.longest == 355_635_001 and not result.passes
    table["measure"][4,].duration = float("nan")
    with pytest.raises(Reject):
        pf.hw.timing(device, [circuit] * 12)
    with pytest.raises(pf.Hold, match="duration"):
        pf.screen(False)


def _stub(monkeypatch: pytest.MonkeyPatch) -> tuple[Any, Mock]:
    props = NS(backend_name="ibm_fez", last_update_date=datetime.now(UTC),
               is_qubit_operational=lambda q: True, to_dict=lambda: {"rev": 1})
    status = NS(backend_name="ibm_fez", operational=True, status_msg="active")
    backend = NS(name="ibm_fez", is_mock=False, max_circuits=12, target=object(),
                 configuration=Mock(side_effect=[object(), NS(backend_name="ibm_fez", simulator=False)]),
                 refresh=Mock(), status=Mock(return_value=status), properties=Mock(return_value=props))
    service = Mock(return_value=NS(backend=Mock(return_value=backend)))
    monkeypatch.setitem(sys.modules, "qiskit_ibm_runtime", NS(QiskitRuntimeService=service))
    monkeypatch.delenv("QISKIT_IBM_TOKEN", raising=False)
    monkeypatch.setattr(pf.hw, "software", lambda: {})
    return backend, service


@pytest.mark.parametrize("token", [None, "dummy-for-unit-test"])
def test_service_choice_and_refresh(monkeypatch: pytest.MonkeyPatch, token: str | None) -> None:
    backend, service = _stub(monkeypatch)
    if token:
        monkeypatch.setenv("QISKIT_IBM_TOKEN", token)
    assert pf.live_backend() is backend
    if token:
        service.assert_called_once_with(channel="ibm_quantum_platform", token=token, verify=True)
    else:
        service.assert_called_once_with(verify=True)
    service.return_value.backend.assert_called_once_with("ibm_fez")
    backend.refresh.assert_called_once_with()
    assert pf.check_backend(backend, True) is backend.properties.return_value


@pytest.mark.parametrize("fault", ["mock", "small", "inactive", "qubit", "missing", "stale"])
def test_unavailable(monkeypatch: pytest.MonkeyPatch, fault: str) -> None:
    backend, _ = _stub(monkeypatch)
    if fault == "mock":
        backend.is_mock = True
    elif fault == "small":
        backend.max_circuits = 11
    elif fault == "inactive":
        backend.status.return_value.status_msg = "internal"
    elif fault == "qubit":
        backend.properties.return_value.is_qubit_operational = lambda q: q != 4
    elif fault == "missing":
        backend.target = None
    else:
        backend.configuration.side_effect = None  # same object after refresh
    with pytest.raises(pf.Hold):
        pf.check_backend(pf.live_backend(), True)


def test_one_line_no_account_echo(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    _, service = _stub(monkeypatch)
    secret = "test-canary-never-emit"

    def fail(**kwargs: Any) -> None:
        print(kwargs["token"])
        print(secret, file=sys.stderr)
        logging.error(secret)
        raise RuntimeError(secret)

    service.side_effect = fail
    monkeypatch.setenv("QISKIT_IBM_TOKEN", secret)
    assert pf.main([]) == 1
    service.assert_not_called()
    capsys.readouterr()
    assert pf.main(["--live"]) == 1
    out, err = capsys.readouterr()
    assert out == "HOLD ibm_fez Fez access or refresh failed\n" and not err


def test_frozen_gate_before_access(monkeypatch: pytest.MonkeyPatch) -> None:
    _, service = _stub(monkeypatch)
    packet = pf.hw.frozen()
    packet["trials"]["fake_kingston"]["score"]["verdict"] = "FAIL"
    monkeypatch.setattr(pf.hw, "frozen", lambda: packet)
    with pytest.raises(pf.Hold, match="frozen gate"):
        pf.screen(True)
    service.assert_not_called()


@pytest.mark.parametrize("change", [True, False])
def test_second_calibration_read(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
                                 change: bool) -> None:
    backend, _ = _stub(monkeypatch)
    backend.properties.side_effect = [backend.properties.return_value, NS(to_dict=lambda: {"rev": 2 if change else 1})]
    monkeypatch.setattr(pf, "compile_frozen", lambda device, props, rows: [None]*12)
    monkeypatch.setattr(pf.hw, "timing", lambda device, circuits: {"inclusive_ps": [250_000_000]*12})
    assert pf.main(["--live"]) == int(change)
    out, err = capsys.readouterr()
    assert not err and len(out.splitlines()) == 1
    assert out.startswith("HOLD" if change else "GO")
    assert ("calibration" if change else "launch=HOLD") in out
    backend.properties.assert_called_with(refresh=True)


def test_drift_before_timing(monkeypatch: pytest.MonkeyPatch) -> None:
    qiskit = pytest.importorskip("qiskit")
    row = pf.hw.frozen()["targets"]["fake_fez"]["circuits"][0]
    props = NS(faulty_gates=lambda: [])
    tc = NS(layout=NS(final_index_layout=lambda: [2, 4, 3]))
    monkeypatch.setattr(qiskit, "transpile", lambda *a, **kw: tc)
    with pytest.raises(pf.Hold, match="layout drift k2z"):
        pf.compile_frozen(None, props, [row])
    tc.layout.final_index_layout = lambda: [2, 3, 4]
    from qiskit import qasm3
    dump = qasm3.dumps
    monkeypatch.setattr(qasm3, "dumps", lambda obj: "drift" if obj is tc else dump(obj))
    with pytest.raises(pf.Hold, match="native QASM drift k2z"):
        pf.compile_frozen(None, props, [row])


def test_pinned_fake_fez(monkeypatch: pytest.MonkeyPatch) -> None:
    pytest.importorskip("qiskit_ibm_runtime")
    pytest.importorskip("qiskit_aer")
    pytest.importorskip("qiskit_qasm3_import")
    monkeypatch.setattr(pf, "live_backend", lambda: pytest.fail("live access"))
    result = pf.screen(False)
    assert result.passes
    assert result.longest == 261_304_000
    assert result.serial == 11_602_260_992_000
    assert result.worst4 == 13_632_710_656_000
    assert pf.seconds(result.quick) == "14.9024s"


# CE. All provider operations are in-memory stubs. No SDK is needed here.
CE_ID = "a" * 20
CE_PROBE = ["--calibration"]


class Samples(list[Any]):
    metadata: dict[str, Any]


def test_probe_integer_boundaries() -> None:
    e = pf.estimate([260_000_000]*12)
    assert pf.payload(e) == 4_200_000_000
    assert pf.BELL_FIXED + pf.payload(e) == 1_969_200_000_000
    assert 2 * pf.PS + pf.payload(e) == 2_004_200_000_000
    r: dict[str, Any] = dict(meter_ps=50_000_000_000, drift_ps=47_600_000_000, full_subjobs=1)
    assert pf.timing_vote(e, 2*pf.PS, r) == (True, 15*pf.PS)
    r["drift_ps"] += 1
    assert pf.timing_vote(e, 2*pf.PS, r) == (False, 15*pf.PS+1)
    r.update(meter_ps=0, drift_ps=0)
    assert pf.timing_vote(e, pf.PS, r) == (True, e.quick)
    assert not pf.timing_vote(e, 2*pf.PS+1, r)[0]
    serial = pf.estimate([352_000_000]*12)
    assert serial.serial > serial.quick and pf.payload(serial) == 12*352_000_000
    assert pf.timing_vote(serial, 2*pf.PS, r) == (True, serial.serial)
    assert not pf.timing_vote(serial, 2*pf.PS, dict(r, drift_ps=30_000_000_000))[0]
    for key, bad in [("meter_ps", None), ("drift_ps", -1), ("meter_ps", True),
                     ("full_subjobs", True), ("full_subjobs", 2), ("full_subjobs", None)]:
        with pytest.raises(pf.Hold):
            pf.timing_vote(e, pf.PS, dict(r, **{key: bad}))


@pytest.fixture
def probe(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Any:
    circuit_list = [object() for _ in range(12)]
    data = dict(usage_consumed_seconds=578, usage_allocation_seconds=600)
    session = NS(base_url="https://unit.invalid", verify=True, mount=Mock(),
                 get_adapter=lambda _: NS(max_retries=NS(total=0)))
    client = NS(_instance="test", cloud_usage=lambda: data, _session=session)
    service = NS(instances=lambda: [dict(crn="test", plan="open")], active_instance=lambda: "test",
                 _api_clients={"test": client}, job=Mock())
    backend = NS(service=service, _instance="test", _api_client=client, name=pf.DEVICE,
                 processor_type=dict(family="Heron", revision="2"), default_rep_delay=0.00025)
    result = replace(pf.estimate([260_000_000]*12), calibration=datetime.now(UTC).isoformat())
    check = pf.Checked(result, backend, circuit_list, "test-snapshot")
    monkeypatch.setattr(pf, "JOURNAL", tmp_path / "attempt")
    monkeypatch.setattr(pf, "checked", Mock(return_value=check))
    monkeypatch.setattr(pf.hw, "software", lambda: {"version": "stub"})
    monkeypatch.setattr(pf, "source_id", lambda: "test-source")
    monkeypatch.setattr(pf, "check_pub", lambda item, tc: pf.require(item is tc, "wrong circuit"))
    monkeypatch.setitem(sys.modules, "requests.adapters", NS(HTTPAdapter=Mock()))
    span = NS(pub_idxs=list(range(12)), size=12, mask=lambda i: NS(tolist=lambda: [True]))
    bits = NS(shape=(), num_bits=3, num_shots=1, get_bitstrings=lambda: ["101"])
    out = Samples(NS(data=NS(keys=lambda: ["c"], c=bits)) for _ in range(12))
    out.metadata = dict(execution=dict(execution_spans=[span]))
    usage = dict(status="complete", qpu_charge_time_seconds=2)
    job = NS(result=lambda: out, job_id=lambda: CE_ID, backend=lambda: backend, private=False, instance="test",
             status=lambda: "DONE", usage=lambda: 2, metrics=lambda: {"usage": usage}, primitive_id="sampler",
             inputs=dict(support_qiskit=True, version=2, options=pf.OPTIONS, pubs=list(circuit_list)))
    service.job.return_value = job
    run = Mock(return_value=job)

    def sampler(mode: Any, options: Any) -> Any:
        assert mode is backend and options == dict(pf.OPTIONS, max_execution_time=2,
                                                  environment={"private": False, "job_tags": job.tags})
        return NS(_backend=mode, _service=service, mode=None, run=run,
                  options=NS(max_execution_time=2, environment=NS(**options["environment"])))

    factory = Mock(side_effect=sampler)
    monkeypatch.setitem(sys.modules, "qiskit_ibm_runtime.server_side", NS(SamplerV2=factory))
    approval = tmp_path / "review.json"
    evidence = tmp_path / "review.json.evidence"
    evidence.write_bytes(b"unit fixture only")
    review = dict(plan=pf.plan_id(check, 22), evidence=pf.digest(evidence.read_bytes()), probe_subjobs=1,
                  probe_overhead_ps=1_995_800_000_000, full_subjobs=1, meter_ps=50_000_000_000,
                  drift_ps=47_600_000_000, project_s=22, physical_ok=True, approved=True, witnessed=True)

    def args() -> list[str]:
        approval.write_bytes(pf.encode(review))
        sha = pf.digest(approval.read_bytes())
        job.tags = ["ce-" + sha]
        return [*CE_PROBE, "--submit", str(approval), sha]

    return NS(checked=pf.checked, args=args, run=run, service=service, data=data, check=check, job=job, factory=factory,
              review=review, evidence=evidence, span=span, bits=bits, usage=usage, out=out, session=session)


def test_read_only_and_exact_cli(probe: Any, capsys: pytest.CaptureFixture[str]) -> None:
    for args in (["--submit"], ["--fake-fez", "--submit"], ["--live", "--submit"],
                 [*CE_PROBE, "--submit"], [*CE_PROBE, "--live", "--submit"],
                 [*probe.args(), "--submit"], [*CE_PROBE, "--collect", "bad", "a"*64]):
        assert pf.main(args) == 1
    probe.checked.assert_not_called()
    assert pf.main(CE_PROBE) == 1
    probe.checked.assert_called_once_with(False)
    assert pf.main([*CE_PROBE, "--live"]) == 1
    text = capsys.readouterr().out
    assert "empirical=1.9692s baseline=2.0042s" in text and "plan=" + probe.review["plan"] in text
    assert not pf.JOURNAL.exists()
    probe.factory.assert_not_called()
    probe.service.job.assert_not_called()


def test_registered_attempt_and_collect(probe: Any, capsys: pytest.CaptureFixture[str]) -> None:
    args = probe.args()

    def submit(circuits: list[Any], shots: int) -> Any:
        assert circuits == probe.check.circuits and len(circuits) == 12 and shots == 1
        assert (pf.JOURNAL / "intent.json").is_file()
        assert not (pf.JOURNAL / "receipt.json").exists()
        return probe.job

    probe.run.side_effect = submit
    assert pf.main(args) == 0
    assert "SUBMITTED probe job=" + CE_ID in capsys.readouterr().out
    assert probe.session.max_redirects == 0
    assert pf.main(args) == 1
    assert pf.main([*CE_PROBE, "--collect", "b"*20, args[-1]]) == 1
    probe.service.job.assert_not_called()
    collect = [*CE_PROBE, "--collect", CE_ID, args[-1]]
    probe.data["usage_consumed_seconds"] = 580
    probe.usage["status"] = "pending"
    assert pf.main(collect) == 1
    probe.usage["status"] = "complete"
    assert pf.main(collect) == 0
    out = capsys.readouterr().out
    assert "GO hw4 timing only" in out and "charge=2s projected=15s launch=HOLD" in out
    probe.run.assert_called_once_with(probe.check.circuits, shots=1)
    probe.factory.assert_called_once()


@pytest.mark.parametrize(("field", "bad"), [
    ("approved", False), ("physical_ok", 1), ("witnessed", False), ("project_s", 21),
    ("probe_subjobs", True), ("probe_subjobs", 2), ("probe_overhead_ps", 1_995_800_000_001),
    ("probe_overhead_ps", 0), ("probe_overhead_ps", None), ("meter_ps", -1),
    ("plan", "b"*64), ("evidence", "f"*64), ("unknown", 0),
])
def test_reject_bad_review(probe: Any, field: str, bad: Any) -> None:
    probe.review[field] = bad
    assert pf.main(probe.args()) == 1
    assert not pf.JOURNAL.exists()
    probe.factory.assert_not_called()


def test_missing_proof_or_wrong_pins(probe: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    args = probe.args()
    assert pf.main([*args[:-1], "b"*64]) == 1
    probe.evidence.unlink()
    assert pf.main(args) == 1
    monkeypatch.setattr(pf, "CE_REG", "0"*64)
    assert pf.main(CE_PROBE) == 1
    probe.factory.assert_not_called()


def test_account_and_device_checks(probe: Any) -> None:
    b = probe.check.backend
    assert pf.allocation(b, 22) == pf.digest(b"test")
    for usage in ({}, {"usage_consumed_seconds": 578.000001, "usage_allocation_seconds": 600},
                  {"usage_limit_seconds": None}, {"usage_remaining_seconds": False},
                  {"usage_remaining_ru": 1, "usage_remaining_seconds": 21},
                  {"usage_limit_reached": True, "usage_remaining_ru": 1},
                  {"usage_consumed_ru": 9.7, "usage_allocation_ru": 10}):
        probe.data.clear()
        probe.data.update(usage)
        with pytest.raises(pf.Hold):
            pf.allocation(b, 22)
    probe.data.update(usage_consumed_ru=9.5, usage_allocation_ru=10)
    assert pf.allocation(b, 22)
    with pytest.raises(pf.Hold, match="stale"):
        pf.plan_id(replace(probe.check, result=replace(probe.check.result, calibration="2000-01-01T00:00:00+00:00")), 22)
    b.processor_type["revision"] = 3
    with pytest.raises(pf.Hold, match="Heron"):
        pf.plan_id(probe.check, 22)
    probe.service.instances = lambda: [dict(crn="test", plan="paid")]
    with pytest.raises(pf.Hold, match="Open"):
        pf.allocation(b, 22)


@pytest.mark.parametrize("bad", [False, 0, -1, "2", None, float("nan"), float("inf"), 1.999])
def test_bad_final_charge(probe: Any, bad: Any) -> None:
    probe.job.usage = lambda: bad
    with pytest.raises(pf.Hold):
        pf.final_usage(probe.job)
    probe.job.usage = lambda: 1.9990000000001
    probe.usage["qpu_charge_time_seconds"] = 1.9990000000001
    assert pf.final_usage(probe.job) == 1_999_000_000_001


@pytest.mark.parametrize("change", [
    "split", "gap", "missing", "two shots", "options", "order", "private", "billing", "job tag", "device",
    "status", "reserve", "plan", "drift", "uncertainty", "full split", "receipt",
])
def test_failed_collection_never_resubmits(probe: Any, change: str, monkeypatch: pytest.MonkeyPatch,
                                          capsys: pytest.CaptureFixture[str]) -> None:
    if change == "uncertainty":
        probe.review["meter_ps"] = None
    if change == "full split":
        probe.review["full_subjobs"] = 2
    args = probe.args()
    assert pf.main(args) == 0
    capsys.readouterr()
    match change:
        case "split":
            probe.out.metadata["execution"]["execution_spans"].append(probe.span)
        case "gap":
            probe.span.mask = lambda i: NS(tolist=lambda: [i != 4])
        case "missing":
            probe.out.pop()
        case "two shots":
            probe.bits.num_shots = 2
        case "options":
            probe.job.inputs["options"] = {}
        case "order":
            probe.job.inputs["pubs"].reverse()
        case "private":
            probe.job.private = True
        case "billing":
            probe.job.instance = "other"
        case "job tag":
            probe.job.tags = []
        case "device":
            probe.job.backend = lambda: NS(name="other")
        case "status":
            probe.job.status = lambda: "CANCELLED"
        case "reserve":
            probe.data["usage_consumed_seconds"] = 581
        case "plan":
            monkeypatch.setattr(pf, "source_id", lambda: "changed")
        case "drift":
            monkeypatch.setattr(pf, "checked", lambda live: replace(probe.check, snapshot="changed"))
        case "receipt":
            (pf.JOURNAL / "receipt.json").write_text("{}")
    assert pf.main([*CE_PROBE, "--collect", CE_ID, args[-1]]) == 1
    assert capsys.readouterr().out.startswith("HOLD")
    probe.run.assert_called_once()
    probe.factory.assert_called_once()


def test_ambiguous_send_is_terminal(probe: Any, capsys: pytest.CaptureFixture[str]) -> None:
    args = probe.args()
    probe.run.side_effect = RuntimeError("test-canary-no-echo")
    assert pf.main(args) == pf.main(args) == 1
    out, err = capsys.readouterr()
    assert "never retry" in out and "test-canary" not in out and not err
    assert (pf.JOURNAL / "intent.json").is_file()
    assert not (pf.JOURNAL / "receipt.json").exists()
    probe.run.assert_called_once()


def test_real_pub_shape_and_identity() -> None:
    qiskit = pytest.importorskip("qiskit")
    circuit = qiskit.QuantumCircuit(3, 3)
    circuit.x(2)
    circuit.measure([0, 1, 2], [0, 1, 2])
    pf.check_pub((circuit, None, 1), circuit)
    with pytest.raises(pf.Hold):
        pf.check_pub((circuit, None, 2), circuit)
    other = circuit.copy()
    other.x(1)
    with pytest.raises(pf.Hold):
        pf.check_pub((circuit, None, 1), other)


def test_pinned_sampler_wire_contract() -> None:
    """Exercise the actual SDK serializer, job options and span masks locally."""
    pytest.importorskip("qiskit_ibm_runtime")
    from qiskit import QuantumCircuit
    from qiskit.primitives import BitArray, DataBin, PrimitiveResult, SamplerPubResult
    from qiskit_ibm_runtime import IBMBackend
    from qiskit_ibm_runtime.execution_span import DoubleSliceSpan, ExecutionSpans
    from qiskit_ibm_runtime.fake_provider import FakeFez
    from qiskit_ibm_runtime.json import RuntimeDecoder, RuntimeEncoder

    fake = FakeFez()
    service = Mock()
    session = Mock(verify=True, base_url="https://unit.invalid")
    session.get_adapter.return_value.max_retries.total = 0
    client = Mock(_session=session)
    backend = IBMBackend(fake.configuration(), service, client, instance="fixture")
    backend._properties = fake.properties()
    backend._target = fake.target
    circuits: list[Any] = []
    for i in range(12):
        qc = QuantumCircuit(fake.num_qubits, 3)
        qc.x(2 + i % 3)
        qc.measure([2, 3, 4], [0, 1, 2])
        circuits.append(qc)
    with pytest.warns(DeprecationWarning):
        primitive = pf.sender_for(backend, "a"*64)
    primitive.run(circuits, shots=1)
    service._run.assert_called_once()
    kw = service._run.call_args.kwargs
    assert kw["program_id"] == "sampler" and kw["dry_run"] is False
    assert kw["options"]["max_execution_time"] == 2 and kw["options"]["backend"] is backend
    assert kw["options"]["job_tags"] == ["ce-" + "a"*64]
    assert kw["options"]["instance"] == "fixture" and kw["options"]["private"] is False
    inputs = json.loads(json.dumps(kw["inputs"], cls=RuntimeEncoder), cls=RuntimeDecoder)
    start = datetime(2026, 12, 30, tzinfo=UTC)
    span = DoubleSliceSpan(start, start + timedelta(seconds=1),
                           {i: ((1,), slice(0, 1), slice(0, 1)) for i in range(12)})
    results = [SamplerPubResult(DataBin(c=BitArray.from_samples(["101"]))) for _ in range(12)]
    out = PrimitiveResult(results, {"execution": {"execution_spans": ExecutionSpans([span])}})
    pf.check_samples(inputs, out, circuits)

