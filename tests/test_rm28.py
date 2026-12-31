"""RM-28 product weights, paired inference and raw-only gates. No native build needed."""

from __future__ import annotations

import csv
import math
import statistics
from fractions import Fraction
from pathlib import Path

import pytest

from experiments import zeldovich as z
from simtheory import qct


def table(prefix: Path, name: str) -> list[dict[str, str]]:
    with Path(f"{prefix}_{name}.tsv").open(encoding="ascii") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def test_pins_and_refusal(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    z.require(Path(f"{z.RM28}_REGISTRATION.md"), z.RM28_PIN)
    z.require(Path(f"{z.BAB}_rates.tsv"), z.ENTRY_RATES_PIN)
    raw = tmp_path / "raw.tsv"
    raw.write_bytes(b"invalid\n")
    with pytest.raises(ValueError, match="digest mismatch .*raw.tsv"):
        z.rm28(raw, tmp_path / "test")
    monkeypatch.setattr(z, "RM28_PIN", "0" * 64)
    with pytest.raises(ValueError, match="digest mismatch .*REGISTRATION"):
        z.rm28(raw, tmp_path / "test")
    assert not list(tmp_path.glob("test*"))


def test_gaussian_not_a_probability() -> None:
    quantum = 1904.204 * 6.62607015e-34 * 29979245800 / 1.602176634e-19
    sigma = 0.10 / math.sqrt(8 * math.log(2))
    peak = 1 / (sigma * math.sqrt(2 * math.pi))
    for n in (0, 1, 3, 11):
        center = (n + 0.5) * quantum
        assert float(z.gaussian_no(center)) == pytest.approx(peak, rel=1e-13)
        for sign in (-1, 1):
            w = z.gaussian_no(center + sign * 0.05 * quantum)
            assert isinstance(w, Fraction) and float(w) == pytest.approx(peak / 2, rel=1e-12)
    assert 0 < z.gaussian_no(quantum) < 1e-27
    with pytest.raises(ValueError, match="energy"):
        z.gaussian_no(math.nan)


def test_exact_bit_controls_cut_even_when_floats_tie() -> None:
    energy = float(z.ZPE[4])
    weights = z.product_weights({1: True, 2: False}, {1: energy, 2: energy})
    assert weights["raw"] is None
    assert weights["hard"] == {1: 0, 2: 1}
    gb, both = weights["gb"], weights["hard_gb"]
    assert gb is not None and both is not None and gb[1] == gb[2] > 1
    assert both[1] == 0 and both[2] == gb[2]
    with pytest.raises(ValueError, match="endpoint"):
        z.product_weights({1: True}, {2: energy})


def test_joint_weights_and_full_denominator() -> None:
    # Proposal equals target. A closed success and a timeout still contribute to the mass.
    rows = [dict(E="0.1", K="0.1", gap="0.2", fate="1" if i < 90 else "2") for i in range(120)]
    flags = {i: i < 30 for i in range(90)}
    weights = {i: (Fraction(1, 6), Fraction(1, 2), Fraction(0))[i // 30] for i in flags}
    flux = math.pi * 9e-9 * math.sqrt(8 * qct.KB * 2500 / (math.pi * qct.AMU * qct.air_mu(7)))
    raw, _ = z.estimate("entry", 7, 2500, rows, flags, weights)
    assert raw.hits == 60 and raw.raw_fraction == 0.5 and raw.weighted_fraction == 0.25
    values = {i: Fraction(0 if i < 30 else 2 if i == 30 else 1) for i in flags}
    deleted: list[float] = []
    scored, _ = z.estimate("entry", 7, 2500, rows, flags, weights, product=values, deletions=deleted)
    assert math.isclose(scored.k, flux * 15.5 / 120, rel_tol=1e-14)
    assert math.isclose(scored.ess, 31**2 / (4 + 29), rel_tol=1e-14)
    assert len(deleted) == 30
    for j, k in enumerate(deleted):
        assert math.isclose(k, flux * (14.5 if j == 0 else 15.0) / 116, rel_tol=1e-14)
    for bad in ({}, {**values, 0: Fraction(-1)}):
        with pytest.raises(ValueError, match="product weights"):
            z.estimate("entry", 7, 2500, rows, flags, weights, product=bad)


def test_raw_gate_survives_zero_diagnostics(monkeypatch: pytest.MonkeyPatch) -> None:
    # Synthetic nonzero raw slopes. Every product lies below the threshold.
    rows = [dict(E="1", K="0.01", gap="0.1", fate="1") for _ in range(30)]
    flags = dict.fromkeys(range(30), True)
    factors = dict.fromkeys(flags, Fraction(1, 6))
    rates = {t: z.estimate("entry", 7, t, rows, flags, factors)[0].k for t in z.TEMPS}
    monkeypatch.setattr(z, "reference", lambda c, t: rates[t])
    prior: dict[tuple[int, int], dict[str, str]] = {}
    for t in z.TEMPS:
        row = z.estimate("entry", 7, t, rows, flags, factors)[0]
        prior[7, t] = dict(zip(z.FIELDS, map(str, row), strict=True))
    masks: dict[int, tuple[int, ...]] = dict.fromkeys(flags, (2,))
    energies = dict.fromkeys(flags, 0.0)
    points, fits, gates = z.channel_scan(7, rows, masks, flags, energies, prior)
    assert all(gates) and all(r[9] == r[11] == 0 < float(r[8]) for r in points)
    assert fits[1][2:4] == fits[3][2:4] == ("NA", "NA")
    prior[7, 2500]["se"] = "corrupt"
    with pytest.raises(ValueError, match="2500"):
        z.channel_scan(7, rows, masks, flags, energies, prior)


def test_signed_ols_and_paired_jackknife() -> None:
    x = [1 / t for t in z.TEMPS]
    for c in (6, 7):
        rates = [z.reference(c, t) for t in z.TEMPS]
        expected = statistics.linear_regression(x, [math.log(k) for k in rates]).slope
        assert expected < 0 and z.signed_slope(rates) == pytest.approx(expected, rel=1e-12)
    # Large common, group-specific intercept fluctuations cancel within each fit.
    slopes = [-5000 + j * 7 for j in range(30)]
    samples = [[math.exp(j / 3 + s * u) for j, s in enumerate(slopes)] for u in x]
    assert z.slope_se(samples) == pytest.approx(math.sqrt(29) * statistics.pstdev(slopes), rel=1e-12)
    samples[2][7] = 0.0
    assert z.slope_se(samples) is None
    with pytest.raises(ValueError, match="paired"):
        z.slope_se(samples[:2])


@pytest.mark.parametrize("bad", [0, -1, math.nan, math.inf])
def test_invalid_rate_cannot_pass(bad: float) -> None:
    assert z.signed_slope([1, bad, 3]) is None
    assert not all(z.raw_gates([1, bad, 3], -100, -100))
    assert not all(z.raw_gates([1, 1, 1], None, -100))


def test_gate_edges_and_every_required_cell() -> None:
    for s in (-75.0, -125.0):
        assert all(z.raw_gates([1 / 3, 1, 3], s, -100))
    for s in (math.nextafter(-75, 0), math.nextafter(-125, -200), math.nan, 100):
        assert not all(z.raw_gates([1, 1, 1], s, -100))
    for r in (math.nextafter(1 / 3, 0), math.nextafter(3, 4)):
        for j in range(3):
            assert not z.raw_gates([r if i == j else 1 for i in range(3)], -100, -100)[j]
    for c in (6, 7):
        for j in range(4):
            failed = tuple(i != j for i in range(4))
            both = z.gate_rows({c: failed, 13 - c: (True,) * 4})[-1]
            assert both[1 + j] == both[-1] == "FAIL" and both.count("FAIL") == 2
    with pytest.raises(ValueError, match="incomplete"):
        z.raw_gates([1, 1], -100, -100)
    with pytest.raises(ValueError, match="incomplete"):
        z.gate_rows({6: (True,) * 4})


def test_published_tables() -> None:
    old = {(r["case"], r["T"]): r for r in table(z.BAB, "rates") if r["model"] == "entry"}
    rates = table(z.RM28, "rates")
    assert [(r["case"], r["T"]) for r in rates] == list(old) and len(rates) == 6
    for row in rates:
        prior = old[row["case"], row["T"]]
        for key in ("n", "hits", "below", "raw_fraction", "weighted_fraction", "ref"):
            assert row[key] == prior[key]
        for key in ("k", "ratio", "se", "ess"):
            assert row[key + "_raw"] == prior[key]
        expected = float(prior["k"]) * (1 - float(prior["weighted_fraction"]))
        assert math.isclose(float(row["k_hard"]), expected, rel_tol=1e-14)
        assert 0 < float(row["k_hard_gb"]) <= float(row["k_gb"])
        for m in ("raw", "hard", "gb", "hard_gb"):
            k = float(row["k_" + m])
            assert float(row["ratio_" + m]) == k / float(row["ref"])
            assert 1 <= float(row["ess_" + m]) <= int(row["hits"])
            assert float(row["se_" + m]) >= 0
    slopes = table(z.RM28, "slopes")
    assert len(slopes) == 8
    assert {(r["case"], r["method"]) for r in slopes} == {
        (c, m) for c in ("6", "7") for m in ("raw", "hard", "gb", "hard_gb")
    }
    for fit in slopes:
        group = [r for r in rates if r["case"] == fit["case"]]
        x = [1 / int(r["T"]) for r in group]
        for column, field in (("slope_K", "k_" + fit["method"]), ("reference_K", "ref")):
            slope = statistics.linear_regression(x, [math.log(float(r[field])) for r in group]).slope
            assert math.isclose(float(fit[column]), slope, rel_tol=1e-12)
        expected_error = abs(float(fit["slope_K"]) / float(fit["reference_K"]) - 1)
        assert math.isclose(float(fit["abs_relative_error"]), expected_error, rel_tol=1e-12)
        assert math.isfinite(float(fit["se_K"])) and float(fit["se_K"]) >= 0
    verdicts = table(z.RM28, "gate")
    assert [r["case"] for r in verdicts] == ["6", "7", "both"]
    for gate in verdicts[:2]:
        case = gate["case"]
        for point in (r for r in rates if r["case"] == case):
            ok = 1 / 3 <= float(point["ratio_raw"]) <= 3
            assert gate["raw_" + point["T"]] == ("PASS" if ok else "FAIL")
        fit = next(r for r in slopes if r["case"] == case and r["method"] == "raw")
        ok = abs(float(fit["slope_K"]) / float(fit["reference_K"]) - 1) <= 0.25
        assert gate["raw_slope"] == ("PASS" if ok else "FAIL")
        cells = [v for k, v in gate.items() if k.startswith("raw_")]
        assert gate["verdict"] == ("FAIL" if "FAIL" in cells else "PASS")
    for key in ("raw_2000", "raw_2500", "raw_3000", "raw_slope", "verdict"):
        assert (verdicts[-1][key] == "PASS") == all(g[key] == "PASS" for g in verdicts[:2])
