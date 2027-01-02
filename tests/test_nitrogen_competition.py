"""Native-free fixtures for RM-36g."""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest

from experiments import nitrogen_competition as nc
from simtheory import mixed_paths as mp
from simtheory.contracts import reactive_bend as b

WAIT = math.ceil(5 / mp.DT)


def test_exposure_components(tmp_path: Path) -> None:
    for tick, expected in ((0, 0), (2, 5), (4, 8)):
        assert math.isclose(nc.integral([3.0, 1.0], 4, tick, [0.0, 8.0]), expected, abs_tol=1e-14)
    sp = nc.src.SP
    n, h, o = (sp.index(k) for k in (2, 0, 1))
    sites = sp.count(2)
    changes = [(0, []), (1, [[h, o]]), (2, [[h, o]]), (3, [[h, o], [o, n]]), (mp.END, [])]
    path = tmp_path / "links.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in changes))
    assert nc.observed(path) == [(0, sites, 0), (1, sites, 1), (3, sites - 1, 0), (mp.END, sites, 0)]


def trace(sp: tuple[int, ...], *entries: tuple[int, tuple[b.Edge, ...]]) -> mp.Trace:
    return mp.Trace(sp, [a for a, _ in entries], [mp.adjacency(len(sp), g) for _, g in entries])


def test_entrance() -> None:
    nc.freeze()
    for i, (law, name, _) in enumerate(nc.PLAN[:5]):
        f, impact, energy = nc.launch(name, 360700000000000000 + i * 10000000, law)
        assert f.momentum() == b.ZERO and f.forces().bonds == ((1, 2),)
        assert 0 <= impact <= nc.parameter(name) and energy > 0
        assert f.identity[2] == law
        assert not any(0 in e for e in nc.mixed.neighbours(f.box, f.x))
    f24 = nc.launch("OH", 7231, 24)[0]
    f25 = nc.launch("OH", 7231, 25)[0]
    assert f24.x == f25.x and f24.p == f25.p and f24.forces() == f25.forces()
    assert f24.root() != f25.root()
    assert math.isclose(nc.rate("H2"), 1.654728135e-13, rel_tol=1e-8)
    assert math.isclose(nc.rate("NH"), 8.72509736e-11, rel_tol=1e-8)
    assert math.isclose(nc.rate("OH"), 3.9361034662e-11, rel_tol=1e-8)


def test_exits() -> None:
    for name in nc.PAIRS:
        assert nc.fate(name, (1, 2)) == "return"
    assert nc.fate("OH", (0, 1)) == "product"
    assert nc.fate("OH", (0, 2)) == "NH+O"
    for i in (1, 2):
        assert nc.fate("H2", (0, i)) == "product"
        assert nc.fate("N2", (0, i)) == "exchange"
    assert nc.fate("NH", (0, 2)) == "exchange"
    assert nc.fate("NH", (0, 1)) == "product"


@pytest.mark.parametrize(("sp", "partner"), [((2, 0, 0), "H2"), ((2, 2, 0), "NH"), ((2, 2, 2), "N2")])
def test_budget(sp: tuple[int, ...], partner: str) -> None:
    tr = trace(sp, (0, ((1, 2),)), (1000, ((0, 1),)))
    rows, transitions = nc.profile(tr, (2, 4, 6), 30, 0)
    assert len(transitions) == 1
    assert transitions[0]["route"] == "N+" + partner and transitions[0]["strict"]
    assert rows[-1]["ph_" + partner] == (mp.END if partner == "N2" else 1000)
    assert rows[-1]["N"] == int(partner == "N2")
    assert rows[-1]["other_N"] == 0


def test_disconnected_evidence_and_ambiguous_product() -> None:
    a = trace((2, 0, 0, 0), (0, ((1, 2),)), (WAIT, ((0, 1), (2, 3))))
    assert nc.precursor(a, (0, 1), "NH", 0, WAIT)["strict"] == 0
    assert nc.precursor(a, (0, 1), "NH", 1, WAIT)["route"] == "unassigned"
    b0 = trace((2, 2, 0), (0, ()), (WAIT, ((0, 1),)), (WAIT * 2 - 1, ()))
    assert not nc.profile(b0, (4, 2, -1), 30, 2)[1]
    assert nc.precursor(b0, (0, 1), "N2", 0, WAIT)["route"] == "N+N"
    assert not nc.pairs((2, 2, 0), mp.adjacency(3, ((0, 1), (0, 2))))
    assert nc.pairs((2, 2, 0), mp.adjacency(3, ((0, 1),))) == {(0, 1): "N2"}


def test_read_only_ledger(tmp_path: Path) -> None:
    # A three-atom approach that never separates must stay out of the rate.
    with pytest.raises(ArithmeticError):
        nc.box.vacuum_audit(nc.NATIVE, b"", 0, 0)
    with pytest.raises(ArithmeticError):
        nc.box.vacuum_audit(nc.NATIVE, bytes(32), 0, 1)
    path = tmp_path / "beam0.tsv"
    path.write_text("law\tpartner\ti\n25\tOH\t0\n")
    with pytest.raises(ArithmeticError, match="order"):
        nc.summarize(tmp_path, 0)
