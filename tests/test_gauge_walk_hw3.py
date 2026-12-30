"""Boundary and evidence checks for the registered one-wire gauge walk."""

import json
import socket
import sys
from copy import deepcopy
from datetime import UTC, datetime, timedelta
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace as NS
from typing import Any

import pytest

from simtheory.quantum import gauge_walk_hw3 as g

N = 3072
SCALE = 10**9
ORDER = ("X0", "Xpi", "single0", "Outside", "Y1", "Y3", "K0", "K1", "K2", "K3", "all0", "all1")
ZEROS = (N, 0, 1536, N, N, 0, 2048, 2560, 1024, 512, N, 0)


def batch(**changes: int) -> list[dict[str, int]]:
    assert set(changes) <= set(ORDER)
    zeros = [changes.get(name, k) for name, k in zip(ORDER, ZEROS, strict=True)]
    return [{"0": k, "1": N - k} for k in zeros]


def words() -> list[str]:
    return ["0" * k + "1" * (N - k) for k in ZEROS]


def test_reference_and_shot_reconstruction() -> None:
    assert (g.N, g.NAMES, g.IDEAL) == (N, ORDER, ZEROS)
    result = g.score(batch())
    assert result["verdict"] == "PASS"
    assert [r["case"] for r in result["rows"]] == list(ORDER)
    assert [r["counts"] for r in result["rows"]] == batch()
    assert g.evaluate(words()) == result
    assert g.evaluate([w[::-1] for w in words()]) == result
    swapped = words()
    swapped[4], swapped[5] = swapped[5], swapped[4]
    assert g.evaluate(swapped)["verdict"] == "FAIL"


def test_wilson_outward_to_one_billionth_for_every_count() -> None:
    # Invert the score inequality directly, independently of the quadratic roots.
    def polynomial(k: int, x: int) -> int:
        return 4 * (N * x - k * SCALE) ** 2 - 49 * N * x * (SCALE - x)

    for k in range(N + 1):
        lower, upper = g.wilson(k)
        assert isinstance(lower, Fraction) and isinstance(upper, Fraction)
        assert 0 <= lower <= Fraction(k, N) <= upper <= 1
        left, right = int(lower * SCALE), int(upper * SCALE)
        assert (left, right) == (lower * SCALE, upper * SCALE)
        assert polynomial(k, left) >= 0 > polynomial(k, left + 1)
        assert polynomial(k, right) >= 0 > polynomial(k, right - 1)
    assert g.wilson(2388)[0] == Fraction(3, 4)
    assert g.wilson(684)[1] == Fraction(1, 4)


@pytest.mark.parametrize(
    ("case", "edge", "miss", "other"),
    [
        ("X0", 2823, 2822, {}),
        ("Xpi", 249, 250, {}),
        ("single0", 1324, 1323, {}),
        ("single0", 1748, 1749, {}),
        ("Outside", 2823, 2822, {}),
        ("Y1", 2823, 2822, {}),
        ("Y3", 249, 250, {}),
        ("K0", 1837, 1836, {"K2": 900}),
        ("K0", 2273, 2274, {"K1": 2700}),
        ("K1", 2339, 2338, {"K0": 1900}),
        ("K1", 2818, 2819, {}),
        ("K2", 1235, 1236, {"K0": 2172}),
        ("K2", 799, 798, {"K3": 372}),
        ("K3", 733, 734, {"K2": 1172}),
        ("K3", 254, 253, {}),
        ("all0", 2823, 2822, {}),
        ("all1", 249, 250, {}),
    ],
)
def test_one_shot_changes_band(case: str, edge: int, miss: int, other: dict[str, int]) -> None:
    good = g.score(batch(**{**other, case: edge}))
    bad = g.score(batch(**{**other, case: miss}))
    assert good["verdict"] == "PASS"
    assert bad["verdict"] == "FAIL"
    assert Fraction(good["slack"][case]) > 0 >= Fraction(bad["slack"][case])


