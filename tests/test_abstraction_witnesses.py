"""OF A4–A7. Exercise the public law on the supplied geometric witnesses."""

from __future__ import annotations

import math
from fractions import Fraction

from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import ABSTRACTION, abstraction, bond_order, carbon, mixed, nitrogen
from simtheory.contracts.reactive_subcycle import Vecs

Q, U, BOX = b.Q, b.U, 20 * b.Q
H, O, C, N = b.H, b.O, carbon.C, nitrogen.N


def line(*milli: int) -> Vecs:
    return tuple((BOX // 2 + b.nearest(x * Q, 1000), BOX // 2, BOX // 2) for x in milli)


def test_a4_half_occupied_oxygen() -> None:
    # The second O-H is halfway through its contact switch. Its occupancy
    # is 1/2 and so is the cubic of that occupancy. Partial coordination
    # must interpolate the atomic and occupied terms AND push on the far H.
    sp = (C, H, O, H)
    edges = mixed.neighbours(BOX, line(0, 1060, 2600, 4150))
    before = bond_order.evaluate(sp, edges)
    after = abstraction.evaluate(sp, edges)
    t = (1.8 - 1.54) / 0.5
    y = t * t * (3 - 2 * t)
    atomic = -0.343 * 256 / 27 * y**3 * (1 - y)
    occupied = 0.932 * y
    delta = (after.potential - before.potential) / U
    assert math.isclose(delta, (atomic + occupied) / 2, abs_tol=2e-8)
    # d switch / d occupancy = 1.5 and d occupancy / d distance = -3 / Å.
    impulse = (after.kick[3][0] - before.kick[3][0]) / (1 << 28)
    assert math.isclose(impulse, 4.5 * (occupied - atomic), abs_tol=2e-7)


def test_a5_nitrogen_is_not_carbon() -> None:
    edges = mixed.neighbours(BOX, line(0, 1040, 2400))
    sp = (N, H, H)
    assert abstraction.evaluate(sp, edges) == bond_order.evaluate(sp, edges)
    control = (C, H, H)
    assert abstraction.evaluate(control, edges).potential < bond_order.evaluate(control, edges).potential


def test_a6_permanent_nitrogen_mark() -> None:
    sp = (N, O)
    edges = mixed.neighbours(BOX, line(0, 1150))
    active, spectator = (2, 9), (6, 9)
    assert mixed.marks(sp, 0, 2000, active) == (2, -1)
    assert mixed.marks(sp, 0, 2000, spectator) == (6, -1)
    open_pair = abstraction.evaluate(sp, edges, ids=active)
    closed = abstraction.evaluate(sp, edges, ids=spectator)
    assert open_pair.bonds == ((0, 1),) and open_pair.potential < 0
    assert closed.bonds == () and closed.potential > 0
    assert closed.kick[0][0] < 0 and closed.kick[0][0] == -closed.kick[1][0]
    assert closed == bond_order.evaluate(sp, edges, ids=spectator)


def test_a7_genesis_stagger() -> None:
    p = ((3, 2, -5), (-1, 4, 7), (-2, -6, -2))
    frame = abstraction.Frame(BOX, (C, H, O), line(0, 1060, 2580), p, seed=18, temperature=2500)
    kick = frame.forces().kick
    assert any(v != b.ZERO for v in kick)
    start = ABSTRACTION.start(frame, Fraction(1, 10))
    for i, momentum in enumerate(start.frame.p):
        for j, value in enumerate(momentum):
            assert value == 16 * p[i][j] + 7 * kick[i][j]
