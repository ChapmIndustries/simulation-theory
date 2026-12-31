"""RM-15 tests. Native cases need the optional build documented in reactive_md_rm15."""

from __future__ import annotations

import csv
import math
from pathlib import Path
from random import Random
from decimal import Decimal, localcontext
from types import SimpleNamespace
from typing import Any

import pytest

from experiments import rm15_score as score
from simtheory import qct
from simtheory import rm15_core as rm
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub

Frame = tuple[b.Vector, ...]


def test_rejection_envelope() -> None:
    # Inspect every cubic segment of the four inner ADAPTIVE potentials.
    # Fixed-point Horner floors contribute at most 6/S eV plus pair rounding.
    with localcontext() as ctx:
        ctx.prec = 55
        for k, order in [(0, b.S), (1, b.S), (2, b.S), (1, b.order(b.S))]:
            q = Decimal(order) / b.S
            table = b.table(k)
            lower = Decimal(0)
            for j in range(2 * b.PARAM[k][3]):
                x, dx, y, dy = table[j]
                u, du, v, dv = table[j + 1]
                a, da = (x - y * q) / b.S, (dx - dy * q) / b.S
                z, dz = (u - v * q) / b.S, (du - dv * q) / b.S
                cubic = 2 * (a - z) + da + dz
                quad = 3 * (z - a) - 2 * da - dz
                disc = quad**2 - 3 * cubic * da
                lower = min(lower, a, z)
                if disc >= 0:
                    for sign in (-1, 1):
                        t = (-quad + sign * disc.sqrt()) / (3 * cubic)
                        if 0 < t < 1:
                            lower = min(lower, a + t * (da + t * (quad + t * cubic)))
            gap = lower + Decimal(b.PARAM[k][0]) * q * q
            assert Decimal("-1e-8") < gap < 0


def line(*positions: float) -> Frame:
    return tuple((round(a * b.Q), 0, 0) for a in positions)


def rule_cases() -> list[tuple[str, int, int, list[Frame], int]]:
    oh = line(0, 1, 4)
    near = line(0, 1, 2.95)
    shelf = line(0, 1, 3.1)
    split = line(0, 1.9, 5)
    new = line(0, 4, 1)
    hoo = line(0, 1, 2.3)
    return [
        ("duration", 1, 3, [oh] * 3, 0),
        ("inclusive", 1, 3, [oh] * 4, 4),
        ("survive", 1, 3, [oh, oh, split, oh, oh], 0),
        ("recross", 1, 3, [oh, oh, near, oh, oh], 0),
        ("start", 1, 3, [shelf] * 5, 0),
        ("taper", 1, 3, [oh, line(0, 1.6, 5), oh, oh], 4),
        ("no loose formation", 1, 3, [line(0, 1.45, 5)] * 4, 0),
        ("partner swap", 1, 3, [oh, oh, new, new], 0),
        ("other OH", 1, 3, [new] * 4, 4),
        ("hold after start", 1, 3, [oh, shelf, shelf, oh], 4),
        ("water", 0, 3, [line(0, 5, 1, 2)] * 4, 2),
        ("exchange", 2, 3, [oh] * 4, 8),
        ("capture", 2, 3, [hoo] * 4, 128),
        ("fleeting capture", 2, 3, [hoo, hoo, oh, oh], 0),
        ("two OH", 3, 3, [line(0, 6, 1, 5)] * 4, 16),
        ("two OH permuted", 3, 3, [line(0, 6, 5, 1)] * 4, 16),
        ("H2 and O2", 3, 3, [line(0, 0.75, 5, 6.2)] * 4, 32),
        ("water and O2", 4, 3, [line(1, 0, 2, 5, 6.2)] * 4, 64),
        ("water wrong remnant", 4, 3, [line(1, 0, 2, 5, 9)] * 4, 0),
        ("hot fragments", 1, 3, [oh, split, oh, oh, oh, oh], 4),
    ]


def check_products(trace: Any) -> None:
    for name, case, wait, seq, expected in rule_cases():
        assert trace(case, wait, tuple(seq))[2] == expected, name


def test_products() -> None:
    native = pytest.importorskip("experiments._qct")
    check_products(native.trace)


def test_product_clocks() -> None:
    assert (rm.WAIT - 1) * qct.DT < 200 <= rm.WAIT * qct.DT
    assert rm.LIMIT * qct.DT <= 300 < (rm.LIMIT + 1) * qct.DT


