"""RM-36 reference checks use only the pinned text tables and Python."""

from __future__ import annotations

from pathlib import Path

import pytest

from simtheory import mixed_reference as ref


def test_measured_rates_and_sensitivities() -> None:
    base = ref.rates()
    assert [r.k for r in base] == [
        4.26409403e-11, 1.85647707e-11, 0.0, 7.84909682e-11, 7.84909682e-11,
        4.7841075e-11, 2.26118078e-10, 1.4791442394643988e-12, 7.922218491612935e-19, 8.012487261900859e-12,
    ]
    old = ref.rates(air=31)
    assert old[:-2] == base[:-2]
    assert (old[-2].k, old[-1].k) == (7.38416688514263e-19, 4.262236367543654e-12)
    no_capture = ref.rates(retain=False)
    assert no_capture[:6] + no_capture[7:] == base[:6] + base[7:]
    assert no_capture[6].k == 0
    with pytest.raises(ValueError):
        ref.rates(air=33)


def test_input_integrity(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    for rows in ([], [{"k": "1"}, {"k": "1"}], [{"k": "-1"}], [{"k": "nan"}]):
        with pytest.raises(ValueError):
            ref._k(rows)
    h = ref.rates()[0].source
    (tmp_path / h).write_bytes(b"T\tk\n2000\t1\n")
    monkeypatch.setattr(ref, "_RUNS", tmp_path)
    with pytest.raises(ValueError, match="changed rate table"):
        ref.rates()


def test_equal_tail_quantiles_and_threshold() -> None:
    assert ref.band(0) == (0, 0)
    assert ref.band(0.01) == (0, 0)
    assert ref.band(1) == (0, 3)
    assert ref.band(5) == (1, 10)
    assert ref.band(9) == (4, 15)
    assert ref.band(10) == (5, 20)
    assert ref.band(10.25) == (5.125, 20.5)
    for mean in (-1.0, float("nan"), float("inf")):
        with pytest.raises(ValueError):
            ref.band(mean)


def test_analytic_isolated_equimolar_consumption() -> None:
    # CO + OH alone produces CO2 and H. Integrate dX/dt = -k X^2/V.
    times = [0, 1, 37, 9311]
    initial = {"CO": 20, "OH": 20}
    observed = ref.integrate(initial, 8, times, subdivisions=2)
    assert list(observed) == times
    for t, y in observed.items():
        seconds = t * ref.DT_FS / 8 * 1e-15
        volume = (8e-8) ** 3
        expected = 1 / (1 / 20 + 1.4791442394643988e-12 * seconds / volume)
        assert y["CO"] == y["OH"] == pytest.approx(expected, abs=1e-12)
        assert y["CO2"] == y["H"] == pytest.approx(20 - expected, abs=1e-12)
    assert initial == {"CO": 20, "OH": 20}


def test_stoichiometry_and_closure() -> None:
    def elements(counts: dict[str, float]) -> tuple[float, ...]:
        return (
            2 * (counts["H2"] + counts["H2O"]) + counts["OH"] + counts["HO2"] + counts["H"],
            2 * (counts["O2"] + counts["CO2"] + counts["HO2"]) + counts["NO"]
            + counts["CO"] + counts["OH"] + counts["O"] + counts["H2O"],
            counts["CO"] + counts["CO2"],
            2 * counts["N2"] + counts["N"] + counts["NO"],
        )

    initial = dict.fromkeys(ref.SPECIES, 2)
    result = ref.integrate(initial, 11, [0, 1023])
    assert elements(result[0]) == pytest.approx((14, 22, 4, 8))
    assert elements(result[1023]) == pytest.approx(elements(result[0]), abs=1e-12)
    assert result[1023]["H2O"] > 2
    assert result[1023]["NO"] > ref.integrate(initial, 11, [0, 1023], air=31)[1023]["NO"] > 2
    assert result[1023]["HO2"] > ref.integrate(initial, 11, [0, 1023], retain=False)[1023]["HO2"]


def test_invalid_inputs_and_no_silent_clipping() -> None:
    for times in ([], [1], [0, 0], [0, -1]):
        with pytest.raises(ValueError):
            ref.integrate({}, 8, times)
    for side, sub in ((0, 1), (8, 0)):
        with pytest.raises(ValueError):
            ref.integrate({}, side, [0], subdivisions=sub)
    for initial in ({"He": 1}, {"O": -1}):
        with pytest.raises(ValueError):
            ref.integrate(initial, 8, [0])
    with pytest.raises(ArithmeticError):
        ref.integrate({"H": 1000, "O2": 1000}, 1, [0, 32])
