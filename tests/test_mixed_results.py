"""Rebuild the IB conclusions from the compact artifacts without native code."""

import csv
import json
from collections import Counter
from hashlib import sha256
from pathlib import Path

import pytest

from experiments import mixed_box as box
from simtheory import mixed_paths as path
from simtheory import mixed_reference as ref


def artifact(name: str) -> Path:
    return box.ROOT / "runs" / (path.STEM + name)


def rows(tag: str) -> list[dict[str, str]]:
    with artifact(tag + ".tsv").open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def test_launch_counts_and_controls() -> None:
    campaigns = rows("qct")
    assert len(campaigns) == 8
    for r in campaigns:
        name = r["route"][3:]
        hits, n = int(r["success"]), int(r["N"])
        assert n == box.PLAN[name] == sum(int(r[k]) for k in ("success", "returned", "guard", "open"))
        assert hits == int(r["both"]) + int(r["old_only" if r["law"] == "23" else "new_only"])
        assert 0 <= hits <= int(r["ever"]) <= n
        assert 0 <= float(r["max_drift_eV"]) <= 0.1
        assert len(bytes.fromhex(r["sha256"])) == 32
        scale = box.coefficient(name)
        lo, hi = box.interval(hits, n)
        for key, expected in (
            ("k", scale * hits / n),
            ("lo95", scale * lo),
            ("hi95", scale * hi),
            ("literature", box.reference(name)),
        ):
            assert float(r[key]) == pytest.approx(expected, rel=1e-12, abs=1e-30)
    for old, new in zip(campaigns[:4], campaigns[4:], strict=True):
        assert old["route"] == new["route"]
        if old["route"] in ("CO+OH", "CO+O"):
            assert all(old[k] == new[k] for k in old if k not in ("law", "sha256"))
        else:
            assert float(old["lo95"]) > 3 * float(old["literature"])


def test_attribution_unions_and_censoring() -> None:
    spells = rows("original")
    first = [r for r in spells if r["first"] == "1"]
    assert len(spells) == 1998 and len(first) == 38
    assert sum(int(r["first_C"]) for r in spells) == 22
    assert Counter(r["first_route"] for r in first if r["final_triple"] == "1") == {
        "CO+O": 8,
        "CO+O2": 5,
        "multi-body": 4,
    }
    assert {r["tick"] for r in first} == {r["entry"] for r in rows("extract")}
    assert sum(int(r["retained200"]) for r in rows("extract")) == 3
    for name in ("original", "control", "fresh"):
        history = rows(name)
        by_ids: dict[tuple[str, ...], list[dict[str, str]]] = {}
        for row in history:
            key = tuple(row[k] for k in ("C", "O1", "O2"))
            end = int(row["exit_excl"])
            t = int(row["tick"])
            assert 0 < t < end <= path.END + 1
            seq = by_ids.setdefault(key, [])
            assert int(row["first"]) == int(not seq)
            if seq:
                assert int(seq[-1]["exit_excl"]) < t
            seq.append(row)
            assert seq[0]["tick"] == row["first_tick"]
            assert row["first_route"] == seq[0]["route"]
            assert (row["final_spell"] == "1") == (end == path.END + 1)
            if t + path.WAIT <= path.END:
                assert int(row["continuous_200fs"]) == int(t + path.WAIT < end)
            else:
                assert row["at_200fs"] == "NA"
        for seq in by_ids.values():
            for r in seq:
                lag = int(r["tick"]) + path.WAIT
                if lag <= path.END:
                    assert int(r["at_200fs"]) == any(int(w["tick"]) <= lag < int(w["exit_excl"]) for w in seq)


def test_explorer_gates_and_audits(tmp_path: Path) -> None:
    raw = artifact("series.json").read_bytes()
    assert len(raw) < 2_000_000
    payload = json.loads(raw)
    assert payload["run"] == "RM-36b" and payload["registration_sha256"] == box.FRESH
    first, repeat = rows("replay")
    assert all(first[k] == repeat[k] for k in first if k != "run")
    assert payload["byte_identical"] and first["identical"] == "1"
    audit = rows("audit")
    assert len(audit) == path.END // box.PERIOD
    assert sha256(artifact("audit.tsv").read_bytes().replace(b"\r\n", b"\n")).hexdigest() == first["audit_sha256"]
    assert payload["root"] == first["root"] == audit[-1]["root"]
    for j, row in enumerate(audit, 1):
        assert int(row["tick"]) == j * box.PERIOD
        assert sum(int(row[k]) for k in ("gas", "defect", "heat")) == int(first["energy0"])
        assert abs(int(row["defect"])) <= int(row["peak_abs_segment"])
    assert int(first["max_residual"]) == max(int(r["peak_abs_segment"]) for r in audit)
    snapshots = payload["snapshots"]
    assert [s["tick"] for s in snapshots] == list(range(0, path.END + 1, 4096))
    for name, key in (("control", "paired_law23"), ("fresh", "counts")):
        entries = rows(name)
        for snap in snapshots:
            assert snap[key]["CO2"] == sum(int(r["tick"]) <= snap["tick"] < int(r["exit_excl"]) for r in entries)
        tab = payload["comparison"][name]
        assert tab["metadata"]["element_counts"] == {"H": 67, "O": 103, "N": 32, "C": 24}
        assert tab["metadata"]["blocks"] == 98304 and isinstance(tab["events"], list)
        assert tab["metadata"]["law"] == (23 if name == "control" else 24)
        assert tab["metadata"]["registration"] == box.FRESH
        assert [(e["N"], e["NO_O"], e["free_O"]) for e in tab["events"]] == [(211, 71, 70), (208, 50, 51)]
        for pair in rows(name + "_exposure"):
            integral = int(pair["pair_phases"]) * path.DT * 1e9 / box.SIDE**3
            assert float(pair["mean"]) == pytest.approx(float(pair["k"]) * integral, rel=1e-12)
        fields = (*ref.SPECIES, "C", "other_atoms")
        f = tmp_path / (name + ".tsv")
        box.write_table(f, [{"tick": s["tick"], **{k: s[key][k] for k in fields}} for s in snapshots])
        assert sha256(f.read_bytes()).hexdigest() == tab["hashes"]["census.tsv"]
    scores = rows("gates")
    assert len(scores) == 20
    assert [(int(r["tick"]), r["species"]) for r in scores] == [
        (t, s)
        for t in (*box.EARLY, *box.POINTS)
        for s in (("CO2", "OH") if t in box.EARLY else ("H2O", "OH", "CO2", "NO"))
    ]
    primary = ref.integrate(box.INITIAL, box.SIDE, [0, *box.EARLY, *box.POINTS])
    for score in scores:
        t, s = int(score["tick"]), score["species"]
        mu = primary[t][s]
        assert float(score["mu"]) == pytest.approx(mu, abs=1e-10)
        lo, hi = ref.band(mu)
        for law, tag in (("23", "paired_law23"), ("24", "counts")):
            y = snapshots[t // 4096][tag][s]
            assert y == int(score["law" + law])
            assert int(score["pass" + law]) == (lo <= y <= hi)
    assert payload["max_ref_error"] <= 1e-6
    ok = all(r["pass24"] == "1" for r in scores) and 10 * int(first["max_residual"]) <= box.DEN
    assert payload["verdict"] == ("PASS" if ok else "FAIL")
