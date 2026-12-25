"""Shared IBM device selection, provenance and sampling for the quantum runners."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from qiskit import QuantumCircuit

SEED_TRANSPILER = 11
SEED_SIMULATOR = 2026


def get_backend(name: str, exclude: tuple[str, ...] = ()) -> tuple[Any, str]:
    if name.startswith("fake_"):
        from qiskit_ibm_runtime import fake_provider
        cls = getattr(fake_provider, "Fake" + name[5:].capitalize())
        return cls(), "fake-snapshot"
    if name != "ibm":
        sys.exit("hardware runs pick the device by the pre-registered rule: use --backend ibm (least busy eligible "
                 "Heron r2+ device at submission); a hand-picked device is refused")
    from qiskit_ibm_runtime import QiskitRuntimeService
    token = os.environ.get("QISKIT_IBM_TOKEN")
    if not token:
        sys.exit("set QISKIT_IBM_TOKEN to your IBM Quantum API key (see the run note for steps)")
    kw: dict[str, Any] = {"channel": "ibm_quantum_platform", "token": token}
    if os.environ.get("QISKIT_IBM_INSTANCE"):
        kw["instance"] = os.environ["QISKIT_IBM_INSTANCE"]
    service = QiskitRuntimeService(**kw)
    return pick_device(service.backends(operational=True, simulator=False), exclude), "hardware"


def pick_device(backends: list[Any], exclude: tuple[str, ...] = ()) -> Any:
    """The registered device rule: least busy eligible Heron r2+ device, minus the replication's excluded ones."""
    eligible = [b for b in backends if heron_r2_plus(b) and b.name not in exclude]
    if not eligible:
        sys.exit("no operational Heron r2+ device is available to this account"
                 + (f" other than {', '.join(exclude)}" if exclude else "") + "; nothing was submitted")
    queue = {b.name: b.status().pending_jobs for b in eligible}
    print("eligible devices and pending jobs:", queue)
    return min(eligible, key=lambda b: queue[b.name])


def heron_r2_plus(backend: Any) -> bool:
    """PREREG device rule: IBM Heron revision 2 or newer."""
    proc = getattr(backend, "processor_type", None) or {}
    return proc.get("family") == "Heron" and float(proc.get("revision", 0)) >= 2


def calibration_blob(backend: Any) -> bytes:
    """The backend's full calibration data as canonical JSON bytes (stored beside the records, gzipped)."""
    try:
        props = backend.properties()
        blob = props.to_dict() if props is not None else {}
    except Exception:  # noqa: BLE001 - some backends expose no properties
        blob = {}
    return json.dumps(blob, sort_keys=True, default=str, separators=(",", ":")).encode()


def _windows_module_alias(name: str, source: Path) -> bool:
    """Accept only a relative spelling of the same four entries, including real 8.3 names."""
    parts = name.replace("\\", "/").split("/")
    if len(parts) != 4 or ":" in name or any(p in ("", ".", "..") for p in parts):
        return False
    parent = source.parents[3]
    for part, long_name in zip(parts, source.parts[-4:], strict=True):
        target = parent / long_name
        if part != long_name:
            # Check both identity (no redirect or case-sensitive twin) and the
            # expanded name (a different hard link is a different index path).
            alias = parent / part
            try:
                if not os.path.samestat(alias.lstat(), target.lstat()) or alias.resolve(strict=True) != target:
                    return False
            except FileNotFoundError:
                return False
        parent = target
    return True


def _source_commit() -> str:
    """Name only the checkout that supplied this module. Unknown provenance cannot authorize a run."""
    module = "src/simtheory/quantum/hardware.py"
    try:
        source = Path(__file__).resolve(strict=True)
        if Path(*source.parts[-4:]) != Path(module):
            return ""  # Installed wheel, not this project's source tree.
        root = source.parents[3]
        # A calling hook or shell may point Git at another checkout or index despite cwd.
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}

        def git(*args: str) -> str:
            result = subprocess.run(["git", *args], cwd=root, env=env, capture_output=True, encoding="utf-8")
            result.check_returncode()
            return result.stdout

        top, commit = git("rev-parse", "--show-toplevel", "--verify", "HEAD^{commit}").splitlines()
        # File identity survives drive case, slash direction and 8.3 paths.
        checkout = Path(top)
        if not checkout.is_absolute() or not checkout.samefile(root) or not re.fullmatch("[0-9a-f]{40}", commit):
            return ""  # Includes unversioned copies inside an unrelated repository.
        # Git status can silently omit assume-unchanged and skip-worktree entries.
        indexed = git("ls-files", "-v", "--", "src", "experiments").splitlines()
        if any(not row.startswith("H ") for row in indexed):
            return ""
        if f"H {source.relative_to(root).as_posix()}" not in indexed:
            if os.name != "nt" or not any(_windows_module_alias(row[2:], source) for row in indexed):
                return ""
        status = git("status", "--porcelain=v2", "--branch", "--untracked-files=all",
                     "--", "src", "experiments").splitlines()
        if f"# branch.oid {commit}" not in status:
            return ""  # HEAD changed between checks, or the status response is incomplete.
        return commit + ("+dirty" if any(not row.startswith("# ") for row in status) else "")
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError):
        return ""


def software_info() -> dict[str, str]:
    import platform

    import qiskit
    import qiskit_aer
    import qiskit_ibm_runtime
    return {"python": platform.python_version(), "qiskit": qiskit.__version__, "qiskit_aer": qiskit_aer.__version__,
            "qiskit_ibm_runtime": qiskit_ibm_runtime.__version__, "repo_commit": _source_commit()}


def sample(backend: Any, kind: str, circuits: list[QuantumCircuit], shots: int, *,
           announce: bool = False) -> tuple[list[dict[str, int]], str]:
    """Return counts in circuit order and the job ID. Momentum reports the ID before waiting."""
    if kind == "fake-snapshot":
        from qiskit_aer import AerSimulator
        sim = AerSimulator.from_backend(backend, seed_simulator=SEED_SIMULATOR)
        res = sim.run(circuits, shots=shots).result()
        return [res.get_counts(i) for i in range(len(circuits))], "aer-local"
    from qiskit_ibm_runtime import SamplerV2
    job = SamplerV2(mode=backend).run(circuits, shots=shots)
    if announce:
        print(f"submitted job {job.job_id()} on {backend.name}; waiting for the result", flush=True)
    out = job.result()
    return [getattr(pub.data, c.cregs[0].name).get_counts() for pub, c in zip(out, circuits)], job.job_id()
