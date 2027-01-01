"""Rebuild the IB and JA conclusions from compact artifacts without native code."""

import csv
import json
import math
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


def flux_rows(name: str) -> list[dict[str, str]]:
    with (box.ROOT / "runs" / (box.STEM_C + name + ".tsv")).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def test_flux_rates_and_quantization() -> None:
    rates = box.box_rates()
    assert tuple(rates) == box.CHANNELS
    for j, r in enumerate(flux_rows("pilot")):
        k = float(r["unthinned"])
        assert box.mixed.WIDTHS[j] == round(box.reference(r["channel"]) * 2**20 / k)
    assert box.mixed.WIDTHS[2] == round(box.reference("O") * 2**20 / (160 / 1024 * box.coefficient("O")))
    for name, t in (("qct", 2000), ("2500", 2500), ("3000", 3000)):
        results = flux_rows(name)
        assert len(results) == (3 if t == 2000 else 1)
        for j, r in enumerate(results):
            channel = r["channel"]
            n = int(r["N"])
            assert channel == box.CHANNELS[j]
            assert n == (512 if channel == "O" or t != 2000 else 1536)
            hits = int(r["success"])
            assert 0 < hits <= n
            fore, back = json.loads(r["forward"]), json.loads(r["reverse"])
            assert sum(fore.values()) == sum(back.values()) == n
            if channel != "O":
                assert hits == fore["product"] and n - fore["na"] == back["return"]
                mu = 12 * (16383 / 1024) / (12 + 16383 / 1024)
                scale = 2 * math.pi * 2.25**2 * math.sqrt(8 * box.qct.KB * t / (math.pi * box.qct.AMU * mu)) * 1e-9
                scale *= math.exp(-box.mixed.PEAKS[j] / (2**40 * box.qct.KB * t))
            else:
                assert hits > int(r["retained200"])
                scale = box.coefficient("O")
            k = scale * int(r["width"]) / 2**20 * hits / n
            assert math.isclose(float(r["k"]), k, rel_tol=1e-12)
            assert 0 < float(r["lo95"]) <= k <= float(r["hi95"])
            assert 1 / 3 <= float(r["ratio"]) <= 3
            assert float(r["max_drift_eV"]) <= 0.1
            if t == 2000:
                assert math.isclose(rates[channel], box.lindemann(k) if channel == "O" else k, rel_tol=1e-12)
    assert 0 < rates["O"] < float(flux_rows("qct")[2]["k"])


def test_surface_time_reversal_and_rejection() -> None:
    for name in ("O2", "HO2"):
        rejected = accepted = 0
        for seed in range(100, 126):
            nonce = box.conditioned(seed, name, False)
            assert box.mixed.sheet(nonce, 0) & (1 << box.CHANNELS.index(name))
            pair = box.surface_pair(name, seed, nonce)
            if pair is None:
                rejected += 1
                continue
            accepted += 1
            a, z = pair
            ev = a.forces()
            assert a.x == z.x and a.momentum() == z.momentum() == box.b.ZERO
            assert box.b.plus(a.p, z.p) == box.sub.scale(ev.kick, -2)
            assert box.energy(a, ev) == box.energy(z, ev)
            assert a.step().undo() == a
        assert rejected and accepted


def test_four_pairs_and_audit_reconstruction(tmp_path: Path) -> None:
    audit = flux_rows("audit")
    snaps = flux_rows("series")
    receipts = flux_rows("receipts")
    assert len(receipts) == 8 and len(audit) == 8 * 384 and len(snaps) == 8 * 193
    assert len({r["root"] for r in receipts}) == 8
    for r in receipts:
        law, draw = int(r["law"]), int(r["draw"])
        assert int(r["placement"]) == 363231 + 1000 * draw
        assert int(r["den"]) == box.DEN
        if law == 25 and draw == 0:
            assert r["replay"] == "identical"
        for source, tag in ((audit, "audit"), (snaps, "census")):
            subset = [
                {k: v for k, v in a.items() if k not in ("law", "draw")}
                for a in source
                if (int(a["law"]), int(a["draw"])) == (law, draw)
            ]
            assert len(subset) == (384 if tag == "audit" else 193)
            test = tmp_path / (tag + ".tsv")
            box.write_table(test, [dict(a) for a in subset])
            assert sha256(test.read_bytes()).hexdigest() == r[tag + "_sha256"]
            if tag == "audit":
                assert r["root"] == subset[-1]["root"]
                assert max(int(a["peak_abs_segment"]) for a in subset) == int(r["max_residual"])
                assert 10 * int(r["max_residual"]) <= box.DEN
                for i, a in enumerate(subset, 1):
                    assert int(a["tick"]) == i * 2048
                    assert sum(int(a[k]) for k in ("gas", "heat", "defect")) == int(r["energy0"])
            else:
                box._census(test, list(range(0, 786433, 4096)))
    for draw in range(4):
        control = box.prepare(draw=draw, screened=True)
        primary = box.prepare(draw=draw)
        assert control.x == primary.x and control.forces() == primary.forces()
        assert control.seed == primary.seed == 363233 + 1000 * draw
        assert control.root() != primary.root()


