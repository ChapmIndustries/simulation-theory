"""Native-free checks of RM-43 reference, search, identity, and scoring."""

from __future__ import annotations

import csv
import math
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest

from experiments import rm43 as m
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import valence

TABLE = Path(__file__).resolve().parents[1] / "runs/2027-01-01_rm43.tsv"


def test_panel_and_geometries() -> None:
    m.verify()
    assert set(m.DATA) == set("CH CH2 CH3 NH NH2 HCN H2CO C2H2 C2H4 C2H6 N2H4 CH3OH".split())
    assert sum(len(list(t.starts())) for t in m.TARGETS.values()) == 50
    for t in m.TARGETS.values():
        starts = dict(t.starts())
        for x in starts.values():
            assert len(x) == len(t.species)
            assert all(type(v) is int and 0 <= v < m.BOX for row in x for v in row)
        if t.span:
            for name, distance in (("short", 1120), ("long", 1780)):
                x = starts[name]
                assert x[1][0] - x[0][0] == b.nearest(distance * b.Q, 1000)


def test_zero_point_added_once() -> None:
    # Direct molar arithmetic, independent of atom indexing and the search.
    d0, ref, alt = m.references("CH2")
    assert d0 * m.EV_KJ == Fraction("752.393")
    assert ref - d0 == Fraction(2806 + 963 + 3190, 2) * m.CM_EV
    assert (alt - d0) * m.EV_KJ == Fraction("10.55") * Fraction("4.184")
    assert math.isclose(float(m.EV_KJ), 96.4853321233, rel_tol=1e-11)
    assert math.isclose(float(m.CM_EV), 0.0001239841984332, rel_tol=1e-11)
    assert m.references("H2CO")[0] * m.EV_KJ == Fraction("1495.696")
    assert all(ref > d0 > 0 for d0, ref, _ in map(m.references, m.TARGETS))


def test_connectivity_permutations_and_fragment_rejection() -> None:
    t = m.TARGETS["CH3OH"]
    assert t.matches(((0, 1), (0, 2), (0, 3), (0, 5), (1, 4)))
    assert not t.matches(((0, 2), (0, 3), (0, 4), (1, 5)))
    assert not t.matches(((0, 1), (0, 2), (0, 3), (0, 4), (1, 4)))
    assert not t.matches(((0, 1), (0, 2), (0, 3), (1, 4), (1, 5)))
    assert not m.TARGETS["HCN"].matches(((0, 1), (1, 2)))
    assert not m.TARGETS["N2H4"].matches(((0, 1),))
    assert not m.TARGETS["C2H2"].matches(((0, 1), (0, 2), (2, 3)))


def test_diatom_descent_and_selection() -> None:
    t = m.TARGETS["CH"]
    rows = m.solve(t)
    win = m.choose(rows)
    assert win is not None
    assert win.ev.potential == min(r.ev.potential for r in rows)
    assert all(r.status == "retained" and r.cuts == (-r.ev.potential,) for r in rows)
    assert math.isclose(float(win.binding), 3.6431564, abs_tol=1e-7)
    assert win.ev.potential < m.evaluate(t.species, dict(t.starts())[win.label]).potential
    assert m.choose([win, replace(win, label="tie")]) is win
    broken = replace(win, match=False)
    failed = replace(win, grad=Fraction(1, 400))
    assert m.choose([failed, broken]) is None
    assert m.choose([failed, broken], diagnostic=True) is broken
    assert replace(win, cuts=(m.U // 10000,)).status == "cut"
    assert replace(win, grad=Fraction(1, 500)).status == "retained"
    fields = dict(zip(m.HEADER, m.table_row("CH", [broken]), strict=True))
    assert fields["law_De_eV"] == fields["error_pct"] == ""
    assert fields["lowest_binding_eV"]
    assert len(m.table_row("CH", [failed])) == len(m.HEADER)


def test_frozen_cut_equals_physical_separation() -> None:
    t = m.TARGETS["C2H2"]
    x = dict(t.starts())["nominal"]
    e = m.evaluate(t.species, x)
    apart = tuple((a + (5 * b.Q if i in (1, 3) else 0), y, z)
                  for i, (a, y, z) in enumerate(x))
    assert m.separation(t, x, e)[0] == m.evaluate(t.species, apart).potential - e.potential
    assert not t.matches(m.evaluate(t.species, apart).bonds)
    assert m.separation(t, apart, m.evaluate(t.species, apart))[0] == 0


def test_gate_is_inclusive_and_unrounded() -> None:
    good = [Fraction(-25), Fraction(5), Fraction(0)]
    assert m.score(good) == (Fraction(10), Fraction(25), True)
    assert not m.score(good, unresolved=True)[2]
    tiny = Fraction(1, 10**10)
    assert not m.score([*good[:2], tiny])[2]  # mean only
    assert not m.score([Fraction(25) + tiny, Fraction(), Fraction()])[2]  # max only
    assert not m.score([Fraction(-11), Fraction(11)])[2]
    assert m.percent(Fraction(3), Fraction(4)) == -25
    with pytest.raises(ValueError):
        m.score([])


def test_published_coordinates_replay_through_frame() -> None:
    with TABLE.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    assert [r["molecule"] for r in rows] == list(m.DATA)
    errors: list[Fraction] = []
    for row in rows:
        name = row["molecule"]
        t = m.TARGETS[name]
        points = tuple(m.vector(*map(int, s.split(","))) for s in row["endpoint_Q32"].split(";"))
        frame = valence.Frame(m.BOX, t.species, points, (b.ZERO,) * len(points), seed=7)
        e = frame.forces()
        assert all(sum(v) == 0 for v in zip(*e.kick, strict=True))
        assert m.residual(t.species, points) <= Fraction(1, 500)
        assert t.matches(e.bonds) == (row["status"] == "retained")
        assert row["bonds_0based"] == ",".join(f"{i}-{j}" for i, j in e.bonds)
        if name in {"N2H4", "CH3OH"}:
            assert row["status"] == "census" and not row["law_De_eV"] and not row["error_pct"]
            continue
        assert min(m.separation(t, points, e)) * 10000 > b.U
        binding = Fraction(-e.potential, b.U)
        assert row["law_De_eV"] == m.decimal(binding)
        errors.append(m.percent(binding, m.references(name)[1]))
        assert row["error_pct"] == m.decimal(errors[-1], True)
    mean, worst, passed = m.score(errors)
    assert len(errors) == 10 and mean < 10 and worst > 25 and not passed