def check_sample(module: Any) -> None:
    for c in range(5):
        seed = 91 + c
        radius = qct.RADIUS[c]
        st, impact, energy = module.sample(8, c, 1500, seed, radius)
        g = Random(seed)
        assert impact == radius * math.sqrt(g.random()), "disk"
        assert math.isclose(
            energy, -1500 * 8.617333262145e-5 * (math.log(1 - g.random()) + math.log(1 - g.random()))
        ), "flux"
        assert st.momentum() == b.ZERO, "project"
        assert st == module.sample(9, c, 1500, seed, radius)[0], "matched"
        assert st.species == qct.SP[c]
        p = b.plus(st.p, rm.force(8, st).kick)
        n = qct.SPLIT[c]
        ma = sum(b.MASS[h] for h in st.species[:n]) / 1024
        mb = sum(b.MASS[h] for h in st.species[n:]) / 1024
        mu = ma * mb / (ma + mb)
        assert math.isclose(module.mean_speed(c, 1500), math.sqrt(8 * qct.KB * 1500 / (math.pi * qct.AMU * mu)))
        v = sum(u[0] for u in p[:n]) / (128 * 1024 * mu * b.Q * qct.DT)
        assert v > 0 and math.isclose(qct.AMU * mu * v * v / 2, energy, rel_tol=2e-8), "translation"
        assert abs(sum(u[1] for u in p[:n])) < 4
        assert not any(i < n <= j for i, j in b.neighbours(st.box, st.x))
        assert not all(u[2] == 0 for u in p), "thermal"


def test_thermal() -> None:
    check_sample(qct)
    for law, c, t, r in [(7, 1, 1000, 1), (6, 1, 0, 1), (8, 5, 1000, 1), (9, 0, 2000, 4.1)]:
        with pytest.raises(ValueError):
            qct.sample(law, c, t, 1, r)


