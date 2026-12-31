"""Synthetic RM-27b gate fixtures, independent of the native integrator."""

from __future__ import annotations

import math

import pytest

from simtheory.carbon_score import HEADER, Row, score


def example() -> dict[int, Row]:
    return {t: (1000, 100, 10, 300, 3, 10.0 * ref, ref)
            for t, ref in ((2000, 4.), (1500, 2.), (1000, 1.))}


def check(rows: dict[int, Row], verdict: str) -> list[dict[str, object]]:
    result = [dict(zip(HEADER.split(), row, strict=True)) for row in score(rows)]
    assert [r["T"] for r in result] == [1000, 1500, 2000]
    assert [r["verdict"] for r in result] == [verdict] * 3
    return result


def test_rates_and_intervals() -> None:
    a, b, c = check(example(), "PASS")
    assert a["raw_MC_rel_sigma"] == pytest.approx(math.sqrt(.009))
    assert a["raw_ratio"] == 1 and a["filtered_ratio"] == .9
    assert b["k_raw"] == 2 and b["k_filtered"] == 1.8
    assert c["resident_fraction"] == .01 and c["below_fraction"] == .1
    assert a["next_T"] == 1500 and b["next_T"] == 2000 and c["next_T"] is None
    assert a["raw_slope_K"] == pytest.approx(-3000 * math.log(2))
    assert b["filtered_slope_K"] == pytest.approx(-6000 * math.log(2))
    assert c["raw_slope_ok"] is None


@pytest.mark.parametrize("ratio", [1, 9])
def test_rate_bounds_inclusive(ratio: int) -> None:
    rows = {t: (1000, 100, 0, 300, 3, ratio * flux, 3 * ref)
            for t, (_, _, _, _, _, flux, ref) in example().items()}
    check(rows, "PASS")


@pytest.mark.parametrize(("replacement", "field"), [
    ((1000, 100, 10, 300, 6, 10., 1.), "residence_ok"),
    ((1000, 100, 15, 300, 3, 10., 1.), "ZPE_ok"),
    ((400, 40, 4, 100, 1, 10., 1.), "MC_ok"),
    ((1000, 100, 10, 300, 3, 3.5, 1.), "filtered_rate_ok"),
    ((1000, 100, 10, 300, 3, 31., 1.), "raw_rate_ok"),
])
def test_each_strict_cut_and_rate(replacement: Row, field: str) -> None:
    rows = example()
    rows[1000] = replacement
    a = check(rows, "FAIL")[0]
    assert a[field] == 0


@pytest.mark.parametrize(("gain", "verdict"), [(7.99, "FAIL"), (8., "PASS"), (32., "PASS"), (32.01, "FAIL")])
@pytest.mark.parametrize("reverse", [False, True])
def test_inclusive_adjacent_slopes(gain: float, verdict: str, reverse: bool) -> None:
    # First interval scales both rates together. Only the second slope varies.
    data = [(1., 1.), (2., 2.), (2 * gain, 32.)]
    if reverse:
        data.reverse()
    rows = {t: (1000, 100, 0, 300, 3, 10 * raw, ref)
            for t, (raw, ref) in zip((1000, 1500, 2000), data, strict=True)}
    result = check(rows, verdict)
    assert result[int(not reverse)]["raw_slope_ok"] == int(verdict == "PASS")


def test_filtered_slope_is_diagnostic() -> None:
    rows = example()
    rows[1500] = (1000, 100, 0, 300, 3, 11., 1.1)
    a = check(rows, "PASS")[0]
    assert a["filtered_slope_K"] == pytest.approx(-3000 * math.log(1.1 / .9))
    rows[1500] = (1000, 100, 0, 300, 3, 10., 1.)
    assert check(rows, "FAIL")[0]["raw_slope_ok"] == 0


def test_zero_products_or_no_episodes() -> None:
    rows = example()
    rows[1500] = (1000, 0, 0, 0, 0, 20., 2.)
    a, b, _ = check(rows, "FAIL")
    assert a["filtered_slope_K"] is None and b["raw_slope_K"] is None
    assert b["raw_MC_rel_sigma"] is b["below_fraction"] is b["resident_fraction"] is None
    assert b["MC_ok"] == b["ZPE_ok"] == b["residence_ok"] == 0
    assert b["raw_ratio"] == b["filtered_ratio"] == 0


@pytest.mark.parametrize("row", [
    (1000, 100, True, 300, 3, 10., 1.),
    (1000, 100, 101, 300, 3, 10., 1.),
    (1000, 100, 10, 300, 301, 10., 1.),
    (1000, 100, 10, 999, 901, 10., 1.),
    (1000, 100, 10, 300, 3, math.nan, 1.),
    (1000, 100, 10, 300, 3, 10., 0.),
])
def test_invalid_inputs(row: Row) -> None:
    rows = example()
    rows[1000] = row
    with pytest.raises(ValueError):
        score(rows)
    del rows[1000]
    with pytest.raises(ValueError):
        score(rows)
