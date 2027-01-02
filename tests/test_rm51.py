"""Replay the RM-51 evidence directly with the pure integer evaluator."""

from __future__ import annotations

import csv
import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from types import ModuleType

import pytest

from experiments import rm51 as driver
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_subcycle import Vecs
from simtheory.contracts.reactive_md import abstraction, bond_order, co_entry, mixed

RUNS = Path(__file__).resolve().parents[1] / "runs"
KEYS = "EO EH NO NH WO WH MO CO OO MH EN".split()
TARGETS = dict(
    zip(KEYS, map(Fraction, "3.69 12.02 4.39 15.20 5.10 21.20 1.27 3.17 3.60 9.70 10.40".split()), strict=True)
)
K = Fraction("96.48533212331") / Fraction("4.184") / b.U


def table(name: str) -> list[dict[str, str]]:
    with (RUNS / f"2027-01-02_rm51_{name}.tsv").open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def evaluate(symbols: str, text: str, law: ModuleType = co_entry) -> b.Evaluation:
    x = tuple(tuple(p) for p in json.loads(text))
    assert len(x) == len(symbols)
    sp = tuple("HONC".index(z) for z in symbols)
    ids = tuple(1 if z == "N" else i + 10 for i, z in enumerate(symbols))
    ev = law.evaluate(sp, mixed.neighbours(20 * b.Q, x), seed=7, ids=ids, temperature=2000)
    assert all(sum(v) == 0 for v in zip(*ev.kick, strict=True))
    return ev


def test_detached_limits_and_crest_energies() -> None:
    rows = table("paths")
    assert [r["key"] for r in rows] == KEYS
    assert rows[4]["peak"] == rows[5]["peak"]
    assert rows[4]["trace"] == rows[5]["trace"]
    for r in rows:
        sp = r["species"]
        a = evaluate(sp, r["start"])
        p = evaluate(sp, r["peak"])
        c = evaluate(sp, r["end"])
        assert (a.potential, p.potential, c.potential) == tuple(int(r[f]) for f in ("zero_U", "peak_U", "end_U"))
        assert a.bonds != c.bonds
        assert math.isclose(float(r["path"]), float((p.potential - a.potential) * K), abs_tol=1e-10)
        for m, k in ((bond_order, "at28"), (abstraction, "at29")):
            e = evaluate(sp, r["peak"], m).potential - evaluate(sp, r["start"], m).potential
            assert math.isclose(float(r[k]), float(e * K), abs_tol=1e-10)


def test_saddles_and_missing_scores() -> None:
    paths = {r["key"]: r for r in table("paths")}
    roots = table("roots")
    extra = table("interior")
    assert len(roots) == 48
    recovery = table("recovery")
    for r in roots + extra + recovery:
        path = paths[r["key"]]
        sp = path["species"]
        ev = evaluate(sp, r["Q32"])
        assert ev.potential == int(r["U"])
        assert math.isclose(float(r["delta"]), float((ev.potential - int(path["zero_U"])) * K), abs_tol=1e-10)
        if r["status"] == "connected":
            assert float(r["residual"]) <= 0.002
            assert float(r["curvature"]) < 0
            for field in ("spectrum", "spectrum2"):
                assert sum(float(x) < -0.01 for x in r[field].split(",")) == 1
            ends = set()
            for field in ("down", "up"):
                endpoint = evaluate(sp, r[field + "_Q32"])
                assert endpoint.potential == int(r[field + "_U"]) < ev.potential
                ends.add(endpoint.bonds)
            assert ends == {evaluate(sp, path[k]).bonds for k in ("start", "end")}
    scores = table("scores")
    assert len(scores) == 4 * len(KEYS)
    for r in scores:
        key = r["key"]
        assert Fraction(r["target"]) == TARGETS[key]
        p = paths[key]
        pool = roots + extra if r["method"] == "expanded" else roots
        if r["method"] == "recovered":
            pool = roots + extra + recovery
        values = [
            int(v["U"]) for v in pool if v["key"] == ("WO" if key == "WH" else key) and v["status"] == "connected"
        ]
        if r["method"] == "path":
            values = [int(p["peak_U"])]
        if not values:
            assert r["estimate"] == r["error"] == r["abs_error"] == ""
            continue
        e = float(K * (min(values) - int(p["zero_U"])))
        assert math.isclose(e, float(r["estimate"]), abs_tol=1e-10)
        assert math.isclose(e - float(TARGETS[key]), float(r["error"]), abs_tol=1e-10)
        assert math.isclose(abs(float(r["error"])), float(r["abs_error"]), abs_tol=1e-10)


def test_well_evidence() -> None:
    rows = table("wells")
    assert len(rows) == 6 and {r["isomer"] for r in rows} == {"trans", "cis"}
    for r in rows:
        zero = sum(evaluate(z, r[z]).potential for z in ("CO", "OH"))
        ev = evaluate("COOH", r["Q32"])
        assert ev.bonds == ((0, 1), (0, 2), (2, 3))
        assert zero == int(r["fragments_U"]) and ev.potential == int(r["well_U"])
        assert math.isclose(float((zero - ev.potential) * K), float(r["depth"]), abs_tol=1e-10)
        assert r["retained"] == "True" and (float(r["signed"]) < 0) == (r["isomer"] == "trans")


