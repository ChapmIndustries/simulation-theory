"""Synthetic checks independent of the outcome of the registered sensitivity."""

import json
from fractions import Fraction as F
from pathlib import Path

import pytest

from experiments import rm18_analysis as a
from simtheory import ignited
from simtheory import rm14_core as r
from simtheory.ho2_episodes import Spell


def test_pins_caps_and_rounding() -> None:
    r.validate()
    r.check_match()
    assert r.horizon([8192]*10 + [7936]) == 6144
    assert r.horizon([4096, 8192]) == 4096
    with pytest.raises(ValueError):
        r.horizon([3840, 8192])
    assert r.matched_target(1500, F(1, 2), F(0)) == 1500
    assert r.matched_target(1500, F(3, 2), F(0)) == 1502
    assert r.matched_target(2500, F(6000), F(2000)) == 5000
    assert r.matched_target(2500, F(500), F(4000)) == 500


def test_tape_window_and_blinding(tmp_path: Path) -> None:
    scale = int(1 / ignited.temp(1))
    for p, s in r.TRAIN:
        end, tape = r.schedule(tmp_path, p, s)
        assert end == 8192 and tape[0] == 1500
        if p == 4096:
            assert tape[4096] == 1500
        else:
            assert tape[p] == (3000 if p == 256 else 2650)
            assert tape[4096] == (2350 if p == 256 else 1950)
        folder = r.cell(tmp_path, p, s)
        folder.mkdir()
        with (folder / "audit").open("w") as out:
            for j in range(1, 49):
                # Average of the three anchor offsets = 20 K.
                target = 2000 if s == r.PILOT else 2000 + (s-r.PILOT)*10 + 2*j
                print(json.dumps(dict(kin=scale * target, t=j*128, reg=r.MATCH_REG, period=p, seed=s)), file=out)
    end, tape = r.schedule(tmp_path, 256, r.MATCH_SEEDS[0])
    assert end == 6144 and max(tape) == 5888 and tape[256] == 3027 and tape[4096] == 2437
    _, tape = r.schedule(tmp_path, 1024, r.MATCH_SEEDS[2])
    assert tape[1024] == 2695 and tape[4096] == 2043
    f = r.cell(tmp_path, 4096, r.MATCH_SEEDS[2]) / "audit"
    f.write_text(f.read_text().replace(r.MATCH_REG, "bad"))
    with pytest.raises(ValueError, match="calibration"):
        r.schedule(tmp_path, 256, r.MATCH_SEEDS[0])


def test_match_gates() -> None:
    base = [F(2000)] * 16
    assert a.compare(base, [F(2150)]*16)["ok"]
    assert not a.compare(base, [F(2151)]*16)["ok"]
    # Identical full means can hide history differences.
    shift = [F(1799)]*8 + [F(2201)]*8
    assert not a.compare(base, shift)["ok"]
    late = a.compare(base, [F(2000)]*8 + [F(2201)]*8)
    assert not late["ok"] and late["rms_fraction"] < 0.1
    flip = a.compare(base, [F(1800), F(2200)]*8)
    assert flip["ok"] and flip["rms_K"] == 0 and flip["rms128_K"] == 200
    assert not a.compare(base, [F(1700)]*8 + [F(2100)]*8)["ok"]
    with pytest.raises(ValueError):
        a.compare(base, base[:7])


def test_eligible_boundary_and_returns() -> None:
    seq = [Spell((0, 1, 2), 0, 4097, None, None),
           Spell((3, 1, 2), 1, 2, None, None),
           Spell((3, 1, 2), 3, 3000, None, None),
           Spell((4, 5, 6), 2049, 4097, None, None),
           Spell((7, 8, 9), 2050, 4097, None, None)]
    row = a.endpoints(seq, 4096)
    assert (row["eligible"], row["reached"], row["capped"]) == (3, 2, 4097)
    assert (row["first_n"], row["first_sum"]) == (2, 2049)
    assert row["initial_persistent"] == 1
    assert row["late_sum"] == 2048 + 951 + 2048 + 2047


def test_score_equal_cells_and_gate_priority() -> None:
    data = {(p, s): dict(eligible=i, capped=i*{256: 1100, 1024: 1050, 4096: 1000}[p])
            for p in r.PERIODS for i, s in enumerate(r.MATCH_SEEDS, 1)}
    assert a.verdict(data, False)["verdict"] == "INCONCLUSIVE"
    assert a.verdict(data, True)["verdict"] == "PASS"
    data[256, r.MATCH_SEEDS[0]]["capped"] -= 1
    assert a.verdict(data, True)["verdict"] == "FAIL"
    assert a.verdict(data, True)["exact"] == str(F(3299, 3000))
    data[1024, r.MATCH_SEEDS[0]]["eligible"] = 0
    assert a.verdict(data, True)["verdict"] == "INCONCLUSIVE"
