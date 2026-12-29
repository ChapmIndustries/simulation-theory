"""Strict RM-7 graph and explorer checks on synthetic data."""

from __future__ import annotations

from itertools import combinations, product
from typing import Any

import pytest

from simtheory import mixture_shell as old
from simtheory import water_census as wc
from simtheory.contracts.reactive_bend import H, O, Edge


def test_all_graphs_through_five_atoms() -> None:
    """All element assignments, components, paths, cycles, branches and extra edges."""
    for n in range(6):
        edges = tuple(combinations(range(n), 2))
        for mask in range(1 << len(edges)):
            bonds = tuple(e for k, e in enumerate(edges) if (mask >> k) & 1)
            for sp in product((H, O), repeat=n):
                c, water, residual = wc.census(sp, bonds)
                assert wc.balanced(c, sp.count(H), sp.count(O))
                ref, triples = wc._paths(sp, bonds)
                assert c == ref and sorted(water) == sorted(triples)
                prior, waters, other = old.census(sp, bonds)
                assert water == waters
                assert c[:6] == prior[:6]
                assert c[8] + c[6] + 2 * c[7] == prior[6]
                assert c[9] + 2 * c[6] + 2 * c[7] == prior[7]
                other["H1O2/2"] -= c[6]
                other["H2O2/3"] -= c[7]
                assert residual == other


def test_mixed_and_order_invariance() -> None:
    sp = tuple("HO".index(x) for x in "H O HH OO OH HOH HOO HOOH OHO HOHO".replace(" ", ""))
    lengths = (1, 1, 2, 2, 2, 3, 3, 4, 3, 4)
    edges = [(k, k + 1) for i, m in enumerate(lengths) for k in range(sum(lengths[:i]), sum(lengths[:i]) + m - 1)]
    result = wc.census(sp, tuple(edges))
    assert result == ((1, 1, 1, 1, 1, 1, 1, 1, 3, 4), [(9, 8, 10)], {"H1O2/2": 1, "H2O2/3": 1})
    assert result == wc.census(sp, tuple((j, i) for i, j in reversed(edges)))
    assert not wc.balanced(result[0], sp.count(H), sp.count(O) - 1)
    assert not wc.balanced((-1, 1, 1, 1, 1, 1, 1, 1, 5, 4), sp.count(H), sp.count(O))


@pytest.mark.parametrize("bonds", [((0, 0),), ((-1, 0),), ((0, 2),), ((0, 1), (1, 0)), ((False, 1),)])
def test_invalid_edges(bonds: tuple[Edge, ...]) -> None:
    with pytest.raises(ValueError):
        wc.census((H, O), bonds)


def test_invalid_element() -> None:
    with pytest.raises(ValueError):
        wc.census((O, 2), ((0, 1),))


def _movie() -> dict[str, Any]:
    # Deliberately coincident display coordinates test use of the exported edges.
    frame = dict(t=1, x=[[0, 0, 0] for _ in range(384)], bonds=[[0, 256], [1, 256]], root="d" * 64)
    return dict(schema="rm-h2o/1", box=24000, unitsPerAngstrom=1000, species=[H] * 256 + [O] * 128,
                focus=[256, 0, 1], overview=[dict(frame, t=0, bonds=[]), dict(frame, t=2, bonds=[])], detail=[frame])


@pytest.mark.parametrize("field, bad", [
    ("t", -1), ("t", False), ("x", []), ("x", [[0, 0, 24000]] * 384),
    ("bonds", [[0, 256], [1, 256], [2, 256]]), ("bonds", [[1, 256], [0, 256]]),
    ("bonds", [[0, 1], [0, 256]]), ("bonds", [[0, 256], [1, 256], [2, 384]]),
    ("root", "g" * 64), ("root", "a" * 63),
])
def test_detail_mutations(field: str, bad: Any) -> None:
    movie = _movie()
    wc.validate_movie(movie)
    movie["detail"][0][field] = bad
    with pytest.raises(ValueError):
        wc.validate_movie(movie)


def test_duplicate_tick() -> None:
    movie = _movie()
    movie["detail"][0]["t"] = 0
    movie["overview"][0] = dict(movie["detail"][0])
    wc.validate_movie(movie)
    movie["detail"][0]["root"] = "e" * 64
    with pytest.raises(ValueError):
        wc.validate_movie(movie)


def test_empty_focus_and_overview_cadence() -> None:
    movie = _movie()
    movie.update(focus=[], detail=[])
    wc.validate_movie(movie)
    movie["overview"][-1]["t"] = 4097
    with pytest.raises(ValueError):
        wc.validate_movie(movie)
    movie["overview"].insert(1, dict(movie["overview"][0], t=4096))
    wc.validate_movie(movie)
    movie["overview"][-1]["bonds"] = [[0, 256], [1, 256]]
    with pytest.raises(ValueError):
        wc.validate_movie(movie)


def test_oxygen_tie_break() -> None:
    movie = _movie()
    movie["detail"][0]["bonds"] = [[0, 257], [1, 257], [2, 256], [3, 256]]
    movie["focus"] = [256, 2, 3]
    wc.validate_movie(movie)
    movie["focus"] = [257, 0, 1]
    with pytest.raises(ValueError):
        wc.validate_movie(movie)
