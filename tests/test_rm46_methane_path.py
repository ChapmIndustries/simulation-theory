"""Small native-free checks for the RM-46 scan and the rate test."""

from __future__ import annotations

import csv
import math

import pytest

from experiments import rm46_methane_path as m
from simtheory.contracts.reactive_md import mixed, valence


def test_pins_rates_and_joint() -> None:
    m.check()
    rates = m.read_rates()
    assert [(rates[k].hits, rates[k].n) for k in ("OH", "H", "O")] == [(192, 3840), (0, 9216), (1, 3840)]
    assert math.isclose(m.limit(rates["H"]), 0.214921, abs_tol=0.00001)
    assert m.joint(["PASS"] * 3) == "PASS"
    assert m.joint(["PASS", "UNTESTED", "PASS"]) == "INCONCLUSIVE"
    assert m.joint(["PASS", "UNTESTED", "FAIL"]) == "FAIL"


def test_rate_gate() -> None:
    rates = m.read_rates()
    row = rates["O"]
    for multiple in (0.5, 2):
        assert m.decide(multiple * row.observed, row) == "PASS"
    for multiple in (0.499, 2.001):
        assert m.decide(multiple * row.observed, row) == "FAIL"
    h = rates["H"]
    assert m.decide(2 * m.limit(h), h) == "UNTESTED"
    assert m.decide(2.01 * m.limit(h), h) == "FAIL"
    assert m.decide(1e-7, h) == "UNTESTED"
    with pytest.raises(ValueError):
        m.decide(math.nan, row)
    assert math.isclose(m.predict(3 + m.RT, 3), 1 / math.e)
    assert math.isclose(m.predict(3, 3 + m.RT), math.e)


def test_minimax_requires_continuous_path() -> None:
    # The diagonal shortcut from (0,0) to (1,1) is illegal.
    mesh = {(0, 0): -6, (0, 1): 5, (1, 1): -2, (1, 0): 8, (2, 0): -3, (2, 1): 1}
    peak, path = m.solve(mesh, (0, 0), (2, 0))
    assert peak == 5
    assert path == [(0, 0), (0, 1), (1, 1), (2, 1), (2, 0)]
    assert m.solve(mesh, (0, 0), (2, 0), 2)[0] == -3
    with pytest.raises(ValueError, match="disconnected"):
        m.solve({(0, 0): 0, (1, 1): -9}, (0, 0), (1, 1))


def test_integer_search_and_interpolation() -> None:
    assert abs(m.minimum(lambda k: (k - 2520) ** 2, -4000, 20000) - 2520) < 768
    assert m.minimum(lambda k: -k, 1, 10000) == 10000
    with pytest.raises(ValueError):
        m.minimum(int, 1, 1)
    a, z = m.Image(100, 83, 29), m.Image(71, 142, 11)
    chain = [a, *m.join(a, z, 7)]
    assert chain[-1] == z and not list(m.join(a, a, 7))
    for p, q in zip(chain, chain[1:]):
        assert all(abs(i - j) <= 7 for i, j in zip(p, q, strict=True))


@pytest.mark.parametrize("c", m.CHANNELS, ids=lambda c: c.name)
def test_integer_geometry_and_endpoints(c: m.Channel) -> None:
    u = m.methane()
    initial = m.Image(u, 3 * m.Q, u)
    final = m.Image(3 * m.Q, c.product_s, m.relax(3 * m.Q))
    m.endpoint(c, initial, False)
    m.endpoint(c, final, True)
    with pytest.raises(ArithmeticError, match="contact"):
        m.endpoint(c, initial._replace(s=m.tick(1500)), False)
    p = m.entry(c, m.tick(c.stop))
    xyz = m.points(c, p)
    assert all(type(n) is int for row in xyz for n in row)
    assert xyz[1][0] - xyz[0][0] == p.r and xyz[5][0] - xyz[1][0] == p.s
    ev = valence.evaluate(m.CH4 + c.reagent, mixed.neighbours(m.BOX, xyz))
    assert all(sum(a) == 0 for a in zip(*ev.kick, strict=True))
    zero = m.value(c, initial)
    assert sum(m.components(c, p, zero)) == ev.potential - zero


def table(label: str) -> list[dict[str, str]]:
    with (m.RUNS / f"{m.PREFIX}_{label}.tsv").open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


@pytest.mark.parametrize("c", m.CHANNELS, ids=lambda c: c.name)
def test_saved_path_and_gate(c: m.Channel) -> None:
    path = [r for r in table("paths") if r["X"] == c.name]
    [row] = [r for r in table("barriers") if r["X"] == c.name]
    [score] = [r for r in table("scores") if r["X"] == c.name]
    assert len(path) == int(row["images"])
    assert [int(r["i"]) for r in path] == list(range(len(path)))
    images = [m.Image(int(r["r_Q"]), int(r["s_Q"]), int(r["w_Q"])) for r in path]
    assert images[0].s == images[-1].r == 3 * m.Q
    for a, z in zip(images, images[1:]):
        assert max(abs(i - j) for i, j in zip(a, z, strict=True)) <= m.Q // 1000
    energies = [int(r["energy_U"]) for r in path]
    k = int(row["peak_i"])
    assert energies[k] == max(energies)
    for i in (0, k - 1, k, k + 1, len(path) - 1):
        assert m.value(c, images[i]) == energies[i]
    barrier = (energies[k] - energies[0]) * m.KCAL / m.U
    assert math.isclose(barrier, float(row["barrier_kcal"]), abs_tol=1e-8)
    assert math.isclose(barrier, float(row["grid10_kcal"]), abs_tol=0.02)
    ep = images[k]
    for d in (-m.tick(1), m.tick(1)):
        assert m.value(c, ep._replace(r=ep.r + d)) > energies[k]
        assert m.value(c, ep._replace(s=ep.s + d)) < energies[k]
    predicted = m.predict(barrier, c.reference)
    assert math.isclose(predicted, float(score["predicted"]))
    assert m.decide(predicted, m.read_rates()[c.name]) == score["status"]
