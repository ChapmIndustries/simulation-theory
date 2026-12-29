"""RM-9 static reference. No trajectory, its counts or its timing enter."""

import json
from math import fsum

import pytest

from simtheory import bath_forecast2 as old
from simtheory import bath_forecast3 as fc
from simtheory.chem_equilibrium import KB_EV


def test_distinct_weight_and_pair_temperatures() -> None:
    cold, hot = fc._grid(1200), fc._grid(1500)
    assert cold.THERMAL == KB_EV * 1200
    assert hot.THERMAL == old.THERMAL == KB_EV * 1500
    assert cold.TEMP_K == 1200 and hot.TEMP_K == old.TEMP_K == 1500
    for kind in range(3):
        assert cold.pair(kind).bound > hot.pair(kind).bound
    for end in (0, 1):
        assert cold.trimer(end, 4, 4) > hot.trimer(end, 4, 4)
    point = (0.5, 0.5, 0.5, 0.25, 0.25, 0.25)
    assert cold.peroxide(point) > hot.peroxide(point) > 0


def test_oxygen_derivative_by_enumeration() -> None:
    # At two H and two O, the empty, one-pair, two-pair, HOH, HOO
    # and HOOH terms have weights 1, 24, 47, 14, 22 and 13.
    toy = {
        "atoms_H_O": [2, 2], "volume_A3": 1,
        "pairs_A3": {"HH": {"I_b": 2, "J": 3}, "OH": {"I_b": 3, "J": 4}, "OO": {"I_b": 4, "J": 5}},
        "K_H2O_A6": [7], "K_HO2_A6": [11], "K_H2O2_A9": [13],
    }
    assert fc.oxygen_counts(toy, 0) == pytest.approx([n / 121 for n in (82, 66, 12, 16, 60, 14, 22, 13, 0, 0)])


def test_shares_have_different_denominators() -> None:
    parts = fc.shares([0, 0, 80, 0, 0, 0, 32, 32, 0, 0])
    assert parts["component_share"] == [n / 144 for n in (0, 0, 80, 0, 0, 0, 32, 32)]
    assert parts["H_share"] == [0, 0, 0.625, 0, 0, 0, 0.125, 0.25, 0, 0]
    assert parts["O_share"] == [0, 0, 0, 0, 0, 0, 0.5, 0.5, 0, 0]


@pytest.mark.parametrize("index,value", [(0, 1), (1, -1), (2, float("nan")), (5, 127), (8, 1), (9, 1)])
def test_invalid_inventory(index: int, value: float) -> None:
    row = [0.0] * 10
    row[5] = 128
    row[index] = value
    with pytest.raises(ValueError):
        fc.shares(row)


def test_registration_precedes_quadrature(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(fc, "PLAN_SHA", "0" * 64)
    monkeypatch.setattr(fc, "_grid", lambda t: pytest.fail("unsealed integration"))
    with pytest.raises(ValueError, match="registration"):
        fc.main()


def test_published_grids_and_sensitivity() -> None:
    doc = json.loads(fc.DEST.read_bytes())
    assert fc.validate(doc)
    baseline = json.loads(old.DEST.read_bytes())
    hot, cold = doc["forecasts"]
    assert hot["prediction"] == pytest.approx(baseline["prediction"], rel=1e-9, abs=1e-16)
    assert cold["prediction"][5] > hot["prediction"][5]
    for row in (hot, cold):
        for index in (6, 7):
            assert row["prediction"][index] > 0
        for key in ("component_share", "H_share", "O_share"):
            assert fsum(row[key]) == pytest.approx(1, abs=1e-10)
    hot["O_share"][6] *= 0.5
    assert not fc.validate(doc)
    hot["O_share"][6] *= 2
    hot["K_H2O2_A9"][1] *= 1e14
    assert not fc.validate(doc)
