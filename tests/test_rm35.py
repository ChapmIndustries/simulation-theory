"""RM-35. Test the choice, exact contacts, replay and all decision branches."""

from __future__ import annotations

import hashlib
import math
from dataclasses import replace
from fractions import Fraction
from pathlib import Path
from random import Random

import pytest

from experiments import thermal_no as r
from simtheory import qct
from simtheory.contracts import heat_bath as bath
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import nitrogen as air
from simtheory.contracts.reactive_md import zeldovich_surfaces as z

BASE = Path("runs") / r.HA_NAME


def test_plan_and_rate_inputs() -> None:
    refs, forecast, chosen = r.ha_plan()
    assert len(refs) == 16
    assert [d["T"] for d in forecast if d["eligible"]] == [4500, 5000, 5500, 6000]
    assert (chosen["T"], chosen["L"]) == (4500, 2719744)
    assert chosen["late_total"] == pytest.approx(280.24260070529)
    assert forecast[3]["cap_events"] == pytest.approx(180.49675989185)
    assert chosen["CPU_s"] < 12000
    for d in forecast:
        assert d["L"] % 8192 == 0 and d["L"] <= d["cap_L"]
        assert d["cap_L"] * 16 * d["seconds_per_trial"] <= 12000
        assert (d["cap_L"] + 8192) * 16 * d["seconds_per_trial"] > 12000
    for t in r.TEMPS:
        for source in ("JANAF", "model"):
            first, second, *coef = r.fe_constants(t, source)
            ha = r.fe_constants(t, source, rm35=True)
            assert ha[:2] == pytest.approx((first, second))
            assert ha[2:] == pytest.approx([x * (64/14)**3 for x in coef])


