"""RM-30 reverse preparations, branch accounting and native observer parity."""

from __future__ import annotations

import csv
import math
from dataclasses import replace
from decimal import localcontext
from fractions import Fraction
from pathlib import Path
from random import Random
from typing import Any

import pytest

from experiments import zeldovich as z
from simtheory import qct, zeldovich_core
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md as md
from simtheory.contracts.reactive_md import nitrogen as air

NATIVE = pytest.mark.skipif(not Path(z.__file__).with_name("_air.so").exists(), reason="build experiments/_air.so")


def test_pinned_inputs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    z.rm30_pins()
    path = tmp_path / "scratch.tsv"
    path.write_text("truncated")
    with pytest.raises(ValueError, match="digest mismatch .*scratch"):
        z.rm30(path, tmp_path / "out")
    monkeypatch.setattr(z, "RM30_PIN", "0" * 64)
    with pytest.raises(ValueError, match="digest mismatch .*REGISTRATION"):
        z.reverse_campaign(tmp_path / "new", 1)
    assert list(tmp_path.iterdir()) == [path]


@pytest.mark.parametrize("c,sp,tp", [(6, (2, 2, 1), 3000), (7, (1, 1, 2), 9000)])
def test_no_target(c: int, sp: tuple[int, ...], tp: int) -> None:
    m, u, v = (air.MASS[s] for s in sp)
    mu = m * (u + v) / ((m + u + v) * 1024)
    assert qct.air_mu(c, reverse=True) == pytest.approx(mu)
    for i in range(12):
        f, impact, energy, kinetic, gap = z.reverse_launch(c, i)
        g = Random(300202612310000000 + c * 10**6 + i)
        assert f.species == sp and f.momentum() == b.ZERO and f.forces().bonds == ((1, 2),)
        assert impact**2 == pytest.approx(9 * g.random())
        assert energy == pytest.approx(-qct.KB * tp * math.log((1 - g.random()) * (1 - g.random())))
        e, b2 = z.reverse_entry(c, f)
        assert type(e) is type(b2) is Fraction
        assert abs(float(e) - energy) < 1e-9 and abs(float(b2) - impact**2) < 1e-8
        assert gap == pytest.approx(f.forces().potential / b.U + 6.624662, abs=1e-11)
        for x, y in zip(*f.x[1:], strict=True):
            assert abs(Fraction(x * u + y * v, u + v) - f.box // 2) <= Fraction(1, 2)
        _, p, q = b.plus(f.p, f.forces().kick)
        dv = [(x / u - y / v) / (16 * b.Q * md.DT_FS) for x, y in zip(p, q, strict=True)]
        check = qct.AMU * (u * v / (1024 * (u + v))) * sum(x * x for x in dv) / 2
        assert abs(kinetic - check) < 1e-9
        assert f.step().undo() == f
        with pytest.raises(ValueError, match="preparation"):
            air.channels(f)  # Forward ledger semantics remain unchanged.


def test_guards_and_dispatch(monkeypatch: pytest.MonkeyPatch) -> None:
    f = z.reverse_launch(7, 0)[0]
    for c, i in ((7, 150000), (6, -1), (5, 0)):
        with pytest.raises(ValueError):
            z.reverse_launch(c, i)
    with pytest.raises(ValueError, match="direction"):
        qct.sample_air(6, 3000, 0, reverse=1)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="preparation"):
        z.reverse_entry(6, f)
    with pytest.raises(ValueError, match="geometry"):
        z.reverse_entry(7, replace(f, p=(b.ZERO,) * 3))
    with pytest.raises(ValueError, match="nonlocal"):
        z.reverse_entry(7, replace(f, x=(b.ZERO, *f.x[1:])))
    with pytest.raises(ValueError, match="native input"):
        z.native(7, f)
    seen: list[int] = []

    def fake(code: int, *args: Any) -> int:
        seen.append(code)
        return 0

    monkeypatch.setattr(zeldovich_core, "_library", lambda: fake)
    for case in (6, 7):
        for reverse in (False, True):
            start = qct.sample_air(case, 3000, 11, reverse=reverse)[0]
            assert z.native(case, start, reverse=reverse)[1] == start
    assert seen == [6, -6, 7, -7]


