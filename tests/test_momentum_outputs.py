"""Momentum snapshot paths and exclusive publication. No Qiskit, device or archived writes."""

import gzip
import os
import sys
import warnings
from pathlib import Path

import pytest

from simtheory.quantum import momentum_record as MR
from simtheory.quantum import momentum_run as run
from simtheory.quantum import record as R


@pytest.fixture
def plan(monkeypatch):
    pytest.importorskip("numpy")
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "experiments"))
    with warnings.catch_warnings():
        import walk_momentum_plan

        monkeypatch.setattr(walk_momentum_plan, "exact_tables", lambda ticks: None)
        monkeypatch.setattr(walk_momentum_plan, "coverage", lambda pre, trials: None)
        yield walk_momentum_plan


@pytest.mark.parametrize("version", ["v1", "v2"])
def test_default_plan_uses_new_directories_and_quick_writes_nothing(plan, tmp_path, monkeypatch, version):
    monkeypatch.chdir(tmp_path)
    seen = []
    monkeypatch.setattr(plan, "dry_run", lambda name, pre, directory: seen.append(directory))
    argv = ["plan", "--registration", version]
    monkeypatch.setattr(sys, "argv", [*argv, "--quick"])
    plan.main()
    assert seen == [None] and not list(tmp_path.iterdir())
    monkeypatch.setattr(sys, "argv", argv)
    plan.main()
    plan.main()
    _, first, second, third, fourth = seen
    assert first == second and third == fourth and first != third
    for directory in (first, third):
        assert Path(directory).is_dir() and Path(directory).resolve().parent == tmp_path / "runs/snapshots"


def test_plan_preflights_second_backend_before_first_simulation(plan, tmp_path, monkeypatch):
    sentinel = tmp_path / "walk_momentum_v2_fake_torino.calibration.json.gz"
    sentinel.write_bytes(b"saved")
    monkeypatch.setattr(sys, "argv", ["plan", "--registration", "v2", "--outdir", str(tmp_path)])
    monkeypatch.setattr(plan, "exact_tables", lambda ticks: pytest.fail("started work before checking both outputs"))
    with pytest.raises(SystemExit, match="never overwritten"):
        plan.main()
    assert list(tmp_path.iterdir()) == [sentinel] and sentinel.read_bytes() == b"saved"


@pytest.mark.parametrize("sidecar", [False, True], ids=["records", "calibration"])
def test_explicit_output_refused_before_backend_lookup(tmp_path, monkeypatch, sidecar):
    out = str(tmp_path / "chosen.jsonl")
    sentinel = Path(R.calibration_path(out) if sidecar else out)
    sentinel.write_bytes(b"saved")
    monkeypatch.setattr(run.hw, "get_backend", lambda *args: pytest.fail("backend lookup before collision check"))
    with pytest.raises(SystemExit, match="never overwritten"):
        run.dry_run("fake_fez", MR.PREREG, None, out=out)
    assert list(tmp_path.iterdir()) == [sentinel] and sentinel.read_bytes() == b"saved"


def test_standalone_paths_avoid_all_five_archives_and_publish_complete_pairs(tmp_path):
    from simtheory.quantum.snapshot import write_snapshot

    archive = Path(__file__).resolve().parents[1] / "runs" / "quantum"
    tracked = {p.name for p in archive.glob("*walk_momentum*fake*.jsonl")}
    for pre in (MR.PREREG, MR.PREREG_V2):
        for name in ("fake_fez", "fake_torino", "fake_marrakesh"):
            out = run.snapshot_path(name, pre, str(tmp_path))
            assert Path(out).name not in tracked
            records = [{"backend": name, "registration": pre["id"]}]
            write_snapshot(out, records, b"shared calibration")
            assert R.load(out) == records
            with gzip.open(R.calibration_path(out)) as gz:
                assert gz.read() == b"shared calibration"
            with pytest.raises(SystemExit, match="never overwritten"):
                run.dry_run(name, pre, str(tmp_path))


@pytest.mark.parametrize("sidecar", [False, True], ids=["records", "calibration"])
def test_competing_file_between_preflight_and_publish_is_preserved(tmp_path, monkeypatch, sidecar):
    from simtheory.quantum.snapshot import write_snapshot

    out = str(tmp_path / "test")
    cal = R.calibration_path(out)
    sentinel = Path(cal if sidecar else out)
    link = os.link

    def race(src, dst):
        if Path(dst) == sentinel:
            sentinel.write_bytes(b"competing file")
        link(src, dst)

    monkeypatch.setattr(os, "link", race)
    with pytest.raises(SystemExit, match="never overwritten"):
        write_snapshot(out, [{"test": 1}], b"calibration")
    assert sentinel.read_bytes() == b"competing file"
    if sidecar:
        assert not Path(out).exists()
    else:
        with gzip.open(cal) as gz:
            assert gz.read() == b"calibration"
