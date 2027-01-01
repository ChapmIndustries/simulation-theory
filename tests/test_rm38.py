"""RM-38. Native-free checks of split mass, scores, training and archived paths."""

from __future__ import annotations

import hashlib
import math
from fractions import Fraction as F
from pathlib import Path

import pytest

from experiments import thermal_no as r
from simtheory import qct


def test_pins_and_addresses() -> None:
    r.ia_pins()
    seen: set[int] = set()
    for t in r.IA_LENGTH:
        for i in range(16):
            for branch in range(5):
                for trial in (1, r.IA_LENGTH[t]):
                    nonce, sheet = r.ia_sheet(qct.AIR_SPECIES[7], t, i, branch, trial)
                    assert nonce >> 8 not in seen and sheet in (2, 4)
                    seen.add(nonce >> 8)
    for rep, branch, trial in ((16, 0, 1), (1, 5, 1), (0, 1, 0), (0, 1, 50331649)):
        with pytest.raises(ValueError):
            r.ia_sheet(qct.AIR_SPECIES[6], 3000, rep, branch, trial)


@pytest.mark.parametrize("t", r.IA_LENGTH)
def test_split_and_terminal_estimator(t: int) -> None:
    rows: list[r.Record] = []
    for parent, x in enumerate((0, 2)):
        m = r.ia_split(t, x)
        assert m == (2 if x else 3 if t == 4500 else 4)
        w = F(r.IA_MASS[t], m)
        assert sum([w]*m) == r.IA_MASS[t]
        for _ in range(m):
            row: r.Record = dict.fromkeys(r.HA_SUMS, 0)
            row.update(rep=parent, num=w.numerator, den=w.denominator, fate1=1, rxn6=1)
            row[f"at{x}"] = 11
            rows.append(row)
    result = r.ia_window(rows)
    assert result["NO"] == 1
    assert result["weighted"] == 2*r.IA_MASS[t]
    assert result["raw"] == (5 if t == 4500 else 6)
    assert result["w2"] == sum(r.ia_weight(row)**2 for row in rows)
    assert result["ess"] < result["raw"]
    assert result["T_N"] is None
    with pytest.raises(ValueError):
        r.ia_window([])


def test_exact_stationarity_and_training_separation() -> None:
    rates = {6: F(3, 5000), -6: F(7, 250), 7: F(1, 6), -7: F(1, 22)}
    pi = r.ia_master(rates)
    assert len(pi) == 10 and sum(pi) == 1 and min(pi) > 0
    # Advance a full uniform-slot kernel with its null diagonal.
    new = list(pi)
    for x, w in enumerate(pi):
        n, o, nn, oo, _ = r.ha_counts(x)
        for c, pairs in zip(r.HA_CASES, (o*nn, n*oo, n*x, o*x), strict=True):
            if pairs:
                change = w*rates[c]*pairs/20
                new[x] -= change
                new[x+1 if c > 0 else x-1] += change
    assert tuple(new) == pi
    row: r.Record = dict(branch=0, eighth=6)
    for c, p in rates.items():
        row[f"try{c}"], row[f"rxn{c}"] = p.denominator, p.numerator
    assert r.ia_fit([row]) == (rates, pi)
    for field, val in (("branch", 2), ("eighth", 7)):
        with pytest.raises(ArithmeticError, match="training leak"):
            r.ia_fit([{**row, field: val}])
    for field in ("try-7", "rxn6"):
        with pytest.raises(ValueError):
            r.ia_fit([{**row, field: 0}])


@pytest.mark.parametrize("t", r.IA_LENGTH)
def test_independent_janaf(t: int) -> None:
    gn, go, gno = {3000: (278.946, 54.327, 52.439), 3500: (244.915, 20.555, 46.239),
                   4500: (176.285, -47.133, 34.124)}[t]
    ref = r.ha_ref(t, "JANAF")
    a = -1000/(8.31446261815324*t)
    assert ref["K6"] == pytest.approx(math.exp(a*(gno+gn-go)), rel=1e-12)
    assert ref["K7"] == pytest.approx(math.exp(a*(gno+go-gn)), rel=1e-12)
    assert ref["K6"]*ref["K7"] == pytest.approx(math.exp(2*a*gno), rel=1e-12)
    p = {6: F(ref["K6"]), 7: F(1), -6: F(1), -7: 1/F(ref["K7"])}
    assert float(sum(i*w for i, w in enumerate(r.ia_master(p)))) == pytest.approx(ref["cell_NO"])


