"""Native-free verification of RM-38b thermodynamics, paths and decisions."""

from __future__ import annotations

import hashlib
import math
from fractions import Fraction
from pathlib import Path

import pytest

from experiments import thermal_no as m
from simtheory import qct

PLAN = m.JB_PLAN


def table(name: str) -> list[m.Record]:
    return m.eb_read(Path(f"runs/{PLAN.name}_{name}.tsv"))


def compare(got: list[m.Record], expected: list[m.Record]) -> None:
    for row, ref in zip(got, expected, strict=True):
        assert row.keys() == ref.keys()
        for k, v in ref.items():
            if isinstance(v, float):
                assert math.isclose(float(row[k]), v, rel_tol=1e-10, abs_tol=1e-12)
            else:
                assert row[k] == ("" if v is None else str(v))


def test_domains_and_pins() -> None:
    m.jb_pins()
    assert hashlib.sha256(Path(f"runs/{PLAN.name}_RATE_PLAN.md").read_bytes()).hexdigest() == m.JB_RATE_PIN
    keys: set[int] = set()
    blocks: set[int] = set()
    for plan in (m.IA_PLAN, PLAN):
        for t, length in plan.lengths.items():
            for rep in range(16):
                for j in range(plan.children(t, 0)+1):
                    key = plan.seed(t, rep)*plan.stride+j
                    assert key not in keys
                    keys.add(key)
                    for trial in (1, length):
                        nonce, sheet = m.ia_sheet(m.air.ONN, t, rep, j, trial, plan)
                        assert 0 <= nonce < 2**64 and sheet == 3
                        assert (nonce >> 8) % 2**32 == trial
                        if trial == 1:
                            assert nonce >> 40 not in blocks
                            blocks.add(nonce >> 40)
                        else:
                            assert nonce >> 40 in blocks
                        if plan == PLAN:
                            assert key == 16*(381000000+100*t+rep)+j
                            assert nonce >> 40 == 2**23+(16*t+rep)*16+j
    assert blocks.isdisjoint(range(12582912, 12582912+128))
    assert keys.isdisjoint(range(7100000000, 7100000000+128))
    assert PLAN.lengths == {2500: 268435456, 4500: 2719744}
    for x in range(10):
        for t in PLAN.lengths:
            count = PLAN.children(t, x)
            assert count == ({2500: 6, 4500: 2} if x else {2500: 8, 4500: 3})[t]
            assert sum([Fraction(PLAN.mass[t], count)]*count) == PLAN.mass[t]
    for t, j, i in ((3500, 0, 1), (2500, 9, 1), (2500, 1, 0), (4500, 0, 2719745)):
        with pytest.raises(ValueError):
            m.ia_sheet(m.air.ONN, t, 0, j, i, PLAN)


@pytest.mark.parametrize("t", m.JB_TEMPS)
def test_thermodynamics(t: int) -> None:
    rows = m.jb_terms(t)
    assert [row["case"] for row in rows] == [6, 7, 67]
    o = 5+3*math.exp(-227.8/t)+math.exp(-326.6/t)
    no = 2+2*math.exp(-177.1/t)
    for row, e in zip(rows, (4*no/o, o*no/12, no*no/3), strict=True):
        assert math.isclose(row["electronic"], e, rel_tol=1e-12)
        assert math.isclose(row["JANAF"], math.exp(-1000*row["G_kJ_mol"]/(8.31446261815324*t)))
    assert math.isclose(rows[2]["model"], rows[0]["model"]*rows[1]["model"])
    assert math.isclose(rows[2]["JANAF"], math.exp(-2000*{2500: 58.720, 3000: 52.439,
                                                           3500: 46.239, 4500: 34.124}[t]/(8.31446261815324*t)))
    assert rows[0]["ZPE"] > 1 > rows[1]["ZPE"]
    assert math.isclose(rows[2]["inner"], 1, rel_tol=.005)
    for c in m.HA_CASES:
        sp = (qct.AIR_SPECIES if c > 0 else qct.REVERSE_AIR)[abs(c)]
        active = m.ha_active(t)[c]
        prob = m.law22.probabilities(sp, 0)
        if abs(c) == 7:
            assert prob[4] == 2*prob[2]
        else:
            assert set(prob) == {3, 0}
        if t in (2500, 3000):
            weights = m.law22.probabilities(sp, t)
            assert active == sum(weights.get(s, 0) for s in (2, 3, 4))
    for source in ("model", "JANAF"):
        stat = m.jb_cell(t, source)
        for field in ("K_finite", "K_one"):
            assert math.isclose(stat[field], stat["Knet"], rel_tol=1e-10)
        if t == 2500:
            assert stat["one_radical"] < .5*stat["continuous"]
            assert abs(stat["restriction"]) < 1e-6
    compare([r for r in table("thermo") if int(r["T"]) == t], rows)


def test_transient_post_trial_clock() -> None:
    p = {6: Fraction(1, 4), 7: Fraction(1, 3), -6: Fraction(1, 5), -7: Fraction(1, 8)}
    for length in (4, 12, 28):
        predicted = m.jb_transient(p, length)
        for start, value in zip((0, 8), predicted, strict=True):
            state = [Fraction(int(x == start)) for x in range(10)]
            total = Fraction()
            for tick in range(1, length+1):
                old = state.copy()
                for x, w in enumerate(old):
                    n, o, nn, oo, _ = m.ha_counts(x)
                    for c, pairs in zip(m.HA_CASES, (o*nn, n*oo, n*x, o*x), strict=True):
                        if pairs:
                            flow = w*p[c]*pairs/20
                            state[x] -= flow
                            state[x+(1 if c > 0 else -1)] += flow
                if tick > 3*length//4:
                    total += sum(i*w for i, w in enumerate(state))
            assert math.isclose(value, float(total*4/length), rel_tol=1e-13)
    with pytest.raises(ValueError):
        m.jb_transient(p, 7)


