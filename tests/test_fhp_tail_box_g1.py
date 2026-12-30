"""Small synthetic tail with exact G1 coverage. Never run a production kernel or write to runs/."""

import json
import sys
from multiprocessing.pool import ThreadPool
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
from simtheory import fhp_tail_box as tb


@pytest.fixture
def tail(monkeypatch, tmp_path):
    monkeypatch.setattr(tb, "RAW", tmp_path)
    monkeypatch.setattr(tb, "OUT", tmp_path / "result.json")
    monkeypatch.setattr(tb, "KERNELS", tmp_path / "kernels.gz")
    monkeypatch.setattr(tb, "BOXES", {128: (1000, 1001, 1002), 64: (10000, 10001, 10002)})
    monkeypatch.setattr(tb, "provenance", lambda: {})
    monkeypatch.setattr(tb, "Pool", ThreadPool)
    monkeypatch.setattr(sys, "argv", ["fhp_tail_box.py", "analyse", "--workers", "1"])
    rng = np.random.default_rng(42)
    tm, am = {}, {}
    for L, seeds in tb.BOXES.items():
        pred = 1e-3 * np.exp(-np.arange(tb.MAXLAG + 1) / L)
        for name in ("pred", "pred_xy", "pred_n", "boltz"):
            tm[f"{name}_{L}"] = pred
        for name in ("full", "full05", "full10", "snd100", "snd112"):
            am[f"{name}_{L}"] = pred
        for seed in seeds:
            c = pred + rng.normal(0, 1e-8, (2, len(pred)))
            c[:, 0] = 0.25
            np.save(tmp_path / f"c_{L}_{seed}_{tb.T_RUN}.npy", c)
    monkeypatch.setattr(tb, "_TEMPLATES", tm)
    monkeypatch.setattr(tb, "_AMEND", am)
    return tmp_path / f"audit_{tb.T_RUN}.json"


JOBS = [[128, 1000, tb.T_RUN], [64, 10000, tb.T_RUN]]


@pytest.mark.parametrize(("audit", "status"), [
    pytest.param(None, "INCOMPLETE", id="missing"),
    pytest.param({"pass": False, "seeds": 2}, "VOID", id="failed"),
    pytest.param({"pass": True, "seeds": 2}, "INCOMPLETE", id="legacy-count-only"),
    pytest.param({"pass": 1, "seeds": 2, "jobs": JOBS}, "INCOMPLETE", id="nonboolean"),
    pytest.param({"pass": True, "seeds": 1, "jobs": JOBS}, "INCOMPLETE", id="wrong-count"),
    pytest.param({"pass": True, "seeds": 2, "jobs": [JOBS[0], JOBS[0]]}, "INCOMPLETE", id="duplicate"),
    pytest.param({"pass": True, "seeds": 2, "jobs": [JOBS[0], [64, 10001, tb.T_RUN]]},
                 "INCOMPLETE", id="same-count-wrong-seed"),
    pytest.param({"pass": True, "seeds": 2, "jobs": [JOBS[0], [128, 10000, tb.T_RUN]]},
                 "INCOMPLETE", id="wrong-box"),
    pytest.param({"pass": True, "seeds": 2, "jobs": [JOBS[0], [64, 10000, tb.T_PILOT]]},
                 "INCOMPLETE", id="wrong-duration"),
])
def test_no_verdict_without_exact_g1(tail, audit, status, capsys):
    if audit is not None:
        tail.write_text(json.dumps(audit))
    with pytest.raises(SystemExit, match=f"^{status} - G1"):
        tb.main()
    assert capsys.readouterr().out == ""
    assert not tb.OUT.exists() and not tb.KERNELS.exists()


def test_bad_json_stops_before_loading(tail, monkeypatch):
    tail.write_text("{")
    monkeypatch.setattr(tb, "load", lambda *args: pytest.fail("loaded kernels before checking G1"))
    with pytest.raises(SystemExit, match="^INCOMPLETE - G1"):
        tb.main()


@pytest.mark.parametrize("row", [[], [64, 10000], [64, 10000, tb.T_RUN, 0]],
                         ids=["empty", "missing-ticks", "extra-field"])
def test_g1_rejects_malformed_rows_even_if_the_plan_matches(tail, row, monkeypatch):
    # A shared schema error in the producer and reader defeats equality alone.
    tail.write_text(json.dumps({"pass": True, "seeds": 1, "jobs": [row]}))
    monkeypatch.setattr(tb, "_audit_jobs", lambda *args: [tuple(row)])
    monkeypatch.setattr(tb, "load", lambda *args: pytest.fail("malformed G1 reached kernel loading"))
    with pytest.raises(SystemExit, match="^INCOMPLETE - G1"):
        tb.main()
    assert not tb.OUT.exists() and not tb.KERNELS.exists()


def test_audit_records_exact_jobs_and_unlocks_analysis(tail, monkeypatch):
    monkeypatch.setattr(tb, "audit_job", lambda job: list(job) in JOBS)
    sys.argv[1] = "audit"
    tb.main()
    audit = json.loads(tail.read_text())
    assert sorted(audit["jobs"]) == sorted(JOBS)
    audit["jobs"].reverse()  # coverage is independent of job order
    tail.write_text(json.dumps(audit))
    sys.argv[1] = "analyse"
    tb.main()
    result = json.loads(tb.OUT.read_text())["result"]
    assert result["overall"] == "tail seen at the predicted size"
    assert result["strict"].startswith("strong confirmation")
    assert result["G1"] == audit


def test_failed_replay_voids_audit_and_analysis(tail, monkeypatch):
    monkeypatch.setattr(tb, "audit_job", lambda job: job[0] == 128)
    for stage in ("audit", "analyse"):
        sys.argv[1] = stage
        with pytest.raises(SystemExit, match="^VOID - G1"):
            tb.main()
    assert json.loads(tail.read_text())["pass"] is False
    assert not tb.OUT.exists() and not tb.KERNELS.exists()


def test_publish_cannot_bypass_g1(tail):
    data = {L: tb.load(L, seeds, tb.T_RUN) for L, seeds in tb.BOXES.items()}
    _, provisional = tb.analyse(data)
    assert provisional["overall"] == "tail seen at the predicted size"
    with pytest.raises(SystemExit, match="^INCOMPLETE - G1"):
        tb.publish(data, provisional)
    assert not tb.OUT.exists() and not tb.KERNELS.exists()
