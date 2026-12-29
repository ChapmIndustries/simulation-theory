"""Regression and failure-path checks for the registered XB-17 experiment."""

import runpy
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path

import pytest

from simtheory import first_impulse as xb
from simtheory import momentum_ledger as ml
from simtheory.contracts import free_recoil as law


def test_registration(tmp_path: Path) -> None:
    plan = Path(__file__).resolve().parents[1] / "runs/2026-12-29_xb17_first_impulse_REGISTRATION.md"
    xb.check_plan(plan)
    edited = tmp_path / "plan"
    edited.write_bytes(plan.read_bytes() + b" ")
    with pytest.raises(ValueError, match="registration"):
        xb.check_plan(edited)


def test_frozen_numbers() -> None:
    x = (-4429, -5527, -6625, -7723, -4978, -6076, -7174, -8272)
    y = (-40667, -52745, -64823, -76901, -46706, -58784, -70862, -82940)
    assert xb.RADII == (4, 6, 8, 10, 5, 7, 9, 11)
    for r, a, b in zip(xb.RADII, x, y, strict=True):
        assert xb.pulse(r) == (F(a, 3631696), F(b, 3631696))
    assert xb.predict("live", 4).offset == (
        F(1728682962149571627, 4086554612888189377055817728), F(16257874400955, 1948621088451475800064))
    assert xb.predict("frozen", 4).offset == (
        F(51527106969, 121789305406701436928), F(3876477, 464589330317312))
    for mode in ("live", "frozen"):
        assert xb.predict(mode, 8).offset == (
            F(206112899481, 1948628886507222990848), F(3876477, 1858357321269248))
    for q in (4, 8):
        assert xb.predict("pulse", q).offset == law.ZERO
    with pytest.raises(ValueError):
        xb.predict("live", 5)


@pytest.mark.parametrize("mode,q", xb.CASES)
def test_deposition(mode: str, q: int) -> None:
    p = xb.predict(mode, q)
    s = law.start(q, mode)
    for _ in range(3):
        s = law.step(s)
        assert xb.source_ok(s, p)
    if mode == "neutral":
        return
    assert not xb.source_ok(s, replace(p, third={}))
    assert not xb.source_ok(s, replace(p, grid=(0, 0)))
    assert not xb.source_ok(s, replace(p, bin3=p.bin3+1))
    # Read the correction back from the six curl locations only.
    def curl(x: int, y: int) -> F:
        j = s.j
        return F(j.get((1, x+1, y), 0) - j.get((1, x, y), 0)
                 - j.get((0, x, y+1), 0) + j.get((0, x, y), 0), s.F)

    dx = (-11*curl(-2, 0) - 12*curl(1, 0) + curl(1, -1))/122
    dy = (-curl(0, -2) - 12*curl(0, 1) + 11*curl(-1, 1))/122
    assert (dx, dy) == p.offset


def test_first_nonzero_and_scoring() -> None:
    z = law.ZERO
    empty = ml.Balance(4, z, z, z, z, z, z, z, z)
    quiet = [empty]*13
    target = xb.pulse(4)
    assert xb.score(quiet, None).hit
    assert not xb.score(quiet, target).hit
    with pytest.raises(ValueError):
        xb.score(quiet[:-1], None)
    with pytest.raises(ValueError):
        xb.score([replace(empty, radius=6), *quiet[1:]], None)

    e = F(-12, 59536*16**4), F(-132, 59536*16**4)
    m = ml.sub((target[0]/16**4, target[1]/16**4), e)
    hit = replace(empty, electric_flux=e, magnetic_flux=m)
    ideal = quiet.copy()
    ideal[5] = hit
    assert xb.score(ideal, target).hit
    assert not xb.score(ideal, None).hit

    tiny = F(0), F(1, 10**100)
    early = ideal.copy()
    early[2] = replace(empty, magnetic_flux=tiny)
    result = xb.score(early, target)
    assert result.first == 3 and not result.timing and not result.band and not result.hit
    ideal[5] = replace(hit, magnetic_flux=ml.add(m, tiny))
    result = xb.score(ideal, target)
    assert result.timing and result.band and not result.exact and not result.hit
    ideal[5] = replace(hit, electric_flux=m, magnetic_flux=e)
    result = xb.score(ideal, target)
    assert result.exact and not result.split and not result.hit
    quiet[0] = replace(empty, electric_flux=tiny, magnetic_flux=ml.sub(z, tiny))
    assert not xb.score(quiet, None).hit
    assert not xb.balanced(replace(empty, routing=tiny))


def test_replay(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exit_status:
        runpy.run_module("experiments.xb17_first_impulse", run_name="__main__")
    assert exit_status.value.code == 0
    out = capsys.readouterr().out
    assert "original 24/24  extension 24/24  neutral 16/16" in out
    assert "common original 8/24  common all 16/48" in out
    assert "field audits 104/104  source checks 104/104  cut checks 832/832" in out
