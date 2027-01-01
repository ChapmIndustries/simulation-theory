"""Independent integer checks of the ChemistryEM cloud and signed link fluxes."""

from itertools import product

from simtheory.contracts import chemistry_em as ce
from simtheory.contracts import reactive_bend as b

N = 7
L = N * ce.A
LABELS = (1, -1)
Point = tuple[int, int]
Grid = list[list[int]]


def _frame(a: Point, c: Point, tick: int = 0) -> b.State:
    x = tuple((i % L, j % L, 0) for i, j in (a, c))
    return b.State(L, (b.H, b.O), x, (b.ZERO, b.ZERO), tick)


def _empty() -> Grid:
    return [[0] * N for _ in range(N)]


def _walk(start: Point, end: Point) -> tuple[Grid, Grid]:
    """Transfer one subdivision at a time in unwrapped coordinates for one positive ion."""
    flux = (_empty(), _empty())
    for order in ((0, 1), (1, 0)):
        p = [v // 256 for v in start]
        for axis in order:
            target = end[axis] // 256
            step = 1 if target > p[axis] else -1
            while p[axis] != target:
                low = min(p[axis], p[axis] + step) // ce.D
                row, frac = divmod(p[1 - axis], ce.D)
                for k, w in enumerate((ce.D - frac, frac)):
                    x, y = (low, row + k) if axis == 0 else (row + k, low)
                    flux[axis][y % N][x % N] += step * w
                p[axis] += step
    return flux


def test_short_walks_across_periodic_corners() -> None:
    other = (3 * ce.A, 4 * ce.A)
    for x, y in product((-257, -1, 0, 255, 256), repeat=2):
        for dx, dy in ((-513, -768), (513, -512), (-255, 513), (0, 0), (769, 257)):
            start, end = (x, y), (x + dx, y + dy)
            old, new = _frame(start, other), _frame(end, other, 1)
            assert ce.current(old, new, LABELS) == _walk(start, end)
            assert ce.current(_frame(end, other), _frame(start, other, 1), LABELS) == _walk(end, start)


def test_negative_ion_cloud_and_long_diagonal_through_seam() -> None:
    # Three eighths of an angstrom west and half an angstrom north.
    u, v = 3 << 21, 4 << 21
    d = ce.D
    anchor = (4 * ce.A, 4 * ce.A)
    old = _frame(anchor, (0, 0))
    new = _frame(anchor, (-256 * u, 256 * v), 1)
    pos, neg = _empty(), _empty()
    pos[4][4] = ce.R
    neg[0][-1], neg[0][0] = 2 * u * (d - v), 2 * (d - u) * (d - v)
    neg[1][-1], neg[1][0] = 2 * u * v, 2 * (d - u) * v
    assert ce.deposit(new, LABELS) == (pos, neg)
    jx, jy = _empty(), _empty()
    jx[0][-1], jx[1][-1] = u * (2 * d - v), u * v
    jy[0][-1], jy[0][0] = -u * v, -(2 * d - u) * v
    assert ce.current(old, new, LABELS) == (jx, jy)


def test_cell_translation_and_distant_motion() -> None:
    start, end = (-513, 127), (257, -258)
    sx, sy = 5, 6
    a = (start[0] + sx * ce.A, start[1] + sy * ce.A)
    c = (end[0] + sx * ce.A, end[1] + sy * ce.A)
    far = (2 * ce.A, 3 * ce.A)
    old, new = _frame(a, far), _frame(c, far, 1)
    local = ce.current(old, new, LABELS)
    both = ce.current(old, _frame(c, (far[0] + 512, far[1] - 513), 1), LABELS)
    assert local != both
    for axis, g in enumerate(_walk(start, end)):
        for y, x in product(range(N), repeat=2):
            j, i = (y + sy) % N, (x + sx) % N
            assert local[axis][j][i] == g[y][x]
            if x in (N - 1, 0, 1) and y in (N - 1, 0, 1):
                assert both[axis][j][i] == g[y][x]


def test_opposite_tokens_cancel_but_occupancies_remain() -> None:
    old = _frame((1, 2), (3, 4))
    new = _frame((513, -510), (515, -508), 1)
    for s in (old, new):
        pos, neg = ce.deposit(s, LABELS)
        assert pos == neg and sum(map(sum, pos)) == ce.R
    assert ce.current(old, new, LABELS) == (_empty(), _empty())
