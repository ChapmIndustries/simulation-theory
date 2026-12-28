"""Regression checks for the XB-6 code shared with the instability experiment."""

import runpy
import sys
from pathlib import Path

import pytest

from experiments import walk_light6_mutants as mutants
from simtheory import walk_light_xb6 as xb

ROOT = Path(__file__).resolve().parents[1]


def test_runners_share_helpers_without_sibling_imports(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    for name in (
        "experiments",
        "walk_light6",
        "walk_instability",
        "experiments.walk_light6",
        "experiments.walk_instability",
    ):
        monkeypatch.setitem(sys.modules, name, None)
    wave = runpy.run_path(str(ROOT / "experiments/walk_light6.py"))
    ea = runpy.run_path(str(ROOT / "experiments/walk_instability.py"))
    assert ea["xb"] is xb
    assert wave["np"] is xb.np
    assert wave["REG"] == xb.REG == ROOT / "runs/2026-12-26_walk_light6_REGISTRATION.md"
    for name in ("freeze", "dual", "tangent", "cosine", "flag", "CASES", "History", "start", "spectral", "residual"):
        assert wave[name] is getattr(xb, name)
    ea["freeze"]()


def test_ea_enforces_xb6_plan(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    from experiments import walk_instability as ea

    altered = tmp_path / xb.REG.name
    altered.write_bytes(xb.REG.read_bytes() + b" ")
    freeze = xb.freeze
    monkeypatch.setattr(xb, "freeze", lambda: freeze(altered))
    with pytest.raises(ValueError, match="XB-6 registration mismatch"):
        ea.freeze()


def test_mutants_edit_the_shared_source() -> None:
    assert mutants.SOURCE == Path(xb.__file__).resolve()
    source = mutants.SOURCE.read_text(encoding="utf-8")
    assert len(mutants.EDITS) == 34
    for label, old, new, _ in mutants.EDITS:
        assert old != new and source.count(old) == 1, label
    # A tangent change must reach the spectrum probe without changing live code.
    old, new, observation = next(edit[1:] for edit in mutants.EDITS if edit[0] == "reversed kick")
    assert not mutants.exercise(source.replace(old, new), observation)
    assert mutants.probe(xb, observation)
