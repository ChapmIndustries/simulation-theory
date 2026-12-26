"""XB-4 cross-check by scattering in the identity gauge on a rectangular torus."""

from fractions import Fraction as F

import pytest

from simtheory.contracts.rational_phase_walk import FEEDBACK_OFF, FULL, PHASE_OFF
from simtheory.contracts.walk_waves import Mesh, Setup

Pair = tuple[F, F]
Field = dict[tuple[int, int], F]
W, H = 8, 4
SITES = range(W * H)
UNITS = ((F(1), F()), (F(), F(1)), (F(-1), F()), (F(), F(-1)))


def move(i: int, d: int) -> int:
    dx, dy = ((1, 0), (0, 1), (-1, 0), (0, -1))[d]
    return (i % W + dx) % W + W * ((i // W + dy) % H)


def loop(i: int) -> tuple[tuple[tuple[int, int], int], ...]:
    right, up = move(i, 0), move(i, 1)
    corner = move(up, 0)
    return (((i, right), 1), ((right, corner), 1), ((up, corner), -1), ((i, up), -1))


def faraday(e: Field, b: list[F]) -> list[F]:
    return [b[i] - sum((s * e[a] for a, s in loop(i)), F()) / 4 for i in SITES]


def energy(e: Field, b: list[F]) -> F:
    # Staggered magnetic product. The second factor is one half-step ahead of E.
    return (sum((x * x for x in e.values()), F()) + 4 * sum((x * y for x, y in zip(b, faraday(e, b))), F())) / 2


def mul(a: Pair, b: Pair) -> Pair:
    return a[0] * b[0] - a[1] * b[1], a[1] * b[0] + a[0] * b[1]


def rotation(theta: F) -> Pair:
    # Greedy high-to-low ternary expansion, with Fraction's own rounding.
    remainder = round(3**17 * theta / 2)
    z = UNITS[0]
    for j in range(6, 18):
        place = 3 ** (17 - j)
        digit = round(F(remainder, place))
        assert abs(digit) <= 1
        remainder -= digit * place
        u = F(digit, 3**j)
        z = mul(z, ((1 - u * u) / (1 + u * u), 2 * u / (1 + u * u)))
    assert remainder == 0 and z[0] ** 2 + z[1] ** 2 == 1
    return z


@pytest.mark.parametrize("mode", [FULL, FEEDBACK_OFF, PHASE_OFF])
def test_curl_scatter(mode: int) -> None:
    pulse = tuple(((i * 7) % 13 - 6, (i * i + 2) % 9 - 4) for i in SITES)
    frames = tuple(((3, 4), (0, -5), (-4, 3), (5, 0), (4, -3))[i % 5] for i in SITES)
    box = Setup(Mesh(W, H), 17, 2, mode, frames, 5, pulse).start()
    gauge = [(F(x, 5), F(y, 5)) for x, y in frames]
    psi = [[UNITS[(i % W - i // W - d % 2) % 4] for d in range(4)] for i in SITES]
    e = {(i, move(i, d)): F(pulse[i][d], 2**17) for i in SITES for d in range(2)}
    b = [F() for _ in SITES]
    theta = dict.fromkeys(e, F())
    initial, work = energy(e, b), F()
    for t in range(1, 6):
        if mode != PHASE_OFF:
            theta = {a: h - F(355, 904) * e[a] for a, h in theta.items()}
        links = {a: rotation(h) for a, h in theta.items()}
        rate = F(4, 256 * 2**t)
        crossed = dict.fromkeys(e, F())
        incoming = [[UNITS[0]] * 4 for _ in SITES]
        for i, ports in enumerate(psi):
            for d in range(4):
                j = move(i, d)
                edge, sign = ((i, j), 1) if d < 2 else ((j, i), -1)
                a, c = ports[d & 2], ports[(d & 2) + 1]
                k = 1 - 2 * (d % 2)
                x, y = a[0] + k * c[0], a[1] + k * c[1]
                crossed[edge] += sign * rate * (x * x + y * y)
                r, s = links[edge]
                incoming[j][d] = mul((x, y), (r, sign * s))
        psi = incoming
        b = faraday(e, b)
        assert any(b)
        old, e = e, e.copy()
        for i in SITES:
            for edge, sign in loop(i):
                e[edge] += sign * b[i]
        if mode != FEEDBACK_OFF:
            for edge, current in crossed.items():
                e[edge] -= current
                work += (old[edge] + e[edge]) * current / 2
        assert energy(e, b) + work == initial
        box = box.step()
        assert box.t == t and box.B == 2 ** (17 + t) * box.L**2
        for i in SITES:
            assert F(box.b[i], box.B) == b[i]
            density = rate * sum((x * x + y * y for x, y in psi[i]), F())
            assert F(box.rho[i], box.B) == density
            for d, (re, im) in enumerate(box.psi[i].psi):
                assert (F(re, box.L), F(im, box.L)) == mul(gauge[i], psi[i][d])
            for d in range(2):
                edge = (i, move(i, d))
                assert F(box.j[i][d], box.B) == crossed[edge]
                assert F(box.v[i][d], 904 * box.B) == theta[edge]
                assert F(box.e[i][d], box.B) == e[edge]
