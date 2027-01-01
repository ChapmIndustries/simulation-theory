"""Regression of the RM-44 freeze, graph matching and published stationary points."""

from __future__ import annotations

import csv
from dataclasses import replace
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

import pytest

from experiments import rm44 as rm
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import bond_order as bo, valence

TABLE = Path(__file__).resolve().parents[1] / "runs/2027-01-01_rm44.tsv"


def test_freeze_and_units() -> None:
    rm.verify()
    source = Path(rm.__file__).read_bytes().replace(b"\r\n", b"\n")
    # Undo the post-registration valence.py pin move (PR 151 merge) to recover the registered bytes exactly.
    moved = (b"# valence.py pin moved to the merged file (PR 151 7f1ba65: docstring/frame-root spelling only;\n"
             b"# registered hash was acff9c53...; physics byte-identical, outputs reproduce).\n"
             b'CONTROL = "e26f6a481f8436158111b34ae99fef725d7646e5b0666121844053963d4c0f0a"')
    assert source.count(moved) == 1
    source = source.replace(moved, b'CONTROL = "acff9c5372683709db33c947553b2ece93e532712397237f7e09e4fffdcf0e4b"')
    digest = sha256(source.replace(rm.REGISTRATION.encode(), b"REPLACE_HASH")).hexdigest()
    assert digest == "884787f696fcae62039546b713bf208d511ffd7db7e6e1de223151985bf6f973"
    assert len(rm.PANEL) == 8 and set(rm.CONTROLS) == {"N2", "CO"}
    assert not set(rm.PANEL) & set("CH CH2 CH3 CH4 NH NH2 NH3 HCN H2CO C2H2 C2H4 C2H6 N2H4 CH3OH N2 CO".split())
    for m in {**rm.PANEL, **rm.CONTROLS}.values():
        starts = dict(m.starts())
        assert len(starts) == len(set(starts.values())) == 5
        assert all(len(x) == len(m.species) for x in starts.values())
        assert all(0 <= v < rm.BOX and type(v) is int for x in starts.values() for p in x for v in p)
    d0, ref = rm.PANEL["C2N2"].energies()
    assert d0 * rm.EV_KJ == Fraction("2055.784")
    assert ref - d0 == 3404 * rm.CM_EV


def test_isomers_and_permutation() -> None:
    linear = ((0, 1), (1, 2))
    propyne = (*linear, (0, 3), (0, 4), (0, 5), (2, 6))
    allene = (*linear, (0, 3), (0, 4), (2, 5), (2, 6))
    a, p = rm.PANEL["allene"], rm.PANEL["propyne"]
    assert a.matches(allene) and p.matches(propyne)
    assert not a.matches(propyne) and not p.matches(allene)
    assert p.matches(((0, 2), (1, 2), (1, 6), (1, 3), (1, 5), (0, 4)))
    assert not p.matches((*linear, (0, 3), (0, 4), (0, 5), (5, 6)))
    assert not p.matches((*linear, (0, 3), (0, 4), (0, 5), (2, 5)))
    assert not rm.PANEL["HNCO"].matches((*linear, (2, 3)))


def test_gates_and_selection() -> None:
    errors = list(map(Fraction, [25, -15, 10, 10, 5, 5, 5, 5]))
    assert rm.score(errors, 8) == (Fraction(10), Fraction(25), True)
    assert not rm.score(errors, 9)[-1]
    eps = Fraction(1, 10**20)
    assert not rm.score([*errors[:-1], 5 + eps], 8)[-1]
    assert not rm.score([25 + eps, Fraction(), Fraction()], 3)[-1]
    with pytest.raises(ValueError):
        rm.score([], 8)
    ends = rm.solve(rm.CONTROLS["CO"], bo.evaluate)
    w = rm.winner(ends)
    assert w is not None and w.ev.potential == min(e.ev.potential for e in ends)
    assert rm.winner([w, replace(w, tag="tied")]) is w
    assert replace(w, grad=Fraction(1, 500)).status == "retained"
    assert rm.winner([replace(w, grad=Fraction(1, 500) + eps), replace(w, costs=()),
                      replace(w, costs=(b.U // 10000,))]) is None


def test_tree_cut_is_physical_separation() -> None:
    m = rm.PANEL["C2N2"]
    x = dict(m.starts())["nominal"]
    opt = rm.Search(m.species, bo.evaluate)
    ev = opt.at(x)
    assert m.matches(ev.bonds)
    y = tuple((a + (5 * b.Q if i > 1 else 0), b0, c) for i, (a, b0, c) in enumerate(x))
    assert opt.cuts(x, ev)[ev.bonds.index((1, 2))] == opt.at(y).potential - ev.potential
    with pytest.raises(ValueError, match="cycle"):
        opt.cuts(x, replace(ev, bonds=((0, 1), (0, 2), (1, 2))))


def test_published_endpoints() -> None:
    with TABLE.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    assert len(rows) == 100 and list(rows[0]) == rm.HEADER
    for law in (bo, valence):
        for name, m in {**rm.PANEL, **rm.CONTROLS}.items():
            group = [r for r in rows if r["law"] == str(law.LAW) and r["molecule"] == name]
            assert [r["start"] for r in group] == list(dict(m.starts()))
            opt = rm.Search(m.species, law.evaluate)
            ends: list[rm.Endpoint] = []
            for r in group:
                x = tuple(rm.vector(*map(int, p.split(","))) for p in r["endpoint_Q32"].split(";"))
                ev = law.Frame(rm.BOX, m.species, x, (b.ZERO,) * len(x), seed=7).forces()
                assert all(sum(v) == 0 for v in zip(*ev.kick, strict=True))
                costs = opt.cuts(x, ev) if m.matches(ev.bonds) else ()
                ends.append(rm.Endpoint(r["start"], x, ev, int(r["steps"]), r["stop"], opt.residual(x), costs))
            win = rm.winner(ends)
            for r, e in zip(group, ends, strict=True):
                assert list(r.values()) == rm.row(law.LAW, name, m, e, win is e)