def test_master_boundaries_and_missing_direction() -> None:
    ok = dict(information=True, local="PASS", NO=6)
    for value, status in ((4, "PASS"), (9, "PASS"), (3.9999, "FAIL"), (9.0001, "FAIL"),
                          (None, "INCONCLUSIVE"), (math.nan, "INCONCLUSIVE")):
        assert m.jb_gate(ok, value)["with_master"] == status
    assert m.jb_gate(dict(ok, NO=0), 1)["with_master"] == "FAIL"
    assert m.jb_gate(dict(ok, local="FAIL"), 6)["with_master"] == "FAIL"
    assert m.jb_gate(dict(ok, information=False), 6)["with_master"] == "INCONCLUSIVE"
    training: list[m.Record] = [dict(T=2500, branch=0, eighth=i, rep=j, **dict.fromkeys(m.HA_SUMS, 0))
                                for i in range(1, 7) for j in range(16)]
    for row in training:
        for c in m.HA_CASES:
            row[f"try{c}"], row[f"rxn{c}"] = 10, int(c != -6)
    pred, rates = m.ia_predict(2500, training)
    assert math.isnan(pred["NO"]) and rates[2]["probability"] == "0"
    assert not m.jb_gate(ok, pred["NO"])["information"]


def test_prefix_effect() -> None:
    data = [m.ha_parse(r) for r in m.eb_read(Path(f"runs/{m.IA_NAME}_bins.tsv"))]
    rows = m.jb_windows(3500, data)
    compare([r for r in table("windows") if int(r["T"]) == 3500], rows)
    prefix = next(r for r in rows if r["first"] == 1 and r["last"] == 6)
    assert math.isclose(prefix["K6"], (61/75150250)/(81/13101), rel_tol=1e-12)
    assert math.isclose(prefix["K7"], (108/17973)/(128/10581265), rel_tol=1e-12)
    assert math.isclose(prefix["over_JANAF"], 1.5648808301171648, rel_tol=1e-12)
    assert math.isclose(prefix["stationary_NO"], 1.7653598968390256, rel_tol=1e-12)


def test_archive() -> None:
    series = [m.ha_parse(r) for r in table("bins")]
    products = [m.ha_parse(r) for r in table("events")]
    audits = table("audit")
    assert [(int(d["T"]), int(d["rep"])) for d in audits] == [(t, i) for i in range(16) for t in PLAN.lengths]
    assert len(products) == sum(row["fate1"] for row in series)
    for audit in audits:
        t, rep = int(audit["T"]), int(audit["rep"])
        rows = [r for r in series if (r["T"], r["rep"]) == (t, rep)]
        events = [r for r in products if (r["T"], r["rep"]) == (t, rep)]
        wire = "\n".join(["\t".join(rows[0]), *("\t".join(map(str, r.values())) for r in rows)])+"\n"
        assert hashlib.sha256(wire.encode()).hexdigest() == audit["bins"]
        assert hashlib.sha256(m.h.canonical([r["chain"] for r in rows])).hexdigest() == audit["chain"]
        assert PLAN.seed(t, rep) == int(audit["seed"])
        assert rows[5]["end_NO"] == int(audit["split"])
        assert int(audit["m"]) == PLAN.children(t, rows[5]["end_NO"])
        m.ia_replay(rows, events, sparse=True, plan=PLAN)
        with pytest.raises(ArithmeticError, match="weight"):
            m.ia_replay([*rows[:-1], dict(rows[-1], num=99)], events, sparse=True, plan=PLAN)
        if events:
            with pytest.raises(ArithmeticError, match="mark"):
                m.ia_replay(rows, [dict(events[0], nonce=0), *events[1:]], sparse=True, plan=PLAN)
    computed = m.ia_tables(series, PLAN)
    for name, rows in computed.items():
        compare(table(name), rows)
    missing = [dict(r, rxn6=0) if r["T"] == 2500 and r["branch"] == 0 else r for r in series]
    assert m.ia_tables(missing, PLAN)["scores"][0]["verdict"] == "INCONCLUSIVE"
    with pytest.raises(ArithmeticError, match="training census"):
        m.ia_tables(series[1:], PLAN)


def test_fixed_exposure() -> None:
    blocks: list[m.Record] = []
    for row in table("blocks"):
        blocks.append({k: v if k in ("raw", "sha256") else float(v) if k == "cpu_s" else int(v)
                       for k, v in row.items()})
    rates, comparison = m.jb_rates(blocks)
    compare(table("fixed"), rates)
    compare(table("comparison"), [comparison])
    assert [r["selections"] for r in rates] == [671088640, 2097152, 2097152, 33554432]
    assert [row["key"] for row in blocks] == list(range(7100000000, 7100000128))
    assert len({row["sha256"] for row in blocks}) == 128
    ref = {r["case"]: r["fate1"]/r["selections"] for r in rates}
    assert math.isclose(comparison["Knet"], ref[6]*ref[7]/(ref[-6]*ref[-7]), rel_tol=1e-14)
    assert math.isclose(comparison["Knet_log_SE"], math.hypot(*(r["se"]/r["k"] for r in rates)))
    with pytest.raises(ArithmeticError, match="block census"):
        m.jb_rates(blocks[1:])
    with pytest.raises(ArithmeticError, match="block counts"):
        m.jb_rates([dict(blocks[0], hits3=blocks[0]["hits3"]+1), *blocks[1:]])
