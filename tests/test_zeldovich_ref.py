"""BE controls. Keep the blind comparator independent even when a convention is clarified."""

from decimal import localcontext
from fractions import Fraction
from itertools import product

import pytest

from experiments import zeldovich_differential as audit
from impl import zeldovich_ref as ref
from impl import zeldovich_ref_v2 as amended
from impl.zeldovich_ref import Q
from simtheory.contracts.reactive_md import nitrogen as prod

Z = (0, 0, 0)


def test_nearest_signed_ties() -> None:
    for i, m in product(range(-17, 18), range(1, 10)):
        assert ref.nearest(i, m) == round(Fraction(i, m))


def test_private_decimal_and_kind() -> None:
    assert ref.kind(2, 0) == ref.kind(0, 2) == 3
    assert ref.kind(1, 1) == 2
    ref.knots.cache_clear()
    with localcontext() as ctx:
        ctx.prec = 5
        for k in range(6):
            assert ref.knots(k) == prod.table(k)
            assert ref.knots(k)[-1] == (0, 0, 0, 0)


@pytest.mark.parametrize("k", range(6))
def test_isolated_pair(k: int) -> None:
    i, j = ref._PAIRS[k]
    r = ref.nearest(11 * Q, 10)
    y = ref.radial(k, r)
    v, q = ref.evaluate(7 * Q, (i, j), (Z, (r, 0, 0)))
    assert v == (y.rep - y.att) << 19
    jx = ref.nearest(200 * (y.dr - y.da), 4096)
    assert q == ((jx, 0, 0), (-jx, 0, 0))
    assert ref.evaluate(7 * Q, (j, i), (Z, (r, 0, 0))) == (v, q)
    assert ref.evaluate(7 * Q, (i, j), (Z, (2 * Q, 0, 0))) == (0, (Z, Z))
    assert ref.evaluate(7 * Q, (i, j), (Z, Z))[1] == (Z, Z)


def test_wrap_ties_energy_and_undo() -> None:
    for a, m in enumerate(ref.MASS):
        p = (64 * m, 192 * m, -320 * m)
        f = ref.Frame(14 * Q, (a,), (Z,), (p,))
        assert f.step().x == ((0, 2, 14 * Q - 2),)
        assert f.step().undo() == f
        assert f.cross() == Fraction(sum(v * v for v in p), m << 69)
    with pytest.raises(ValueError):
        f.undo()