def test_pooled_gates_from_raw_counts() -> None:
    snaps = flux_rows("series")
    rates = box.box_rates()
    target = ref.integrate(box.INITIAL, box.SIDE, [0, *box.POINTS], oxidation=rates)
    gates = flux_rows("gates")
    assert len(gates) == 24
    assert {(int(r["law"]), int(r["tick"]), r["species"]) for r in gates} == {
        (law, t, s) for law in (24, 25) for t in box.POINTS for s in ("H2O", "CO2", "OH", "NO")
    }
    for r in gates:
        s = r["species"]
        samples = [a for a in snaps if a["law"] == r["law"] and a["tick"] == r["tick"]]
        assert [a["draw"] for a in samples] == list("0123")
        assert [a[s] for a in samples] == [r["d" + i] for i in "0123"]
        obs = sum(int(a[s]) for a in samples)
        expected = 4 * target[int(r["tick"])][s]
        assert math.isclose(expected, float(r["expected"]), abs_tol=1e-10)
        lo, hi = ref.band(expected)
        assert math.isclose(float(r["lo"]), lo, abs_tol=1e-10)
        assert math.isclose(float(r["hi"]), hi, abs_tol=1e-10)
        assert obs == int(r["observed"])
        assert r["status"] == ("PASS" if lo <= obs <= hi else "FAIL")
        assert float(r["halfstep_error"]) <= 1e-6


def test_identity_table_tracks_snapshot_co2() -> None:
    receipts = {(int(r["law"]), int(r["draw"])): r for r in flux_rows("receipts")}
    hist = flux_rows("history")
    assert len(hist) == 8
    for row in hist:
        assert int(row["checked"]) == 193
        assert sum(json.loads(row["first_routes"]).values()) == int(row["distinct"]) <= int(row["entries"])
    records = flux_rows("identities")
    keys = set()
    for item in records:
        law, d, t, c, a, z = (int(item[k]) for k in ("law", "draw", "tick", "C", "O1", "O2"))
        assert (law, d, t, c, a, z) not in keys
        keys.add((law, d, t, c, a, z))
        assert a < z and t in box.POINTS
        start = int(item["spell_start"])
        assert 0 < int(item["first_tick"]) <= start <= t
        assert math.isclose(float(item["continuous_fs"]), (t - start) * box.qct.DT, abs_tol=1e-12)
        if law == 25:
            assert int(item["mark"]) == box.mixed.sheet(int(receipts[law, d]["preparation"]), c)
        else:
            assert item["mark"] == "NA"
    for row in flux_rows("gates"):
        if row["species"] == "CO2":
            for d in range(4):
                assert sum(
                    (r["law"], r["draw"], r["tick"]) == (row["law"], str(d), row["tick"]) for r in records
                ) == int(row[f"d{d}"])

    nearby = flux_rows("proximity")
    assert len(nearby) == len(keys)
    for near in nearby:
        key = tuple(int(near[k]) for k in ("law", "draw", "tick", "C", "O1", "O2"))
        assert key in keys
        keys.remove(key)
        assert int(near["OH_inner"]) == int(float(near["OH_A"]) < 1.3)
        assert int(near["clear_halo"]) == int(float(near["nearest_A"]) > box.hoco_saddle.HALO / box.Q)
    assert not keys
