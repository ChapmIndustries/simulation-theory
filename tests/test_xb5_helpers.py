"""XB-5 helper sharing, fixed-point replay and CB source integrity."""

import json
import runpy
import sys
from hashlib import sha256
from pathlib import Path

import pytest

from experiments import walk_light_differential as cb
from simtheory import walk_light_xb5 as xb

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "tests/fixtures/generate_walk_light_lab.py"


def test_consumers_share_one_implementation(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    # Exercise direct script loading, including the fixture's path setup, outside the checkout.
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "path", sys.path.copy())
    for name in ("experiments", "experiments.walk_light5", "walk_light5"):
        monkeypatch.setitem(sys.modules, name, None)
    runner = runpy.run_path(str(ROOT / cb.RUNNER))
    lab = runpy.run_path(str(LAB))
    differential = runpy.run_path(str(ROOT / "experiments/walk_light_differential.py"))
    assert lab["xb"] is differential["xb"] is cb.xb is xb
    assert lab["JOBS"] == xb.DRIVEN == cb.DRIVES
    assert xb.STANDING == cb.WAVES
    assert runner["REG"] == xb.REG == ROOT / "runs/2026-12-26_walk_light5_REGISTRATION.md"
    for name in (
        "freeze", "div", "cos", "sin", "roots", "cutoff", "prediction", "plasma", "pattern", "launch",
        "sheets", "read", "extract", "standing_fit", "spatial_fit", "fmt", "Q", "PI", "History",
    ):
        assert runner[name] is getattr(xb, name)
    xb.freeze()
    altered = tmp_path / xb.REG.name
    altered.write_bytes(xb.REG.read_bytes() + b" ")
    with pytest.raises(ValueError, match="XB-5 registration mismatch"):
        xb.freeze(altered)


def test_rounding_and_driven_readout() -> None:
    assert [xb.div(i, 2) for i in (-5, -3, -1, 1, 3, 5)] == [-2, -2, 0, 0, 2, 2]
    with pytest.raises(ValueError, match="positive divisor"):
        xb.div(0, 0)
    fixture = LAB.with_name("walk_light_lab.json").read_bytes()
    assert sha256(fixture).hexdigest() == "5ee081587288f7e9567c10265482858d40ee1c971893c4480faf04670ef2466c"
    cases = json.loads(fixture)["cases"]
    for (s, upper), case in zip(xb.DRIVEN, cases, strict=True):
        assert (case["s"], case["upper"]) == (s, upper)
        rows = tuple(tuple(map(int, row)) for row in case["q80"])
        grid = xb.launch(s, 24, 0, xb.FULL)
        assert xb.read(grid) == rows[0]
        assert xb.read(grid.step(xb.sheets(1, upper))) == rows[1]
        channels = xb.extract(rows[1:], s, upper)
        assert channels == tuple(tuple(map(int, row)) for row in case["channels"])
        _, loss, ratio, shape = xb.spatial_fit(channels, upper)
        assert shape and 2500 * loss <= xb.Q and xb.fmt(ratio) == case["ratio"]


def test_cb_checks_every_file_and_keeps_the_frozen_manifest(tmp_path: Path) -> None:
    manifest = cb.verify()
    assert manifest[-1] == ("f6b2e6a1a9720137979c313b3e75d8b61e8ec122d7acc03a98e6893baa605f56", cb.RUNNER)
    paths = [name for _, name in manifest] + [cb.ADDENDUM, cb.HELPER]
    assert len(set(paths)) == 10
    for name in paths:
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / name).read_bytes())
    assert cb.verify_files(tmp_path) == manifest
    for name in paths:
        target = tmp_path / name
        original = target.read_bytes()
        target.write_bytes(bytes([original[0] ^ 1]) + original[1:])
        with pytest.raises(ValueError, match="mismatch"):
            cb.verify_files(tmp_path)
        target.unlink()
        with pytest.raises(FileNotFoundError):
            cb.verify_files(tmp_path)
        target.write_bytes(original)
    assert cb.verify_files(tmp_path) == manifest


def test_cb_rejects_shadow_helper_and_schedule_drift(monkeypatch: pytest.MonkeyPatch) -> None:
    with monkeypatch.context() as patch:
        patch.setattr(xb, "__file__", str(ROOT / cb.RUNNER))
        with pytest.raises(ValueError, match="wrong module " + cb.HELPER):
            cb.verify()
    monkeypatch.setattr(xb, "DRIVEN", xb.DRIVEN[::-1])
    with pytest.raises(ValueError, match="XB-5 schedule"):
        cb.verify()
