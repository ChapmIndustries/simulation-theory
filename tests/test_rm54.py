"""Independent native-free replay of RM-54 decisions from quantized evidence."""

from __future__ import annotations

import csv
import json
import math
from fractions import Fraction as Fr
from pathlib import Path
from types import ModuleType

from experiments import rm44
from simtheory.contracts import reactive_bend as b, reactive_subcycle as sub
from simtheory.contracts.reactive_md import co_entry, mixed, valence_screen as vs

RUNS = Path(__file__).resolve().parents[1] / "runs"
K = Fr("96.48533212331") / Fr("4.184")
Row = dict[str, str]
TARGET = dict(
    zip(
        "EO EH NO NH WO WH MO CO OO MH EN".split(),
        map(Fr, "3.69 12.02 4.39 15.20 5.10 21.20 1.27 3.17 3.60 9.70 10.40".split()),
        strict=True,
    )
)


def table(name: str) -> list[Row]:
    with (RUNS / f"2027-01-02_rm54_{name}.tsv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def energy(name: str, coords: str, model: ModuleType = vs) -> b.Evaluation:
    points = tuple(sub.vector(*x) for x in json.loads(coords))
    sp = tuple(map("HONC".index, name))
    ids = tuple(1 if z == "N" else i + 10 for i, z in enumerate(name))
    ev = model.evaluate(sp, mixed.neighbours(20 * b.Q, points), seed=7, ids=ids, temperature=2000)
    assert all(sum(k) == 0 for k in zip(*ev.kick, strict=True))
    return ev


def test_contacts_and_acids() -> None:
    for model, ref in ((co_entry, (7.566520777, 7.341183060)), (vs, (4.228159045, 4.035546644))):
        rows = table(f"law{model.LAW}")
        assert len(rows) == 258
        best: dict[str, int] = {}
        for row in rows:
            ev = energy(row["name"], row["Q32"], model)
            assert ev.potential == int(row["U"])
            assert str(ev.bonds) == row["links"]
            assert math.isclose((ev.potential - int(row["zero_U"])) / b.U, float(row["delta_eV"]), abs_tol=1e-14)
            if row["status"] == "retained":
                assert float(row["residual"]) <= 0.002
                key = row["label"]
                best[key] = min(best.get(key, ev.potential), ev.potential)
        for i, (name, kj) in enumerate((("H", "412.198"), ("CHHH", "394.972"))):
            depth = Fr(best["trans"] + (best["methyl"] if i else 0) - best[name + "-COOH"], b.U)
            assert math.isclose(float(depth), ref[i], abs_tol=1e-8)
            assert (abs(depth * Fr("96.48533212331") / Fr(kj) - 1) <= Fr(1, 10)) == (model is vs)
        for visitor, r0, r1 in (("HH", 1100, 2100), ("H", 800, 1700)):
            grid = [r for r in rows if r["label"] == visitor]
            for mode in ("rigid", "fixed", "free"):
                assert [int(r["start_mA"]) for r in grid if r["mode"] == mode] == [*range(r0, r1 + 1, 25), 3000]
            assert sum(r["mode"] == "released" for r in grid) == 1
            zero = best["trans"] + (best["H2"] if visitor == "HH" else 0)
            assert all(int(r["zero_U"]) == zero for r in grid)
            keep = [r for r in grid if r["mode"] != "rigid" and r["status"] == "encounter"]
            assert any(float(r["residual"]) <= 0.002 for r in keep)
            low = min(int(r["U"]) for r in keep)
            assert ((low - zero) * 10 >= -b.U) == (model is vs)


def test_atomization_regression() -> None:
    rows = table("panel")
    assert len(rows) == 50
    errs: list[Fr] = []
    for name, mol in {**rm44.PANEL, **rm44.CONTROLS}.items():
        group = [r for r in rows if r["molecule"] == name]
        assert [r["start"] for r in group] == [s for s, _ in mol.starts()]
        search = rm44.Search(mol.species, vs.evaluate)
        for r in group:
            p = tuple(sub.vector(*map(int, a.split(","))) for a in r["endpoint_Q32"].split(";"))
            ev = search.at(p)
            assert ev.potential == int(r["potential_Q59"])
            assert all(sum(col) == 0 for col in zip(*ev.kick, strict=True))
            if r["selected"] == "1":
                assert mol.matches(ev.bonds) and search.residual(p) <= Fr(1, 500)
                assert min(search.cuts(p, ev)) * 10000 > b.U
        (winner,) = (r for r in group if r["selected"] == "1")
        assert int(winner["potential_Q59"]) == min(int(r["potential_Q59"]) for r in group if r["status"] == "retained")
        if name in rm44.PANEL:
            err = 100 * (Fr(-int(winner["potential_Q59"]), b.U) / mol.energies()[1] - 1)
            assert math.isclose(float(err), float(winner["error_pct"]), abs_tol=1e-8)
            errs.append(abs(err))
    assert len(errs) == 8
    assert math.isclose(float(sum(errs, Fr()) / 8), 4.589140310875, abs_tol=1e-9)


def test_secondary_adduct_is_not_cured() -> None:
    from simtheory.contracts.reactive_md import abstraction, bond_order

    rows = table("restart")
    assert [r["mode"] for r in rows] == ["restart", "mode-1", "mode1", "z-1", "z1", "restart"]
    for r in rows:
        ev = energy("COOH" + r["visitor"], r["Q32"])
        assert ev.potential == int(r["U"])
        assert str(ev.bonds) == r["links"]
        rel = (ev.potential - int(r["zero_U"])) / b.U
        assert math.isclose(rel, float(r["delta_eV"]), abs_tol=1e-10)
        assert float(r["residual"]) <= 0.002
        if r["mode"] != "restart":
            assert ev.bonds == ((0, 1), (0, 2), (2, 3), (4, 5))
            assert math.isclose(rel, -0.45019602, abs_tol=1e-7)
    # Hold the distorted geometry fixed in both fragments. The inherited
    # shared-H attraction accounts for most of the spurious stabilization.
    coords = rows[1]["Q32"]
    x = json.loads(coords)

    def interaction(m: ModuleType) -> int:
        whole = energy("COOHHH", coords, m).potential
        return whole - energy("COOH", json.dumps(x[:4]), m).potential - energy("HH", json.dumps(x[4:]), m).potential

    e28, e29, e32 = map(interaction, (bond_order, abstraction, vs))
    assert math.isclose((e29 - e28) / b.U, -0.870704870123, abs_tol=1e-9)
    assert math.isclose((e32 - e29) / b.U, -0.020908457506, abs_tol=1e-9)


def test_connected_barriers_and_scores() -> None:
    paths = {r["key"]: r for r in table("paths")}
    assert list(paths) == list(TARGET)
    for t in ("paths", "roots", "interior", "recovery", "scores", "wells"):
        assert all(r["law"] == "32" for r in table(t))
    assert paths["WH"]["peak"] == paths["WO"]["peak"]
    for p in paths.values():
        for kind, col in (("start", "zero_U"), ("peak", "peak_U"), ("end", "end_U")):
            assert energy(p["species"], p[kind]).potential == int(p[col])
    primary = table("roots")
    assert len(primary) == 48
    assert sum(r["status"] == "connected" for r in primary) == 15
    expanded = primary + table("interior")
    recovered = expanded + table("recovery")
    for r in recovered:
        p = paths[r["key"]]
        name = p["species"]
        ev = energy(name, r["Q32"])
        assert ev.potential == int(r["U"])
        if r["status"] == "connected":
            assert float(r["residual"]) <= 0.002 and float(r["curvature"]) < 0
            for field in ("spectrum", "spectrum2"):
                assert sum(float(y) < -0.01 for y in r[field].split(",")) == 1
            observed: set[tuple[tuple[int, int], ...]] = set()
            for side in ("down", "up"):
                end = energy(name, r[side + "_Q32"])
                assert end.potential == int(r[side + "_U"]) < ev.potential
                observed.add(end.bonds)
            assert observed == {energy(name, p[t]).bonds for t in ("start", "end")}
    scores = table("scores")
    assert len(scores) == 4 * len(TARGET)
    known: dict[str, Fr] = {}
    path_error: dict[str, Fr] = {}
    for r in scores:
        k, mode = r["key"], r["method"]
        assert Fr(r["target"]) == TARGET[k]
        trials = {"path": [], "saddle": primary, "expanded": expanded, "recovered": recovered}[mode]
        values = [int(z["U"]) for z in trials if z["status"] == "connected" and z["key"] == ("WO" if k == "WH" else k)]
        if mode == "path":
            values = [int(paths[k]["peak_U"])]
        if not values:
            assert r["estimate"] == r["abs_error"] == r["error"] == ""
            continue
        val = Fr(min(values) - int(paths[k]["zero_U"]), b.U) * K
        err = val - TARGET[k]
        for col, value in (("estimate", val), ("error", err), ("abs_error", abs(err))):
            assert math.isclose(float(r[col]), float(value), abs_tol=1e-10)
        if mode == "path":
            path_error[k] = abs(err)
        if mode == "saddle":
            known[k] = val
    for keys, expected, count in (
        ("EO EH NO NH WO WH MO CO", 2.544988123666052, 5),
        ("EO EH NO NH MO OO MH EN", 3.932991924860630, 3),
    ):
        group = keys.split()
        mean = sum((path_error[k] for k in group), Fr()) / len(group)
        assert math.isclose(float(mean), expected, abs_tol=1e-9)
        assert sum(k in known for k in group) == count < len(group)
    assert math.isclose(float(known["NH"]), 14.409637410312294, abs_tol=1e-6)
    assert set(known) == set("EH NH WO WH CO MH".split())


def test_anchors() -> None:
    rows = table("wells")
    assert len(rows) == 6
    assert {(r["isomer"], Fr(r["dz"])) for r in rows} == {
        (i, j) for i in ("trans", "cis") for j in (Fr(0), Fr(1, 50), Fr(-1, 50))
    }
    for r in rows:
        ev = energy("COOH", r["Q32"])
        assert ev.potential == int(r["well_U"])
        zero = sum(energy(m, r[m]).potential for m in ("CO", "OH"))
        assert zero == int(r["fragments_U"])
        assert math.isclose(float(K * Fr(zero - ev.potential, b.U)), float(r["depth"]), abs_tol=1e-9)
        assert r["retained"] == "True"
        assert math.isclose(float(r["depth"]), 29.590068 if r["isomer"] == "trans" else 27.819851, abs_tol=1e-6)