def test_decisions() -> None:
    roots: list[r.Record] = [dict(rep=i, NO=1 if i < 8 else 1.5, exposure=3*r.IA_LENGTH[3000]//4)
                             for i in range(16)]
    late: r.Record = dict(NO=1.25, raw=150, weighted=F(150), rawF6=10, rawR6=10, rawF7=65, rawR7=65,
                          roots6=2, roots7=2, balance6=True, balance7=True, exposure=16*roots[0]["exposure"])
    for name in r.GA_SPECIES:
        late["T_"+name], late["raw_"+name] = 3090, 1000
    assert r.ia_local(3000, roots, late)["local"] == "PASS"
    for key, value, want in (("raw", 149, "INCONCLUSIVE"), ("weighted", F(599, 4), "INCONCLUSIVE"),
                             ("roots7", 1, "INCONCLUSIVE"), ("raw_NO", 999, "INCONCLUSIVE"),
                             ("T_NO", math.nan, "INCONCLUSIVE"), ("rawF6", 9, "INCONCLUSIVE"),
                             ("balance7", False, "FAIL"), ("T_N", 3091, "FAIL")):
        assert r.ia_local(3000, roots, {**late, key: value})["local"] == want
    for a, b in ((0, 0), (1, 1.50001), (2, 2), (0.4, 0.4)):
        new = [dict(row, NO=a if row["rep"] < 8 else b) for row in roots]
        assert r.ia_local(3000, new, dict(late, NO=(a+b)/2))["local"] == "FAIL"
    for value, info, verdict in ((2.41, True, "PASS"), (4.0, True, "FAIL"), (2.4, False, "INCONCLUSIVE")):
        check = r.ia_control(dict(T=4500, NO=value, information=info, pooled_SE=0.1))
        assert check["control"] == verdict
        assert r.ia_verdict("PASS", verdict) == verdict
    assert r.ia_verdict("FAIL", "PASS") == "FAIL"


def test_weighted_poisson_boundary() -> None:
    row: r.Record = dict.fromkeys(r.HA_SUMS, 0)
    row.update(rep=0, num=3, den=4, at0=11, fate1=9, rxn6=9)
    assert r.ia_window([row])["balance6"]
    assert not r.ia_window([dict(row, fate1=10, rxn6=10)])["balance6"]


def table(name: str) -> list[r.Record]:
    return r.eb_read(Path(f"runs/{r.IA_NAME}_{name}.tsv"))


def test_archive() -> None:
    rows = [r.ha_parse(d) for d in table("bins")]
    events = [r.ha_parse(d) for d in table("events")]
    audits = table("audit")
    assert len(audits) == 48
    assert len(events) == sum(d["fate1"] for d in rows)
    for audit in audits:
        t, i = int(audit["T"]), int(audit["rep"])
        bins = [d for d in rows if (d["T"], d["rep"]) == (t, i)]
        ev = [d for d in events if (d["T"], d["rep"]) == (t, i)]
        wire = "\n".join(["\t".join(bins[0]), *("\t".join(map(str, row.values())) for row in bins)])+"\n"
        assert hashlib.sha256(wire.encode()).hexdigest() == audit["bins"]
        assert hashlib.sha256(r.h.canonical([row["chain"] for row in bins])).hexdigest() == audit["chain"]
        assert int(audit["m"]) == r.ia_split(t, bins[5]["end_NO"])
        r.ia_replay(bins, ev, sparse=True)
        with pytest.raises(ArithmeticError, match="weight"):
            r.ia_replay([*bins[:-1], dict(bins[-1], den=9999)], ev, sparse=True)
        if ev:
            with pytest.raises(ArithmeticError, match="mark"):
                r.ia_replay(bins, [dict(ev[0], sheet=0), *ev[1:]], sparse=True)
            with pytest.raises(ArithmeticError):
                r.ia_replay(bins, [dict(ev[0], num=0), *ev[1:]], sparse=True)
    for name, want in r.ia_tables(rows).items():
        for actual, expected in zip(table(name), want, strict=True):
            assert actual.keys() == expected.keys()
            for k, v in expected.items():
                if isinstance(v, float):
                    assert float(actual[k]) == pytest.approx(v, abs=1e-15, rel=1e-11)
                elif v is None:
                    assert actual[k] == ""  # no COM sample in this window
                else:
                    assert actual[k] == str(v)
