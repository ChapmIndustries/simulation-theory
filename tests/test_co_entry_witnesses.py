"""PF survivor classes. Preserve law 31 even where its physics needs repair."""

from __future__ import annotations

import pytest

from simtheory.contracts import reactive_bend as b, reactive_subcycle as sub
from simtheory.contracts.reactive_md import co_entry as ce, mixed

BOX, Z = 20 * b.Q, b.ZERO
TRANS = (Z, (-709, 939, 0), (1339, 0, 0), (1633, -915, 0))


def xyz(points: sub.Vecs) -> sub.Vecs:
    return tuple(sub.vector(*(BOX // 2 + b.nearest(t * b.Q, 1000) for t in p)) for p in points)


def check(names: str, points: sub.Vecs, potential: int, kick: b.Vector) -> None:
    species = tuple(map("HONC".index, names))
    graph = mixed.neighbours(BOX, xyz(points))
    ev = ce.CO_ENTRY.evaluate(species, graph, seed=7)
    assert ev.potential == potential
    assert ev.kick[-1] == kick
    assert all(sum(col) == 0 for col in zip(*ev.kick, strict=True))


@pytest.mark.parametrize(
    "names, points, energy, kick",
    [
        # Exposure on O, competition from a second ligand on C, and a partly occupied O-C-O.
        ("HCOH", ((-1530, 95, 0), Z, (1170, 25, 0), (2710, 0, 0)), -5004089648278870085, (5143511959, -83498570, 0)),
        ("COHH", (Z, (1190, 0, 0), (-1340, 0, 0), (0, 1640, 70)), -6987634566495207424, (0, -1380873952, -58939742)),
        (
            "COHH",
            (Z, (1180, 0, 0), (-1500, -500, 0), (-420, 1700, 110)),
            -6348283443872792576,
            (-18763469, 75947376, 4914242),
        ),
        (
            "HCOO",
            ((-1540, 50, 0), Z, (1210, 0, 0), (0, 1690, 85)),
            -6831462981021728768,
            (-256573392, 631380567, 31755828),
        ),
    ],
)
def test_c3_partial_entry(names: str, points: sub.Vecs, energy: int, kick: b.Vector) -> None:
    # A changed switch and its consistent derivative can pass a gradient test together.
    check(names, points, energy, kick)


def test_c5_preparation_through_both_wrappers() -> None:
    sp = tuple(map("HONC".index, "HCON"))
    x = xyz(((-1530, 0, 0), Z, (1170, 0, 0), (2460, 0, 0)))
    graph = mixed.neighbours(BOX, x)
    # Vary temperature at constant seed and seed at constant temperature.
    for seed, temp, sheet in ((3, 2000, 6), (3, 2500, 4), (4, 2500, 6), (4, 3000, 4)):
        assert mixed.marks(sp, seed, temp)[3] == sheet
        ev = ce.evaluate(sp, graph, seed=seed, temperature=temp)
        assert ev.potential == (-4647859556119478272 if sheet == 6 else -3354071068507111424)
        assert ev.kick[3][0] == (4544417881 if sheet == 6 else -402504416)
        assert ce.CO_ENTRY.potential(sp, graph, seed=seed, temperature=temp) == ev.potential
        assert ce.Frame(BOX, sp, x, (Z,) * 4, seed=seed, temperature=temp).forces() == ev


@pytest.mark.parametrize(
    "points, energy, kick",
    [
        # Partly detached OH, visitors at C or H, and simultaneous partial arms.
        # Keeping C-H in range makes removal of the O-H arm observable in both pair kernels.
        ((*TRANS[:3], (640, -1370, 10)), -8202251462377996888, (-1775097061, -2455411397, 18045441)),
        ((*TRANS[:3], (1800, -1410, 10)), -7262549007855878104, (364696596, -1011474902, 7397441)),
        ((*TRANS, (-850, -1410, 50)), -10706431015882574635, (2027391941, 3363085455, -119258349)),
        ((*TRANS, (2000, -2050, 30)), -10788822721231517808, (-8074549, 24971697, -660045)),
        ((*TRANS, (-870, -1450, 0), (-1252, -2086, 0)), -12437848598543685963, (-9461824, -15753195, 0)),
        (
            (*TRANS[:2], (1690, 0, 0), (2150, -1410, 20), (-870, -1450, 0)),
            -7266784935462876637,
            (727503848, 1212506413, 0),
        ),
    ],
)
def test_c10_partial_quartet(points: sub.Vecs, energy: int, kick: b.Vector) -> None:
    check("COOHHH"[: len(points)], points, energy, kick)
