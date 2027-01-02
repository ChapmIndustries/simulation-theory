"""Native-free tests for RM-41. No production driver or stochastic gate tests."""

from __future__ import annotations

import csv
import math
from fractions import Fraction
from pathlib import Path

import pytest

from experiments import rm41_methane as m
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import mixed, valence


@pytest.mark.parametrize(
    ("j", "expected", "ea"),
    [
        (0, (2.040461039e-12, 7.745327183e-12, 1.816027716e-11), 35.91191252),
        (1, (2.588983583e-13, 3.563261832e-12, 1.634706251e-11), 68.42850689),
        (2, (8.429622476e-13, 7.001770168e-12, 2.495401787e-11), 55.83209602),
    ],
)
def test_baulch(j: int, expected: tuple[float, ...], ea: float) -> None:
    values = [m.reference(j, t) for t in m.TEMPS]
    assert all(math.isclose(a, d) for a, d in zip(values, expected, strict=True))
    got = m.activation(values)
    assert got is not None and math.isclose(got, ea)
    assert m.decide(1, got, ea) == (True, True)


def test_gate_edges_and_zero_count() -> None:
    assert m.decide(1 / 3, 1.0, 2.0) == (True, True)
    assert m.decide(3.0, 3.0, 2.0) == (True, True)
    assert m.decide(3.01, 3.01, 2.0) == (False, False)
    assert m.decide(1.0, m.activation([0.0, 1.0, 2.0]), 1.0) == (True, False)
    assert m.activation([1.0, math.inf, 2.0]) is None
    lo, hi, upper = m.interval(1000, 0)
    assert upper is not None and math.isclose((1 - upper) ** 1000, 0.05)
    assert math.isclose(lo, 0.0) and hi > upper
    assert m.interval(1000, 1)[2] is None
    with pytest.raises(ValueError):
        m.interval(0, 0)


def test_registration_and_stream() -> None:
    m.check()
    seeds = {m.address(*key) for w in range(12) for key in m.keys(w)}
    assert len(seeds) == 12 * 2432
    with pytest.raises(ValueError):
        m.address(0, 1, 100000)
    assert math.isclose(m.scale(1, 1500), 2.35633447714e-9)


@pytest.mark.parametrize("j", range(3))
def test_thermal_frame(j: int) -> None:
    f, impact, e, speed = m.launch(j, j, 91000)
    assert type(f) is valence.Frame and f.temperature == 2000
    assert f.momentum() == b.ZERO and f.root() == m.launch(j, j, 91000)[0].root()
    assert 0 <= impact < m.DISK[j] and math.isclose(2 * e, m.reduced(j) * m.qct.AMU * speed**2)
    assert all(a >= 5 or d < 5 for a, d in mixed.neighbours(f.box, f.x))
    assert m.topology(f.species, f.forces().bonds) == ("back", (0, 1, 2, 3, 4))
    num, den = m.separation(f, (0, 1, 2, 3, 4))
    assert math.isclose(num / (den * b.Q**2), 5.8**2)
    for a in range(1, 5):
        for d in range(1, a):
            assert math.dist(f.x[a], f.x[d]) > 1.4 * b.Q
    assert f.step().undo() == f
    law = valence.VALENCE_CHEMISTRY
    state = law.genesis(f, Fraction(1, 100))
    receipt = law.audit_block(state)
    assert law.undo(receipt) == state
    assert law.verify(state, receipt) == receipt.state


@pytest.mark.parametrize("j", range(3))
def test_separated_stars_and_decomposition(j: int) -> None:
    sp = m.CH4 + m.REAGENTS[j]
    u = 1.063
    xyz = m.points(j, 3.0, 0.74144 if j == 1 else 0.96966, u)
    ev = valence.evaluate(sp, mixed.neighbours(m.BOX, xyz))
    assert m.topology(sp, ev.bonds) == ("hit", (0, 2, 3, 4))
    assert m.topology(sp, (*ev.bonds, (0, 5))) is None
    assert m.topology(sp, ev.bonds[:-1]) is None
    e0 = m.energy(sp, m.points(j, u, 3.0, u))
    e = m.energy(sp, m.points(j, 1.1, 1.5, u))
    assert abs(e - e0 - sum(m.parts(j, 1.1, 1.5, u))) < 1e-8 * b.U


def test_synthetic_wave_and_censoring(tmp_path: Path) -> None:
    # Keep one timeout in every denominator. Never impute it as a hit.
    raw = tmp_path / "wave00.tsv"
    data = "".join(
        m.Row(j, l, i, 1.0, 0.25, "timeout" if i == 0 else "back", 2048, 1, "a" * 64).line() for j, l, i in m.keys(0)
    )
    raw.write_text(data)
    (tmp_path / "cpu00.txt").write_text("".join(f"{j} {l} 0.25\n" for j in range(3) for l in range(3)))
    m.analyze(tmp_path, tmp_path)
    with (tmp_path / f"{m.PREFIX}_rates.tsv").open() as f:
        rates = list(csv.DictReader(f, delimiter="\t"))
    assert len(rates) == 9
    for row in rates:
        assert row["timeout"] == "1" and row["hits"] == "0"
        assert math.isclose(float(row["k_if_all_unresolved"]), float(row["scale"]) / int(row["n"]))
    raw.write_text(data.split("\n", 1)[1])
    with pytest.raises(ValueError):
        m.read(tmp_path)
