"""Regression against the RM-15 registration and independent fixed rate fixtures."""

import math
from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest

from experiments import rm15_score
from simtheory import kinetics_reference as ref

TEMPS = (1000, 1500, 2000)


def test_all_registered_values() -> None:
    raw = Path("runs/2026-12-29_rm15_REGISTRATION.md").read_text()
    records = raw.split("TRANSFER pred/ref\n")[1].split("\n\n")[0].splitlines()
    seen: set[tuple[int, int]] = set()
    for row in records:
        i, j, printed = row.split()[:3]
        ch, t = int(i), int(j)
        seen.add((ch, t))
        expected = pytest.approx(float(printed), rel=5e-9, abs=0)
        assert ref.k(ch, t, extrapolate=True) == expected
        assert rm15_score.reference(ch, t) == expected
    assert seen == {(ch, t) for ch in range(1, 8) for t in TEMPS}
    assert rm15_score.RANGES == ((250, 2500), (298, 3300), (800, 3500), (250, 1000),
                                 (250, 1000), (1300, 2000), (298, 1500))
    for ch in (0, 8):
        with pytest.raises(ValueError):
            rm15_score.reference(ch, 1500)


def test_additional_channels() -> None:
    expected = {
        8: (1.8e-33, 1.2e-33, 9e-34),
        9: (1.27899361780e-34, 9.47501776203e-35, 8.15522336455e-35),
        10: (2.3e-32, 1.02222222222e-32, 5.75e-33),
        11: (7591.64508454, 25858163.8141, 1509136682.13),
    }
    for ch, row in expected.items():
        assert [ref.k(ch, t, extrapolate=True) for t in TEMPS] == pytest.approx(row, abs=0, rel=5e-12)
        assert ref.RATES[ch].units == (ref.UNI if ch == 11 else ref.TER)
    assert ref.OH_HO2_COLD.k(300) == 4.8e-11 * math.exp(250 / 300)
    assert ref.H2O2_LOW.k(1000) == 3.8e-8 * math.exp(-21.96)
    assert ref.H_HO2_OTHER.k(298) == 2.4e-12
    with pytest.raises(ValueError):
        ref.H_HO2_OTHER.k(300)


def test_sources_units_and_ranges() -> None:
    assert tuple(ref.RATES) == tuple(range(1, 12))
    assert ref.RATES[1].factors == (10**0.1, 10**0.3)
    assert ref.RATES[4].factors == (10**0.15,) * 2
    assert ref.RATES[9].factors == (1.3, 1.3)
    for ch, row in ref.RATES.items():
        assert row.doi == (ref.TH86 if ch == 9 else ref.B05)
        assert "p." in row.row and min(row.factors) > 1
        lo, hi = row.valid_K
        assert row.k(lo) > 0 and row.k(hi) > 0
        for t in (lo - 1, hi + 1):
            with pytest.raises(ValueError):
                ref.k(ch, t)
        for bad in (0, -1, math.inf, math.nan, True):
            with pytest.raises(ValueError):
                ref.k(ch, bad, extrapolate=True)
        with pytest.raises(FrozenInstanceError):
            setattr(row, "limit", "changed")  # noqa: B010
    with pytest.raises(ValueError):
        ref.branching(1500)


def test_conditional_branching_and_ffcm() -> None:
    for t, f, trial, release in zip(TEMPS, (0.854689351, 0.840488093, 0.832975568),
                                    (0.813485825, 0.715245616, 0.614862495),
                                    (0.819248999, 0.723010754, 0.623925719), strict=True):
        assert ref.branching(t, extrapolate=True) == pytest.approx((f, 1 - f), abs=1e-9)
        assert ref.ffcm_branching(t, "trial")[0] == pytest.approx(trial, abs=1e-9)
        assert ref.ffcm_branching(t, "release")[0] == pytest.approx(release, abs=1e-9)
        full = ref.ffcm_branching(t, "release", include_other=True)
        assert sum(full) == pytest.approx(1) and 0 < full[0] < release and full[2] > 0
    assert [ref.ffcm_k(6, t, "trial") for t in TEMPS] == pytest.approx(
        [2.320055323e-11, 3.587060380e-11, 6.306829330e-11], abs=0, rel=1e-9)
    assert [ref.ffcm_k(6, t, "release") for t in TEMPS] == pytest.approx(
        [2.422235363e-11, 3.684633110e-11, 6.418778658e-11], abs=0, rel=1e-9)
    assert ref.ffcm_k(4, 1500, "trial") == pytest.approx(1.063097904e-10, abs=0, rel=1e-9)
    assert ref.ffcm_k(5, 1500, "release") == pytest.approx(3.387083919e-11, abs=0, rel=1e-9)
