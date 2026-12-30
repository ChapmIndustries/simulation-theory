"""Native-free checks of the registered RM-10 start and bath conventions."""

from __future__ import annotations

import json
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest

from simtheory import ignited as ig
from simtheory import mixture_shell as mix
from simtheory.contracts import heat_bath as bath
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import SYNCHRONIZED
from simtheory.contracts.reactive_subcycle import Subcycle


@pytest.fixture(scope="module")
def mixture() -> b.State:
    return mix.genesis()


def test_fresh_inventory_and_source_guard(mixture: b.State, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "absent.json"
    fresh = ig.initial("fresh", path)
    assert any(p != b.ZERO for p in mixture.p)
    assert fresh == replace(mixture, p=(b.ZERO,) * 384)
    assert ig.census(fresh) == (0, 0, 128, 64, 0, 0, 0, 0, 0, 0)
    with pytest.raises(ValueError, match="inventory"):
        ig.census(b.State(fresh.box, (b.H,), (b.ZERO,), (b.ZERO,)))
    with pytest.raises(ValueError, match="case"):
        ig.initial("unknown", path)
    monkeypatch.setattr(mix, "genesis", lambda: fresh)
    with pytest.raises(ValueError, match="wrong mixture"):
        ig.source()


def test_ignited_validates_hot_frame_then_resets(
    mixture: b.State, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(mix, "genesis", lambda: mixture)
    # A synthetic endpoint avoids replaying 3072 blocks. A translation
    # distinguishes the accepted checkpoint positions from the fresh ones.
    hot = replace(mixture, x=tuple(((x + 1) % mixture.box, y, z) for x, y, z in mixture.x), tick=3072 * 8)
    boundary = SYNCHRONIZED.State(Subcycle(8, hot), -123, Fraction(1, 10))
    row = dict(reg=ig.REG, ref=boundary.reference, x=hot.x, p=hot.p, root=boundary.root())
    path = tmp_path / "hot.json"
    path.write_text(json.dumps(row))
    assert ig.initial("ignited", path) == replace(hot, tick=0, p=(b.ZERO,) * 384)
    # Even the discarded momenta must be authenticated before the reset.
    for change in (dict(p=(b.ZERO,) * 384), dict(x=mixture.x), dict(ref=-122)):
        path.write_text(json.dumps({**row, **change}))
        with pytest.raises(ValueError, match="preparation file"):
            ig.initial("ignited", path)
    path.write_text(json.dumps({**row, "reg": "0" * 64}))
    with pytest.raises(ValueError, match="registration"):
        ig.initial("ignited", path)


def test_registration_guard(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(Path(__file__).resolve().parents[1])
    ig.check_plan()
    altered = tmp_path / "altered.md"
    altered.write_bytes(ig.PLAN.read_bytes() + b"\n")
    monkeypatch.setattr(ig, "PLAN", altered)
    with pytest.raises(ValueError, match="broken registration"):
        ig.check_plan()


def test_canonical_record(capsys: pytest.CaptureFixture[str]) -> None:
    ig.emit(seed=291230, block=64)
    assert capsys.readouterr().out == '{"block":64,"seed":291230}\n'


@pytest.mark.parametrize("seed,elapsed", [(291230, 0), (291231, 64)])
def test_redraw_recovers_common_centered_momenta(seed: int, elapsed: int) -> None:
    gas = b.State(24 * b.Q, (b.H, b.O), (b.ZERO, (b.Q, 0, 0)), ((1, 2, 3), (4, 5, 6)))
    kick = ((7, -3, 11), (-7, 3, -11))
    rule = bath.ScheduledLaw(seed, delay=0, period=1, hot=1500, cold=1500)
    refreshed = ig.redraw(gas, kick, seed, elapsed)
    assert replace(refreshed, p=gas.p) == gas
    for i, element in enumerate(gas.species):
        draw = bath._draw(rule, elapsed, i, element, b.ZERO)
        assert draw is not None
        assert tuple(p + j for p, j in zip(refreshed.p[i], kick[i], strict=True)) == tuple(16 * v for v in draw)


def test_redraw_requires_every_atom(monkeypatch: pytest.MonkeyPatch) -> None:
    gas = b.State(24 * b.Q, (b.H,), (b.ZERO,), (b.ZERO,))
    monkeypatch.setattr(bath, "_draw", lambda *args: None)
    with pytest.raises(ValueError, match="missing draw"):
        ig.redraw(gas, (b.ZERO,), 291230, 0)


def test_temperature_uses_exact_sample_mean() -> None:
    # A total of one eV spread over three observation times.
    assert ig.temp(SYNCHRONIZED.DEN, 3) == Fraction(2 * 10**14, 3 * 384 * 3 * 8617333262)
    assert ig.temp(7) == ig.temp(35, 5)
