"""Species-law, audit and decision checks independent of the measured outcome."""

import json
from dataclasses import replace
from fractions import Fraction as F
from math import isqrt
from pathlib import Path

import pytest

from experiments import rm18_analysis as score
from simtheory import ignited, rm14_core as core
from simtheory.contracts import heat_bath as bath
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub

Rule = bath.SpeciesRadialLaw
ZERO = b.ZERO
J = ((1, -7, 3), (-3, 5, -9), (2, 2, 6))
GAS = b.State(24*b.Q, (1, 0, 1), ((1, 0, 0), (b.Q, 0, 0), (4*b.Q, 0, 0)),
              ((2**35, -2**37, 2**32), (-10, 1, 0), (-2, -2, -6)), 16)


def test_rm5_default_bath() -> None:
    expected = bath.ConstantLaw(1800, 291229, 4096, 128)
    assert bath.ConstantLaw() == bath.RM5 == expected
    assert bath.Ledger(GAS, bath.RM5).root() == bath.Ledger(GAS, expected).root()


def test_rm7_default_ramp() -> None:
    expected = bath.ScheduledLaw(291207, 4096, 256, 7500, 1500, 24576)
    law = bath.ScheduledLaw()
    assert [law.target(t) for t in (4095, 4096, 16384, 28672)] == [0, 7500, 4500, 1500]
    assert law == bath.RM7 == expected
    assert bath.Ledger(GAS, bath.RM7).root() == bath.Ledger(GAS, expected).root()


def test_registration_and_domains() -> None:
    core.check_equip()
    for args in ((True, 16), (1, 16, 1.0), (1, 16, 1, False)):
        with pytest.raises(TypeError):
            Rule(*args)  # type: ignore[arg-type]
    for invalid in ((-1, 16), (2**64, 16), (1, 8), (1, 257), (1, 16, 0), (1, 16, 1, 10**6+1)):
        with pytest.raises(ValueError):
            Rule(*invalid)
    with pytest.raises(ValueError):
        Rule(0, 256).contact(replace(GAS, tick=8), J)
    with pytest.raises(ValueError):
        Rule(0, 256).contact(GAS, J[:2])
    with pytest.raises(TypeError):
        Rule(0, 256).contact(GAS, (J[0], J[1], (True, 2, 3)))


