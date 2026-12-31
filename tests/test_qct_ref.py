"""Small deterministic tests. No raw data, native extension or full long run."""

import math
from fractions import Fraction

import pytest

from impl import qct_ref as q
from simtheory.contracts.reactive_md import ADAPTIVE, ATCT, TRANSFER


def line(*tenths: int) -> q.Positions:
    return tuple((v * q.Q // 10, 0, 0) for v in tenths)


def sample(o: q.Observer, t: int, x: q.Positions) -> int | None:
    # Piecewise constant synthetic frames. No motion, hence no outgoing exit.
    return o.observe(t, x, ((0, 0, 0),) * len(x))


def test_mixed_star_public_blocks() -> None:
    # Worked v0.9 example exercises an actual HH/OH competition, unlike launch.
    coords = tuple((q.BOX // 2 + round(x * q.Q), q.BOX // 2, q.BOX // 2) for x in (-0.74, 0, 0.96))
    f = q.bend.State(q.BOX, (q.H, q.H, q.O), coords, (q.bend.ZERO,) * 3)
    assert q.impulse(9, f).potential - q.impulse(8, f).potential == -80128044570175865
    for code in (6, 8, 9):
        g = q.bend.State(f.box, f.species, f.x, q.sub.scale(q.impulse(code, f).kick, -1))
        cycle = q.sub.Subcycle(8, g)
        band = Fraction(1, 10)
        if code == 6:
            boundary = ADAPTIVE.State.genesis(cycle, band)
            expected = ADAPTIVE.apply_block(boundary, fast=False)
        elif code == 8:
            expected = ATCT.apply_block(ATCT.genesis(cycle, band))
        else:
            expected = TRANSFER.apply_block(TRANSFER.genesis(cycle, band))
        for _ in range(8):
            g = q.advance(g, q.impulse(code, g))
        assert expected.cycle.frame == g


def test_launch_and_stagger() -> None:
    a = q.launch(8, 1, 1000, 0)
    other = q.launch(9, 1, 1000, 0)
    assert a.digest() == other.digest() == q.launch(8, 1, 1000, 0).digest()
    assert (a.b, a.energy) == (other.b, other.energy)
    assert a.b == pytest.approx(2.3423003686070203, abs=1e-14, rel=0)
    assert a.energy == pytest.approx(0.1320589628375736, abs=1e-14, rel=0)
    assert a.digest() != q.launch(8, 1, 1000, 1).digest()
    assert q.DT / 8 * (q.HOLD - 1) < 200 <= q.DT / 8 * q.HOLD
    for law in (6, 8, 9):
        f = q.launch(law, 1, 1000, 0).frame
        assert f.momentum() == (0, 0, 0)
        assert all(q.dsq(f.x[0], x) > (2 * q.Q + 1) ** 2 for x in f.x[1:])
        for _ in range(3):
            ev = q.impulse(law, f)
            g = q.advance(f, ev)
            for i, s in enumerate(f.species):
                for d in range(3):
                    p = f.p[i][d] + 2 * ev.kick[i][d]
                    assert g.p[i][d] == p
                    assert g.x[i][d] == f.x[i][d] + q.bend.nearest(p, 128 * q.MASS[s])
            if law == 6:
                assert g == q.sub.Subcycle(8, f).step().frame
            f = g


def test_departure_at_h2_oh_shell() -> None:
    # Intact H2 and OH, with equal transverse mass centroids. Shift the
    # OH centroid one coordinate tick past the registered 4 Å shell.
    h, o = q.MASS[q.H], q.MASS[q.O]
    dy = q.Q // (h + o)

    def frame(gap: int) -> q.Positions:
        return ((0, -3 * q.Q // 8, 0), (0, 3 * q.Q // 8, 0), (gap, -h * dy, 0), (gap, o * dy, 0))

    outward = ((-1, 0, 0), (-1, 0, 0), (1, 0, 0), (1, 0, 0))
    obs = q.Observer(0)
    assert obs.observe(1, frame(4 * q.Q), outward) is None
    assert obs.observe(2, frame(4 * q.Q + 1), outward) == 0


def test_diatomic_thermal_components() -> None:
    # Reconstruct translation from the actual integer launch, including the J lift.
    a = q.launch(8, 1, 1500, 4)
    f = a.frame
    p = q.bend.plus(f.p, q.impulse(8, f).kick)
    va = [v / (16 * q.MASS[1] * q.Q * q.DT) for v in p[0]]
    ratio = q.MASS[1] / (2 * q.MASS[0])
    assert va[0] > 0 and va[1:] == [0, 0]
    assert q.CM * (q.MASS[1] / 1024) * (1 + ratio) * va[0] ** 2 / 2 == pytest.approx(a.energy, rel=1e-9)
    r = [u - v for u, v in zip(f.x[1], f.x[2])]
    dv = [u - v for u, v in zip(p[1], p[2])]
    projection = sum(x * y for x, y in zip(r, dv))
    assert 0 < projection**2 < sum(x * x for x in r) * sum(y * y for y in dv)
    transverse = math.hypot(*(f.x[0][j] - (f.x[1][j] + f.x[2][j]) / 2 for j in (1, 2))) / q.Q
    assert abs(transverse - a.b) < 2 / q.Q


@pytest.mark.parametrize(
    ("case", "ch", "xyz"),
    [
        (0, 1, (-10, 10, 0, 45)),
        (0, 1, (-10, 45, 0, 10)),
        (1, 2, (0, 40, 10)),
        (2, 3, (0, 40, 10)),
        (3, 4, (0, 50, 60, 10)),
        (3, 5, (0, 8, 40, 52)),
        (4, 6, (40, -10, 10, 0, 52)),
        (4, 6, (0, 40, 60, 12, 50)),
    ],
)
def test_permuted_products(case: int, ch: int, xyz: tuple[int, ...]) -> None:
    obs = q.Observer(case)
    x = line(*xyz)
    assert sample(obs, 0, x) is None
    assert obs.separated & (1 << ch)
    assert sample(obs, q.HOLD - 1, x) is None and obs.valid == 0
    assert sample(obs, q.HOLD, x) == 1 and obs.valid == 1 << ch


def test_water_swap_cannot_pool_clocks() -> None:
    obs = q.Observer(0)
    x = line(-10, 45, 0, 10)
    y = line(45, -10, 0, 10)
    sample(obs, 0, x)
    sample(obs, q.HOLD - 1, x)
    assert sample(obs, q.HOLD, y) is None
    assert sample(obs, q.HOLD + 1, y) is None
    assert obs.valid == 0
    assert sample(obs, 2 * q.HOLD, y) == 1
    assert obs.stats()[7] == 2


def test_residence_identity_then_exchange() -> None:
    obs = q.Observer(2)
    a, b, c = line(-10, 0, 13), line(6, 0, 13), line(23, 0, 13)
    sample(obs, 0, a)
    sample(obs, 100, b)
    assert sample(obs, q.HOLD, c) is None and obs.valid == 0
    assert sample(obs, q.HOLD + 100, c) is None and obs.valid == 128
    x = line(35, 0, 45)
    assert sample(obs, q.HOLD + 101, x) is None
    assert sample(obs, 2 * q.HOLD + 101, x) == 1 and obs.valid == 136


def test_separation_reset_and_bond_hysteresis() -> None:
    obs = q.Observer(1)

    def point(t: int, gap: int, bond: int = q.Q) -> None:
        sample(obs, t, ((0, 0, 0), (-bond, 0, 0), (gap, 0, 0)))

    threshold = 22 * q.Q // 10
    point(0, threshold)
    assert obs.seen == 4 and not obs.separated
    point(1, threshold + 1)
    point(2, 2 * q.Q + 1, 16 * q.Q // 10)
    assert obs.clocks[0].start == 1
    point(3, 2 * q.Q)
    point(4, threshold)
    assert obs.clocks[0].start == -1
    point(5, threshold + 1)
    point(6, threshold + 1, 18 * q.Q // 10 + 1)
    point(7, threshold + 1, 16 * q.Q // 10)
    assert obs.clocks[0].start == -1
    point(8, threshold + 1, 13 * q.Q // 10)
    assert obs.clocks[0].start == 8 and obs.clocks[0].runs == 3


def test_summary_decoder_is_separate_from_replay() -> None:
    row = ["0"] * len(q.FIELDS)
    row[6], row[8], row[14] = str(q.WINDOW + 10), "10", str(q.HOLD)
    assert q.decode(2, row) == (2, 128)
    # The decoder deliberately ignores both fate columns.
    row[7], row[12] = "1", "8"
    assert q.decode(2, row) == (2, 128)
    row[13] = str(q.HOLD)
    assert q.decode(2, row) == (1, 136)
    a = row.copy()
    a[4], a[5], a[8] = "0.0", "1e-20", "11"
    assert q.differences(a, row) == ["E", "contact"]


def test_window_and_timeout() -> None:
    near, far = line(0, -10, 20), line(0, -10, 30)
    obs = q.Observer(1)
    sample(obs, 0, near)
    assert sample(obs, q.WINDOW, far) is None
    assert sample(obs, q.WINDOW + q.HOLD - 1, far) is None
    assert sample(obs, q.WINDOW + q.HOLD, far) == 1
    late = q.Observer(1)
    sample(late, 0, near)
    assert sample(late, q.WINDOW + 1, far) == 2 and late.separated == 0
    assert sample(q.Observer(1), 10 * q.WINDOW, line(0, 40, 48)) == 3
