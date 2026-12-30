"""WC read-only preflight. Import preflight(name, service, ...) with a supplied service.

No login, submission or refresh of a fake backend from a provider.
The command line only exercises offline calibration fixtures.
"""

from __future__ import annotations

from datetime import UTC, datetime
from importlib.metadata import version
from math import isfinite
from types import SimpleNamespace
from typing import Any

from simtheory.quantum import h2_draft as tc
from simtheory.quantum import heh_draft as wc

# A new review and a new registration are needed to change this offline decision.
OFFLINE_QUALIFIED = False


class CalibrationError(ValueError):
    """Locally generated diagnostics safe to show to the caller."""


def pair_noise(props: Any) -> Any:
    """Use the refreshed properties, not possibly cached Target error entries."""
    from qiskit_aer.noise import NoiseModel
    from qiskit_aer.noise.device import basic_device_gate_errors, basic_device_readout_errors

    pair = set(tc.PAIR)
    local = SimpleNamespace(qubits=props.qubits, gates=[
        g for g in props.gates if set(g.qubits) <= pair and g.gate in ("cz", "sx", "x", "rz")
    ])
    noise = NoiseModel()
    for name, wires, err in basic_device_gate_errors(local):
        noise.add_quantum_error(err, name, wires)
    for wires, err in basic_device_readout_errors(local):
        if set(wires) <= pair:
            noise.add_readout_error(err, wires)
    return noise


def inspect_pair(backend: Any, props: Any, now: datetime, reasons: list[str]) -> None:
    """Check each timestamp independently. SI units from the Runtime accessors."""
    def dated(stamp: datetime) -> None:
        if stamp.utcoffset() is None or not 0 <= (now - stamp).total_seconds() <= 86400:
            reasons.append("stale, undated or future calibration")

    def value(label: str, entry: Any, limit: float | None = None) -> float:
        x, date = entry
        if type(x) not in (int, float) or not isfinite(x) or x < 0 or (x == 0 if limit is None else x > 1):
            raise CalibrationError(f"invalid {label}")
        dated(date)
        if limit is not None and x > limit:
            reasons.append(f"{label} > {limit:g}")
        return float(x)

    def gate(name: str, qs: tuple[int, ...], limit: float) -> None:
        if not props.is_gate_operational(name, qs):
            reasons.append(f"faulty {name}{qs}")
        error = value(f"{name}{qs}", props.gate_property(name, qs, "gate_error"), limit)
        length = value("gate length", props.gate_property(name, qs, "gate_length"))
        print(name, qs, "error", error, "ns", length*1e9)

    print("backend", backend.name, "pair", tc.PAIR, "snapshot", props.last_update_date)
    dated(props.last_update_date)
    if not backend.status().operational:
        reasons.append("backend unavailable")
    for q in tc.PAIR:
        if not props.is_qubit_operational(q):
            reasons.append(f"faulty qubit {q}")
        t1 = value("T1", props.qubit_property(q, "T1"))
        t2 = value("T2", props.qubit_property(q, "T2"))
        ro = value(f"readout q{q}", props.qubit_property(q, "readout_error"), .02)
        flip = [value(key, props.qubit_property(q, key), 1.) for key in ("prob_meas1_prep0", "prob_meas0_prep1")]
        if abs(sum(flip)/2-ro) > 1e-6:
            reasons.append("inconsistent assignment data")
        if t2 > 2*t1:
            reasons.append("T2 exceeds 2 T1")
        print("q", q, "T1 T2 us", 1e6*t1, 1e6*t2, "readout", ro, "1|0 0|1", *flip)
        for name in ("sx", "x"):
            gate(name, (q,), .002)
    if not backend.target.instruction_supported("cz", tc.PAIR):
        for pair in (tc.PAIR, tc.PAIR[::-1]):
            if backend.target.instruction_supported("ecr", pair):
                gate("ecr", pair, .01)
        raise CalibrationError("fixed CZ layout unavailable, ECR substitution prohibited")
    gate("cz", tc.PAIR, .01)
    if backend.target.instruction_supported("cz", tc.PAIR[::-1]):
        gate("cz", tc.PAIR[::-1], .01)


def preflight(name: str, service: Any, *, timing: tuple[int, float, float] | None = None,
              cap_verified: bool = False) -> bool:
    """Return GO for review only. A missing external timing proof always blocks GO."""
    reasons: list[str] = []
    if not OFFLINE_QUALIFIED:
        reasons.append("offline qualification absent")
    if cap_verified is not True:
        reasons.append("no independently enforced cap")
    try:
        if timing is None:
            reasons.append("no timing proof")
        else:
            print("seconds upper bound", wc.wc_budget(*timing))
    except (TypeError, ValueError, OverflowError):
        reasons.append("invalid timing or >=20 s")
    try:
        for package, expected in (("qiskit", "2.6.3"), ("qiskit-aer", "0.18.4"),
                                  ("qiskit-ibm-runtime", "0.53.0"), ("numpy", "2.3.5")):
            if version(package) != expected:
                raise CalibrationError(f"unsupported {package} version")
        backend = service.backend(name)
        if name != "ibm_fez" or backend.name != name:
            reasons.append("unregistered backend or fixture")
        props = backend.properties(refresh=True)
        expected_name = "ibm_fez" if name in ("fake_fez", "degraded") else name
        if props is None or props.backend_name != expected_name:
            raise CalibrationError("missing or mismatched properties")
        inspect_pair(backend, props, datetime.now(UTC), reasons)
        circuits = wc.compile_wc(backend.target)
        pop = wc.channel_probs(circuits, pair_noise(props))
        hits, lo, hi = wc.wc_predict(pop)
        print("model hits", hits, "/4096 p", hits/4096, "Wilson95", lo, hi)
        print("model population scores", wc.wc_points(pop))
        if not lo >= .90:
            reasons.append("predicted lower bound < 0.90")
    except Exception as exc:
        # Avoid printing credential-bearing provider error strings.
        detail = str(exc) if isinstance(exc, CalibrationError) else type(exc).__name__
        reasons.append("calibration or model unavailable: " + detail)
    print("HOLD | " + " | ".join(dict.fromkeys(reasons)) if reasons else "GO | review only")
    return not reasons


def fixture(degraded: bool) -> Any:
    from qiskit_ibm_runtime.fake_provider import FakeFez
    from qiskit_ibm_runtime.models import BackendProperties

    fake = FakeFez()
    if not degraded:
        return fake
    data = fake.properties().to_dict()
    for gate in data["gates"]:
        if gate["gate"] == "cz" and set(gate["qubits"]) == set(tc.PAIR):
            for item in gate["parameters"]:
                if item["name"] == "gate_error":
                    item["value"] = .04
    for q in tc.PAIR:
        for param in data["qubits"][q]:
            if param["name"] in ("readout_error", "prob_meas0_prep1", "prob_meas1_prep0"):
                param["value"] = .045
            elif param["name"] in ("T1", "T2"):
                param["value"] *= .25

    def properties(*, refresh: bool) -> Any:
        if refresh is not True:
            raise RuntimeError("refresh required")
        return BackendProperties.from_dict(data)

    return SimpleNamespace(name="degraded", target=fake.target, properties=properties, status=fake.status)


def demo(degraded: bool) -> bool:
    backend = fixture(degraded)
    return preflight(backend.name, SimpleNamespace(backend=lambda name: backend), timing=(2, 350., 2.))


if __name__ == "__main__":
    for degraded in (False, True):
        if demo(degraded):
            raise RuntimeError("unexpected GO")
