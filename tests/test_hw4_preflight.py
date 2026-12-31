"""BC checks. The service constructor is always a local stub in live-path tests."""

from __future__ import annotations

import logging
import sys
from datetime import UTC, datetime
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
