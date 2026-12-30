"""Independent checks of the off-ledger RM-5, RM-7 and RM-9 forecasts."""

import json
from decimal import Decimal, localcontext
from math import exp, fsum, pi

import pytest

from simtheory import bath_forecast as fc
from simtheory import chem_mayer
from simtheory.chem_equilibrium import KB_EV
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
        data = json.loads(fc.RM5.dest.read_bytes(), parse_float=Decimal)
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


PAIRS = (fc.Pair(2, 1, -1), fc.Pair(3, 1, -1), fc.Pair(4, 1, -1))


def test_count_by_hand_for_two_of_each() -> None:
    # 1 empty set, 6 possible single pairs, 3 two-pair matchings, 4 trimers, 1 tetramer.
    # The positive integrals include both strict HOO and both strict HOOH assignments.
    z = 1 + (3 + 4 * 4 + 5) + (3 * 5 + 2 * 4**2) + 2 * 7 + 2 * 11 + 13
    h2, o2, oh = 2 * (1 + 5) / z, 4 * (1 + 3) / z, 3 * (4 + 4 * 4) / z
    w, r, t = 14 / z, 22 / z, 13 / z
    free_h = 2 - 2 * h2 - oh - 2 * w - r - 2 * t
    free_o = 2 - 2 * o2 - oh - w - 2 * r - 2 * t
    got = fc.cluster_counts(2, 2, 1, PAIRS, 7, 11, 13)
    assert got == pytest.approx([free_h, free_o, h2, o2, oh, w, r, t, 0, 0])


def test_old_basis_is_exact_restriction() -> None:
    base = fc.counts(13, 5, 23, PAIRS, 0.75)
    assert fc.cluster_counts(13, 5, 23, PAIRS, 0.75, 0, 0) == [*base, 0, 0]


@pytest.mark.parametrize("x", [-1, float("inf"), float("nan")])
def test_invalid_cluster_rejected(x: float) -> None:
    with pytest.raises(ValueError):
        fc.cluster_counts(2, 2, 1, PAIRS, 7, x, 13)
    with pytest.raises(ValueError):
        fc.cluster_counts(2, 2, 1, PAIRS, 7, 11, x)


