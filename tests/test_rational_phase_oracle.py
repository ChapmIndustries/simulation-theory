"""XB-3 cross-check against an explicit 16-site torus with rational amplitudes."""

from fractions import Fraction as F
from itertools import product

import pytest

from simtheory.contracts.rational_phase_walk import FEEDBACK_OFF, FULL, PHASE_OFF, RationalPhaseWalk

Point = tuple[int, int]
Pair = tuple[F, F]
Edges = dict[tuple[Point, int], F]
BOX = tuple(product(range(4), range(4)))
AXES = (0, 1)
PORTS = range(4)


def neighbor(u: Point, d: int) -> Point:
    dx, dy = ((1, 0), (0, 1), (-1, 0), (0, -1))[d]
    return (u[0] + dx) % 4, (u[1] + dy) % 4


def divergence(edges: Edges, u: Point) -> F:
    return sum((edges[u, d] - edges[neighbor(u, d + 2), d] for d in AXES), F())


def coin(a: Pair, b: Pair, sign: int) -> Pair:
    return a[0] + sign * b[0], a[1] + sign * b[1]


def weight(z: Pair) -> F:
    return z[0] * z[0] + z[1] * z[1]


def hop(z: Pair, angle: F, q: int) -> Pair:
    # Cayley quotient (1+i h)/(1-i h), with independent Fraction rounding.
    h = F(round(q * angle), 2 * q)
    c, b = (1 - h * h) / (1 + h * h), 2 * h / (1 + h * h)
    return c * z[0] - b * z[1], b * z[0] + c * z[1]


@pytest.mark.parametrize(
    "s,q,p,mode",
    [
        (1, 2**30, 17, FULL),
        (2, 2**31, 17, FULL),
        (3, 2**30, 18, FULL),
        (3, 2**30, 17, FEEDBACK_OFF),
        (2, 2**30, 17, PHASE_OFF),
    ],
)
def test_explicit_torus(s: int, q: int, p: int, mode: int) -> None:
    w = RationalPhaseWalk.start(s, q, p, mode)
    powers = ((F(1), F()), (F(), F(1)), (F(-1), F()), (F(), F(-1)))
    cells = {u: [powers[(u[0] - u[1] - d % 2) % 4] for d in PORTS] for u in BOX}
    k, e0 = F(s * s, 256), F(1, 2**p)
    rho = {u: 4 * k for u in BOX}
    field: Edges = {(u, d): e0 if d == 0 else -e0 for u in BOX for d in AXES}
    theta = {edge: F() for edge in field}
    credit = {u: F() for u in BOX}
    for t in range(7):
        assert w.t == t and w.B == 2 ** (p + t) * w.L**2
        for u in BOX:
            assert cells[u] == [(F(x, w.L), F(y, w.L)) for x, y in w.site(*u)]
            assert rho[u] == 4 * k and divergence(field, u) == rho[u] - 4 * k
            assert credit[u] == F(w.W, w.B**2) == e0**2 - F(w.U, w.B) ** 2
            for d in AXES:
                assert field[u, d] == (-1) ** d * F(w.U, w.B)
                assert theta[u, d] == (-1) ** d * F(w.V, 904 * w.B)
        if t == 6:
            break

        rate = k / 2 ** (t + 1)
        if mode != PHASE_OFF:
            theta = {edge: a - F(355, 904) * field[edge] for edge, a in theta.items()}
        mixed = {u: [coin(z[i], z[i + 1], sign) for i in (0, 2) for sign in (1, -1)] for u, z in cells.items()}
        # Count crossings by scattering each sender's weights before transport.
        flux = {edge: F() for edge in field}
        for u, ports in mixed.items():
            for d, z in enumerate(ports):
                tail = u if d < 2 else neighbor(u, d)
                flux[tail, d % 2] += (1 if d < 2 else -1) * rate * weight(z)

        # Gather amplitudes at each destination from the four adjacent sources.
        for u in BOX:
            for d in PORTS:
                src = neighbor(u, (d + 2) % 4)
                angle = theta[src, d] if d < 2 else -theta[u, d - 2]
                cells[u][d] = hop(mixed[src][d], angle, q)
        for u in BOX:
            new = rate * sum(map(weight, cells[u]), F())
            assert new - rho[u] + divergence(flux, u) == 0
            rho[u] = new
            for d in AXES:
                received = weight(cells[neighbor(u, d)][d]) - weight(cells[u][d + 2])
                assert flux[u, d] == rate * received
                source = F() if mode == FEEDBACK_OFF else flux[u, d]
                old = field[u, d]
                field[u, d] -= source
                credit[u] += (old + field[u, d]) * source / 2
        w = w.step()
