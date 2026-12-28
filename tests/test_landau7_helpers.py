"""Regression checks for shared preparation and worker selection."""

import os
import runpy
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import pytest

from experiments import walk_crossed_differential as fb
from experiments import walk_landau7_mutants as mutants
from experiments import walk_radiate9 as radiation
from simtheory import experiment_workers as workers
from simtheory import walk_landau7 as prep
from simtheory import walk_light_xb6 as light

ROOT = Path(__file__).resolve().parents[1]


def test_runners_and_generator_load_without_other_experiments(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "path", sys.path.copy())
    for name in ("experiments", "walk_landau7", "walk_light6", "experiments.walk_landau7", "experiments.walk_light6"):
        monkeypatch.setitem(sys.modules, name, None)
    seven = runpy.run_path(str(ROOT / "experiments/walk_landau7.py"))
    nine = runpy.run_path(str(ROOT / "experiments/walk_radiate9.py"))
    fixture = runpy.run_path(str(ROOT / "tests/fixtures/generate_walk_light_turn.py"))
    for name in ("angles", "packet", "harper", "project", "normalized", "TAU"):
        assert seven[name] is getattr(prep, name)
    for name in ("angles", "packet"):
        assert nine[name] is seven[name]
    assert fixture["xb"] is light
    for module in (seven, nine, fixture):
        module["freeze"]()
    nine["launch"](16)  # Also detect delayed imports hidden in launch.


@pytest.mark.parametrize("q", (16, 32))
def test_centered_integer_packet(q):
    raw = prep.packet(q, prep.angles(1, q))
    padded = radiation.launch(q)
    assert padded.shape == (4, 96, 96, q // 2) and padded.dtype == object
    edge = (96 - q) // 2
    window = padded[:, edge:-edge, edge:-edge]
    np.testing.assert_array_equal(window, raw)
    assert any(window.flat) and all(type(x) is int for x in window.flat)
    window.fill(0)
    assert not padded.any()


def test_fixture_still_checks_xb6(monkeypatch, tmp_path):
    monkeypatch.setattr(sys, "path", sys.path.copy())
    fixture = runpy.run_path(str(ROOT / "tests/fixtures/generate_walk_light_turn.py"))
    changed = tmp_path / light.REG.name
    changed.write_bytes(light.REG.read_bytes() + b" ")
    freeze = light.freeze
    monkeypatch.setattr(light, "freeze", lambda: freeze(changed))
    with pytest.raises(ValueError, match="XB-6 registration mismatch"):
        fixture["freeze"]()


def test_live_mutant_source_and_shared_seam(monkeypatch, tmp_path):
    unit = mutants.FILES["X"]
    body = unit.read_text()
    assert sha256(body.encode()).hexdigest() == "b1c00b7ed465ffbb68a65f9dd6c23ab920099d601da892758f264c1bce811d6a"
    assert unit.shared == Path(prep.__file__)
    source = unit.shared.read_text(encoding="utf-8")
    assert len(mutants.EDITS) == 27
    seam_edits = []
    for label, key, old, new, probe in mutants.EDITS:
        assert old != new and mutants.FILES[key].read_text(encoding="utf-8").count(old) == 1, label
        if probe == "seam":
            seam_edits.append(label)
            assert source.count(old) == 1
            assert not mutants.evaluate(key, body.replace(old, new), probe)
    assert seam_edits == ["wrong-holonomy", "twice-flux"]
    assert mutants.probe(prep, "seam")
    altered = tmp_path / "changed.py"
    altered.write_text(source.replace("ty - TAU", "ty + TAU"), encoding="utf-8")
    monkeypatch.setattr(unit, "shared", altered)
    with pytest.raises(ValueError, match="source drift"):
        unit.read_text()


@pytest.mark.parametrize("bad", ("", "0", "000", "-1", "+2", " 1", "1.0", "1_0", "two", "１"))
def test_invalid_workers(monkeypatch, bad):
    monkeypatch.setenv("ST_WORKERS", bad)
    with pytest.raises(ValueError, match="ST_WORKERS"):
        workers.worker_pool(4)


@pytest.mark.parametrize(("value", "default"), [(None, 1), ("1", 4), ("01", 9)])
def test_no_pool_for_one(monkeypatch, value, default):
    def forbidden(**kwargs):
        pytest.fail("unexpected process pool")

    monkeypatch.setattr(workers, "ProcessPoolExecutor", forbidden)
    monkeypatch.delenv("ST_WORKERS", raising=False)
    if value is not None:
        monkeypatch.setenv("ST_WORKERS", value)
    with workers.worker_pool(default) as pool:
        assert list(pool.map(lambda n: (os.getpid(), n), [3, 1, 2])) == [(os.getpid(), n) for n in (3, 1, 2)]
        with pytest.raises(ZeroDivisionError):
            list(pool.map(lambda n: 1 / n, [1, 0]))


def test_default_override_and_limit(monkeypatch):
    monkeypatch.setattr(workers, "ProcessPoolExecutor", lambda *, max_workers: max_workers)
    monkeypatch.delenv("ST_WORKERS", raising=False)
    assert workers.worker_pool(4) == 4
    assert workers.worker_pool(7, limit=9) == 7
    monkeypatch.setenv("ST_WORKERS", "2")
    assert workers.worker_pool(4) == workers.worker_pool(1, limit=24) == 2
    monkeypatch.setenv("ST_WORKERS", "100")
    assert workers.worker_pool(4) == 4
    assert workers.worker_pool(4, limit=9) == 9


def test_serial_differential_reports_registration_order(monkeypatch):
    monkeypatch.setenv("ST_WORKERS", "1")
    seen = []

    def run(case):
        seen.append(case)
        return case

    monkeypatch.setattr(fb, "run_case", run)
    monkeypatch.setattr(fb, "report", tuple)
    assert fb.main() == fb.ref.CASES
    assert seen == sorted(fb.ref.CASES, key=lambda case: -case.L)


def test_serial_radiation_order(monkeypatch):
    monkeypatch.setenv("ST_WORKERS", "1")
    seen = []
    reports = []

    def run(case):
        seen.append(case)
        return case

    def report(q, off, on):
        reports.append((q, off, on))
        return True

    monkeypatch.setattr(radiation, "paired", run)
    monkeypatch.setattr(radiation, "report", report)
    radiation.run()
    assert seen == [(32, False), (32, True), (16, False), (16, True)]
    assert reports == [(q, (q, False), (q, True)) for q in (16, 32)]
