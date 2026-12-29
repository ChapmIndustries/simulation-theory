"""Native-free checks for helpers whose main tests need the _rm9 kernel or qiskit (CI has neither)."""
from __future__ import annotations

import json
from fractions import Fraction

import pytest

from simtheory import rm9_kernel as k
from simtheory.contracts import heat_bath as h
from simtheory.contracts import reactive_bend as b


def test_kernel_pure_helpers() -> None:
    assert k.plus((1, 2, 3), (4, -5, 6)) == (5, -3, 9)
    assert k.temperature(0) == 0
    assert k.temperature(6 * h.DEN * 384 * h.KB_NUM, 2) == Fraction(h.KB_DEN, 2)
    assert k.encode({"b": 1, "a": [1, 2]}) == b'{"b":1,"a":[1,2]}\n'
    with pytest.raises(ValueError):
        k.encode({"x": float("nan")})
    k.require(True, "ok")
    with pytest.raises(ArithmeticError, match="boom"):
        k.require(False, "boom")
    assert len(k.TABLE) == 3


def test_kernel_audit_identity_and_bound() -> None:
    before, after, work = 10, 7, 4 * h.BASE * 3
    change = 4 * h.BASE * (before - after) - work
    old = 4 * h.BASE * after + 5 + change
    metric = (work, 4 * (before - after), 0, 5, 2, 3, 0)
    assert k.audit(old, before, after, metric) == (change, 4 * h.BASE * after + 2)
    with pytest.raises(ArithmeticError, match="posting"):
        k.audit(old + 1, before, after, metric)


def test_paired_bath_starts_masks_and_draws() -> None:
    rm9 = h.RM9
    rm9.seal()
    r, p = rm9.initial("R"), rm9.initial("P")
    assert r.gas.species == p.gas.species and r.law is p.law is rm9.law
    assert r.gas.x != p.gas.x and r.gas.p == p.gas.p
    with pytest.raises(ValueError):
        rm9.initial("Q")
    assert rm9.mask(rm9.law.delay - 1) == ()
    hits = 0
    for t in range(rm9.law.delay, rm9.law.delay + 64):
        sel = rm9.mask(t)
        assert sel == tuple(sorted(set(sel)))
        for i in sel:
            el = r.gas.species[i]
            v = h._draw(rm9.law, t, i, el, b.ZERO)
            if v is None:
                with pytest.raises(ArithmeticError):
                    rm9.draw(t, i, el, b.ZERO)
            else:
                assert rm9.draw(t, i, el, b.ZERO) == v
                hits += 1
    assert hits > 0


def test_h2_entry_points_print(capsys: pytest.CaptureFixture[str]) -> None:
    from simtheory.quantum import h2_curve, h2_draft

    h2_curve.main()
    h2_draft.main()
    out = capsys.readouterr().out
    assert "max eigenvalue error" in out and "DRAFT UNRUN" in out
    json.dumps(out)


def test_rm9_trace_reads_published_movies_and_projection() -> None:
    from simtheory import rm9_trace as tr

    assert tr.line("a", 1, 2.5) == "a\t1\t2.5\n"
    for side in "RP":
        species, snaps = tr.data(side)
        assert len(species) == 384 and tr.HOLD in snaps and max(snaps) == tr.END
        assert all(0 <= i < j < 384 for g in snaps.values() for i, j in g)
    p = tr.projection(10**6)
    assert p["k"] > 0 and p["slope_eV"] > 0 and p["benchmark_events"] > 0
    with pytest.raises(ValueError):
        tr.check(False)


def test_rm9_forecast_validate_published_and_mutants() -> None:
    from pathlib import Path

    from simtheory.bath_forecast import RM9

    doc = json.loads(Path("runs/2026-12-29_rm9_forecast.json").read_bytes())
    assert RM9.validate(doc) is True

    def bad(edit: object) -> bool:
        d = json.loads(json.dumps(doc))
        edit(d)  # type: ignore[operator]
        return RM9.validate(d)

    assert not bad(lambda d: d.update(plan_sha256="0" * 64))
    assert not bad(lambda d: d["forecasts"][0].update(temperature_K=1))
    assert not bad(lambda d: d["forecasts"][1].update(max_abs_grid_change=0.3))
    assert not bad(lambda d: d["forecasts"][0].pop("prediction"))
    assert not bad(lambda d: d["forecasts"][1]["prediction"].__setitem__(0, d["forecasts"][1]["prediction"][0] + 1.0))