def test_entry_saddles_and_masks() -> None:
    for (x, y, deg, kcal), ts in zip(((3.46, 2.33, 112.1, 8.07), (3.26, 2.39, 108, 15.01)), z.TS_REVERSE, strict=True):
        r2, barrier = ts
        angle = math.radians(deg)
        radius = math.hypot(y * math.cos(angle) - x * 14339 / 30722, y * math.sin(angle)) * 0.529177210903
        assert r2 == Fraction(str(round(radius**2, 9)))
        assert barrier == Fraction(str(kcal)) * 4184 / (
            Fraction("6.02214076e23") * Fraction("1.602176634e-19")
        ) + Fraction("1.411661")
        assert air._opens(2 * barrier, r2 / 2, ts)
        assert not air._opens(2 * barrier, r2 / 2 + Fraction(1, 10**15), ts)
    assert z.reverse_masks(6, z.reverse_launch(6, 0)[0]) == (3, 3)
    for i, expected in ((0, (0, 2)), (1, (0, 0)), (2, (0, 6)), (53, (2, 6)), (135, (6, 6))):
        assert z.reverse_masks(7, z.reverse_launch(7, i)[0]) == expected


@pytest.mark.parametrize("t", [2500, 3000])
def test_partition(t: int) -> None:
    with localcontext() as ctx:
        ctx.prec = 4
        qno = z.nitric_oxide(t)
    assert abs(float(qno) - (2 + 2 * math.exp(-177.1 / t))) < 5.1e-13
    assert (qno * 10**12).denominator == 1
    q_o = 5 + 3 * math.exp(-227.8 / t) + math.exp(-326.6 / t)

    # Absolute species factors with common powers of T, h and c removed.
    def q(m: int, n: int, re: float, nu: float, d: float, g: float, symmetry: int) -> float:
        inertia = m * n * re**2 / (m + n)
        return (m + n) ** 1.5 * g * inertia / (nu * symmetry) * math.exp(d / (qct.KB * t))

    n, o = 14339, 16383
    no = q(n, o, 1.15077, 1904.204, 6.624661, float(qno), 1)
    nn = q(n, n, 1.097685, 2358.57, 9.905180, 1, 2)
    oo = q(o, o, 1.20752, 1580.19, 5.213, 3, 2)
    a, d = z.equilibrium(6, t), z.equilibrium(7, t)
    assert math.isclose(a.Kmodel, no * 4 * n**1.5 / (nn * q_o * o**1.5), rel_tol=1e-12)
    assert math.isclose(d.Kmodel, no * q_o * o**1.5 / (oo * 4 * n**1.5), rel_tol=1e-12)
    assert math.isclose(a.Kjanaf, {2500: 1.19444768809e-6, 3000: 1.49998146369e-5}[t], rel_tol=1e-10)
    assert math.isclose(d.Kjanaf, {2500: 2945.14259608, 3000: 995.088187368}[t], rel_tol=1e-10)


def test_gate_and_independent_error() -> None:
    eq = z.equilibrium(7, 2500)._replace(Kmodel=2, Kjanaf=100)
    for a in (1.0, 4.0):
        result = z.compare_rates(a, 0.03 * a, 1, 0.04, eq)
        assert result.verdict == "PASS"
        assert result.se_over_model == pytest.approx(a * 0.025)
        assert result.over_janaf == a / 100
    for a in (math.nextafter(1, 0), math.nextafter(4, 5), 0, math.inf):
        assert z.compare_rates(a, 0, 1, 0, eq).verdict == "FAIL"
    missing = z.compare_rates(1, 0, 0, 0, eq)
    assert missing.verdict == "FAIL" and missing.ratio == "NA"


def test_all_launch_denominator_and_shared_sheet() -> None:
    data = [dict(gap="0", E="0", K="0", mask="6", literal="6", fate="0") for _ in range(60)]
    data[0]["fate"] = "1"
    data[1].update(fate="1", mask="2")
    data[2].update(fate="1", mask="0")
    data[3]["fate"] = "4"
    data[4]["fate"] = "2"
    for r in data[30:]:
        r.update(gap="0.1", E="0.2")
    a = z.reverse_rate(7, 3000, data)
    delta = (1 / 3000 - 1 / 9000) / qct.KB
    den = 30 * (1 + math.exp(-0.1 * delta))
    flux = math.pi * 9e-9 * math.sqrt(8 * qct.KB * 3000 / (math.pi * qct.AMU * qct.air_mu(7, reverse=True)))
    one = flux * 3**3.5 / (den * float(z.oxygen(3000) * z.nitric_oxide(3000)))
    assert a.hits == 2 and a.ess_r == 64 / 40 and a.largest == 0.75
    assert math.isclose(a.kr, one * 8) and math.isclose(a.k_all_timeouts, one * 14)
    assert math.isclose(a.k_literal, one * 18) and math.isclose(a.k_open, one * 18)
    assert math.isclose(a.k_doublet, one * 4) and a.k_doublet == a.k_quartet
    deleted = [one * y * 30 / 29 for y in (2, 6, *([8] * 28))]
    assert math.isclose(a.se_r, math.sqrt(29 / 30 * sum((v - 8 * one) ** 2 for v in deleted)))
    data[0]["fate"] = data[1]["fate"] = "0"
    empty = z.reverse_rate(7, 3000, data)
    assert empty.kr == empty.se_r == empty.ess_r == 0


