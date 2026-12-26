"""Independent checks on XB-4 initialization, dispersion and the registered readout."""

from dataclasses import replace
from fractions import Fraction as F
from math import factorial
from pathlib import Path

import pytest

from experiments import walk_plasma4 as xb

PI_LO = F(314159265358979323846, 10**20)
PI_HI = PI_LO + F(1, 10**20)


def test_pi_bounds() -> None:
    def atan(inv: int, terms: int) -> F:
        return sum((F((-1) ** i, (2 * i + 1) * inv ** (2 * i + 1)) for i in range(terms)), F())

    # Machin's identity and alternating series bounds.
    assert PI_LO < 16 * atan(5, 16) - 4 * atan(239, 7)
    assert PI_HI > 16 * atan(5, 17) - 4 * atan(239, 6)


def cosine(x: F) -> tuple[F, F]:
    """Enclose cos(pi*x) using monotonicity and opposite Taylor remainders."""
    assert 0 <= x < 1

    def partial(y: F, n: int) -> F:
        return sum(((-1) ** j * y ** (2 * j) / factorial(2 * j) for j in range(n)), F())

    return partial(PI_HI * x, 18), partial(PI_LO * x, 19)


@pytest.mark.parametrize("m", range(4))
def test_pulse_and_bracket(m: int) -> None:
    pulse = xb.pattern(m)
    assert len(pulse) == 32
    for r, w in enumerate(pulse):
        j = (2 * r + 1) * m % 64
        low, high = cosine(F(min(j, 64 - j), 32))
        assert round(low * 2**30) == w == round(high * 2**30)
    c0, c1 = cosine(F(m, 16))
    assert round(c0 * 2**50) == xb.COS_K[m] == round(c1 * 2**50)
    # For z = cos(2*pi/P) > C/2, (2z-C)^2 + C^2 + A increases with P.
    lo, hi = xb.PERIODS[m]
    _, left = cosine(F(2000, lo))
    right, _ = cosine(F(2000, hi))
    g = F(355 * 9, 904 * 128)
    assert c1 / 2 < left < right < 1
    assert (2 * left - c0) ** 2 + c1**2 + g * (1 + c1) < 2
    assert (2 * right - c1) ** 2 + c0**2 + g * (1 + c0) > 2


@pytest.mark.parametrize("m", range(4))
def test_reference_against_linear_coin(m: int) -> None:
    # Scale X,Y by sin(k/2) and u,v by cos(k/2) to remove square roots.
    c = F(xb.COS_K[m], 2**50)
    x = y = u = v = delta = F()
    e = F(1)
    fields, currents = xb.reference(m)
    for t in range(1, 13):
        delta += F(355, 904) * e
        j = F(9, 128) * ((1 - c) * x - (1 + c) * v)
        x, y, u, v = (
            c * x + (1 + c) * v,
            c * y - (1 + c) * u + delta,
            (1 - c) * x - c * v,
            (1 - c) * y + c * u - delta,
        )
        e -= j
        for r, w in enumerate(xb.pattern(m)):
            assert fields[t][r] == (w * e * 2**18) // 1
            assert currents[t - 1][r] == (w * j * 2**18) // 1


def test_filter_interpolation_and_limits() -> None:
    # First crossing interpolates between the first two filtered samples.
    # C(16,9)-C(16,11)=7072 and C(16,8)-C(16,6)=4862.
    p = [17] * 137
    assert xb.timing(tuple(p)) == (0, None)
    p[10], p[12], p[69], p[127] = 19, 18, 18, 18
    assert xb.timing(tuple(p)) == (3, (127 - 10 - F(7072, 7072 + 4862)) / 2)
    for m, (lo, hi) in enumerate(xb.PERIODS):
        for end, out in ((249 * hi, -1), (251 * lo, 1)):
            assert xb.period_ok(m, 3, F(end, 250000))
            assert not xb.period_ok(m, 2, F(end, 250000))
            assert not xb.period_ok(m, 3, F(end + out, 250000))
    assert xb.timing_order([F(3), F(4), F(2), F(1)])
    assert not xb.timing_order([F(3), F(3), F(2), F(1)])
    assert not xb.timing_order([F(4), F(3), F(2), F(1)])
    assert not xb.timing_order([F(3), None, F(2), F(1)])


def test_outward_errors() -> None:
    assert xb.error_ppt(((2, -3, 1),), ((1, -1, 10),)) == (113 * 10**12 + 80) // 81
    with pytest.raises(ValueError, match="power"):
        xb.error_ppt(((1,),), ((1,),))


@pytest.mark.parametrize("m", range(4))
def test_restoration_requires_every_grid_sample(m: int) -> None:
    e, j = xb.reference(m)
    read = xb.observe(m, 0, e, j)
    assert read.restored and read.field_ppt == read.current_ppt == 1
    silent = xb.observe(m, 2, (e[0],) * 137, ((0,) * 32,) * 136)
    assert not silent.restored and silent.count == 0 and silent.period is None

    # Corrupt the very last cell of just one series.
    def spike(rows: xb.Samples) -> xb.Samples:
        return (*rows[:-1], (*rows[-1][:-1], 1 << 54))

    assert not xb.observe(m, 0, spike(e), j).restored
    assert not xb.observe(m, 0, e, spike(j)).restored
    with pytest.raises(ValueError):
        xb.observe(m, 0, e, j[:-1])
    with pytest.raises(ValueError):
        xb.observe(m, 0, (e[0][:-1], *e[1:]), j)


def test_registration(tmp_path: Path) -> None:
    xb.freeze()
    changed = tmp_path / "different.md"
    changed.write_bytes(xb.PLAN.read_bytes() + b" ")
    with pytest.raises(ValueError, match="registration"):
        xb.freeze(changed)


def test_nonuniform_gauge_case() -> None:
    xb.curl_case()


def test_diagonal_reduction() -> None:
    full = xb.launch(3, 0, diagonal=0)
    stripe = xb.launch(3, 0)
    for _ in range(4):
        full, stripe = full.step(), stripe.step()
        assert full.B == stripe.B and full.L == stripe.L
        for i in range(1024):
            r = (i % 32 - i // 32) % 32
            for a, b in (
                (full.psi, stripe.psi),
                (full.e, stripe.e),
                (full.b, stripe.b),
                (full.j, stripe.j),
                (full.v, stripe.v),
                (full.rho, stripe.rho),
            ):
                assert a[i] == b[r]


def test_score_matrix() -> None:
    rows = []
    roots = bytes(32 * 137)
    for m, mode in xb.JOBS:
        e, j = xb.reference(m)
        if mode:
            e = (e[0],) * 137
            j = (((1 if mode == 1 else 0),) * 32,) * 136
        rows.append(xb.Row((m, mode), e, j, mode != 0, mode != 2, roots, 59494))
    assert xb.score(rows)
    for bad in (
        replace(rows[1], active=False),
        replace(rows[1], currents=rows[0].currents),
        replace(rows[2], constant=False),
        replace(rows[2], active=True),
    ):
        altered = rows.copy()
        altered[bad.job[1]] = bad
        assert not xb.score(altered)
    with pytest.raises(ValueError, match="matrix"):
        xb.score(rows[1:])
    with pytest.raises(ValueError, match="storage"):
        xb.score([replace(rows[0], bits=59493), *rows[1:]])


def test_legacy_projection() -> None:
    # Post-run regression fixture for the 27 matched preparations.
    assert xb.legacy() == (371, "68c15d81aafad58968b254966494a2be9473cdd24542902d933858bbd8ccc055")
