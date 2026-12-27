"""Check that the two runners can load independently and share the exact XB-4 helpers."""

import runpy
import sys
from pathlib import Path

import pytest

from simtheory import walk_plasma_xb4 as xb4

ROOT = Path(__file__).resolve().parents[1]


def test_runners_share_helpers_without_importing_each_other(monkeypatch: pytest.MonkeyPatch) -> None:
    # Block package and direct-script imports even if another test already loaded a runner.
    for name in ("experiments", "walk_plasma4", "spectral_xb34"):
        monkeypatch.setitem(sys.modules, name, None)
    wave = runpy.run_path(str(ROOT / "experiments/walk_plasma4.py"))
    spectral = runpy.run_path(str(ROOT / "experiments/spectral_xb34.py"))
    assert spectral["xb4"] is xb4
    for name in ("launch", "pattern", "reference", "timing", "freeze"):
        assert wave[name] is getattr(xb4, name)
    assert wave["PLAN"] == xb4.PLAN == ROOT / "runs/2026-12-26_walk_plasma4_REGISTRATION.md"
    spectral["freeze"]()