@pytest.mark.parametrize("t", [0, 16, 128, 256, 272, 4096])
def test_species_draws_cross_heat_and_recoil(t: int) -> None:
    frame = replace(GAS, tick=t)
    law = Rule(902, 256, 1200, 1950)
    rows = [ignited.redraw(frame, (ZERO,)*3, 902, t//8, kelvin=k).p for k in (1200, 1950)]
    before = b.plus(frame.p, J)
    rc = law.contact(frame, J)
    assert rc == law.contact(frame, J)
    assert rc.frame == replace(frame, p=rc.frame.p)
    after = b.plus(rc.frame.p, J)
    for i, (e, u) in enumerate(zip(frame.species, before, strict=True)):
        target = rows[e][i]
        if t % 256 and any(u):
            scale = isqrt((sum(v*v for v in target) << 128) // sum(v*v for v in u))
            assert after[i] == tuple(round(F(scale*a, 1 << 64)) for a in u)
        else:
            assert after[i] == target
    f = b.Evaluation(-912, J, ())
    assert sub.Subcycle(8, frame).numerator(f) - sub.Subcycle(8, rc.frame).numerator(f) == sum(rc.heat)
    for e in (0, 1):
        ids = [i for i, x in enumerate(frame.species) if x == e]
        assert rc.recoil[e] == tuple(sum(frame.p[i][j] - rc.frame.p[i][j] for i in ids) for j in range(3))
        assert rc.heat[e] == sub.BASE // b.MASS[e] * sum(
            b.dot(before[i], before[i]) - b.dot(after[i], after[i]) for i in ids)


def test_locality_and_receipt_binding() -> None:
    law = Rule(5, 256)
    rc = law.contact(GAS, J)
    moved = replace(GAS, p=(GAS.p[0], ZERO, ZERO), x=(GAS.x[0], (10*b.Q, 0, 0), (9*b.Q, 0, 0)))
    assert law.contact(moved, J).frame.p[0] == rc.frame.p[0]
    assert replace(law, hydrogen=1000).contact(GAS, J).frame.p[0] == rc.frame.p[0]
    assert replace(law, oxygen=1000).contact(GAS, J).frame.p[0] != rc.frame.p[0]
    longer = replace(law, period=4096).contact(GAS, J)
    assert rc.frame == longer.frame and rc.digest != longer.digest
    assert law.contact(moved, J).digest != rc.digest
    assert bath._radial((1, -2, 2), (4, 0, 0)) == (1, -3, 3)
    assert bath._radial((3, 4, 0), ZERO) == ZERO


def _cells() -> dict[tuple[int,int], score.Row]:
    return {(p,s): dict(bins=[[3000,1500] for _ in range(8)]) for s in core.EQUIP_SEEDS for p in core.PERIODS}


def test_equivalence_rounding_window_and_cross_period(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(score, "species_temp", lambda pair, n: (F(pair[0]*512,n), F(pair[1]*1024,n)))
    cells = _cells()
    assert score.equivalence(cells)["passed"]
    for seed in core.EQUIP_SEEDS:
        cells[256,seed]["bins"] = [[3000,1500]]*4 + [[3090,1500]]*4
    assert score.equivalence(cells)["passed"]
    cells[256,core.EQUIP_SEEDS[0]]["bins"][-1] = [3091,1500]
    assert not score.equivalence(cells)["passed"]  # late only
    for seed in core.EQUIP_SEEDS:
        cells[256,seed]["bins"] = [[3060,1530]]*8
        cells[4096,seed]["bins"] = [[2940,1470]]*8
    assert not score.equivalence(cells)["passed"]  # between arms only
    for seed in core.EQUIP_SEEDS:
        cells[256,seed]["bins"] = [[3060,1470]]*8
        cells[4096,seed]["bins"] = [[3000,1500]]*8
    assert not score.equivalence(cells)["passed"]  # between species only
    for key in cells:
        cells[key]["bins"] = [[3300,1650]]*8
    assert not score.equivalence(cells)["passed"]  # both species off target
    cells.popitem()
    with pytest.raises(ValueError):
        score.equivalence(cells)


def test_conditional_results_and_censoring() -> None:
    cells = _cells()
    for (p,_), row in cells.items():
        row.update(buffered_late=(4 if p == 256 else 3)*4096, strict_late=0, initial_late=0,
                   strict_splits=1, buffered_splits=1, eligible=1, censored=0, escapes=int(p==4096),
                   events=[dict(verdict="escape" if p==4096 else "near")])
    def result(passed: bool = True) -> score.Row:
        return score.contrast(cells, core.EQUIP_SEEDS, passed)
    assert result()["primary"] == result()["escape"] == "PASS"
    assert result(False)["primary"] == result(False)["escape"] == "INCONCLUSIVE"
    for s in core.EQUIP_SEEDS:
        cells[256,s].update(buffered_late=3*4096, eligible=0, censored=1, events=[dict(verdict="censored")])
    assert result()["primary"] == "FAIL"
    assert result()["escape"] == "UNRESOLVED"
    for s in core.EQUIP_SEEDS:
        cells[256,s].update(buffered_late=8*4096, eligible=1, censored=0, events=[dict(verdict="near")])
        cells[4096,s].update(escapes=0, events=[dict(verdict="interrupted")])
    assert result()["positive"] and result()["primary"] == "FAIL"
    assert result()["escape"] == "UNRESOLVED"


def test_movie_kinetic_integral_and_signed_flow(tmp_path: Path) -> None:
    species = (1, 0, 0)*128
    end, step = 1024, 256
    gains = [0, 0]
    expected = [0, 0]
    with (tmp_path/"frames").open("wb") as movie, (tmp_path/"audit").open("w") as audit:
        for t in range(end+1):
            for tick in ([t, -t] if t and t < end and not t % step else [t]):
                age = (t-1)%step+1 if tick>0 else 0
                x, y = 2**38+age, 2**37-age
                movie.write(core.PACKET.pack(tick, *([0]*1152), -y, 0, 0, x, 0, 0, *([0]*1146)))
                if tick > 0:
                    pair = [x*x*bath.FACTOR[0], y*y*bath.FACTOR[1]]
                    if not t%128:
                        print(json.dumps(dict(t=t, kin=sum(pair))), file=audit)
                    for e in (0, 1):
                        expected[e] += pair[e]
                        if age == step:
                            gains[e] = pair[e] - (2**(38-e))**2*bath.FACTOR[e]
    data = score.flow(tmp_path, species, end, step)
    assert data["bins"] == [expected]
    assert data["gain"] == [4*a for a in gains]
    assert data["heat"] == [3*a for a in gains]
    assert data["recoil"] == [[768,0,0],[768,0,0]]
    assert score.species_temp([2,1], 1) == (384*ignited.temp(1)/128,)*2
    (tmp_path/"audit").write_text('{"t":128,"kin":1}\n')
    with pytest.raises(ValueError, match="flow sample"):
        score.flow(tmp_path, species, end, step)