def test_three_edge_reach_periodicity_and_order() -> None:
    sp = (2, 1, 2, 2, 0)
    results: list[tuple[int, ref.Vectors]] = []
    for box in (14 * Q, 70 * Q, 4096 * Q):
        for off in (0, box // 2, Q):
            x = tuple(((ref.nearest(v * Q, 100) + off) % box, off, off) for v in (-123, 0, 119, 283, 388))
            frame = ref.Frame(box, sp, x, (Z,) * 5)
            assert frame.step().undo() == frame
            v, j = ref.evaluate(box, sp, x)
            results.append((v, j))
            assert all(sum(d) == 0 for d in zip(*j, strict=True))
            assert ref.evaluate(box, sp[::-1], x[::-1]) == (v, j[::-1])
            assert ref.evaluate(box, sp, x[:4] + ((x[4][0] + Q // 16, off, off),))[1][0] == j[0]
            changed = (*x[:3], ((x[3][0] + Q // 16) % box, off, off), x[4])
            assert ref.evaluate(box, sp, changed)[1][0] != j[0]
    assert len(set(results)) == 1


def line(sp: ref.Species, coords: tuple[int, ...]) -> tuple[int, int, int]:
    box = 16 * Q
    x = tuple((v % box, 0, 0) for v in coords)
    v, j = ref.evaluate(box, sp, x)
    live = prod.Frame(box, sp, x, (Z,) * len(sp)).forces()
    assert v == live.potential
    return v, j[0][0], live.kick[0][0]


def test_rounding_witnesses() -> None:
    # Characterize the two readings at 2d8db97. Update production expectations
    # deliberately if a future ruleset changes this arithmetic.
    assert line((2, 2, 2), (0, 1073746417, 8804687550)) == (433483782804102184960, -1225148961845, -1225148961844)
    assert line((2, 2, 2, 1), (0, 1073741854, 8804682987, 14817637201)) == (
        430628773833110716416,
        -1225156356208,
        -1225156356207,
    )


def test_zero_share_witness() -> None:
    a = line((2, 2, 2, 0), (0, 1073741841, 8804682974, -2 * Q - 1))
    b = line((2, 2, 2, 0), (0, 1073741841, 8804682974, -2 * Q - 2))
    assert a[:2] == b[:2] == (433486585953415331840, -1225156381238)
    assert (a[2], b[2]) == (-1225156381237, -1225156381238)


@pytest.mark.parametrize(
    "sp,points,bit,left,right",
    [
        ((2, 2, 2), (0, 4724469422, 9878430177), audit.SLOPE, -2831386823, -2831386824),
        ((2, 2, 2, 1), (0, 4724464114, 9878424869, 15891379083), audit.DOUBLE, -2414385878, -2414385877),
        ((2, 2, 2, 0), (0, 4724464503, 9878425258, -2 * Q - 1), audit.HALO, -2831426208, -2831426207),
    ],
)
def test_one_bit_at_a_time(sp: ref.Species, points: tuple[int, ...], bit: int, left: int, right: int) -> None:
    g = audit.Geometry("minimal", 16 * Q, sp, tuple((v % (16 * Q), 0, 0) for v in points))
    assert audit.diagnostic(g, 0) == ref.evaluate(g.box, g.s, g.x)[1]
    assert audit.diagnostic(g, audit.ALL) == audit.production(g)[1]
    assert audit.diagnostic(g, audit.ALL ^ bit)[0][0] == left
    assert audit.diagnostic(g, audit.ALL)[0][0] == right
    assert line(sp, points)[1:] == (left, right)
    assert amended.evaluate(g.box, g.s, g.x) == audit.production(g)
    if bit == audit.HALO:
        moved = (*points[:-1], -2 * Q - 2)
        assert line(sp, moved) == (line(sp, points)[0], left, left)
        # The axial move changes the floor radius. The transverse move
        # changes the squared distance by just one and leaves isqrt intact.
        x, _, _ = g.x[-1]
        for last in ((x - 1, 0, 0), (x, 1, 0)):
            outside = g._replace(x=(*g.x[:-1], last))
            v, j = amended.evaluate(g.box, g.s, outside.x)
            assert (v, j) == audit.production(outside)
            assert v == audit.production(g)[0] and j[0][0] == left and j[-1] == Z


def clock_frame(t: int, a: int, b: int) -> ref.Frame:
    m = 2048 * Q
    return ref.Frame(4096 * Q, (1, 2, 2), ((m, m, m), (m + a, m, m), (m + b, m, m)), (Z, Z, Z), t)


def test_clock_inclusive_deadline_extra_window_and_guard() -> None:
    watch = audit.Clock(6)
    assert watch.outcome(clock_frame(0, 2 * Q, 3 * Q)) is None and watch.contact == 0
    assert watch.outcome(clock_frame(30175, Q, 4 * Q)) is None
    assert watch.outcome(clock_frame(30175 + 20116, Q, 4 * Q)) is None
    assert watch.outcome(clock_frame(30175 + 20117, Q, 4 * Q)) == 1
    watch = audit.Clock(6)
    assert watch.outcome(clock_frame(301750, 3 * Q, 4 * Q)) == 3


def test_clock_break_at_equality() -> None:
    watch = audit.Clock(6)
    assert watch.outcome(clock_frame(0, Q, 4 * Q)) is None
    assert watch.window == (1, 0)
    assert watch.outcome(clock_frame(1, Q, 3 * Q)) is None
    assert watch.window is None
    assert watch.outcome(clock_frame(30175, 2 * Q, 3 * Q)) == 2


def test_case6_exchange_one_tick() -> None:
    """Case 6, index 100. Common last state before the two rounding choices separate."""
    f = ref.Frame(
        4096 * Q,
        (1, 2, 2),
        (
            (8788837881467, 8796207366752, 8795439029795),
            (8791368438603, 8792259308135, 8797085147814),
            (8794406184715, 8800539132496, 8795600255173),
        ),
        (
            (-481985918871, 718941642802, -1062905858040),
            (-2089053235806, -2719902352533, 1833886771007),
            (2571039154677, 2000960709731, -770980912967),
        ),
        3542,
    )
    live = prod.Frame(f.box, f.s, f.x, f.p, f.tick)
    v, j = ref.evaluate(f.box, f.s, f.x)
    assert live.forces().potential == v == -3786783203138732032
    assert (j[0][0], live.forces().kick[0][0]) == (62830955, 62830954)
    assert f.cross() - live.energy() == Fraction(-1021511053370095, 1444477441333423004255780864)
    blind, expected = f.step(), live.step()
    assert blind.x == expected.x and blind.tick == expected.tick == 3543
    assert [a - b for v1, v2 in zip(blind.p, expected.p, strict=True) for a, b in zip(v1, v2, strict=True)] == [
        2,
        0,
        0,
        0,
        0,
        0,
        -2,
        0,
        0,
    ]
    assert audit.same(audit.staged_step(f), expected)
    corrected = amended.Frame(f.box, f.s, f.x, f.p, f.tick)
    assert corrected.cross() == live.energy()
    step = corrected.step()
    assert (step.tick, step.x, step.p) == (expected.tick, expected.x, expected.p)
    assert step.undo() == corrected
    assert blind.undo() == f and expected.undo() == live