@pytest.mark.parametrize("t", r.HA_G)
def test_conditioned_moments_by_consecutive_ratios(t: int) -> None:
    for source in ("JANAF", "model"):
        row = r.ha_ref(t, source)
        for prefix in ("", "cell_"):
            n, o, y, w, x = (row[prefix+s] for s in r.GA_SPECIES)
            assert n + 2*y + x == pytest.approx(32)
            assert o + 2*w + x == pytest.approx(9)
        assert n+o == pytest.approx(1)
        weights = [1.0]
        for x0 in range(9):
            ratio = row["K6"] * ((32-x0)//2) if x0 % 2 == 0 else row["K7"] * ((9-x0)//2)
            weights.append(weights[-1] * ratio / (x0+1))
        assert sum(i*w0 for i, w0 in enumerate(weights)) / sum(weights) == pytest.approx(x)
    if t == 4500:
        assert r.ha_ref(t, "JANAF")["NO"] == pytest.approx(2.6525909655930)
        assert r.ha_ref(t, "model")["NO"] == pytest.approx(2.7056423279367)


def test_assignment_and_two_exchanges() -> None:
    cell = r._HACell(0, 4500)
    assert cell.sp.count(air.N) == 32 and cell.sp.count(b.O) == 9
    assert r.ha_order(cell.sp, cell.atom, cell.slots[16])[0] == 0
    for c, slot, choice in ((6, 0, 2), (7, 16, 1), (-7, 16, 1), (-6, 0, 1)):
        case, ids = r.ha_order(cell.sp, cell.atom, cell.slots[slot])
        assert c == case
        cell.exchange(c, slot, ids, choice)
        cell.check()
    assert cell.x == cell.binding == 0
    cell.slots[1] = cell.slots[2]
    with pytest.raises(ArithmeticError, match="IDs"):
        cell.check()
    with pytest.raises(ValueError):
        r.ha_partner(-7, (0, 1, 2), 2)
    with pytest.raises(ValueError):
        r.ha_partner(7, (1, 1, 2), 1)
    with pytest.raises(ValueError):
        r.ha_counts(10)


@pytest.mark.parametrize("c", r.HA_CASES)
def test_marks_and_contact(c: int, monkeypatch: pytest.MonkeyPatch) -> None:
    sp = (qct.AIR_SPECIES if c > 0 else qct.REVERSE_AIR)[abs(c)]
    for t in (2500, 3000):
        assert r.ha_active(t)[c] == sum(z.probabilities(sp, t)[i] for i in ((3,) if abs(c) == 6 else (2, 4)))
    seen: set[int] = set()
    for j in range(1, 49):
        nonce, sheet = r.ha_sheet(sp, 15, j)
        seen.add(sheet)
        assert z.draw(sp, 0, nonce) == sheet
        assert all(z.draw(sp, 0, i) in (0, 6) for i in range(256*((15 << 36)+j), nonce))
    assert seen == ({2, 4} if abs(c) == 7 else {3})
    with pytest.raises(ValueError):
        r.ha_sheet(sp, 1, 0)
    monkeypatch.setattr(r, "ha_sampler", lambda: None)
    rule = bath.SpeciesRadialLaw(35, 16)
    for tick in (16, 1024, 123456):
        ids = (4, 2, 0)
        u = r.ha_draw(rule, 4500, tick, ids, sp)
        ms = tuple(air.MASS[k] for k in sp)
        assert u == tuple(rule.synced_mass(tick, i, m, 4500, (3, -4, 8)) for i, m in zip(ids, ms, strict=True))
        v = r.ha_com(u, ms)
        assert [sum(w) for w in zip(*v, strict=True)] == [0, 0, 0]
        delta = [Fraction(x, ms[0])-Fraction(y+z0, sum(ms[1:])) for x, y, z0 in zip(*u, strict=True)]
        vel = r.ha_speed(u, ms)
        assert vel**2 <= sum(a*a for a in delta) < (vel+1)**2
    with pytest.raises(ValueError):
        r.ha_draw(rule, 4500, 17, (1, 2, 3), sp)
    with pytest.raises(ArithmeticError):
        r.ha_speed(((2**60, 0, 0), b.ZERO, b.ZERO), ms)


def test_contact_ledger_and_mutations(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(r, "ha_sampler", lambda: None)
    cell = r._HACell(8, 4500)
    stats = dict.fromkeys(r.HA_SUMS, 0)
    for k, slot in enumerate((12, 0, 1, 12), 1):
        c, ids = r.ha_order(cell.sp, cell.atom, cell.slots[slot])
        sp = tuple(cell.sp[i] for i in ids)
        v = cell.refresh(ids, sp, k, stats)
        assert tuple(cell.u[i] for i in ids) == v
        assert stats["samples_O"] + stats["samples_N"] == stats["contacts"]
        if k == 1:
            cell.exchange(c, slot, ids, 1)
        cell.check()
    assert stats["contacts"] == 25
    cell.heat += 1
    with pytest.raises(ArithmeticError, match="heat"):
        cell.check()
    cell.heat -= 1
    cell.recoil[1] -= 1
    with pytest.raises(ArithmeticError, match="recoil"):
        cell.check()


def test_launch_singleton_and_filter() -> None:
    g = Random(35)
    for c in r.HA_CASES:
        sp = (qct.AIR_SPECIES if c > 0 else qct.REVERSE_AIR)[abs(c)]
        nonce, sheet = r.ha_sheet(sp, 0, 1)
        p = 1 << 43
        u = ((p, 7, 16), (-p//2, -7, -8), (-p//2, 0, -8))
        f = r.ha_launch(c, sp, u, 4500, nonce, g)
        assert f is not None and f.sheet == sheet and f.momentum() == b.ZERO
        assert b.plus(f.p, f.forces().kick) == u
        assert f.step().undo() == f
        assert f.flip().step().flip().step() == replace(f, tick=2)
        if c in (6, -7):
            low = r.ha_launch(c, sp, ((1, 0, 0), (-1, 0, 0), b.ZERO), 4500, nonce, Random(715))
            assert low is None


def test_inflight_contact_and_stagger() -> None:
    rule = bath.SpeciesRadialLaw(123, 1024)
    sp = qct.AIR_SPECIES[7]
    nonce, sheet = r.ha_sheet(sp, 0, 300)
    p = 1 << 41
    frame = r.ha_launch(7, sp, ((p, 0, 0), (-p, 2, 2), (0, -2, -2)), 4500, nonce, Random(2))
    assert frame is not None
    ids = (13, 2, 17)
    with pytest.raises(ValueError):
        r.ha_refresh_flight(frame, ids, 123)
    f = replace(frame, tick=1024)
    child, heat, recoil = r.ha_refresh_flight(f, ids, 123)
    assert child.x == f.x and child.sheet == sheet
    assert f.energy() - child.energy() == Fraction(heat, air.DEN)
    assert b.plus((child.momentum(),), (recoil,)) == (f.momentum(),)
    assert b.plus(child.p, child.forces().kick) == tuple(
        rule.synced_mass(1024, i, air.MASS[e], 4500, b.ZERO) for i, e in zip(ids, sp, strict=True))


def test_scores_and_missing_data() -> None:
    reps: list[r.Record] = []
    for i in range(16):
        reps.append(dict(rep=i, NO=2 + i%2, trials=8, **{"rxn6": 2, "rxn-6": 2, "rxn7": 1, "rxn-7": 1}))
    totals: r.Record = dict(trials=128)
    for s in r.GA_SPECIES:
        totals["samples_"+s], totals["T_"+s] = 1000, 4500

    def score() -> str:
        for k in ("rxn6", "rxn-6", "rxn7", "rxn-7"):
            totals[k] = sum(d[k] for d in reps)
        totals["NO"] = sum(d["NO"] for d in reps)/16
        return str(r.ha_score(4500, reps, totals)["result"])

    assert score() == "PASS"
    totals["T_N"] = 4635
    assert score() == "PASS"
    totals["T_N"] = 4636
    assert score() == "FAIL"
    totals["T_N"] = math.nan
    assert score() == "INCONCLUSIVE"
    totals["T_N"], totals["samples_NO"] = 4500, 999
    assert score() == "INCONCLUSIVE"
    totals["samples_NO"] = 1000
    for i, d in enumerate(reps):
        d["NO"] = 1 if i < 8 else 3
    assert score() == "FAIL"
    for d in reps:
        d["NO"] = 7
    assert score() == "FAIL"
    for d in reps:
        d["NO"] = 2
        d["rxn-7"] = 0
    assert score() == "INCONCLUSIVE"
    for d in reps:
        d["rxn7"] = 2
    assert score() == "FAIL"
    with pytest.raises(ArithmeticError):
        r.ha_score(4500, reps[:-1], totals)


def test_archive_native_free() -> None:
    def table(name: str) -> list[r.Record]:
        return r.eb_read(Path(f"{BASE}_{name}.tsv"))
    refs, plan, chosen = r.ha_plan()
    t, length = chosen["T"], chosen["L"]
    for name, expected in (("plan", plan), ("equilibrium", refs)):
        actual = table(name)
        assert len(actual) == len(expected)
        for got, want in zip(actual, expected, strict=True):
            for k, v in want.items():
                if isinstance(v, float):
                    assert float(got[k]) == pytest.approx(v, rel=1e-11, abs=0)
                else:
                    assert got[k] == str(v)
    rows = [r.ha_parse(v) for v in table("bins")]
    events = [r.ha_parse(v) for v in table("events")]
    assert len(rows) == 128 and {x["rep"] for x in events} <= set(range(16))
    replicas: list[r.Record] = []
    for i, audit in enumerate(table("audit")):
        bins = [d for d in rows if d["rep"] == i]
        ev = [e for e in events if e["rep"] == i]
        assert int(audit["events"]) == len(ev) and bins[-1]["chain"] == audit["chain"]
        raw = "\n".join(["\t".join(bins[0]), *("\t".join(map(str, row.values())) for row in bins)])+"\n"
        assert hashlib.sha256(raw.encode()).hexdigest() == audit["bins"]
        r.ha_replay(bins, ev, length, sparse=True)
        replicas.append(dict(rep=i, **r.ha_window(bins[6:])))
        if ev:
            with pytest.raises(ArithmeticError, match="mark"):
                r.ha_replay(bins, [dict(ev[0], sheet=0), *ev[1:]], length, sparse=True)
            with pytest.raises(ArithmeticError):
                r.ha_replay(bins, ev[1:], length, sparse=True)
        with pytest.raises(ArithmeticError):
            r.ha_replay([dict(bins[0], at0=bins[0]["at0"]+1), *bins[1:]], ev, length, sparse=True)
    score = r.ha_score(t, replicas, r.ha_window([v for v in rows if v["eighth"] >= 7]))
    for k, v in score.items():
        stored = table("scores")[0][k]
        if isinstance(v, float):
            assert float(stored) == pytest.approx(v, rel=1e-12)
        else:
            assert stored == str(v)


def test_archived_paired_endpoints() -> None:
    first: dict[tuple[int, int], r.Record] = {}
    for ev in r.eb_read(Path(f"{BASE}_events.tsv")):
        if int(ev["rep"]) == 0:
            first.setdefault((int(ev["case"]), int(ev["sheet"])), ev)
    contacts = r.eb_read(Path(f"{BASE}_contacts.tsv"))
    assert len(contacts) == len(first) == 6
    for row in contacts:
        ev = first.pop((int(row["case"]), int(row["sheet"])))
        assert all(row[k] == ev[k] for k in ("trial", "ticks", "pair", "launch"))
        assert int(row["seed"]) == 351000000 + int(ev["trial"])
        assert int(row["contacts"]) == (int(ev["ticks"])-1)//1024
        assert 0 <= 100*int(row["max_defect"]) <= air.DEN
        assert int(ev["contact"]) > 1024
        assert int(row["sq12"]) < (2*b.Q)**2 < min(int(row["sq01"]), int(row["sq02"]))
        assert row["same"] == "False"
    assert not first


@pytest.mark.skipif(not Path("experiments/_air_draw.so").is_file(), reason="optional air_draw.cpp")
def test_sparse_native_parity() -> None:
    rule = bath.SpeciesRadialLaw(350450007, 16)
    for c in r.HA_CASES:
        sp = (qct.AIR_SPECIES if c > 0 else qct.REVERSE_AIR)[abs(c)]
        for i in range(1, 64):
            args = (rule, 4500, 128*i+16, (40, 23, 13), sp)
            assert r.ha_draw(*args) == r.ha_draw(*args, fast=False)