@pytest.mark.parametrize(
    ("passing", "failing"),
    [
        ((2061, 2388, 1024, 512), (2062, 2388, 1024, 512)),  # K1 minus K0
        ((2048, 2560, 1011, 684), (2048, 2560, 1010, 684)),  # K2 minus K3
        ((1939, 2560, 1133, 512), (1938, 2560, 1134, 512)),  # K0 minus K2
        ((1980, 2389, 1092, 683), (1980, 2388, 1092, 684)),  # K1 minus K3, exact tie
    ],
)
def test_isolated_contrast_misses(passing: tuple[int, ...], failing: tuple[int, ...]) -> None:
    good = g.score(batch(**dict(zip(ORDER[6:10], passing, strict=True))))
    bad = g.score(batch(**dict(zip(ORDER[6:10], failing, strict=True))))
    assert good["verdict"] == "PASS"
    assert bad["verdict"] == "FAIL"
    assert all(Fraction(bad["slack"][name]) > 0 for name in ORDER)
    assert sum(Fraction(v) <= 0 for v in bad["slack"].values()) == 1


def test_equal_contrast_is_a_miss() -> None:
    result = g.score(batch(K0=1980, K1=2388, K2=1092, K3=684))
    assert Fraction(result["slack"]["K1-K3>50%"]) == 0
    assert result["verdict"] == "FAIL"


@pytest.mark.parametrize(("zero", "outside"), [(2900, 3000), (3000, 2900)])
def test_repeat_uses_both_interval_ends(zero: int, outside: int) -> None:
    result = g.score(batch(X0=zero, Outside=outside))
    lo, hi = g.wilson(zero)
    lo2, hi2 = g.wilson(outside)
    assert Fraction(result["repeat_upper"]) == max(hi - lo2, hi2 - lo)
    for row in result["rows"]:
        bounds = Fraction(row["L"]), Fraction(row["U"])
        assert bounds == g.wilson(row["counts"]["0"])


@pytest.mark.parametrize(
    "row",
    [
        {"0": N}, {"1": N}, {"0": N, "1": 0, "2": 0}, {0: N, 1: 0},
        {"0": N, "1": False}, {"0": N - 1, "1": True}, {"0": float(N), "1": 0},
        {"0": str(N), "1": 0}, {"0": N + 1, "1": -1}, {"0": N - 1, "1": 0},
        {"0": N, "1": 1}, {"0": 0, "1": None},
    ],
)
def test_bad_histogram_is_invalid(row: Any) -> None:
    rows = batch()
    rows[-1] = row
    with pytest.raises(g.Reject):
        g.score(rows)


@pytest.mark.parametrize("change", [-1, 1])
def test_wrong_batch_size(change: int) -> None:
    with pytest.raises(g.Reject):
        g.score((batch() * 2)[:len(ORDER) + change])
    with pytest.raises(g.Reject):
        g.evaluate((words() * 2)[:len(ORDER) + change])


@pytest.mark.parametrize("invalid", ["0" * (N - 1), "1" * (N + 1), "0" * (N - 1) + "2", b"0" * N])
def test_malformed_memory_is_invalid(invalid: Any) -> None:
    rows = words()
    rows[2] = invalid
    with pytest.raises(g.Reject):
        g.evaluate(rows)


COMMIT, JOB = "a" * 40, "b" * 20


def forbidden(*args: Any, **kwargs: Any) -> Any:
    pytest.fail("unexpected service or network")


