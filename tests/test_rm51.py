"""Replay the RM-51 evidence directly with the pure integer evaluator."""

from __future__ import annotations

import csv
import json
import math
from fractions import Fraction
from pathlib import Path
from types import ModuleType

from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import abstraction, bond_order, co_entry, mixed

RUNS = Path(__file__).resolve().parents[1] / "runs"
KEYS = "EO EH NO NH WO WH MO CO OO MH EN".split()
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
        assert math.isclose(e - float(r["target"]), float(r["error"]), abs_tol=1e-10)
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