@pytest.mark.parametrize("law", [6, 8, 9, 10])
def test_differential(law: int) -> None:
    pytest.importorskip("experiments._qct")
    g = Random(1500)
    for c, sp in enumerate(qct.SP):
        st, _, _ = rm.launch(law, c, 1500, 9000014)
        for rep in range(76):
            coords = tuple(
                sub.vector(*(qct.BOX // 2 + round(b.Q * g.uniform(-1.1, 1.1)) for _ in range(3))) for _ in sp
            )
            if rep >= 70:
                t = sp[0] + sp[1]
                cut = (140, 168, 200)[t] if law != 6 else (170, 180, 200)[t]
                coords = (
                    (qct.BOX // 2,) * 3,
                    (qct.BOX // 2 + round(b.Q * cut / 100) + rep - 73, qct.BOX // 2, qct.BOX // 2),
                    *coords[2:],
                )
            s = b.State(st.box, sp, coords, st.p) if rep else st
            assert rm.force(law, s).kick == rm.advance(law, c, s, -1)
        # Rebase inside a live encounter, then compare the next 16 fine steps.
        x, p = rm.advance(law, c, st, 3000)[-2:]
        start = b.State(st.box, sp, x, p, 3000)
        s = start
        for _ in range(16):
            s = sub.Subcycle(8, s)._advance(rm.force(law, s))[0].frame
        assert rm.advance(law, c, start, 16)[-2:] == (s.x, s.p)
        assert s.momentum() == b.ZERO


def test_endpoints() -> None:
    pytest.importorskip("experiments._qct")
    for c in range(5):
        t = rm.one(8, c, 1500, 9000004)
        assert abs(t[-1]) < 0.001


def test_rates() -> None:
    assert score.wilson(0, 100) == pytest.approx((0, 0.0369934982))
    assert score.wilson(100, 100) == pytest.approx((0.9630065018, 1))
    assert score.wilson(5, 10) == pytest.approx((0.23659309, 0.76340691))
    assert score.scale(0, 1500) == pytest.approx(math.pi * 16e-9 * qct.mean_speed(0, 1500), abs=1e-20)
    assert [score.reference(i, 1500) * 1e12 for i in range(1, 8)] == pytest.approx(
        [7.5889137, 2.7868691, 1.0923683, 464.04592, 88.068886, 43.327583, 193.35963]
    )
    with pytest.raises(ValueError):
        score.wilson(2, 1)


@pytest.mark.parametrize(
    "ref, lo, hi, expected",
    [
        # Point exactly on either edge. The interval straddles the edge.
        (3, 0.8, 1.2, (1, 0, 1, 1)),
        (1 / 3, 0.8, 1.2, (1, 0, 1, 1)),
        # Point outside. The interval just touches the band, then misses.
        (3.75, 0.8, 1.25, (0, 0, 1, 1)),
        (0.25, 0.75, 1.2, (0, 0, 1, 1)),
        (3.75, 0.8, 1.24, (0, 0, 0, 1)),
        (0.25, 0.76, 1.2, (0, 0, 0, 1)),
        # Precision is relative to the estimate. Check each endpoint separately.
        (2, 0.7, 1.3, (1, 1, 1, 1)),
        (2, 0.69, 1.3, (1, 1, 1, 0)),
        (2, 0.7, 1.31, (1, 1, 1, 0)),
    ],
)
def test_rate_flags(
    monkeypatch: pytest.MonkeyPatch, ref: float, lo: float, hi: float, expected: tuple[int, int, int, int]
) -> None:
    # One hit in two launches at scale 2 gives k = 1. Supply exact interval
    # endpoints to isolate the decisions from Wilson arithmetic (test_rates).
    monkeypatch.setattr(score, "scale", lambda c, t: 2.0)
    monkeypatch.setattr(score, "reference", lambda ch, t: ref)
    monkeypatch.setattr(score, "wilson", lambda h, n: (lo / 2, hi / 2))
    miss = score.Observation(0, 1, rm.LIMIT, 2, 0, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0)
    hit = miss._replace(status=1, close=0, seen=2, separated=2, valid=2, best1=rm.WAIT, runs1=1)
    rates, _ = score.cell([hit, miss], law=9, c=0, t=1500, ch=1, pred=None)
    assert rates[5:9] == [1, lo, hi, ref]
    in3, wholly, possible, precise = rates[13:17]
    assert (in3, wholly, possible, precise) == expected


def test_matched_laws() -> None:
    pytest.importorskip("experiments._qct")
    for c in (0, 2):
        for i in (9000004, 9000010):
            a, w = rm.batch((89, c, 1500, i, 1))[1]
            v = rm.one(9, c, 1500, i)
            assert w[:-2] == v[:-2] and w[-1] == v[-1]
            if c == 2:
                assert a[1:] == w[1:]

            u, z = rm.batch((910, c, 1500, i, 1))[1]
            assert rm.launch(9, c, 1500, i) == rm.launch(10, c, 1500, i)
            assert u[:-2] == v[:-2] and u[-1] == v[-1]
            if c == 2:
                assert u[1:] == z[1:] and z[-2] == 1


def test_rm19_control_reuse(monkeypatch: pytest.MonkeyPatch) -> None:
    """Case 0 has too few atoms for COUPLED. Both rows must reuse the archived observation."""
    regression = Path("runs/2026-12-29_rm15_primary_raw.tsv")
    residence = Path("runs/2026-12-30_rm19_residence.tsv")
    monkeypatch.setattr(rm, "_cache9", {})
    with pytest.raises(ValueError, match="regression digest"):
        rm._controls(residence, regression)
    with pytest.raises(ValueError, match="residence table"):
        rm._controls(regression, regression)
    rm._controls(regression, residence)
    with regression.open() as stream:
        first = next(r for r in csv.reader(stream, delimiter="\t") if r[:2] == ["9", "0"])
    c, t, i = map(int, first[1:4])
    _, (control, trial), _ = rm.batch((911, c, t, i, 1))
    assert control[0] == 9 and trial[0] == 11 and control[1:] == trial[1:]
    assert control[rm.COMMON] == 1
    assert [str(x) for x in control[:-2]] == first[:-2]
    assert control[-1] == float(first[-1])


def test_batch_certificates_and_digests(monkeypatch: pytest.MonkeyPatch) -> None:
    """A zero-step observation isolates pairing and serialization from native dynamics."""
    calls: list[int] = []

    def observe(law: int, case: int, x: Frame, p: Frame, mode: int, wait: int, limit: int, tables: tuple) -> tuple:
        assert (case, mode, wait, limit) == (1, 0, rm.WAIT, rm.LIMIT)
        assert tables == tuple(b.table(i) for i in range(3))
        calls.append(law)
        return 0, 0, -1, -1, 0, 0, 0, 0, 0, 0, 0, certificate, x, p

    def load(name: str) -> SimpleNamespace:
        assert name == "experiments._qct"
        return SimpleNamespace(run=observe)

    monkeypatch.setattr(rm, "import_module", load)
    key = (1, 1500, 9000014)
    for law, order in [(89, (8, 9)), (910, (10, 9)), (6, (6,))]:
        for certificate in (0, 1):
            calls.clear()
            _, rows, _ = rm.batch((law, *key, 1), start_digest=True)
            assert calls == list(order[:1] if certificate else order)
            assert [r[0] for r in rows] == sorted(order)
            for row in rows:
                frame, impact, energy = rm.launch(int(row[0]), *key)
                assert row[1:6] == (*key, impact, energy)
                assert row[-3:] == (certificate, 0.0, rm.initial_state(frame)[0])
                rm.check_digest(str(row[-1]))
    with pytest.raises(ValueError, match="invalid start_sha256"):
        rm.check_digest("a" * 63)


def test_rm19_references() -> None:
    assert [score.reference19(i, 1500)[0] * 1e12 for i in range(1, 8)] == pytest.approx(
        [7.5889137, 2.7868691, 1.0923683, 209.568534, 53.902989, 43.327583, 193.35963]
    )
    assert score.reference19(4, 1000) == (score.reference(4, 1000), "XB_B05")
    assert score.reference19(5, 2000)[1] == "NIST_TH86"
    assert score.reference19(6, 1000)[0] * 1e12 == pytest.approx(23.2007501)
    assert score.reference19(7, 1500)[1] == "XB_B05_proxy"
    assert score.reference19(7, 2000)[1] == "XB_B05_proxy_extrap"
    with pytest.raises(ValueError):
        score.reference19(4, 3000)


def test_rm19_gate() -> None:
    ratios = {i: 1.0 for i in range(1, 8)}
    assert score.gate19(ratios | {3: 0, 4: 1 / 3, 6: 3}, 2, 1) == (6, True, True, True)
    assert score.gate19(ratios | {4: 3.1}, 2, 1) == (6, True, True, True)
    assert score.gate19(ratios | {4: 0.32}, 2, 1) == (6, False, True, False)
    assert score.gate19(ratios, 3, 2) == (7, True, False, False)
    assert score.gate19(ratios | {3: 0, 6: 3.01}, 4, 2) == (5, True, True, False)
    assert score.gate19(ratios | {5: 0}, 1, 0) == (6, True, True, True)
    assert score.gate19(ratios | {4: 0, 5: 0}, 0, 0) == (5, False, False, False)
    with pytest.raises(ValueError):
        score.gate19(ratios | {4: math.nan}, 2, 1)


def test_rm19_coverage(tmp_path: Path) -> None:
    # Fabricated observer rows on a seed outside all scored windows.
    plan = tmp_path / "test_plan.tsv"
    plan.write_text("910 3 1500 9000014 1 1\n")
    raw = tmp_path / "fake.tsv"
    rng = Random(((1520261229 * 10000 + 1500) * 8 + 3) * 10000000 + 9000014)
    impact = 4.5 * math.sqrt(rng.random())
    energy = -1500 * qct.KB * (math.log(1 - rng.random()) + math.log(1 - rng.random()))
    header = "\t".join(rm.RAW) + "\n"
    suffix = f"\t3\t1500\t9000014\t{impact}\t{energy}\t16\t0\t-1\t-1\t0\t0\t0\t0\t0\t0\t0\t1\t0.0\n"
    pair = "9" + suffix + "11" + suffix
    raw.write_text(header + pair)
    assert set(score.read(raw, plan, coupled=True)) == {(9, 3, 1500), (11, 3, 1500)}
    with pytest.raises(ValueError, match="frozen"):
        score.rm19(raw, plan)
    for invalid in ("9" + suffix, pair * 2, pair.replace("9000014", "9000015"), pair.replace("0.0\n", "1.0\n", 1)):
        raw.write_text(header + invalid)
        with pytest.raises(AssertionError):
            score.read(raw, plan, coupled=True)


def test_rm19_tables(tmp_path: Path) -> None:
    # Exercise paired counts and zero-branch reporting on a synthetic one-row grid.
    empty = score.Observation(0.5, 0.1, 16, 0, -1, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0.0)
    grid = {(law, c, 1500): [empty] for law in (9, 11) for c in range(5)}
    grid[11, 3, 1500] = [empty._replace(seen=16, separated=16, valid=16, best1=rm.WAIT, runs1=1)]
    root = tmp_path / "synthetic"
    score.report19(score.summarize(grid, root, coupled=True), root)

    def rows(table: str) -> list[dict[str, str]]:
        with (tmp_path / f"synthetic_{table}.tsv").open() as file:
            return list(csv.DictReader(file, delimiter="\t"))

    selected = {r["role"]: r for r in rows("gate") if r["reference"] == "selected"}
    assert selected["control"]["odds4_5"] == "NA"
    assert selected["primary"]["odds4_5"] == "inf"
    assert selected["primary"]["verdict"] == "FAIL"
    assert [r["only11"] for r in rows("pairs") if r["ch"] == "4"] == ["1"]
    assert all(r["status"] == "NIST_TH86" and r["ref"] != r["ref_B05"] for r in rows("rates") if r["ch"] == "4")


@pytest.mark.parametrize(
    "coords,horizon,expected,graph,fate",
    [
        ((-0.97, 0.97, 0, 4), 8, (4, 6, 0), "HHO + O", "H2O+O"),
        ((-0.97, 0.97, 4, 0), 8, (4, 6, 0), "HHO + O", "H2O+O"),
        ((-0.97, 5, 0, 1.33), 8, (4, 2, 0), "H + HOO", "H+HO2"),
        ((-0.97, 5, 1.33, 0), 8, (4, 2, 0), "H + HOO", "H+HO2"),
        ((-0.97, 2.43, 0, 1.46), 8, (8, 0, -1), "HOOH chain", "HOOH*"),
        ((0, 2.09, -0.97, 3.06), 5, (5, 0, -1), "HO + HO", "censored"),
        ((0, 2.09, -0.97, 3.06), 6, (10, 4, 6), "HO + HO", "2OH"),
        ((0, -0.74, 2.09, 3.30), 5, (5, 0, -1), "HH + OO", "censored"),
        ((0, -0.74, 2.09, 3.30), 6, (10, 5, 6), "HH + OO", "H2+O2"),
    ],
)
def test_rm19_residence(
    monkeypatch: pytest.MonkeyPatch,
    coords: tuple[float, ...],
    horizon: int,
    expected: tuple[int, int, int],
    graph: str,
    fate: str,
) -> None:
    """Synthetic ticks. An instantaneous product graph can precede a qualifying split."""
    from experiments import rm15_fates as fates

    native = pytest.importorskip("experiments._qct")
    mid = qct.BOX // 2
    pos = tuple((mid + round(x * b.Q), mid, mid) for x in coords)
    # In the last four rows the nearest cross distance grows from 2.09 Å
    # by 0.02 Å/tick. The first start outside 2.20 Å is tick 6, inclusive
    # at the longer deadline. The hold may finish beyond that deadline.
    mom = tuple(
        (128 * b.MASS[sp] * round(0.02 * b.Q) if x > 2 else 0, 0, 0)
        for x, sp in zip(coords, qct.SP[3], strict=True)
    )
    st = b.State(qct.BOX, qct.SP[3], pos, mom)
    wait, limit = 4, 5
    out = native.run(9, 3, pos, mom, -2, wait, limit, rm.tables(), horizon)
    assert out[:14] == native.run(9, 3, pos, mom, 0, wait, limit, rm.tables())
    assert out[:3] == (limit, 2, 0)
    assert out[14:17] == expected
    assert out[-2:] == native.run(9, 3, pos, mom, expected[0], wait, limit, rm.tables())[-2:]
    snapshot = native.run(9, 3, pos, mom, wait, wait, limit, rm.tables())[-2]
    mask = sum(
        1 << (5 * i + j)
        for i, x in enumerate(snapshot)
        for j, y in enumerate(snapshot)
        if i < j and 100 * abs(x[0] - y[0]) < b.PARAM[st.species[i] + st.species[j]][4] * b.Q
    )
    assert out[17] == mask
    monkeypatch.setattr(rm, "launch", lambda *args: (st, 0.0, 0.0))
    monkeypatch.setattr(rm, "WAIT", wait)
    monkeypatch.setattr(rm, "LIMIT", limit)
    monkeypatch.setattr(fates, "_LONG", horizon)
    row = dict(zip(rm.RAW + fates._EXTRA, fates._follow((1500, 9000015))[0], strict=True))
    assert (row["short_graph"], row["fate"]) == (graph, fate)
    assert (row["final_tick"], row["start_ticks"]) == (expected[0], expected[2])
    assert row["start_fs"] == ("-" if expected[2] < 0 else expected[2] * qct.DT)
