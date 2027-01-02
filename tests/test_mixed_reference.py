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


def test_rm36e_rates_and_units(monkeypatch: pytest.MonkeyPatch) -> None:
    """Independent high-precision substitutions in the six literature expressions."""
    oxidation = {"O": 7e-14, "O2": 3e-17, "HO2": 2e-14}
    initial = {"H2": 22, "O2": 24, "CO": 24, "N2": 8, "OH": 23, "N": 16, "O": 8}
    original = ref.rates(oxidation=oxidation)
    net = ref.rm36e_rates(oxidation, initial, 18)
    by_pair = {("+".join(r.reactants), "+".join(r.products)): r.k for r in net}
    assert len(net) == len(by_pair) == 17
    assert len(set(original) & set(net)) == 11
    for key, k in {
        ("H+O2", "OH+O"): 3.745079737970173e-12,
        ("O+OH", "O2+H"): 1.4574882942125203e-11,
        ("N+OH", "NO+H"): 3.936103466195801e-11,
        ("N+NO", "N2+O"): 3.5e-11,
        ("N+O", "NO"): 3.005962438888606e-11,
        ("CO+O", "CO2"): 1.6413470881457635e-14,
    }.items():
        assert math.isclose(by_pair[key], k, abs_tol=0, rel_tol=2e-14)
    assert by_pair["H+O2", "HO2"] == original[6].k
    assert original[2].k == 0 and ref.rates(oxidation=oxidation) == original
    monkeypatch.setattr(ref, "rates", lambda **kwargs: original[:-1])
    with pytest.raises(ValueError, match="missing RM-36c"):
        ref.rm36e_rates(oxidation, initial, 18)


def test_rm36e_collider_census_and_volume() -> None:
    ks = dict.fromkeys(("O", "O2", "HO2"), 0.0)
    initial = {"N2": 1, "O2": 2, "N": 3, "O": 4, "NO": 5, "OH": 6, "H2": 7, "CO": 8, "H2O": 9, "CO2": 10}
    # Independent weighted sums. Choose a dilute bath to expose the low-pressure dependence.
    effective = 21 + 2.5 * 7 + 1.9 * 8 + 12 * 9 + 3.8 * 10
    for side in (125, 250):
        density = (side * 1e-8) ** -3
        low = 9.185513779e-34 * density * effective
        co = 1 / (1 / 1.642300017e-14 + 1 / low)
        for all_air, air in ((False, 10), (True, 50)):
            net = ref.rm36e_rates(ks, initial, side, all_air=all_air)
            observed = {r.channel: r.k for r in net}
            no = (2.8e-28 * air + 5.5e-27 * 5) * 2000**-1.5 * density
            assert math.isclose(observed["CO+O(+M)"], co, rel_tol=1e-9)
            assert math.isclose(observed["N+O+M"], no, rel_tol=1e-14)
    sparse = {r.channel: r.k for r in ref.rm36e_rates(ks, {"OH": 9}, 18)}
    assert sparse["N+O+M"] == 0 < sparse["CO+O(+M)"]
    diagnostic = ref.rm36e_rates(ks, {"OH": 9}, 18, all_air=True)
    assert math.isclose(diagnostic[-1].k, 2.8e-28 * 2000**-1.5 * 9 / (18e-8)**3, rel_tol=1e-14)
    for census, side in (({"N": -1}, 18), ({"He": 1}, 18), ({"N2": True}, 18), ({}, 0)):
        with pytest.raises(ValueError):
            ref.rm36e_rates(ks, census, side)


def test_rk4_registered_panel_and_remainder() -> None:
    # A conserved single N collider makes H2 decay linear. Choose k so that
    # 32 ticks give h*lambda = 1. The RK4 stability polynomial gives R(-1)
    # = 3/8 and R(-1/2) = 233/384, distinguishable even at low precision.
    k = 1 / (32 * ref.DT_FS / 8 * 1e9)
    net = (ref.Rate("test", "dissociation", ("N", "H2"), ("N", "H", "H"), k),)
    initial = {"N": 1, "H2": 1}
    y, flows = ref.solve(initial, 1, [0, 48], net)
    remaining = (3 / 8) * (233 / 384)
    assert math.isclose(y[48]["H2"], remaining, rel_tol=1e-13)
    assert math.isclose(flows[48][0], 1 - remaining, rel_tol=1e-13)
    fine, _ = ref.solve(initial, 1, [0, 32], net, subdivisions=2)
    assert math.isclose(fine[32]["H2"], (233 / 384)**2, rel_tol=1e-13)


def test_rm36e_stoichiometry_and_extents() -> None:
    start = dict.fromkeys(ref.SPECIES, 3)
    net = ref.rm36e_rates(dict.fromkeys(("O", "O2", "HO2"), 1e-13), start, 18)

    def atoms(s: str, element: str) -> int:
        return int(element in s) + int(element + "2" in s)

    for term in net:
        for elem in "HCNO":
            assert sum(atoms(s, elem) for s in term.reactants) == sum(atoms(s, elem) for s in term.products)
    y, flow = ref.solve(start, 18, [0, 31, 2157], net)
    assert not any(flow[0]) and all(x > 0 for x in flow[2157])
    for t in (31, 2157):
        for s in ref.SPECIES:
            source = math.fsum(
                (r.products.count(s) - r.reactants.count(s)) * x for r, x in zip(net, flow[t], strict=True)
            )
            assert math.isclose(y[t][s], start[s] + source, rel_tol=0, abs_tol=1e-12)
    for r in (
        ref.Rate("test", "x", ("O", "O"), ("O2",), 1.0),
        ref.Rate("test", "x", ("O", "N"), ("NO",), math.nan),
        ref.Rate("test", "x", ("N", "O"), ("X",), 1e-12),
    ):
        with pytest.raises(ValueError, match="elementary"):
            ref.solve(start, 18, [0, 1], (r,))