def test_energy_accounting() -> None:
    peaks = {p["key"]: int(p["peak_U"]) - int(p["zero_U"]) for p in table("paths")}
    t = table("terms")
    assert {r["key"] for r in t} == {"EO", "EH", "NO", "NH", "MO", "MH"}
    for r in t:
        assert sum(int(r[n]) for n in ("distortion", "HX_association", "donor_loss", "acceptor_loss")) == int(
            r["law28"]
        )
        assert sum(int(r[n]) for n in ("law28", "delta29", "delta31")) == int(r["net"]) == peaks[r["key"]]
        assert int(r["delta31"]) == 0
        assert (int(r["delta29"]) == 0) == r["key"].startswith("N")


def test_minimax_avoids_lower_sum_higher_peak() -> None:
    a, mid, c = (b.nearest(m * b.Q, 1000) for m in (600, 1200, 1800))
    energy = {
        (a, c): 0,
        (mid, c): 0,
        (c, c): 5,
        (a, mid): 4,
        (mid, mid): 100,
        (c, mid): 0,
        (a, a): 4,
        (mid, a): 4,
        (c, a): 0,
    }
    route = driver.minimax(a, a, 600, energy.__getitem__)
    assert route == [(a, 3 * b.Q), (a, c), (a, mid), (a, a), (mid, a), (c, a), (3 * b.Q, a)]


@pytest.mark.parametrize("bend,dimension", [(0, 4), (1, 3)])
def test_internal_basis(bend: int, dimension: int) -> None:
    np = pytest.importorskip("numpy")
    x = np.array([[2.0, 3.0, 1.0], [3.0, 4.0, 1.0], [4.0, 5.0, 1.0 + bend]])
    v = driver.basis(x)
    assert v.shape == (9, dimension)
    np.testing.assert_allclose(v.T @ v, np.eye(dimension), atol=1e-12)
    for d in v.T:
        u = d.reshape(3, 3)
        np.testing.assert_allclose(u.sum(axis=0), 0, atol=1e-12)
        np.testing.assert_allclose(np.cross(x, u).sum(axis=0), 0, atol=1e-12)


def test_stationary_point_on_double_well(monkeypatch: pytest.MonkeyPatch) -> None:
    np = pytest.importorskip("numpy")
    pytest.importorskip("scipy")
    link = ((0, 1),)
    sign = 1

    def surface(self: driver.System, points: Vecs) -> b.Evaluation:
        t = (points[1][0] - points[0][0]) / b.Q - 1
        w = t * t - 1 / 16
        force = round(4 * t * w * 2**28)
        return b.Evaluation(sign * round(w * w * b.U), ((force, 0, 0), (-force, 0, 0)), link if t < 0 else ())

    monkeypatch.setattr(driver.System, "at", surface)

    def probe(length: float, right: driver.Graph = ()) -> driver.Row:
        x = np.array([[0.0, 0.0, 0.0], [length, 0.0, 0.0]])
        return driver.analyze(driver.System("HH"), "model", "line", x, 0, link, right)

    saddle = probe(1)
    assert saddle["status"] == "connected" and (saddle["index"], saddle["index2"]) == (1, 1)
    assert math.isclose(saddle["curvature"], -0.5, abs_tol=1e-5)
    assert {saddle["down"], saddle["up"]} == {str(link), str(())}
    assert max(saddle["down_U"], saddle["up_U"]) < saddle["U"]
    assert probe(1, link)["status"] == "links"
    assert probe(1.25)["status"] == "index"
    assert probe(1.1)["status"] == "residual"
    # Force and energy disagree. A negative force-derived mode is insufficient.
    sign = -1
    assert probe(1)["status"] == "curvature"