@pytest.mark.parametrize("n", [3, 4])
def test_chain_mark_matches_full_kernel(n: int) -> None:
    q = b.Q
    x = tuple((r * q // 100, 0, 0) for r in (-110, 0, 121, 231)[:n])
    species = (b.H, b.O, b.O, b.H)[:n]
    expected = ((0, 1), (1, 2), (2, 3))[: n - 1]
    shifted = b.plus(((7 * q,) * 3,) * n, x)
    f = b.local_evaluation(24 * q, species, shifted)
    assert f.bonds == expected
    assert fc.RM7.grid.mark(species, x, expected) == exp(-(f.potential / b.U) / fc.RM7.grid.thermal)
    assert fc.RM7.grid.mark(species, x, expected[:-1]) == 0
    # Lengthen the OH arm past its strict window. Keep the same species and vertex labels.
    assert fc.RM7.grid.mark(species, ((-14 * q // 10, 0, 0), *x[1:]), expected) == 0


def test_flat_trimer_integrals_check_both_label_factors(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(fc.PeroxideGrid, "mark", lambda *args: 1.0)
    oh = 4 * pi * 1.3**3 / 3
    oo = 4 * pi * 1.6**3 / 3
    assert fc.RM7.grid.trimer(b.H, 4, 4) == pytest.approx(oh**2)
    assert fc.RM7.grid.trimer(b.O, 4, 4) == pytest.approx(2 * oh * oo)


def test_peroxide_jacobian_and_coordinates(monkeypatch: pytest.MonkeyPatch) -> None:
    # Replace each radial map by r=L*u, and select orthogonal OH arms.
    def fake(self: fc.PeroxideGrid, species: tuple[int, ...], x: tuple[b.Vector, ...], wanted: tuple[b.Edge, ...]) -> float:
        assert species == (b.H, b.O, b.O, b.H)
        assert wanted == ((0, 1), (1, 2), (2, 3))
        r, d = round(b.Q * 0.65), round(b.Q * 0.80)
        assert x == ((0, r, 0), b.ZERO, (d, 0, 0), (d, 0, r))
        return 1.0

    monkeypatch.setattr(fc, "radius", lambda u, a, s, limit: (u * limit, limit))
    monkeypatch.setattr(fc.PeroxideGrid, "mark", fake)
    got = fc.RM7.grid.peroxide((0.5, 0.5, 0.5, 0.5, 0.5, 0.25))
    assert got == pytest.approx(2 * (4 * pi) ** 3 * (0.65**2 * 0.80) ** 2 * 1.30**2 * 1.60)


def test_full_support_and_nested_samples() -> None:
    for p in fc.RADII:
        assert fc.radius(0, *p)[0] == pytest.approx(0)
        assert fc.radius(1, *p)[0] == pytest.approx(p[2])
        for u in (0.1, 0.5, 0.9):
            num = (fc.radius(u + 1e-6, *p)[0] - fc.radius(u - 1e-6, *p)[0]) / 2e-6
            assert num == pytest.approx(fc.radius(u, *p)[1])
    assert [fc.radical(i, 2) for i in range(1, 5)] == [0.5, 0.25, 0.75, 0.125]
    coarse = fc.RM7.grid.replicates(2, 4)
    fine = fc.RM7.grid.replicates(4, 8)
    assert len(coarse) == len(fine) == 8
    assert [v for _, v in coarse] == [v for v, _ in fine]
    assert len(set(coarse)) > 1


def test_oxygen_tag_reconstructs_both_forecasts() -> None:
    """Rebuild the partition from O as the tag, using the published rounded volumes."""
    d = json.loads(fc.RM7.dest.read_bytes(), parse_float=Decimal)
    assert d["labels"] == list(fc.EXTENDED_LABELS)
    assert d["atoms_H_O"] == [256, 128]
    assert d["temperature_K"] == 1500
    assert d["volume_A3"] == 24**3
    with localcontext() as ctx:
        ctx.prec = 60
        p = [d["pairs_A3"][kind] for kind in ("HH", "OH", "OO")]
        h, o = d["atoms_H_O"]
        volume = d["volume_A3"]
        hh, oh, oo = (Decimal(q["J"]) / volume for q in p)
        mh, mx, mo = (Decimal(q["I_b"]) / volume for q in p)
        for n, key in enumerate(("coarse_prediction", "prediction")):
            w = Decimal(d["K_H2O_A6"][n]) / volume**2
            r = Decimal(d["K_HO2_A6"][n]) / volume**2
            t = Decimal(d["K_H2O2_A9"][n]) / volume**3
            z = [[Decimal(1)] * (h + 1) for _ in range(o + 1)]
            for j in range(2, h + 1):
                z[0][j] = z[0][j - 1] + (j - 1) * hh * z[0][j - 2]
            for i in range(1, o + 1):
                for j in range(h + 1):
                    value = z[i - 1][j]
                    if i > 1:
                        value += (i - 1) * oo * z[i - 2][j]
                    if j:
                        value += j * oh * z[i - 1][j - 1]
                        if i > 1:
                            value += (i - 1) * j * r * z[i - 2][j - 1]
                    if j > 1:
                        value += (j * (j - 1) // 2) * w * z[i - 1][j - 2]
                        if i > 1:
                            value += (j * (j - 1) // 2) * (i - 1) * t * z[i - 2][j - 2]
                    z[i][j] = value
            ch, co = h * (h - 1) // 2, o * (o - 1) // 2
            numerators = (
                ch * mh * z[o][h - 2],
                co * mo * z[o - 2][h],
                o * h * mx * z[o - 1][h - 1],
                o * ch * w * z[o - 1][h - 2],
                h * co * r * z[o - 2][h - 1],
                ch * co * t * z[o - 2][h - 2],
            )
            for a, bval in zip(numerators, d[key][2:8], strict=True):
                assert abs(a / z[o][h] - bval) <= Decimal("1e-8")


@pytest.mark.parametrize(("kind", "cut", "end"), [(1, 13, 18), (2, 16, 20)])
@pytest.mark.parametrize("energy", [0, -b.U // 8])
def test_first_shell_bin_uses_mayer_weight(
    monkeypatch: pytest.MonkeyPatch, kind: int, cut: int, end: int, energy: int
) -> None:
    """Zero energy isolates the Mayer subtraction. A flat well reveals overlap and normalization."""
    monkeypatch.setattr(b, "pair_energy", lambda *_: energy)
    monkeypatch.setattr(chem_mayer, "GRID", 10)
    pair = fc.RM7.grid.pair(kind)

    def volume(n: int) -> float:
        # First n midpoints at (2i+1)/20 Å. Sum of odd squares is n(4n²-1)/3.
        return pi * n * (4 * n**2 - 1) / 3000

    weight = exp(-energy / b.U / (KB_EV * 1500))
    shell = volume(end) - volume(cut)
    assert pair.bound == pytest.approx(weight * volume(cut), rel=1e-13)
    assert pair.core == pytest.approx(4 * pi * (cut / 10) ** 3 / 3, rel=1e-13)
    assert pair.shell_b2 == pytest.approx((1 - weight) * shell / 2, rel=1e-13, abs=0)


def test_distinct_weight_and_pair_temperatures() -> None:
    hot, cold = fc.RM9.grids
    assert cold.thermal == KB_EV * 1200
    assert hot.thermal == fc.RM7.grid.thermal == KB_EV * 1500
    assert cold.kelvin == 1200 and hot.kelvin == fc.RM7.grid.kelvin == 1500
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
    # The 60-digit Decimal recurrence rounds to the same floats as these exact ratios.
    assert fc.oxygen_counts(toy, 0) == [n / 121 for n in (82, 66, 12, 16, 60, 14, 22, 13, 0, 0)]


@pytest.mark.parametrize("atom,key,total", [(0, "H_share", 256), (1, "O_share", 128)])
def test_registered_atom_tolerance(atom: int, key: str, total: int) -> None:
    # RM-9 allows 1e-8 atom. Both residuals survive exact addition to 128 and 256.
    row = [0.0] * 10
    row[5] = 128.0
    row[atom] = 2.0**-27
    assert fc.shares(row)[key][atom] == row[atom] / total
    row[atom] = 2.0**-26
    with pytest.raises(ValueError, match="inconsistent atom total"):
        fc.shares(row)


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
    monkeypatch.setattr(fc.PeroxideGrid, "forecast", lambda grid: pytest.fail("unsealed integration"))
    with pytest.raises(ValueError, match="registration"):
        fc.RM9.forecast()


def test_published_grids_and_sensitivity() -> None:
    doc = json.loads(fc.RM9.dest.read_bytes())
    assert fc.RM9.validate(doc)
    baseline = json.loads(fc.RM7.dest.read_bytes())
    hot, cold = doc["forecasts"]
    assert hot["prediction"] == pytest.approx(baseline["prediction"], rel=1e-9, abs=1e-16)
    assert cold["prediction"][5] > hot["prediction"][5]
    for row in (hot, cold):
        for index in (6, 7):
            assert row["prediction"][index] > 0
        for key in ("component_share", "H_share", "O_share"):
            assert fsum(row[key]) == pytest.approx(1, abs=1e-10)
    hot["O_share"][6] *= 0.5
    assert not fc.RM9.validate(doc)
    hot["O_share"][6] *= 2
    hot["K_H2O2_A9"][1] *= 1e14
    assert not fc.RM9.validate(doc)