def test_malformed_trajectory(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(z, "REVERSE_N", {7: 1})
    path = tmp_path / "bad.tsv"
    for fate, pair, mask, literal in ((1, 2, 6, 6), (4, 1, 0, 0), (1, 1, 6, 2), (1, 1, 3, 6)):
        with path.open("w") as f:
            out = csv.writer(f, delimiter="\t")
            out.writerow(z.REVERSE_FIELDS)
            out.writerow([7, 0, 0, 4, 1, 1, z.WAIT, fate, 0, 1, 1, pair, 0, "aa" * 32, mask, literal])
        with pytest.raises(ValueError, match="reverse"):
            z.read(path, reverse=True)


def test_published_results() -> None:
    forward = z.forward_table(z.RM28)
    rows = z.forward_table(z.RM30)
    assert set(rows) == {(c, t) for c in (6, 7) for t in (2500, 3000)}
    with Path(f"{z.RM30}_fates.tsv").open() as f:
        counts = list(csv.DictReader(f, delimiter="\t"))
    for (c, t), row in rows.items():
        totals = [r for r in counts if int(r["case"]) == c]
        assert sum(int(r["n"]) for r in totals) == z.REVERSE_N[c] == int(row["n"])
        assert sum(int(r["hit"]) for r in totals if int(r["mask"])) == int(row["hits"])
        for r in totals:
            assert sum(int(r[k]) for k in ("escaped", "hit", "unresolved", "guard", "identity")) == int(r["n"])
        assert row["kf"] == forward[c, t]["k_raw"] and row["se_f"] == forward[c, t]["se_raw"]
        kr = float(row["kr"])
        assert math.isclose(kr, sum(float(row[k]) for k in ("k_triplet", "k_doublet", "k_quartet")))
        assert kr <= float(row["k_literal"]) <= float(row["k_open"])
        eq = z.equilibrium(c, t)
        assert float(row["Kmodel"]) == eq.Kmodel and float(row["Kjanaf"]) == eq.Kjanaf
        if kr:
            ratio = float(row["kf"]) / kr
            assert float(row["over_model"]) == ratio / eq.Kmodel
            assert float(row["over_janaf"]) == ratio / eq.Kjanaf
            assert (row["verdict"] == "PASS") == (0.5 <= ratio / eq.Kmodel <= 2)
        else:
            assert row["verdict"] == "FAIL" and row["ratio"] == "NA"


@NATIVE
@pytest.mark.parametrize("c,i,fate", [(6, 0, 0), (6, 3, 4), (6, 6, 1), (7, 2, 4), (7, 243, 1)])
def test_reverse_paths(c: int, i: int, fate: int) -> None:
    f = z.reverse_launch(c, i)[0]
    obs, end = z.native(c, f, reverse=True)
    assert obs[1] == fate
    assert abs(end.energy() - f.energy()) < Fraction(1, 1000)
    links: set[tuple[int, int]] = set()
    contact, since, product = -1, -1, 0
    for tick in range(obs[0] + 1):
        if tick:
            f = f.step()
        distances: dict[tuple[int, int], int] = {}
        for a, d in ((0, 1), (0, 2), (1, 2)):
            sq = sum((x - y) ** 2 for x, y in zip(f.x[a], f.x[d], strict=True))
            distances[a, d] = sq
            if a == 0 and contact < 0 and sq <= (2 * b.Q) ** 2:
                contact = tick
            inner = air.PARAM[air.KINDS[f.species[a]][f.species[d]]][3]
            if sq * 10000 < (inner * b.Q) ** 2:
                links.add((a, d))
            if sq >= (2 * b.Q) ** 2:
                links.discard((a, d))
        current = next((j for j in (1, 2) if links == {(0, j)}), 0)
        if current == 0:
            since = product = -1
            continue
        nearest = min(distances[0, 3 - current], distances[1, 2])
        if current != product or nearest <= (2 * b.Q) ** 2:
            since = -1
        product = current
        if since < 0 and 0 <= tick - contact <= z.LIMIT and nearest * 25 > (11 * b.Q) ** 2:
            since = tick
        if since >= 0 and tick - since >= z.WAIT:
            assert tick == obs[0] and obs[5] == current and fate == (1 if current == 1 else 4)
    assert contact == obs[2] and f == end
    if fate:
        assert since >= 0 and since + z.WAIT == f.tick
    else:
        assert links == {(1, 2)}
        m, n = (air.MASS[k] for k in f.species[1:])
        u = tuple((m + n) * x - m * y - n * w for x, y, w in zip(*f.x, strict=True))
        assert b.dot(u, u) > (3 * (m + n) * b.Q) ** 2 and b.dot(u, f.p[0]) > 0
