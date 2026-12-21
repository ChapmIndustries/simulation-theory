"""Tests for the frozen BQ main mode: decision rule, scoring, resume, wall cap.

Uses smoke seeds at smoke settings only; never touches main-run seeds.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_residual_vr as v

M = v.MARGIN


def test_frozen_constants_match_registration():
    assert v.MAIN_METHOD == "zero" and v.MAIN_GROUPS == 16 and v.MAIN_WALL_S == 7800
    assert v.MAIN_COUNTS == {64: 2272, 128: 1136}
    pilot = json.loads(Path("runs/2026-12-20_q2_followup_pilot.json").read_text())
    c64, c128 = pilot["cpu_s_per_seed"]
    unit = 2 * c64 + c128
    per = min(9999 // (16 * 2), int(25920 / (16 * unit)))
    assert {64: 16 * per * 2, 128: 16 * per} == v.MAIN_COUNTS
    first = pilot["candidates"][0]
    assert (first["method"], tuple(first["ratio"])) == ("zero", (2, 1))
    text = Path("runs/2026-12-20_q2_followup_REGISTRATION.md").read_text()
    for token in ("2272", "1136", "25920", "7800", "zero", "2.0705614578339132e-7"):
        assert token in text


@pytest.mark.parametrize("d,se,want", [
    (3.01, 1.0, "DIFFERENCE"), (-3.01, 1.0, "DIFFERENCE"),
    (3.0, 1.0, "INCONCLUSIVE"),            # exact equality is not a difference
    (3 * 2.0**-30, 2.0**-30, "INCONCLUSIVE"),  # tie at 3 SE even though the interval is small (Codex)
    (0.0, 1.0, "INCONCLUSIVE"),
    (0.0, M / 3, "NONE AT THIS SCALE"),
    (M - v.T15 * (M / 4), M / 4, "INCONCLUSIVE"),  # boundary sum is not < margin
    (1.0, 0.0, "NO DECISION"), (1.0, -1.0, "NO DECISION"), (float("nan"), 1.0, "NO DECISION"),
])
def test_decide(d, se, want):
    assert v.decide(d, se)[0] == want


def test_difference_reports_practical_smallness():
    assert v.decide(0.9 * M, M / 10) == ("DIFFERENCE", False)
    assert v.decide(M / 100, M / 1000) == ("DIFFERENCE", True)


def test_summarize_rejects_wrong_counts():
    data = {w: np.zeros((32, 49 * len(v.s.LAGS) + 56)) for w in v.WIDTHS}
    with pytest.raises(ValueError, match="wrong count"):
        v.summarize(data, 320)
    data[64][0, 0] = np.nan
    with pytest.raises(ValueError, match="wrong count or nonfinite"):
        v.summarize(data, 320, {64: 32, 128: 32})


def test_run_main_resume_and_score(tmp_path):
    counts = {64: 32, 128: 32}
    out = v.run_main(tmp_path, ticks=320, burn=16, counts=counts, workers=2, tag="smoke")
    assert out["status"] == "COMPLETE" and "note" in out
    assert out["decision"] in ("DIFFERENCE", "NONE AT THIS SCALE", "INCONCLUSIVE")
    assert out["max_closure_error"] <= 1e-10
    assert set(out["cross_centered_rq"]) == {"64", "128", "delta"}
    # delta RQ window equals 128 minus 64 windows and SE is the 16-group jackknife
    w = out["windows"]
    assert abs(w["delta"]["RQ"]["window"] - (w["128"]["RQ"]["window"] - w["64"]["RQ"]["window"])) < 1e-15
    # rows match collect() exactly; a resumed run reuses them and gives the same answer
    row, _ = v.collect(("smoke", 64, 5, 320, 16))
    np.testing.assert_array_equal(np.load(tmp_path / "64_5.npy")[:-1], row)
    (tmp_path / "128_7.npy").unlink()
    again = v.run_main(tmp_path, ticks=320, burn=16, counts=counts, workers=2, tag="smoke")
    assert again["d"] == out["d"] and again["se"] == out["se"]


def test_run_main_wall_cap_is_incomplete(tmp_path):
    out = v.run_main(tmp_path, ticks=320, burn=16, counts={64: 32, 128: 32}, wall=0.0, workers=2, tag="smoke")
    assert out["status"] == "INCOMPLETE" and out["decision"] == "INCOMPLETE" and "d" not in out


def test_run_folder_rejects_other_configuration(tmp_path):
    v.run_main(tmp_path, ticks=320, burn=16, counts={64: 16, 128: 16}, wall=0.0, workers=2, tag="smoke")
    with pytest.raises(ValueError, match="different configuration"):
        v.run_main(tmp_path, ticks=320, burn=8, counts={64: 16, 128: 16}, workers=2, tag="smoke")
    with pytest.raises(ValueError, match="different configuration"):
        v.run_main(tmp_path, ticks=320, burn=16, counts={64: 16, 128: 16}, workers=2, tag="pilot")


def _stall(job):
    import time

    time.sleep(30)
    raise AssertionError("stalled job should have been terminated")


def test_run_main_terminates_stalled_workers_at_wall(tmp_path, monkeypatch):
    # Codex P2 on PR 92: the wall must hold even while no job returns.
    monkeypatch.setattr(v, "_collect_tagged", _stall)
    start = v.time.monotonic()
    out = v.run_main(tmp_path, ticks=320, burn=16, counts={64: 16, 128: 16}, wall=1.0, workers=2, tag="smoke")
    assert out["status"] == "INCOMPLETE"
    assert v.time.monotonic() - start < 15
    assert not list(tmp_path.glob("*_*.npy"))


def test_run_main_resume_past_wall_launches_nothing(tmp_path, monkeypatch):
    (tmp_path / "wall.json").write_text(json.dumps(dict(wall_s=10.0)))
    monkeypatch.setattr(v, "_collect_tagged", _stall)
    out = v.run_main(tmp_path, ticks=320, burn=16, counts={64: 16, 128: 16}, wall=5.0, workers=2, tag="smoke")
    assert out["status"] == "INCOMPLETE"
    assert out["wall_s"] == pytest.approx(10.0, abs=0.5)
