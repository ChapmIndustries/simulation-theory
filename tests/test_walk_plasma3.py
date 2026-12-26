"""Checks on the XB-3 measurement and an optional full nonlinear Bloch replay."""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from fractions import Fraction as F
from itertools import product
from math import factorial
from pathlib import Path

import pytest

from experiments import walk_plasma3 as xb
from simtheory import walk_plasma_xb3 as xh
from simtheory.contracts.rational_phase_walk import FEEDBACK_OFF, FULL, PHASE_OFF, RationalPhaseWalk


def test_registration(tmp_path: Path) -> None:
    xb.freeze()
    plan = tmp_path / "plan.md"
    plan.write_bytes(xh.REGISTRATION.read_bytes() + b" ")
    with pytest.raises(ValueError, match="registration mismatch"):
        xb.freeze(plan)


@pytest.mark.parametrize("s", (1, 2, 3))
def test_analytic_brackets(s: int) -> None:
    # For c > 1/2, 4c(1-c) decreases with P. Enclose cos on each endpoint.
    pi_lo = F(314159265358979, 10**14)
    pi_hi = F(314159265358980, 10**14)

    def cos_sum(x: F, terms: int) -> F:
        return sum(((-1) ** i * x ** (2 * i) / factorial(2 * i) for i in range(terms)), F())

    lo, hi = xh.PERIODS[s - 1]
    upper = cos_sum(2000 * pi_lo / lo, 7)
    lower = cos_sum(2000 * pi_hi / hi, 6)
    assert F(1, 2) < upper < lower < 1
    assert 4 * upper * (1 - upper) > F(355 * s * s, 904 * 64) > 4 * lower * (1 - lower)


@pytest.mark.parametrize("s", (1, 2, 3))
def test_both_branches(s: int) -> None:
    e, delta, prev, z = F(1), F(), F(), F()
    fields, velocities = xb.tangent(s, 40)
    for obs_e, obs_v in zip(fields, velocities, strict=True):
        prev, z = z, 2 * delta - prev
        delta += F(355, 904) * e
        e -= F(s * s, 128) * z
        assert (obs_e, obs_v) == (e * 2**80 // 1, z * 2**79 // 1)


def test_readout_boundaries() -> None:
    times = [xb.crossing(1, 3, 0), xb.crossing(4, 1, -1), xb.crossing(8, 1, -3)]
    mean = xb.mean_interval(times)
    assert mean and F(*mean) == F(25, 8)
    assert xb.mean_interval(times[:1]) is None
    with pytest.raises(ValueError):
        xb.crossing(1, 0, -1)
    lo, hi = xh.PERIODS[0]
    assert not xb.period_ok(1, 6, (113, 1))
    for endpoint, out in ((99 * hi, -1), (101 * lo, 1)):
        assert xb.period_ok(1, 7, (endpoint, 100000))
        assert not xb.period_ok(1, 7, (endpoint + out, 100000))
    assert xb.descending([(9, 2), (4, 1), (10, 3)])
    assert not xb.descending([(9, 2), (4, 1), (8, 2)])
    assert xb.bounds((2, -3), (1, -1), (10, -3)) == (13, 85)
    assert xb.within((1, 400), 400) and not xb.within((1, 399), 400)
    assert xb.within((1, 10000), 10000) and not xb.within((1, 9999), 10000)
    with pytest.raises(ValueError):
        xb.bounds((1,), (1,), (0,))


def test_root_mismatch(monkeypatch: pytest.MonkeyPatch) -> None:
    a, b = RationalPhaseWalk.start(1), RationalPhaseWalk.start(1)
    assert xb.compare(a, b) == a.state_root()
    monkeypatch.setattr(RationalPhaseWalk, "state_root", lambda self: bytes([int(self is b)]) * 32)
    with pytest.raises(ValueError, match="replay mismatch"):
        xb.compare(a, b)


def test_audit_detects_wrong_kick() -> None:
    w = RationalPhaseWalk.start(3)
    wrong = replace(w.step(), V=0)
    with pytest.raises(ValueError, match="kick"):
        xb.audit(w, wrong, -3217)


def test_score_cannot_hide_bad_controls_or_unstable_trace() -> None:
    # Synthetic measurement fixtures exercise the decision function only.
    reference = {s: xb.tangent(s) for s in range(1, 4)}
    rows = []
    for i, s, mode in xb.JOBS:
        e, v = reference[s]
        period = (xh.PERIODS[s - 1][0], 1000) if mode == FULL else None
        if mode != FULL:
            e, v = (1 << 80,) * xb.T, (0,) * xb.T
        rows.append(xb.Record((i, s, mode), e, v, 7 if period else 0, period, 0, 0, bytes(32 * (xb.T + 1))))
    assert xb.score(rows)
    for bad in (replace(rows[1], v=rows[0].v), replace(rows[1], count=1), replace(rows[2], v=rows[0].v)):
        mutated = rows.copy()
        mutated[bad.job[2]] = bad
        assert not xb.score(mutated)
    # 2% amplitude shift passes the 5% single-row gate but fails the 1% paired gate.
    shifted = replace(rows[0], v=tuple(102 * z // 100 for z in rows[0].v))
    assert not xb.score([shifted, *rows[1:]])
    with pytest.raises(ValueError, match="history matrix"):
        xb.score(rows[:-1])


def bloch(job: tuple[int, int, int, int, int]) -> int:
    """Independent spin update. No Gaussian channels, field-current helper or L in this reference."""
    s, q, p, mode, ticks = job
    w = RationalPhaseWalk.start(s, q, p, mode)
    # e=u/H, theta=h/(904 H), coherence and imbalance each in units of 1/H.
    H = 1 << p
    x, y, z, u, h = 0, -H, 0, 1, 0
    for t in range(1, ticks + 1):
        if mode != PHASE_OFF:
            h -= 355 * u
        k, r = divmod(q * abs(h), 904 * H)
        a = k + int(2 * r > 904 * H or (2 * r == 904 * H and k & 1))
        if h < 0:
            a = -a
        re, im = (2 * q - a) * (2 * q + a), 4 * q * a
        cos2, sin2, factor = re**2 - im**2, 2 * re * im, re**2 + im**2
        x, y, z = sin2 * y - cos2 * z, sin2 * z + cos2 * y, factor * x
        h, u, H = h * factor, u * factor, H * factor
        if mode != FEEDBACK_OFF:
            if z % 128:
                raise ValueError("unexpected scale")
            u -= s * s * (z // 128)
        w = w.step()
        if (w.B, w.U, w.V, w.current[0] * 128) != (H << t, u << t, h << t, s * s * z << t):
            raise ValueError(f"Bloch mismatch {job} at {t}")
    return ticks


@pytest.mark.parametrize("mode", (FULL, FEEDBACK_OFF, PHASE_OFF))
def test_nonlinear_spin(mode: int) -> None:
    assert bloch((3, 2**30, 17, mode, 64)) == 64


if __name__ == "__main__":
    # Optional long cross-check, separate from the registered experiment.
    jobs = [
        (s, q, p, mode, 1024)
        for (q, p), s, mode in product(
            ((2**30, 17), (2**31, 17), (2**30, 18)), (1, 2, 3), (FULL, FEEDBACK_OFF, PHASE_OFF)
        )
    ]
    with ProcessPoolExecutor(max_workers=6) as pool:
        print(f"Bloch histories={len(jobs)} comparisons={sum(pool.map(bloch, jobs))} PASS")
