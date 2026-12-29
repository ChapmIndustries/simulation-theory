"""RM-7 forecast checks independent of the MD trajectories."""

import json
from decimal import Decimal, localcontext
from math import exp, pi

import pytest

from simtheory import bath_forecast as old
from simtheory import bath_forecast2 as fc
from simtheory.contracts import reactive_bend as b

PAIRS = (old.Pair(2, 1, -1), old.Pair(3, 1, -1), old.Pair(4, 1, -1))


def test_count_by_hand_for_two_of_each() -> None:
    # 1 empty set, 6 possible single pairs, 3 two-pair matchings, 4 trimers, 1 tetramer.
    # The positive integrals include both strict HOO and both strict HOOH assignments.
    z = 1 + (3 + 4 * 4 + 5) + (3 * 5 + 2 * 4**2) + 2 * 7 + 2 * 11 + 13
    h2, o2, oh = 2 * (1 + 5) / z, 4 * (1 + 3) / z, 3 * (4 + 4 * 4) / z
    w, r, t = 14 / z, 22 / z, 13 / z
    free_h = 2 - 2 * h2 - oh - 2 * w - r - 2 * t
    free_o = 2 - 2 * o2 - oh - w - 2 * r - 2 * t
    got = fc.counts(2, 2, 1, PAIRS, 7, 11, 13)
    assert got == pytest.approx([free_h, free_o, h2, o2, oh, w, r, t, 0, 0])


def test_old_basis_is_exact_restriction() -> None:
    base = old.counts(13, 5, 23, PAIRS, 0.75)
    assert fc.counts(13, 5, 23, PAIRS, 0.75, 0, 0) == [*base, 0, 0]


@pytest.mark.parametrize("x", [-1, float("inf"), float("nan")])
def test_invalid_cluster_rejected(x: float) -> None:
    with pytest.raises(ValueError):
        fc.counts(2, 2, 1, PAIRS, 7, x, 13)
    with pytest.raises(ValueError):
        fc.counts(2, 2, 1, PAIRS, 7, 11, x)


@pytest.mark.parametrize("n", [3, 4])
def test_chain_mark_matches_full_kernel(n: int) -> None:
    q = b.Q
    x = tuple((r * q // 100, 0, 0) for r in (-110, 0, 121, 231)[:n])
    species = (b.H, b.O, b.O, b.H)[:n]
    expected = ((0, 1), (1, 2), (2, 3))[: n - 1]
    shifted = b.plus(((7 * q,) * 3,) * n, x)
    f = b.local_evaluation(24 * q, species, shifted)
    assert f.bonds == expected
    assert fc.mark(species, x, expected) == exp(-(f.potential / b.U) / fc.THERMAL)
    assert fc.mark(species, x, expected[:-1]) == 0
    # Lengthen the OH arm past its strict window. Keep the same species and vertex labels.
    assert fc.mark(species, ((-14 * q // 10, 0, 0), *x[1:]), expected) == 0


def test_flat_trimer_integrals_check_both_label_factors(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(fc, "mark", lambda *args: 1.0)
    oh = 4 * pi * 1.3**3 / 3
    oo = 4 * pi * 1.6**3 / 3
    assert fc.trimer(b.H, 4, 4) == pytest.approx(oh**2)
    assert fc.trimer(b.O, 4, 4) == pytest.approx(2 * oh * oo)


def test_peroxide_jacobian_and_coordinates(monkeypatch: pytest.MonkeyPatch) -> None:
    # Replace each radial map by r=L*u, and select orthogonal OH arms.
    def fake(species: tuple[int, ...], x: tuple[b.Vector, ...], wanted: tuple[b.Edge, ...]) -> float:
        assert species == (b.H, b.O, b.O, b.H)
        assert wanted == ((0, 1), (1, 2), (2, 3))
        r, d = round(b.Q * 0.65), round(b.Q * 0.80)
        assert x == ((0, r, 0), b.ZERO, (d, 0, 0), (d, 0, r))
        return 1.0

    monkeypatch.setattr(fc, "radius", lambda u, a, s, limit: (u * limit, limit))
    monkeypatch.setattr(fc, "mark", fake)
    got = fc.peroxide((0.5, 0.5, 0.5, 0.5, 0.5, 0.25))
    assert got == pytest.approx(2 * (4 * pi) ** 3 * (0.65**2 * 0.80) ** 2 * 1.30**2 * 1.60)


def test_full_support_and_nested_samples() -> None:
    for p in fc.RADII:
        assert fc.radius(0, *p)[0] == pytest.approx(0)
        assert fc.radius(1, *p)[0] == pytest.approx(p[2])
        for u in (0.1, 0.5, 0.9):
            num = (fc.radius(u + 1e-6, *p)[0] - fc.radius(u - 1e-6, *p)[0]) / 2e-6
            assert num == pytest.approx(fc.radius(u, *p)[1])
    assert [fc.radical(i, 2) for i in range(1, 5)] == [0.5, 0.25, 0.75, 0.125]
    coarse = fc.replicates(2, 4)
    fine = fc.replicates(4, 8)
    assert len(coarse) == len(fine) == 8
    assert [v for _, v in coarse] == [v for v, _ in fine]
    assert len(set(coarse)) > 1


def test_oxygen_tag_reconstructs_both_forecasts() -> None:
    """Rebuild the partition from O as the tag, using the published rounded volumes."""
    d = json.loads(fc.DEST.read_bytes(), parse_float=Decimal)
    assert d["labels"] == list(fc.LABELS)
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
