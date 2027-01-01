"""RM-36 reference checks use only the pinned text tables and Python."""

from __future__ import annotations

import math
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


def test_oxidation_channels() -> None:
    ks = {"O": 7e-12, "O2": 3e-13, "HO2": 2e-11}
    network = ref.rates(oxidation=ks)
    assert network[:-3] == ref.rates()
    assert [(r.channel, r.reactants, r.products, r.k) for r in network[-3:]] == [
        ("CO+O2", ("CO", "O2"), ("CO2", "O"), ks["O2"]),
        ("CO+HO2", ("CO", "HO2"), ("CO2", "OH"), ks["HO2"]),
        ("CO+O", ("CO", "O"), ("CO2",), ks["O"]),
    ]
    for invalid in ({"O": 0.0}, {**ks, "OH": 1.0}):
        with pytest.raises(ValueError, match="CO partners"):
            ref.rates(oxidation=invalid)
    for value in (-1.0, math.nan, math.inf, False):
        with pytest.raises(ValueError, match="oxidation rate"):
            ref.rates(oxidation={**ks, "O2": value})


@pytest.mark.parametrize("partner", ["O", "O2"])
def test_single_oxidation_flux_has_one_volume_factor(partner: str) -> None:
    # With H and N absent, stop secondary oxidation by setting the other k's to zero.
    ks = dict.fromkeys(("O2", "HO2", "O"), 0.0)
    ks[partner] = 1e-11
    initial = {"CO": 12, partner: 12}
    y = ref.integrate(initial, 10, [0, 3210], oxidation=ks)[3210]
    elapsed = 3210 * ref.DT_FS / 8 * 1e-15
    remaining = 1 / (1 / 12 + ks[partner] * elapsed / (10e-8) ** 3)
    assert math.isclose(y["CO"], remaining, rel_tol=1e-12)
    assert math.isclose(y[partner], remaining, rel_tol=1e-12)
    assert math.isclose(y["CO2"], 12 - remaining, abs_tol=1e-12)
    if partner == "O2":
        assert math.isclose(y["O"], y["CO2"], abs_tol=1e-12)


def test_ho2_transfer_does_not_require_initial_oh() -> None:
    ks = {"O2": 0.0, "HO2": 1e-11, "O": 0.0}
    initial = {"CO": 7, "HO2": 3}
    y = ref.integrate(initial, 11, [0, 32], oxidation=ks)[32]
    assert y["OH"] > 0 and y["CO2"] > 0
    assert math.isclose(y["CO"] + y["CO2"], 7.0, abs_tol=1e-12, rel_tol=0)
    assert math.isclose(sum(y[k] for k in ("H", "OH", "HO2")) + 2 * (y["H2"] + y["H2O"]), 3.0, abs_tol=1e-12, rel_tol=0)


def test_pooled_gate_scales_mean_before_branching() -> None:
    score = ref.pooled_gate(0.25, [0, 0, 0, 3])
    assert score["draws"] == 4 and score["observed"] == 3
    assert score["band"] == "Poisson95" and score["status"] == "PASS"
    assert (score["lo"], score["hi"]) == (0, 3)
    assert ref.pooled_gate(0.25, [1] * 4)["status"] == "FAIL"
    for total, status in ((4, "FAIL"), (5, "PASS"), (20, "PASS"), (21, "FAIL")):
        gate = ref.pooled_gate(2.5, [total, 0, 0, 0])
        assert gate["band"] == "factor2" and gate["status"] == status
    # Apply unrounded bounds and use the actual number of boxes.
    assert ref.pooled_gate(2.00001, [1] * 5)["status"] == "FAIL"
    for bad in ([1, 1, 1], [0, 0, 0, -1], [False, 0, 0, 0]):
        with pytest.raises(ValueError):
            ref.pooled_gate(2.5, bad)
