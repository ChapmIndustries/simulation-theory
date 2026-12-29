"""Independent small checks on the off-ledger RM-5 approximation."""

import json
from decimal import Decimal, localcontext
from math import exp

import pytest

from simtheory import bath_forecast as fc
from simtheory import chem_mayer
from simtheory.contracts import reactive_bend as b


def test_single_channel_reduces_to_pb() -> None:
    active = fc.Pair(7, 1, -3)
    empty = fc.Pair(0, 0, 0)
    counts = fc.counts(19, 2, 400, (active, empty, empty), 0)
    h2 = active.bound * chem_mayer.pair_factor(19, 400, active.edge)
    assert counts == pytest.approx([19 - 2 * h2, 2, h2, 0, 0, 0, 0, 0])


def test_enumerate_two_of_each() -> None:
    # V=1. HH, OH and OO have edge weights 3, 4 and 5, with only 2, 3 and 4 marked.
    pairs = (fc.Pair(2, 1, -1), fc.Pair(3, 1, -1), fc.Pair(4, 1, -1))
    got = fc.counts(2, 2, 1, pairs, 7)
    # Empty, one edge, two disjoint edges (one like matching or two unlike), water.
    z = 1 + (3 + 4 * 4 + 5) + (3 * 5 + 2 * 4**2) + 2 * 7
    h2, o2 = 2 * (1 + 5) / z, 4 * (1 + 3) / z
    oh, w = 3 * (4 + 4 * 4) / z, 2 * 7 / z
    assert got == pytest.approx([2 - 2 * h2 - oh - 2 * w, 2 - 2 * o2 - oh - w, h2, o2, oh, w, 0, 0])


def test_residual_must_be_nonnegative() -> None:
    bad = fc.Pair(2, 1, 0)
    with pytest.raises(ValueError, match="residual"):
        fc.counts(2, 2, 1, (bad, bad, bad), 0)


def test_mark_matches_independent_census_and_potential() -> None:
    # Bent water with an HH contact in the screened shell. Then lengthen one arm.
    q = b.Q
    a, c = fc.arm(97 * q // 100, 0), fc.arm(-q // 4, 94 * q // 100)
    origin = (6 * q,) * 3
    x = b.plus((origin,) * 3, (a[0], c[0], b.ZERO))
    f = b.local_evaluation(24 * q, (b.H, b.H, b.O), x)
    assert f.bonds == ((0, 2), (1, 2))
    assert fc.water_mark(a, c) == exp(-(f.potential / b.U) / fc.THERMAL)
    assert fc.water_mark(a, fc.arm(-q // 4, 14 * q // 10)) == 0


def test_oxygen_tag_reproduces_sealed_mixed_recursion() -> None:
    """Exchange tags on the actual grid and read back the marked multiplicities."""
    with localcontext() as ctx:
        ctx.prec = 60
        data = json.loads(fc.DEST.read_bytes(), parse_float=Decimal)
        pairs = [data["pairs_A3"][name] for name in ("HH", "OH", "OO")]
        volume = data["volume_A3"]
        hh, oh, oo = (p["J"] / volume for p in pairs)
        hh_mark, oh_mark, oo_mark = (p["I_b"] / volume for p in pairs)
        h, o = data["atoms_H_O"]
        for k, field in zip(data["K_water_A6"], ("coarse_prediction", "prediction"), strict=True):
            w = k / volume**2
            # Each tagged oxygen has zero, one O, one H or two H partners.
            z = [[Decimal(1)] * (h + 1) for _ in range(o + 1)]
            for j in range(2, h + 1):
                z[0][j] = z[0][j-1] + (j-1)*hh*z[0][j-2]
            for i in range(1, o + 1):
                for j in range(h + 1):
                    value = z[i-1][j]
                    if i > 1:
                        value += (i-1)*oo*z[i-2][j]
                    if j:
                        value += j*oh*z[i-1][j-1]
                    if j > 1:
                        value += (j*(j-1)//2)*w*z[i-1][j-2]
                    z[i][j] = value
            actual = [
                (h*(h-1)//2)*hh_mark*z[o][h-2],
                (o*(o-1)//2)*oo_mark*z[o-2][h],
                o*h*oh_mark*z[o-1][h-1],
                o*(h*(h-1)//2)*w*z[o-1][h-2],
            ]
            for val, target in zip(actual, data[field][2:6], strict=True):
                assert abs(val/z[o][h] - target) <= Decimal("1e-8")
