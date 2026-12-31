"""WE-AB-4 read-only Fez timing and circuit screen. Use --live or --fake-fez.

GO (exit 0) is the AA numerical screen for review only. Launch stays on
HOLD. This program has no primitive, job, account-write or submission path.
Run python scripts/hw4_preflight.py --fake-fez with the ZD software pins.
Only --live constructs a service. A saved account is used if the
QISKIT_IBM_TOKEN environment variable is absent.
"""

from __future__ import annotations

import logging
import os
import sys
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from simtheory.quantum import gauge_walk_hw4 as hw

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


def screen(live: bool) -> Estimate:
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
        return result
    except Hold:
        raise
    except (Exception, SystemExit):
        # SDK errors can include account details. Never echo an exception.
        raise Hold(stage) from None


def seconds(ps: int) -> str:
    return f"{ps // PS}.{ps % PS:012d}".rstrip("0").rstrip(".") + "s"


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args not in (["--live"], ["--fake-fez"]):
        print("HOLD choose --live or --fake-fez for the read-only AA screen")
        return 1
    live = args == ["--live"]
    label = DEVICE if live else "FakeFez offline"
    level = logging.root.manager.disable
    try:
        logging.disable(sys.maxsize)
        with redirect_stdout(None), redirect_stderr(None):
            result = screen(live)
    except Hold as exc:
        print(f"HOLD {label} {exc}")
        return 1
    finally:
        logging.disable(level)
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
