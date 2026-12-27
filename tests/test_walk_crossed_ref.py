"""Small exact witnesses from the XB-8 rules, without production imports."""

import pytest

from impl import walk_crossed_ref as ref


def shift(p, k):
    # Read a translated, antiperiodic extension, one output power at a time.
    extended = p + tuple(-a for a in p)
    return tuple(extended[(j - k) % 256] for j in range(128))


def test_signed_powers():
    p = tuple((j - 63) * (2**221 + j) for j in range(128))
    for k in range(-257, 258):
        assert ref.phase(p, k) == shift(p, k)


def test_raw_coin_and_gram():
    columns = []
    for j in range(4):
        basis = tuple((int(i == j),) + (0,) * 127 for i in range(4))
        out = ref.reflect(basis)
        assert all(not any(p[1:]) for p in out)
        columns.append([p[0] for p in out])
        assert columns[j] == [-1 if i == j else 1 for i in range(4)]
    for i, u in enumerate(columns):
        for j, v in enumerate(columns):
            assert sum(a * b for a, b in zip(u, v)) == 4 * (i == j)


def test_periodicity_required():
    with pytest.raises(ValueError):
        ref.Case(16, 1, 8, 20)


@pytest.mark.parametrize("case", ref.CASES)
def test_spacetime_curls_and_inverse_edges(case):
    h = case.L // 2
    axis = range(-h, h)
    assert set(case.sites()) == {(x, y) for y in axis for x in axis}
    t = 6 * case.w - 1
    for gauge in ("A", "B"):

        def edge(r, d, gauge=gauge):
            return ref.link(case, gauge, t, r, d)

        for x, y in case.sites():
            r = (x, y)
            east = (x + 1 if x < h - 1 else -h, y)
            north = (x, y + 1 if y < h - 1 else -h)
            curl = edge(r, 0) + edge(east, 1) - edge(north, 0) - edge(r, 1)
            assert (curl - case.b) % 256 == 0
            for d, dest, field in ((0, east, case.e), (1, north, 0)):
                assert (edge(r, d) + edge(dest, d + 2)) % 256 == 0
                later = ref.link(case, gauge, t + 1, r, d)
                assert (edge(r, d) - later - field) % 256 == 0


@pytest.mark.parametrize("gauge, powers", [("A", (-2, 112, 2, -112)), ("B", (-114, 0, 114, 0))])
def test_corner_scatter_and_locality(gauge, powers):
    case = ref.CASES[0]
    zero = (0,) * 128
    state = {r: (zero,) * 4 for r in case.sites()}
    state[7, 7] = ((1,) + zero[1:], zero, zero, zero)
    old = state.copy()
    out = ref.step(case, gauge, 2, state)
    assert state == old and out.keys() == old.keys()
    actual = {(r, d): p for r, cell in out.items() for d, p in enumerate(cell) if any(p)}
    targets = [((-8, 7), 2), ((7, -8), 3), ((6, 7), 0), ((7, 6), 1)]
    assert actual == {
        target: shift((sign,) + zero[1:], k) for target, k, sign in zip(targets, powers, (-1, 1, 1, 1))
    }


@pytest.mark.parametrize("index", [0, 3, 4])
def test_magnetic_north_slot(index):
    # At (1,1) the S hop from (1,2) cancels that source's phase b.
    case = ref.CASES[index]
    s = 1 if case.b > 0 else -1
    m, a, b, c, d = (274, 907, 422, 729, 685) if case.L == 16 else (187, 952, 306, 859, 513)
    n = 2 * case.L
    here = (65536 * (n - 3) ** 2 // n**2) * 1000
    there = 65536 * (n - 3) ** 5 // n**5
    local = [0] * 128
    local[0], local[64] = here * (1000 + m), -here * s * m
    want = list(shift(tuple(local), case.b // 2))
    want[0] -= there * (1000 * a + m * (c + 2 * s * d))
    want[64] -= there * (1000 * b + m * (d - 2 * s * c))
    assert ref.launch(case, "A")[1, 1][1] == tuple(want)


@pytest.mark.parametrize("case", ref.CASES[7:])
def test_third_arrival(case):
    state = ref.launch(case, "A")
    for t in range(3):
        state = ref.step(case, "A", t, state)
    # The raw west amplitude is 2 z^(-e) - 4 z^(-2e) - 2 z^(-3e).
    want = (0,) * 125 + (2, 4, -2) if case.e else (-4,) + (0,) * 127
    assert state[1, 0][2] == want


def test_frame_and_raw_trace():
    case = ref.CASES[0]
    a, b = (ref.launch(case, gauge) for gauge in ("A", "B"))
    assert a == ref.launch(ref.CASES[5], "A")
    trace = sum(v * v for cell in a.values() for p in cell for v in p)
    assert trace > 0
    for t in range(3):
        for (x, y), cell in a.items():
            assert b[x, y] == tuple(shift(p, -case.b * x * y) for p in cell)
        if t < 2:
            a = ref.step(case, "A", t, a)
            b = ref.step(case, "B", t, b)
            trace *= 4
            assert sum(v * v for cell in a.values() for p in cell for v in p) == trace
