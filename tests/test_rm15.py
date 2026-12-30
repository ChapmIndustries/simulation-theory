"""RM-15 tests. Native cases need the optional build documented in reactive_md_rm15."""

from __future__ import annotations

import math
from random import Random
from decimal import Decimal, localcontext
from typing import Any

import pytest

from experiments import reactive_md_rm15 as rm
from experiments import rm15_score as score
from simtheory import qct
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub

Frame = tuple[b.Vector, ...]


def test_rejection_envelope() -> None:
    # Inspect every cubic segment of the four inner ADAPTIVE potentials.
    # Fixed-point Horner floors contribute at most 6/S eV plus pair rounding.
    with localcontext() as ctx:
        ctx.prec = 55
        for k, order in [(0, b.S), (1, b.S), (2, b.S), (1, b.order(b.S))]:
            q = Decimal(order) / b.S
            table = b.table(k)
            lower = Decimal(0)
            for j in range(2 * b.PARAM[k][3]):
                x, dx, y, dy = table[j]
                u, du, v, dv = table[j + 1]
                a, da = (x - y * q) / b.S, (dx - dy * q) / b.S
                z, dz = (u - v * q) / b.S, (du - dv * q) / b.S
                cubic = 2 * (a - z) + da + dz
                quad = 3 * (z - a) - 2 * da - dz
                disc = quad**2 - 3 * cubic * da
                lower = min(lower, a, z)
                if disc >= 0:
                    for sign in (-1, 1):
                        t = (-quad + sign * disc.sqrt()) / (3 * cubic)
                        if 0 < t < 1:
                            lower = min(lower, a + t * (da + t * (quad + t * cubic)))
            gap = lower + Decimal(b.PARAM[k][0]) * q * q
            assert Decimal("-1e-8") < gap < 0


def line(*positions: float) -> Frame:
    return tuple((round(a * b.Q), 0, 0) for a in positions)


def rule_cases() -> list[tuple[str, int, int, list[Frame], int]]:
    oh = line(0, 1, 4)
    near = line(0, 1, 2.95)
    shelf = line(0, 1, 3.1)
    split = line(0, 1.9, 5)
    new = line(0, 4, 1)
    hoo = line(0, 1, 2.3)
    return [
        ("duration", 1, 3, [oh] * 3, 0),
        ("inclusive", 1, 3, [oh] * 4, 4),
        ("survive", 1, 3, [oh, oh, split, oh, oh], 0),
        ("recross", 1, 3, [oh, oh, near, oh, oh], 0),
        ("start", 1, 3, [shelf] * 5, 0),
        ("taper", 1, 3, [oh, line(0, 1.6, 5), oh, oh], 4),
        ("no loose formation", 1, 3, [line(0, 1.45, 5)] * 4, 0),
        ("partner swap", 1, 3, [oh, oh, new, new], 0),
        ("other OH", 1, 3, [new] * 4, 4),
        ("hold after start", 1, 3, [oh, shelf, shelf, oh], 4),
        ("water", 0, 3, [line(0, 5, 1, 2)] * 4, 2),
        ("exchange", 2, 3, [oh] * 4, 8),
        ("capture", 2, 3, [hoo] * 4, 128),
        ("fleeting capture", 2, 3, [hoo, hoo, oh, oh], 0),
        ("two OH", 3, 3, [line(0, 6, 1, 5)] * 4, 16),
        ("two OH permuted", 3, 3, [line(0, 6, 5, 1)] * 4, 16),
        ("H2 and O2", 3, 3, [line(0, 0.75, 5, 6.2)] * 4, 32),
        ("water and O2", 4, 3, [line(1, 0, 2, 5, 6.2)] * 4, 64),
        ("water wrong remnant", 4, 3, [line(1, 0, 2, 5, 9)] * 4, 0),
        ("hot fragments", 1, 3, [oh, split, oh, oh, oh, oh], 4),
    ]


def check_products(trace: Any) -> None:
    for name, case, wait, seq, expected in rule_cases():
        assert trace(case, wait, tuple(seq))[2] == expected, name


def test_products() -> None:
    native = pytest.importorskip("experiments._qct")
    check_products(native.trace)


def test_product_clocks() -> None:
    assert (rm.WAIT - 1) * qct.DT < 200 <= rm.WAIT * qct.DT
    assert rm.LIMIT * qct.DT <= 300 < (rm.LIMIT + 1) * qct.DT


def check_sample(module: Any) -> None:
    for c in range(5):
        seed = 91 + c
        radius = qct.RADIUS[c]
        st, impact, energy = module.sample(8, c, 1500, seed, radius)
        g = Random(seed)
        assert impact == radius * math.sqrt(g.random()), "disk"
        assert math.isclose(
            energy, -1500 * 8.617333262145e-5 * (math.log(1 - g.random()) + math.log(1 - g.random()))
        ), "flux"
        assert st.momentum() == b.ZERO, "project"
        assert st == module.sample(9, c, 1500, seed, radius)[0], "matched"
        assert st.species == qct.SP[c]
        p = b.plus(st.p, rm.force(8, st).kick)
        n = qct.SPLIT[c]
        ma = sum(b.MASS[h] for h in st.species[:n]) / 1024
        mb = sum(b.MASS[h] for h in st.species[n:]) / 1024
        mu = ma * mb / (ma + mb)
        assert math.isclose(module.mean_speed(c, 1500), math.sqrt(8 * qct.KB * 1500 / (math.pi * qct.AMU * mu)))
        v = sum(u[0] for u in p[:n]) / (128 * 1024 * mu * b.Q * qct.DT)
        assert v > 0 and math.isclose(qct.AMU * mu * v * v / 2, energy, rel_tol=2e-8), "translation"
        assert abs(sum(u[1] for u in p[:n])) < 4
        assert not any(i < n <= j for i, j in b.neighbours(st.box, st.x))
        assert not all(u[2] == 0 for u in p), "thermal"


