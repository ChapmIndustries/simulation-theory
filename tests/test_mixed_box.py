"""RM-36 native-free checks for shared census, thermostat, ledger and published artifacts."""

from __future__ import annotations

import csv
import json
import math
from dataclasses import replace
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

import pytest

from experiments import mixed_box as run
from simtheory import mixed_reference as ref
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import MIXED_CHEMISTRY, mixed

PREFIX = run.ROOT / "runs" / "2026-12-31_rm36_"


def table(suffix: str) -> list[dict[str, str]]:
    with Path(f"{PREFIX}{suffix}.tsv").open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def test_registered_genesis_and_contact() -> None:
    assert sha256(run.REG_FILE.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == run.REG
    f = run.prepare()
    assert f.root() == "820b6f0c92f6356a80d65346a4ccdaecf94514835fd5df9c29931419add56b48"
    assert tuple(f.species.count(e) for e in range(4)) == (67, 103, 32, 24)
    ev = f.forces()
    assert {k: n for k, n in run.census(f, ev).items() if n} == run.INITIAL
    g, q, r, _ = run.contact(f, ev)
    assert run.add(g.momentum(), r) == f.momentum()
    assert (f.energy() - g.energy()) * run.DEN == q
    assert run.energy(g, ev) == g.energy() * run.DEN
    assert g.x == f.x and g.species == f.species and g.root() != f.root()
    assert run.contact(f, ev)[0] == g
    assert table("replay")[0]["initial_root"] == g.root()
    with pytest.raises(ArithmeticError, match="clock"):
        run.contact(replace(g, tick=16), ev)


def test_component_identity_is_more_than_a_formula() -> None:
    sp = (0, 0, 1, 1, 1, 3, 2, 1, 1, 0)
    f = mixed.Frame(18 * b.Q, sp, (b.ZERO,) * len(sp), (b.ZERO,) * len(sp))

    def measure(*links: b.Edge) -> dict[str, int]:
        return {k: n for k, n in run.census(f, b.Evaluation(0, f.p, links)).items() if n}

    assert measure((0, 2), (1, 2), (3, 5), (4, 5), (6, 7), (8, 9)) == {"H2O": 1, "CO2": 1, "NO": 1, "OH": 1}
    assert measure((0, 2), (1, 2), (3, 5), (4, 5), (6, 7), (8, 9), (2, 3)) == {"other_atoms": 6, "NO": 1, "OH": 1}
    assert measure((0, 1), (0, 2), (3, 4), (4, 5), (6, 7), (8, 9)) == {"other_atoms": 6, "NO": 1, "OH": 1}


def test_block_energy_with_independent_work_and_bad_interior() -> None:
    q = b.Q
    sp = (3, 1, 1, 0, 2)
    x = ((0, 0, 0), (17 * q, 0, 0), (q, q, 0), (q, 2 * q, 0), (8 * q, 0, 0))
    f = mixed.Frame(18 * q, sp, x, (b.ZERO,) * len(sp), seed=75)
    origin = run.energy(f, f.forces())
    f, heat, _, _ = run.contact(f, f.forces())
    start = run.energy(f, f.forces())
    rec = MIXED_CHEMISTRY.audit_block(MIXED_CHEMISTRY.genesis(f, Fraction(1, 10)))
    raw = bytearray()
    previous = f.forces()
    for t, e in enumerate(rec.energies):
        work = 0
        if t:
            f = f.step()
            current = f.forces()
            work = 1024 * run.BASE * (current.potential - previous.potential)
            work += sum(
                2 * run.FAC[z] * b.dot(p, run.add(j, k))
                for z, p, j, k in zip(sp, f.p, previous.kick, current.kick, strict=True)
            )
            previous = current
        raw.extend(e.to_bytes(16, "little", signed=True))
        raw.extend(work.to_bytes(16, "little", signed=True))
    gas, defect, peak = run.audit(bytes(raw), start, heat, 0, origin)
    assert gas + heat + defect == origin and peak == max(abs(e - start) for e in rec.energies)
    with pytest.raises(ArithmeticError, match="joint"):
        run.audit(bytes(raw), start, heat + 1, 0, origin)
    with pytest.raises(ArithmeticError, match="short"):
        run.audit(bytes(raw[:-32]), start, heat, 0, origin)
    for i in (0, 3 * 32, 4 * 32 + 16):
        bad = bytearray(raw)
        bad[i] ^= 1
        with pytest.raises(ArithmeticError, match="work"):
            run.audit(bytes(bad), start, heat, 0, origin)


def test_published_audit_and_replay() -> None:
    first, second = table("replay")
    assert first["run"] == "first" and second["run"] == "replay"
    assert first["identical"] == "1"
    assert {k: v for k, v in first.items() if k != "run"} == {k: v for k, v in second.items() if k != "run"}
    assert int(first["den"]) == run.DEN
    assert first["registration"] == run.REG
    data = Path(f"{PREFIX}audit.tsv").read_bytes().replace(b"\r\n", b"\n")
    assert sha256(data).hexdigest() == first["audit_sha256"]
    audit = table("audit")
    assert len(audit) == run.POINTS[-1] // run.PERIOD
    for i, row in enumerate(audit, 1):
        assert int(row["tick"]) == i * run.PERIOD
        assert sum(int(row[k]) for k in ("gas", "heat", "defect")) == int(first["energy0"])
        assert abs(int(row["defect"])) <= int(row["peak_abs_segment"])
    peak = max(int(row["peak_abs_segment"]) for row in audit)
    assert peak == int(first["max_residual"])
    assert (10 * peak <= run.DEN) == (first["energy_band"] == "PASS")
    assert first["root"] == audit[-1]["root"]
    assert int(first["blocks"]) == 98304


def test_explorer_and_frozen_gates(tmp_path: Path) -> None:
    data = Path(f"{PREFIX}series.json").read_bytes()
    assert len(data) < 2_000_000
    payload = json.loads(data)
    first = table("replay")[0]
    assert payload["registration_sha256"] == run.REG and payload["root"] == first["root"]
    snaps = payload["snapshots"]
    ticks = list(range(0, run.POINTS[-1] + 1, 4096))
    assert list(run.POINTS) == payload["checkpoints"]
    assert [s["tick"] for s in snaps] == ticks
    path = tmp_path / "census.tsv"
    fields = (*ref.SPECIES, "C", "other_atoms")
    run.write_table(path, [{"tick": s["tick"], **{k: s["counts"][k] for k in fields}} for s in snaps])
    assert sha256(path.read_bytes()).hexdigest() == first["census_sha256"]
    counts = run._census(path, ticks)
    scores = table("scores")
    assert [(int(row["tick"]), row["species"]) for row in scores] == [
        (t, s) for t in run.POINTS for s in ("H2O", "OH", "CO2", "NO")
    ]
    # Recompute the reference from the same counts independently of the stored series.
    means = ref.integrate(run.INITIAL, run.SIDE, [0, *run.POINTS])
    for row in scores:
        t, s = int(row["tick"]), row["species"]
        mu = means[t][s]
        assert float(row["expected"]) == pytest.approx(mu, abs=1e-10)
        assert snaps[t // 4096]["expected"][s] == float(row["expected"])
        lo, hi = ref.band(mu)
        assert (lo, hi) == pytest.approx((float(row["lo"]), float(row["hi"])), abs=1e-10)
        assert int(row["observed"]) == counts[t][s]
        assert row["status"] == ("PASS" if lo <= counts[t][s] <= hi else "FAIL")
    with pytest.raises(ArithmeticError, match="incomplete"):
        run._census(path, ticks[:-1])


def test_rm36e_cut_and_graph_reentry(tmp_path: Path) -> None:
    step = run.qct.DT
    lag = int(200 / step) + 1
    assert lag == 20117
    assert not run.settled(200) and not run.settled((lag - 1) * step) and run.settled(lag * step)
    with pytest.raises(ArithmeticError, match="age"):
        run.settled(float("nan"))
    frame = run.prepare(draw=0)
    c = frame.species.index(3)
    a, b1, b2 = [i for i, z in enumerate(frame.species) if z == 1][:3]
    first = ((a, c), (b1, c))
    second = ((a, c), (b2, c))
    early, mid, end = run.POINTS
    # Lost and reformed immediately before the age boundary. An O changes exactly at the last vote.
    changes = [(0, ()), (1, first), (early - lag, ()), (early - lag + 1, first), (end, second)]
    (tmp_path / "links.jsonl").write_bytes(b"".join(run.canonical(row) + b"\n" for row in changes))
    counts = {
        t: run.census(frame, b.Evaluation(0, frame.p, edges))
        for t, edges in [(early, first), (mid, first), (end, second)]
    }
    live: list[dict[str, object]] = []
    run.retention(tmp_path, 25, 0, counts, live)
    assert [r["spell_start"] for r in live] == [early - lag + 1, early - lag + 1, end]
    assert [run.settled(float(str(r["continuous_fs"]))) for r in live] == [False, True, False]
    assert live[-1]["O2"] == b2


def test_rm36e_pins_and_address_rules() -> None:
    run.freeze_e()
    for d, screened in ((-1, False), (8, False), (4, True), (True, False)):
        with pytest.raises(ArithmeticError):
            run.prepare(draw=d, screened=screened)


def rm36e_table(name: str, stem: str = run.STEM_E) -> list[dict[str, str]]:
    with (run.ROOT / "runs" / (stem + name + ".tsv")).open(encoding="utf8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def test_rm36e_receipts_and_repeated_genesis() -> None:
    old = {(r["law"], r["draw"]): r for r in rm36e_table("receipts", run.STEM_C)}
    receipts = rm36e_table("receipts")
    audit = rm36e_table("audit")
    assert len(receipts) == 12 and len(audit) == 4 * 384
    assert {(r["law"], int(r["draw"])) for r in receipts} == {
        (law, d) for law, end in (("24", 4), ("25", 8)) for d in range(end)
    }
    for r in receipts:
        d = int(r["draw"])
        assert [int(r[k]) for k in ("placement", "bath", "preparation")] == [363231 + 1000 * d + x for x in range(3)]
        assert int(r["tick"]) == 786432 and int(r["blocks"]) == 98304
        assert 10 * int(r["max_residual"]) <= int(r["den"]) == run.DEN
        if d < 4:
            prior = old.pop((r["law"], r["draw"]))
            keys = [k for k in r if k.endswith("_sha256")] + ["initial_root", "frame_root", "root"]
            assert len(keys) == 8 and all(r[k] == prior[k] for k in keys)
            assert r["registration"] == run.BOX_PIN and r["replay"] == "pinned"
            continue
        assert r["registration"] == run.PIN_E and r["arm"] == "held25"
        frame = run.prepare(draw=d)
        bath = run.heat_bath.SpeciesRadialLaw(frame.seed - 1, run.PERIOD, run.TEMP, run.TEMP)
        assert run.contact(frame, frame.forces(), bath)[0].root() == r["initial_root"]
        if d == 4:
            assert r["replay"] == "identical"
        segments = [z for z in audit if z["draw"] == r["draw"]]
        assert [int(z["tick"]) for z in segments] == list(range(2048, 786433, 2048))
        assert max(int(z["peak_abs_segment"]) for z in segments) == int(r["max_residual"])
        assert all(sum(int(z[k]) for k in ("gas", "heat", "defect")) == int(r["energy0"]) for z in segments)
        assert segments[-1]["root"] == r["root"]
        raw = "\t".join(list(segments[0])[2:]) + "\n"
        raw += "".join("\t".join(list(z.values())[2:]) + "\n" for z in segments)
        assert sha256(raw.encode()).hexdigest() == r["audit_sha256"]
    assert not old


def test_rm36e_votes_and_reference() -> None:
    means = rm36e_table("means")
    gates = rm36e_table("gates")
    live = rm36e_table("identities")
    votes = rm36e_table("votes")
    history = rm36e_table("history")
    assert len(votes) == len(gates) == len(means) == 36
    assert len(history) == 12 and all(int(r["checked"]) == 193 for r in history)
    assert {(r["arm"], int(r["tick"]), r["species"]) for r in gates} == {
        (a, t, s) for a in ("replay24", "replay25", "held25") for t in run.POINTS for s in ("CO2", "OH", "NO", "H2O")
    }
    assert len(live) == len({tuple(z[k] for k in ("law", "draw", "tick", "C", "O1", "O2")) for z in live})
    assert len(live) == sum(int(r["CO2"]) for r in votes)
    for r in votes:
        triples = [z for z in live if all(r[k] == z[k] for k in ("law", "draw", "tick"))]
        assert int(r["CO2"]) == len(triples) == int(r["settled"]) + int(r["transient"])
        for z in triples:
            lag = int(z["tick"]) - int(z["spell_start"])
            assert int(z["O1"]) < int(z["O2"]) and 0 < int(z["first_tick"]) <= int(z["spell_start"])
            assert math.isclose(lag * run.qct.DT, float(z["continuous_fs"]), abs_tol=1e-12)
            assert int(z["settled"]) == int(lag >= 20117)
        assert int(r["settled"]) == sum(int(z["settled"]) for z in triples)
    net = ref.rm36e_rates(run.box_rates(), run.INITIAL, run.SIDE)
    y, flow = ref.solve(run.INITIAL, 18, [0, *run.POINTS], net)
    for r in means:
        assert math.isclose(float(r["mean"]), y[int(r["tick"])][r["species"]], abs_tol=1e-11, rel_tol=1e-12)
        assert float(r["error"]) <= 1e-6 and float(r["closure_error"]) <= 1e-9
    for i, (rate, r) in enumerate(zip(net, rm36e_table("rates"), strict=True)):
        assert rate.source == r["source"] and math.isclose(rate.k, float(r["k"]), rel_tol=1e-13)
        for t in run.POINTS:
            assert math.isclose(4 * flow[t][i], float(r[f"extent4_{t}"]), rel_tol=1e-11, abs_tol=1e-13)
    for r in gates:
        samples = [z for z in votes if z["arm"] == r["arm"] and z["tick"] == r["tick"]]
        assert [int(z["draw"]) for z in samples] == list(range(4, 8) if r["arm"] == "held25" else range(4))
        t, s = int(r["tick"]), r["species"]
        raw = sum(int(z[s]) for z in samples)
        observed = sum(int(z["settled" if s == "CO2" else s]) for z in samples)
        assert (raw, observed) == (int(r["raw"]), int(r["observed"]))
        assert math.isclose(4 * y[t][s], float(r["expected"]), rel_tol=1e-11)
        for tag, count, prefix in (
            ("old_raw", raw, "old_"),
            ("old_residence", observed, "old_"),
            ("new_raw", raw, ""),
            ("status", observed, ""),
        ):
            lo, hi = ref.band(float(r[prefix + "expected"]))
            assert math.isclose(lo, float(r[prefix + "lo"])) and math.isclose(hi, float(r[prefix + "hi"]))
            assert r[tag] == ("PASS" if lo <= count <= hi else "FAIL")


def test_rm36e_pair_clock() -> None:
    frame = run.prepare(draw=0)
    n, o = frame.species.index(2), frame.species.index(1)
    first, mid, last = run.POINTS
    a = run.paths.adjacency(len(frame.species), ())
    z = run.paths.adjacency(len(frame.species), ((o, n),))
    graph = run.paths.Trace(frame.species, [0, first, first + 3, last], [a, z, a, z])
    net = (ref.Rate("test", "N+O", ("N", "O"), ("NO",), 1e-12),)
    history = run.pair_phases(graph, frame, net)
    assert history[first] == [32 * 103 * first]
    for point in (mid, last):
        assert history[point] == [32 * 103 * (point - 3) + 31 * 102 * 3]


def test_rm36e_pair_sums() -> None:
    data = rm36e_table("exposure")
    net = ref.rm36e_rates(run.box_rates(), run.INITIAL, run.SIDE)
    assert len(data) == 3 * 3 * 17
    prior = {(z["tick"], z["route"]): int(z["pair_phases"]) for z in rm36e_table("exposure", run.STEM_D)}
    for z in data:
        term = net[int(z["term"]) - 1]
        assert "+".join(term.reactants) == z["reactants"]
        count = sum(int(z[f"box{i}"]) for i in range(4))
        assert count == int(z["pair_phases"])
        expected = term.k * count * run.qct.DT * 1e-15 / (18e-8)**3
        assert math.isclose(expected, float(z["conditioned"]), rel_tol=1e-12)
        key = z["tick"], "CO+O(+M)" if z["reactants"] == "CO+O" else z["reactants"]
        if z["arm"] == "replay25" and key in prior:
            assert prior.pop(key) == count
    assert not prior
