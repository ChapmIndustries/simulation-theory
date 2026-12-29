"""RM-7 seals, plateau arithmetic, strict majority and synthetic kinetic checks."""

from __future__ import annotations

from collections import deque
from fractions import Fraction
from pathlib import Path

import pytest

from experiments import rm7
from simtheory.contracts import heat_bath as h
from simtheory.contracts import reactive_bend as b


def test_frozen_design_and_forecast(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    prediction, ok = rm7.seals()
    assert ok and 127 < prediction[5] < 128
    for attr in ("PLAN", "FORECAST"):
        edited = tmp_path / attr
        edited.write_bytes(getattr(rm7, attr).read_bytes() + b" ")
        with monkeypatch.context() as context:
            context.setattr(rm7, attr, edited)
            with pytest.raises(ValueError, match="broken registration"):
                rm7.seals()


def test_quality_counts_peroxide_and_both_tails() -> None:
    c = [1., 2., 100., 29., 3., 20., 8., 2., 0., 25.]
    assert rm7.quality(c)
    for i in range(10):
        bad = c.copy()
        bad[i] += 1
        assert not rm7.quality(bad)
    assert not rm7.quality([float("nan")] + c[1:])


def test_windows_exclude_old_endpoint() -> None:
    g = rm7.GROUP
    rows: deque[tuple[int, ...]] = deque(maxlen=4*g)
    with pytest.raises(ValueError):
        rm7.quarters(rows)
    for t in range(4*g+1):
        rows.append((1, t, 999 if t == 0 else (t-1)//g))
    assert rm7.quarters(rows) == [
        [g, (2*i*g+g+1)*g//2, i*g] for i in range(4)
    ]


def test_inclusive_plateau_limits_and_strict_majority() -> None:
    g = rm7.GROUP
    a = 80*g
    assert rm7.flat([a, a+2*g, a, a+g])
    assert rm7.flat([a+g, a, a+2*g, a])
    assert not rm7.flat([a, a+2*g+1, a, a+g])
    assert not rm7.flat([a, a, a, a+g+1])
    assert not rm7.flat([a, a, a])
    w = 64 * rm7.WINDOW
    assert not rm7.majority(w, 65)
    assert not rm7.majority(w+1, 64)
    assert rm7.majority(w+1, 65)


def test_kinetic_temperature_independent_fractions() -> None:
    n = rm7.mix.N
    p = ((-21, 17, 3100), (14, -7, 82)) * (n//2)
    j = ((-3, -7, 23), (3, 7, -23)) * (n//2)
    gas = b.State(24*b.Q, (b.O, b.H) * (n//2), (b.ZERO,)*n, p)
    k = rm7.kinetic(gas, b.Evaluation(0, j, ()))
    actual = sum(
        (a + Fraction(c, 2))**2 / (4*b.MASS[e]*b.U)
        for v, impulse, e in zip(p, j, gas.species, strict=True)
        for a, c in zip(v, impulse, strict=True)
    )
    exact = 2 * actual / (3*n*Fraction(8617333262, 10**14))
    assert rm7.temperature(k) == rm7.temperature(7*k, 7) == exact


def test_registered_schedule() -> None:
    for key in rm7.KEYS:
        law = h.ScheduledLaw(seed=key)
        assert (law.delay, law.period, law.hot, law.cold, law.ramp) == (4096, 256, 7500, 1500, 24576)
        assert [law.target(t) for t in (4095, 4096, 16384, 28672, rm7.CAP)] == [0, 7500, 4500, 1500, 1500]
        for t in range(4096, 28673):
            assert law.target(t) == 1500 + round(Fraction(6000*(28672-t), 24576))
    assert (rm7.FIRST, rm7.STRIDE, rm7.GROUP, rm7.CAP) == (49152, 8192, 4096, 147456)
    assert rm7.FIRST - rm7.WINDOW >= 28672