def test_registered_driver_scores(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    driver.verify()
    assert driver.REF == TARGETS
    assert driver.SETS == dict(
        requested=KEYS[:8], out_of_fit="EO EH NO NH MO OO MH EN".split(), fresh="NO NH MO OO MH EN".split(), all=KEYS
    )
    for key in ("paths", "roots", "interior", "recovery"):
        name = f"{driver.PREFIX}_{key}.tsv"
        (tmp_path / name).write_bytes((RUNS / name).read_bytes())
    driver.scores(tmp_path)
    name = f"{driver.PREFIX}_scores.tsv"
    assert (tmp_path / name).read_bytes() == (RUNS / name).read_bytes()
    verdicts = driver.read(tmp_path, "verdicts")
    assert len(verdicts) == 16
    assert {(v["method"], v["panel"]) for v in verdicts} == {
        (m, k) for m in ("path", "saddle", "expanded", "recovered") for k in driver.SETS
    }
    for v in verdicts:
        assert v["verdict"] == "FAIL"
        if v["method"] != "path":
            assert v["metric"] == "lower_bound"
            assert int(v["n"]) == dict(requested=5, out_of_fit=3, fresh=2, all=6)[v["panel"]]
    lines = capsys.readouterr().out.splitlines()
    assert lines[-1] == "physical FAIL"
    assert all(line.endswith(" FAIL") for line in lines[-17:])


@pytest.mark.parametrize(
    "offset,missing,requested,independent,physical",
    [
        ({}, "", "PASS", "PASS", "PASS"),
        ({"EO": 6}, "", "PASS", "PASS", "PASS"),
        ({"EO": 6}, "EN", "PASS", "INCOMPLETE", "INCOMPLETE"),
        ({"CO": 6}, "CO", "INCOMPLETE", "PASS", "INCOMPLETE"),
        ({"EO": 6, "EH": 6, "NO": 6, "NH": 6}, "", "PASS", "PASS", "PASS"),
        ({"EO": 6, "EH": 6, "NO": 6, "NH": 6, "MO": "0.000000000001"}, "", "FAIL", "FAIL", "FAIL"),
        ({"EO": 6, "EH": 6, "NO": 6, "NH": 6, "MO": 1}, "EN", "FAIL", "FAIL", "FAIL"),
        ({"CO": "-6.000000000001"}, "", "FAIL", "PASS", "FAIL"),
        ({"EN": 7}, "", "PASS", "FAIL", "FAIL"),
        ({"NH": 7}, "EO", "FAIL", "FAIL", "FAIL"),
    ],
)
def test_exact_gate(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    offset: dict[str, int | str],
    missing: str,
    requested: str,
    independent: str,
    physical: str,
) -> None:
    # Use integral synthetic energies. A 10^-12 excess disappears at display precision.
    unit = 10**12
    monkeypatch.setattr(driver, "K", Fraction(1))
    monkeypatch.setattr(driver, "U", unit)
    paths: list[driver.Row] = []
    roots: list[driver.Row] = []
    for key, ref in TARGETS.items():
        zero = int((TARGETS["WO"] - ref) * unit) if key == "WH" else 0
        value = zero + int((ref + Fraction(offset.get(key, 0))) * unit)
        paths.append(dict(key=key, zero_U=zero, peak_U=zero + int(ref * unit)))
        if key != "WH":
            roots.append(dict(key=key, U=value, status="links" if key == missing else "connected"))
    roots += [dict(key="EO", U=0, status="index")] * (48 - len(roots))
    driver.save(tmp_path, "paths", paths)
    driver.save(tmp_path, "roots", roots)
    driver.save(tmp_path, "interior", [])
    driver.save(
        tmp_path, "recovery", [dict(key=missing, U=int(TARGETS[missing] * unit), status="connected")] if missing else []
    )
    driver.scores(tmp_path)
    verdicts = {(v["method"], v["panel"]): v for v in driver.read(tmp_path, "verdicts")}
    assert verdicts["path", "all"]["verdict"] == "PASS"
    for panel, expected in (("requested", requested), ("out_of_fit", independent)):
        item = verdicts["saddle", panel]
        assert item["verdict"] == expected
        assert int(item["n"]) == 8 - int(missing in driver.SETS[panel])
        assert item["metric"] == ("lower_bound" if missing in driver.SETS[panel] else "exact")
        errors = [abs(Fraction(offset.get(k, 0))) for k in driver.SETS[panel] if k != missing]
        assert math.isclose(float(item["mae"]), float(sum(errors, Fraction()) / 8))
        assert math.isclose(float(item["worst"]), float(max(errors)))
        assert verdicts["recovered", panel]["n"] == "8"
    assert capsys.readouterr().out.splitlines()[-1] == f"physical {physical}"


def test_scratch_destination_and_pins(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    evidence = tmp_path / "runs"
    evidence.mkdir()
    monkeypatch.setattr(driver, "RUNS", evidence)
    with pytest.raises(ValueError, match="committed"):
        driver.save(evidence, "scores", [{"key": "X"}])
    monkeypatch.setattr(driver, "RUNS", RUNS)
    for attr, stage in (("REG", driver.verify), ("MODEL", driver.verify)):
        with monkeypatch.context() as patch:
            patch.setattr(driver, attr, "altered")
            with pytest.raises(ValueError, match="SHA-256"):
                stage()
    for attr, search in (("INTERIOR", driver.additional), ("RECOVERY", driver.recovery)):
        with monkeypatch.context() as patch:
            patch.setattr(driver, attr, "altered")
            with pytest.raises(ValueError, match="SHA-256"):
                search(tmp_path)
    monkeypatch.setattr(driver, "RUNS", evidence)
    monkeypatch.setattr(driver, "verify", lambda: None)
    seen: list[Path] = []
    monkeypatch.setattr(driver, "scores", seen.append)
    monkeypatch.setattr(sys, "argv", ["rm51.py", "scores"])
    driver.main()
    assert len(seen) == 1 and seen[0].is_dir() and seen[0].resolve() != evidence
    monkeypatch.setattr(sys, "argv", ["rm51.py", "scores", "--dest", str(evidence)])
    with pytest.raises(SystemExit):
        driver.main()
