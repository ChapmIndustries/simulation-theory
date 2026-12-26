"""XE checks from the contract text alone. No production engine imports."""

import pytest

from impl.backreaction_ref import M, EM, BackreactingBlock, Layer


Z = (0, 0)
EAST = ((1, 0), Z, Z, Z)
BAD = (TypeError, ValueError, OverflowError)


def neutral(size, count):
    em = EM.blank(size, size)
    for grid in (em.pos, em.neg):
        for row in grid:
            row[:] = [count] * size
    return em


def test_single_crossing_and_pinned_background():
    em = EM.blank(3, 3)
    a = BackreactingBlock.start(em, {(0, 0): EAST}, units=4)
    root = a.state_root()
    em.ex[0][0] = 17
    a.em.ex[0][0] = 23
    b = a.step(Layer())
    assert a.state_root() == root and a.em.ex[0][0] == 0
    assert b.background == a.background == ((-4, 0, 0), (0, 0, 0), (0, 0, 0))
    assert b.walk.cells[0][1] == EAST
    e = b.em
    assert e.ex[0] == [-4, 0, 0]
    bare = tuple(e.ex[0][x] - e.ex[0][x-1] + e.ey[0][x] - e.ey[-1][x]
                 for x in range(3))
    assert bare == (-4, 4, 0)
    assert b.gauss_residuals() == ((0, 0, 0),) * 3


@pytest.mark.parametrize("density", [0, M])
@pytest.mark.parametrize("units,returned,weights,field", [
    (8, -1, (1, 9), -11), (0, 1, (9, 1), 0),
])
def test_two_stripes(density, units, returned, weights, field):
    cells = {(x, y): (Z, Z, (2 if x == 0 else 0, 0), (1 if y == 0 else 0, 0))
             for x in range(5) for y in range(5) if x == 0 or y == 0}
    a = BackreactingBlock.start(neutral(5, density), cells, units=units)
    reverse = {(x, y): (2, 3, 0, 1) for x in range(5) for y in range(5)}
    a = a.step(Layer()).step(Layer(routes=reverse))
    assert a.walk.cells[0][0] == ((2, 0), (returned, 0), Z, Z)
    a = a.step(Layer(mix=True))
    assert a.walk.n0 << a.walk.m == 50
    assert tuple(sum(r*r + i*i for r, i in a.walk.cells[y][x])
                 for x, y in ((1, 0), (0, 1))) == weights
    assert a.step(Layer()).em.bz[0][0] == field


def test_frontier_and_first_forbidden_tick():
    a = BackreactingBlock.start(EM.blank(15, 15), {(4, 6): EAST}, units=1024)
    a = a.step(Layer())
    for y, target in enumerate((256, 64, 16, 4, 1), 6):
        a = a.step(Layer())
        assert a.em.bz[y][4] == target
    assert a.em.tick == 6 and a.em.ex[11][4] == -1
    root = a.state_root()
    with pytest.raises(BAD):
        a.step(Layer())
    assert a.state_root() == root


def test_signed_seam_and_noninvolutory_route():
    em = EM.blank(5, 3)
    for row in em.ey:
        row[:] = [4] * 5
    a = BackreactingBlock.start(em, {(0, 0): EAST}, units=-4)
    t = ((3, 0, 0, 0, 0), (0, 0, 0, 0, 0), (1, 0, 0, 0, 0))
    b = a.step(Layer(routes={(0, 0): (1, 2, 3, 0)}), temporal=t)
    # Ay' = -1+3-1 = 1 at the southern endpoint. The hop uses -Ay'.
    assert b.walk.links[1][2][0] == 1
    assert b.walk.cells[2][0] == (Z, Z, Z, (-1, 0))
    assert b.em.ey[2][0] == 0


def test_integer_scale_even_if_all_site_weights_even():
    a = BackreactingBlock.start(EM.blank(3, 3), {(0, 0): ((2, 0), Z, Z, Z)}, units=1)
    with pytest.raises(BAD):
        a.step(Layer(mix=True))
    assert a.step(Layer()).em.ex[0][0] == -4


def test_only_final_field_needs_to_fit():
    em = EM.blank(3, 3)
    high = 2**63 - 4
    for row in em.ex:
        row[:] = [high] * 3
    em.bz[0][0] = 4
    a = BackreactingBlock.start(em, {(0, 0): EAST}, units=4)
    assert a.step(Layer()).em.ex[0][0] == high
    b = BackreactingBlock.start(em, {(0, 0): EAST}, units=0)
    with pytest.raises(BAD):
        b.step(Layer())


def test_grant_priority_and_no_spending_arrivals():
    em = neutral(3, 5)
    p = 2*M // 5
    em.px[0][0] = em.py[0][0] = p
    em.px[0][-1] = em.py[-1][0] = -p
    em.px[0][1] = 8*M // 5
    a = BackreactingBlock.start(em, {(0, 0): EAST}, units=0)
    e = a.step(Layer()).em
    assert (e.ex[0][0], e.ey[0][0], e.ex[0][-1], e.ey[-1][0]) == (2, 2, -1, 0)
    assert (e.ex[0][1], e.neg[0][1]) == (5, 2)


def test_signed_rounding_at_half():
    em = neutral(4, M // 2)
    em.px[0] = [1, 3, -3, -5]
    a = BackreactingBlock.start(em, {(0, 0): EAST}, units=0)
    assert a.step(Layer()).em.ex[0] == [0, 2, -2, -2]
