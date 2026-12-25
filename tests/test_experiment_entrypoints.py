"""Entry points must import without optional quantum packages and refuse closed jobs before connecting."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from simtheory.quantum import hardware as hw
from simtheory.quantum import record as R
from simtheory.quantum import schwinger_v1 as V

ROOT = Path(__file__).resolve().parents[1]


def test_quantum_experiments_import_with_sdk_blocked():
    # A fresh interpreter catches eager transitive imports even in the Qiskit-enabled CI job.
    probe = """
import importlib, json, sys
for package in ('qiskit', 'qiskit_aer', 'qiskit_ibm_runtime'):
    sys.modules[package] = None
broken = {}
for module in sys.argv[1:]:
    try:
        importlib.import_module(module)
    except ImportError as exc:
        broken[module] = str(exc)
print(json.dumps(broken))
"""
    modules = ("qblock_freeze_circuits", "schwinger_plan", "schwinger_run", "schwinger_noise_run",
               "walk_hardware_plan", "walk_hardware_run", "walk_momentum_plan", "walk_momentum_run")
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(ROOT / "src"), str(ROOT / "experiments")]))
    r = subprocess.run([sys.executable, "-c", probe, *modules], cwd=ROOT, env=env,
                       capture_output=True, text=True, timeout=90, check=True)
    assert json.loads(r.stdout.strip().splitlines()[-1]) == {}


@pytest.mark.parametrize("flags", [[], ["--replication"]], ids=["first", "replication"])
def test_position_walk_registration_is_closed_before_backend(flags, monkeypatch):
    from experiments import walk_hardware_run as walk

    monkeypatch.setattr(hw, "get_backend", lambda *a: pytest.fail("backend requested for a closed hardware run"))
    monkeypatch.setattr(sys, "argv", ["walk", "--backend", "ibm", *flags])
    with pytest.raises(SystemExit, match="closed"):
        walk.main()


@pytest.mark.parametrize("runner", ["walk", "schwinger"])
@pytest.mark.parametrize("side", [False, True], ids=["records", "calibration"])
def test_collision_refused_before_snapshot_work(runner, side, tmp_path, monkeypatch):
    from experiments import schwinger_run, walk_hardware_run

    out = str(tmp_path / "test.jsonl")
    sentinel = Path(R.calibration_path(out) if side else out)
    sentinel.write_bytes(b"saved")
    monkeypatch.setattr(hw, "get_backend", lambda *a: pytest.fail("backend requested despite collision"))
    with pytest.raises(SystemExit, match="never overwritten"):
        if runner == "walk":
            monkeypatch.setattr(sys, "argv", ["walk", "--out", out])
            walk_hardware_run.main()
        else:
            schwinger_run.run_snapshot("fake_fez", V.PREREG_V2, out)
    assert sentinel.read_bytes() == b"saved" and list(tmp_path.iterdir()) == [sentinel]


@pytest.mark.parametrize("content", ["{", "null", "{}", '{"prereg":null}'])
def test_unreadable_run_is_invalid_before_circuit_audit(content, tmp_path, monkeypatch):
    from experiments import schwinger_run

    path = tmp_path / "broken.jsonl"
    path.write_text(content)
    monkeypatch.setattr(schwinger_run, "hardware_audit", lambda *a: pytest.fail("audited invalid input"))
    assert schwinger_run.check(str(path)) == "INVALID"