@pytest.fixture(autouse=True)
def isolated(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    for fn in ("connect", "connect_ex"):
        monkeypatch.setattr(socket.socket, fn, forbidden)
    monkeypatch.setattr(socket, "create_connection", forbidden)
    monkeypatch.setattr(socket, "getaddrinfo", forbidden)
    monkeypatch.setattr(g.weab2_live, "connect", forbidden)
    monkeypatch.setattr(g, "JOURNAL", tmp_path / "home" / "WE-AB-3")
    monkeypatch.delenv("QISKIT_IBM_TOKEN", raising=False)


def test_static_path_and_charge() -> None:
    for i, (source, f) in enumerate(zip(g.SOURCES, g.FLUX, strict=True)):
        em = g.EMState.vacuum(12, 10)
        em.bz[4][9 if i == 3 else 4], em.bz[4][8] = f, -f
        before = em.state_root()
        connection, p = g.observe(em, g.COINS[source])
        assert g.draft.loop(connection) == (0 if i == 3 else f)
        assert p == Fraction(ZEROS[i], N) and em.state_root() == before
    em.bz[2][2] = 4
    with pytest.raises(g.Reject, match="field touches"):
        g.observe(em, g.COINS["K"])


def test_registered_evidence(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    data = g.local_pass()
    assert g.manifest(data["circuits"]) == g.MANIFEST
    assert data["qpu_seconds"] == 0
    assert data["timing"]["upper_us"] == 18_745_600
    assert data["timing"]["baseline_us"] == 14_902_400
    for mode in ("ideal", "fake_fez"):
        assert g.evaluate(data[mode]["bits"]) == data[mode]["score"]
        assert data[mode]["score"]["verdict"] == "PASS"
    altered = tmp_path / "changed.md"
    altered.write_bytes(g.REG_FILE.read_bytes() + b" ")
    monkeypatch.setattr(g, "REG_FILE", altered)
    with pytest.raises(g.Reject, match="registration"):
        g.local_pass()


def test_inclusive_cap_and_allocation() -> None:
    assert g.budget([400_000_000]*12)["serial_us"] == 16_745_600
    for duration in (400_000_001, 0, -1, False, float("inf")):
        with pytest.raises(g.Reject):
            g.budget([1]*11 + [duration])  # type: ignore[list-item]
    usage = {"usage_consumed_seconds": 80, "usage_allocation_seconds": 120, "usage_limit_seconds": 100}
    client = NS(_instance="local", cloud_usage=lambda: usage)
    b = NS(_instance="local", _api_client=client)
    assert g.allocation(b)["limit_s"] == 100
    usage["usage_consumed_seconds"] = 81
    with pytest.raises(g.Reject):
        g.allocation(b)


def synthetic_plan() -> g.Data:
    data = g.local_pass()
    now = datetime.now(UTC).isoformat()
    cal = dict(backend_name=g.DEVICE, last_update_date=now, qubits=[[{"name": "readout_error", "value": .02}]])
    account = dict(consumed_s=50, limit_s=70, instance_sha256=g.digest(b"local"))
    return g.plan_for(COMMIT, data["circuits"], data["timing"], cal, now, account, data["software"])


def test_reservation_persists() -> None:
    plan = synthetic_plan()
    pin = g.reserve(plan)
    assert g.digest((g.JOURNAL / "intent.json").read_bytes()) == pin
    with pytest.raises(FileExistsError):
        g.reserve(plan)
    with pytest.raises(g.Reject, match="prior reservation"):
        g.launch(COMMIT)


@pytest.mark.parametrize("field", ["device", "layout", "shots", "circuits", "timing", "charge", "age", "future"])
def test_rehashed_plan_drift(field: str) -> None:
    plan = synthetic_plan()
    if field == "circuits":
        plan[field][0]["qasm3"][1] += " "
    elif field == "timing":
        plan[field]["upper_us"] -= 1
    elif field == "charge":
        plan["allocation"]["limit_s"] = 69
    elif field in ("age", "future"):
        dt = datetime.fromisoformat(plan["checked_utc"]) + timedelta(hours=-25 if field == "age" else 1)
        plan["calibration"]["last_update_date"] = dt.isoformat()
    else:
        plan[field] = None
    with pytest.raises(g.Reject):
        g.check_plan(plan, g.digest(g.encode(plan)))


def test_replay_and_witness() -> None:
    plan = synthetic_plan()
    pin = g.digest(g.encode(plan))
    for charge in (None, True, 0, -1, float("nan"), 19.00001):
        with pytest.raises(g.Reject):
            g.packet(plan, JOB, pin, charge, words())
    record = g.packet(plan, JOB, pin, 19, words())
    assert g.verify(record, JOB, pin) == record
    with pytest.raises(g.Reject):
        g.verify(record, "c"*20, pin)
    with pytest.raises(g.Reject):
        g.verify(record, JOB, "0"*64)
    record["return"]["bits"][1] = "0"*N
    with pytest.raises(g.Reject):
        g.verify(g.prior.seal(plan, record["receipt"], record["return"]), JOB, pin)
    miss = g.packet(plan, JOB, pin, 19, record["return"]["bits"])
    assert g.verify(miss, JOB, pin)["return"]["score"]["verdict"] == "FAIL"


def test_no_implicit_submission(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(g, "launch", forbidden)
    monkeypatch.setattr(sys, "argv", ["xc", "--collect"])
    assert g.main() == 2
    monkeypatch.setattr(sys, "argv", ["xc"])
    with pytest.raises(SystemExit):
        g.main()


def test_real_sdk_to_memory_only(monkeypatch: pytest.MonkeyPatch) -> None:
    """Real transpilation, backend, PUB serialization and options. No network or account."""
    for name in ("qiskit", "qiskit_aer", "qiskit_ibm_runtime", "qiskit_qasm3_import"):
        pytest.importorskip(name)
    if sys.version_info[:2] != (3, 12) or any(g.version(k) != v for k, v in g.PINS.items()):
        pytest.skip("requires the pinned rehearsal stack")
    from qiskit.primitives.containers import BitArray, DataBin, PrimitiveResult, SamplerPubResult
    from qiskit_ibm_runtime.ibm_backend import IBMBackend
    from qiskit_ibm_runtime.json import RuntimeDecoder, RuntimeEncoder
    from qiskit_ibm_runtime.utils.backend_decoder import configuration_from_server_data
    from requests import Session

    sim, _ = g.device("fake_fez")
    cfg = json.loads((Path(sim.dirname) / sim.conf_filename).read_bytes())
    cal = json.loads((Path(sim.dirname) / sim.props_filename).read_bytes())
    cal.update(backend_name=g.DEVICE, last_update_date=(datetime.now(UTC) - timedelta(minutes=5)).isoformat())
    state = NS(sends=0, reads=0, seconds=0, pin="")
    session: Any = Session()
    session.base_url = "https://example.invalid"
    client = NS(_instance="local", _session=session,
                cloud_usage=lambda: dict(usage_consumed_seconds=70, usage_allocation_seconds=100),
                backend_configuration=lambda *a, **kw: deepcopy(cfg), backend_properties=lambda *a, **kw: deepcopy(cal),
                backend_status=lambda name: dict(backend_name=name, backend_version="1", operational=True,
                                                 status_msg="active", pending_jobs=0))
    service: Any = NS(_api_clients={"local": client}, _get_api_client=lambda _: client)
    b = IBMBackend(configuration_from_server_data(deepcopy(cfg)), service, client, instance="local")
    output = PrimitiveResult([SamplerPubResult(DataBin(c=BitArray.from_samples(list(s), num_bits=1)))
                              for s in words()], metadata={"version": 2})
    job = NS(job_id=lambda: JOB, instance="local", backend=lambda: b, primitive_id="sampler", private=False,
             result=lambda: output, usage=lambda: state.seconds, status=lambda: "DONE")

    def send(**kw: Any) -> Any:
        assert kw["program_id"] == "sampler" and not kw.get("dry_run")
        assert kw["options"]["max_execution_time"] == 19 and kw["options"]["private"] is False
        assert session.max_redirects == 0 and session.get_adapter(session.base_url).max_retries.total == 0
        assert (g.JOURNAL / "attempt.json").exists() and (g.JOURNAL / "intent.json").exists()
        state.sends += 1
        job.inputs = json.loads(json.dumps(kw["inputs"], cls=RuntimeEncoder), cls=RuntimeDecoder)
        return job

    def fetch(identity: str) -> Any:
        assert identity == JOB and (g.JOURNAL / "receipt.json").exists()
        state.reads += 1
        return job

    def answer(prompt: str = "") -> str:
        if prompt:
            return "REVIEWED WE-AB-3"
        state.pin = g.digest((g.JOURNAL / "intent.json").read_bytes())
        return "APPROVE WE-AB-3 19s " + state.pin

    service.backend = lambda name: b if name == g.DEVICE else forbidden()
    service._run, service.job = send, fetch
    monkeypatch.setattr(g, "check_source", lambda c: None if c == COMMIT else forbidden())
    monkeypatch.setattr(g.weab2_live, "connect", lambda t: service if t == "placeholder" else forbidden())
    monkeypatch.setenv("QISKIT_IBM_TOKEN", "placeholder")
    monkeypatch.setattr("builtins.input", answer)
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    with pytest.raises(g.Reject, match="usage pending"):
        g.launch(COMMIT)
    with pytest.raises(g.Reject, match="prior reservation"):
        g.launch(COMMIT)
    state.seconds = 14
    result = g.collect(JOB, state.pin, service)
    assert result["return"]["score"]["verdict"] == "PASS"
    assert (state.sends, state.reads) == (1, 2)
    assert g.verify(g.weab2_live.read(g.JOURNAL / "job.json"), JOB, state.pin) == result
    assert all(b"placeholder" not in f.read_bytes() for f in g.JOURNAL.rglob("*.json"))


@pytest.mark.parametrize("fault", ["cancel", "drift", "unknown", "modified"])
def test_one_attempt_after_failure(fault: str, monkeypatch: pytest.MonkeyPatch) -> None:
    plan = synthetic_plan()
    sent: list[int] = []
    native = [row["qasm3"][1] for row in plan["circuits"]]
    calls: list[int] = []

    def stage(b: Any, c: str) -> tuple[g.Data, list[str]]:
        calls.append(1)
        cur = deepcopy(plan)
        if fault == "drift" and len(calls) == 2:
            cur["allocation"]["limit_s"] = 71
        return cur, native

    def approve(prompt: str = "") -> str:
        if prompt:
            return "REVIEWED WE-AB-3"
        if fault == "modified":
            (g.JOURNAL / "intent.json").write_bytes(g.encode({"device": "changed"}))
        return "no" if fault == "cancel" else "APPROVE WE-AB-3 19s " + g.digest(g.encode(plan))

    def send(circuits: list[str], shots: int) -> None:
        assert circuits == native and shots == 3072
        assert (g.JOURNAL / "attempt.json").is_file()
        sent.append(1)
        raise TimeoutError("uncertain")

    monkeypatch.setitem(sys.modules, "qiskit", NS(qasm3=NS(dumps=str)))
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    monkeypatch.setattr(g, "check_source", lambda c: None)
    monkeypatch.setattr(g, "submission", stage)
    monkeypatch.setattr(g, "sampler", lambda *a: NS(run=send))
    monkeypatch.setattr(g.weab2_live, "connect", lambda t: NS(backend=lambda name: object()))
    monkeypatch.setenv("QISKIT_IBM_TOKEN", "placeholder")
    monkeypatch.setattr("builtins.input", approve)
    with pytest.raises(TimeoutError if fault == "unknown" else g.Reject):
        g.launch(COMMIT)
    with pytest.raises(g.Reject, match="prior reservation"):
        g.launch(COMMIT)
    assert len(sent) == int(fault == "unknown")
    assert not (g.JOURNAL / "receipt.json").exists()


def test_cli_does_not_echo_secrets(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(sys, "argv", ["xc", "--live", COMMIT, "--token", "synthetic-example"])
    with pytest.raises(SystemExit):
        g.main()
    assert "synthetic-example" not in capsys.readouterr().err


def test_forecast_matches_frozen_table() -> None:
    means = [Fraction(v) for v in ("3036.75", "35.25", "1536", "3036.75", "3036.75", "35.25",
                                   "2036.25", "2536.5", "1035.75", "535.5", "3036.75", "35.25")]
    assert [Fraction(row["mean"]) for row in g.score(batch())["rows"]] == means
