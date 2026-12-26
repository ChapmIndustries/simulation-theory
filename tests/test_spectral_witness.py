"""Independent hop-three witness for XB-4 same-edge sign reversal."""

from dataclasses import replace
from fractions import Fraction

import pytest

from experiments import walk_plasma4 as xb4
from simtheory.contracts.rational_phase_walk import FULL, PHASE_OFF

Pair = tuple[int, int]


def multiply(a: Pair, b: Pair) -> Pair:
    x, y = a
    u, v = b
    return x * u - y * v, x * v + y * u


def rotation(w: int, kicks: int) -> Pair:
    # No first current, so the second unrounded angle is twice the first.
    a = round(Fraction(-355 * kicks * w * 3**17, 1808 * 2**44))
    z = (1, 0)
    for j in range(17, 5, -1):
        d = (0, 1, -1)[a % 3]
        a = (a - d) // 3
        r = 3**j
        z = multiply(z, (r * r + 1, 0) if not d else multiply((r, d), (r, d)))
    assert a == 0
    return z


@pytest.mark.parametrize("m", range(4))
@pytest.mark.parametrize("mode", range(3))
def test_hop_three_edge_zero(m: int, mode: int) -> None:
    pos = xb4.launch(m, mode)
    neg = replace(pos.cfg, pulse=tuple((-x, -y) for x, y in pos.cfg.pulse)).start()
    for t in range(4):
        if t:
            pos, neg = pos.step(), neg.step()
        assert pos.B == neg.B
        if t < 3:
            assert pos.j[0][0] + neg.j[0][0] == pos.e[0][0] + neg.e[0][0] == 0

    # With the carrier removed, the mixer has diagonal u=(1+i)/2 and
    # off-diagonal u*. For hop-two inputs A,B to the third mixer, its
    # two output weights are (|A|²+|B|²)/2 ∓ Im(A B*). Sum over signs.
    # The density terms cancel between endpoints. The interference at
    # node 0 cancels by reflection. At node 1 the u² and (u*)² terms
    # leave Re[Q0 Q1 (P0* P2 - P0 P1*)], with P,Q the first two links.
    w = xb4.pattern(m)
    k = int(mode != PHASE_OFF)
    p0, p1, p2 = (rotation(x, k) for x in w[:3])
    q = multiply(rotation(w[0], 2 * k), rotation(w[1], 2 * k))
    left = multiply(q, multiply((p0[0], -p0[1]), p2))[0]
    right = multiply(q, multiply(p0, (p1[0], -p1[1])))[0]
    # Each unit-weight channel carries n/4. Four links give divisor D^4.
    expected = Fraction(9 * (left - right), 256 * (p0[0] ** 2 + p0[1] ** 2) ** 2)
    assert (expected > 0) if m and k else (expected == 0)
    assert Fraction(pos.j[0][0] + neg.j[0][0], pos.B) == expected
    assert Fraction(pos.e[0][0] + neg.e[0][0], pos.B) == (-expected if mode == FULL else 0)