def test_thermal() -> None:
    check_sample(qct)
    for law, c, t, r in [(7, 1, 1000, 1), (6, 1, 0, 1), (8, 5, 1000, 1), (9, 0, 2000, 4.1)]:
        with pytest.raises(ValueError):
            qct.sample(law, c, t, 1, r)


@pytest.mark.parametrize("law", [6, 8, 9, 10])
def test_differential(law: int) -> None:
    pytest.importorskip("experiments._qct")
    g = Random(1500)
    for c, sp in enumerate(qct.SP):
        st, _, _ = rm.launch(law, c, 1500, 9000014)
        for rep in range(76):
            coords = tuple(
                sub.vector(*(qct.BOX // 2 + round(b.Q * g.uniform(-1.1, 1.1)) for _ in range(3))) for _ in sp
            )
            if rep >= 70:
                t = sp[0] + sp[1]
                cut = (140, 168, 200)[t] if law != 6 else (170, 180, 200)[t]
                coords = (
                    (qct.BOX // 2,) * 3,
                    (qct.BOX // 2 + round(b.Q * cut / 100) + rep - 73, qct.BOX // 2, qct.BOX // 2),
                    *coords[2:],
                )
            s = b.State(st.box, sp, coords, st.p) if rep else st
            assert rm.force(law, s).kick == rm.advance(law, c, s, -1)
        # Rebase inside a live encounter, then compare the next 16 fine steps.
        x, p = rm.advance(law, c, st, 3000)[-2:]
        start = b.State(st.box, sp, x, p, 3000)
        s = start
        for _ in range(16):
            s = sub.Subcycle(8, s)._advance(rm.force(law, s))[0].frame
        assert rm.advance(law, c, start, 16)[-2:] == (s.x, s.p)
        assert s.momentum() == b.ZERO


def test_endpoints() -> None:
    pytest.importorskip("experiments._qct")
    for c in range(5):
        t = rm.one(8, c, 1500, 9000004)
        assert abs(t[-1]) < 0.001


def test_rates() -> None:
    assert score.wilson(0, 100) == pytest.approx((0, 0.0369934982))
    assert score.wilson(100, 100) == pytest.approx((0.9630065018, 1))
    assert score.wilson(5, 10) == pytest.approx((0.23659309, 0.76340691))
    assert score.scale(0, 1500) == pytest.approx(math.pi * 16e-9 * qct.mean_speed(0, 1500), abs=1e-20)
    assert [score.reference(i, 1500) * 1e12 for i in range(1, 8)] == pytest.approx(
        [7.5889137, 2.7868691, 1.0923683, 464.04592, 88.068886, 43.327583, 193.35963]
    )
    with pytest.raises(ValueError):
        score.wilson(2, 1)


@pytest.mark.parametrize(
    "ref, lo, hi, expected",
    [
        # Point exactly on either edge. The interval straddles the edge.
        (3, 0.8, 1.2, (1, 0, 1, 1)),
        (1 / 3, 0.8, 1.2, (1, 0, 1, 1)),
        # Point outside. The interval just touches the band, then misses.
        (3.75, 0.8, 1.25, (0, 0, 1, 1)),
        (0.25, 0.75, 1.2, (0, 0, 1, 1)),
        (3.75, 0.8, 1.24, (0, 0, 0, 1)),
        (0.25, 0.76, 1.2, (0, 0, 0, 1)),
        # Precision is relative to the estimate. Check each endpoint separately.
        (2, 0.7, 1.3, (1, 1, 1, 1)),
        (2, 0.69, 1.3, (1, 1, 1, 0)),
        (2, 0.7, 1.31, (1, 1, 1, 0)),
    ],
)
def test_rate_flags(
    monkeypatch: pytest.MonkeyPatch, ref: float, lo: float, hi: float, expected: tuple[int, int, int, int]
) -> None:
    # One hit in two launches at scale 2 gives k = 1. Supply exact interval
    # endpoints to isolate the decisions from Wilson arithmetic (test_rates).
    monkeypatch.setattr(score, "scale", lambda c, t: 2.0)
    monkeypatch.setattr(score, "reference", lambda ch, t: ref)
    monkeypatch.setattr(score, "wilson", lambda h, n: (lo / 2, hi / 2))
    miss = score.Observation(0, 1, rm.LIMIT, 2, 0, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0)
    hit = miss._replace(status=1, close=0, seen=2, separated=2, valid=2, best1=rm.WAIT, runs1=1)
    rates, _ = score.cell([hit, miss], law=9, c=0, t=1500, ch=1, pred=None)
    assert rates[5:9] == [1, lo, hi, ref]
    in3, wholly, possible, precise = rates[13:17]
    assert (in3, wholly, possible, precise) == expected


def test_matched_laws() -> None:
    pytest.importorskip("experiments._qct")
    for c in (0, 2):
        for i in (9000004, 9000010):
            a, w = rm.batch((89, c, 1500, i, 1))[1]
            v = rm.one(9, c, 1500, i)
            assert w[:-2] == v[:-2] and w[-1] == v[-1]
            if c == 2:
                assert a[1:] == w[1:]

            u, z = rm.batch((910, c, 1500, i, 1))[1]
            assert rm.launch(9, c, 1500, i) == rm.launch(10, c, 1500, i)
            assert u[:-2] == v[:-2] and u[-1] == v[-1]
            if c == 2:
                assert u[1:] == z[1:] and z[-2] == 1
