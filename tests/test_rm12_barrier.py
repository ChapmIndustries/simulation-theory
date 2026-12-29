"""Checks of both the integer energy samples and the path criterion."""
from itertools import permutations

import pytest

from experiments import rm12_barrier as scan
from simtheory.contracts import reactive_bend as b


@pytest.mark.parametrize("plane", [
    scan.Slice(), scan.Slice(attack_cos=0), scan.Slice(-12360, -95528, 96800, cis=True),
])
@pytest.mark.parametrize("hh,oh", [
    (74144, 208966), (82900, 132900), (93000, 114000), (134000, 109000),
    (186144, 96966), (58144, 80966),
])
def test_reference(plane: scan.Slice, hh: int, oh: int) -> None:
    p = plane.positions(hh, oh)
    assert all(0 < x < scan.BOX for v in p for x in v)
    assert plane.energy(hh, oh) == b.local_evaluation(scan.BOX, scan.SPECIES, p).potential
    assert p[1][1] > p[0][1]
    assert p[3][1] >= p[2][1] if plane.cis else p[3][1] <= p[2][1]
    for i, j, length in ((0, 1, plane.spectator_length), (0, 2, oh), (2, 3, hh)):
        sq = sum((x-y)**2 for x, y in zip(p[i], p[j], strict=True))
        radius = b.nearest(length * b.Q, scan.SCALE)
        assert (radius-2)**2 < sq < (radius+2)**2


def test_all_square_heights() -> None:
    for a, b0, c, d in permutations([-4, -2, 0, 3]):
        vals = [a, b0, c, d]
        peak = max(a, d, min(b0, c))
        assert scan.bottleneck(vals, 2, 0, 3, False) == peak
        assert scan.bottleneck(vals, 2, 0, 3, True) == max(a, d)
        path = scan.shortest(vals, 2, 0, 3, peak)
        assert path in ([0, 1, 3], [0, 2, 3])
        assert max(vals[i] for i in path) == peak
        with pytest.raises(ArithmeticError):
            scan.shortest(vals, 2, 0, 3, peak - 1)


def test_no_wrap_and_detour() -> None:
    vals = [0, 7, 0, 1, 6, 2, 4, 3, 1]
    assert set(scan.adjacent(2, 3, False)) == {1, 5}
    assert set(scan.adjacent(3, 3, True)) == {0, 1, 4, 6, 7}
    assert scan.bottleneck(vals, 3, 2, 3, False) == 4
    assert scan.bottleneck(vals, 3, 2, 3, True) == 3


def test_energies_and_bonds() -> None:
    result = scan.scan(scan.Slice(), 4000, profile=True)
    assert abs(result["reactants"] / b.U + 9.3656) < 1e-7
    assert abs(result["products"] / b.U + 9.242) < 1e-7
    assert 1.04 < result["barrier"] / b.U < 1.10
    assert result["eight_neighbor_barrier"] <= result["barrier"] <= result["subdivided_barrier"]
    assert result["pocket"]["bonds"] == ((0, 1), (0, 2), (2, 3))
    assert result["barrier"] == max(result[key]["relative_energy"] for key in ("entry", "exit"))
    with pytest.raises(ValueError):
        scan.scan(scan.Slice(), 3000)
