"""Tests for registered RM-14 statistics and joining observations to spells."""

from __future__ import annotations

import hashlib
from io import BytesIO
from pathlib import Path

import pytest
from experiments import reactive_md_rm14 as run
from experiments import rm14_analysis as a
from simtheory.contracts import reactive_bend as b
from simtheory.ho2_episodes import Change, Spell, spells

A = (0, 1, 2)
G = ((0, 1), (1, 2))
OO = ((1, 2),)
SP = (b.H, b.O, b.O)
LOSS = Change("HO2->H+O2", "dissociation", (), (), (), ())
BIRTH = Change("H+O2->HO2", "association", (), (), (), ())


def test_endpoint_censoring_and_boundaries() -> None:
    t = 8192
    items = [
        Spell(A, 0, 4097, None, LOSS),
        Spell(A, 4098, 4224, BIRTH, LOSS),
        Spell(A, t - 2047, t + 1, BIRTH, None),
        Spell((3, 4, 5), t - 2046, t + 1, BIRTH, None),
    ]
    d = a.endpoints(items, t)
    assert d["elig"] == 2 and d["clipped"] == 2048 + 126 and d["reached"] == 1
    assert d["late"] == 126 + 2048 + 2047 and d["initial"] == 0 and d["long"] == 2048
    assert d["sample"] == 32 and d["censored"] == 2
    hist = [[int(v) for v in r.split("\t")] for r in a.histogram(items, 256, 1).splitlines()]
    assert [sum(r[i] for r in hist) for i in range(4, 8)] == [1, 2, 1, 0]
    assert next(r[4:] for r in hist if r[2] == 1025) == [0, 2, 0, 0]


def test_contact_redraw_and_recrossing() -> None:
    q = b.Q
    x = ((23 * q, 24 * q - q // 4, 0), b.ZERO, (0, 13 * q // 10, 0))
    s = b.State(24 * q, SP, x, (b.ZERO,) * 3)
    # Deliberately alternate the supplied graph to test the graph/packet join.
    graphs = [OO, G, G, OO, G]
    items = spells(SP, enumerate(graphs), 4)
    hist = a.Tracker(items, 4, 2, 7)
    out = BytesIO()
    for t, graph in enumerate(graphs):
        f = b.State(s.box, s.species, x, s.p, t)
        new = b.State(s.box, s.species, x, ((1000000, 0, 0), b.ZERO, b.ZERO), t) if t == 2 else None
        hist.take(f, new, graph, out)
    assert [r.n for r in hist.records] == [2, 1]
    assert [r.hits for r in hist.records] == [1, 0]
    assert hist.records[0].delta > 0 and len(hist.hits) == 1
    assert hist.stats["direct"] == 2 and hist.stats["hit_unique"] == 1
    assert hist.stats["hit_side"] + hist.stats["hit_end"] == 2
    assert len(out.getvalue().splitlines()) == 4
    assert hist.measure.hexdigest() == hashlib.sha256(out.getvalue()).hexdigest()
    assert a.endpoints(items, 4)["returns"] == [1, 1, 1]


def test_paired_exact_scoring() -> None:
    data: list[a.Row] = []
    for p, s in a.CELLS:
        n = [11, 10, 10][run.PERIODS.index(p)]
        data.append(
            dict(P=p, seed=s, T=8192, late=n * 4096, clipped=n, elig=1, losses={"HO2->H+O2": 1}, audit={"genesis": s})
        )
    assert a.forecast(data)["overall"]
    data[0]["clipped"] -= 1
    data[0]["late"] -= 1
    data[0]["losses"]["different"] = 9
    assert [a.forecast(data)[k] for k in ("A", "B", "C")] == [False] * 3
    data[0]["elig"] = 0
    assert a.forecast(data)["B"] is None
    data[0]["audit"]["genesis"] = 5
    with pytest.raises(ValueError, match="unpaired"):
        a.forecast(data)


def test_corruption(tmp_path: Path) -> None:
    x = (b.ZERO,) * 384
    buf = BytesIO()
    tape = run.Movie(buf, BytesIO())
    for t in (0, 1, 2, -2, 3):
        tape.put(t, x, x, ())
    gas = b.State(24 * b.Q, (0,) * 384, x, x)
    (tmp_path / "frames").write_bytes(buf.getvalue())
    digest = tape.fhash.hexdigest()
    assert [p is not None for _, p in a.packets(tmp_path, 3, 2, gas, digest)] == [False, False, True, False]
    with pytest.raises(ValueError, match="digest"):
        list(a.packets(tmp_path, 3, 2, gas, "0" * 64))
    with pytest.raises(ValueError, match="order"):
        list(a.packets(tmp_path, 3, 1, gas, digest))
