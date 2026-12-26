"""YC-1 pre-run predictions. Direct endpoints only. No ledger or time stepper."""

from __future__ import annotations

from functools import cache
from hashlib import sha256
from math import comb

from simtheory.contracts.backreaction import BackreactingBlock
from simtheory.contracts.closed_system import Accounts, ClosedBlock
from simtheory.contracts.lattice_em import MASS, RULESET_PLASMA, EMState
from simtheory.contracts.quantum_walk import ZERO
from simtheory.contracts.quantum_walk_gauge import GaugeWalk, Links, rotate

EAST = ((1, 0), ZERO, ZERO, ZERO)
N = 15
SITES = [(x, y) for y in range(N) for x in range(N)]
Vector = dict[tuple[int, int], tuple[int, int]]


def curl(v: Vector, x: int, y: int) -> int:
    u, w = v[x, y]
    return v[(x + 1) % N, y][1] - w + u - v[x, (y + 1) % N][0]


def green(t: int) -> tuple[Vector, Vector]:
    """Impulse polynomials for E and the unreduced potential, not a trajectory."""
    e = dict.fromkeys(SITES, ZERO)
    a = e.copy()
    for s in range(t):
        lag = t - 1 - s
        v = dict.fromkeys(SITES, ZERO)
        v[4 + s, 6] = (1024, 0)
        for k in range(lag + 1):
            f, g = comb(lag + k, 2 * k), comb(lag + k, 2 * k + 1)
            for site, (u, w) in v.items():
                ex, ey = e[site]
                ax, ay = a[site]
                e[site] = ex - f * u, ey - f * w
                a[site] = ax + g * u, ay + g * w
            if k < lag:
                c = {p: curl(v, *p) for p in SITES}
                v = {(x, y): (c[x, (y - 1) % N] - c[x, y], c[x, y] - c[(x - 1) % N, y]) for x, y in SITES}
                assert all(n % 4 == 0 for pair in v.values() for n in pair)
                v = {p: (u // 4, w // 4) for p, (u, w) in v.items()}
    assert all(n % 4 == 0 for pair in a.values() for n in pair)
    return e, {p: (u // 4, w // 4) for p, (u, w) in a.items()}


def packet(t: int, k: int, sheet: bool = False) -> BackreactingBlock:
    em = EMState.vacuum(N, N, RULESET_PLASMA)
    em.tick = t
    a = dict.fromkeys(SITES, ZERO)
    if sheet:
        for x, y in SITES:
            em.ex[y][x] = -k * len(range((x - 4) % N, t, N))
    elif k:
        e, a = green(t)
        for x, y in SITES:
            em.ex[y][x], em.ey[y][x] = e[x, y]
            em.bz[y][x] = curl(a, x, y)
    links = Links(*(tuple(tuple(a[x, y][d] % 4 for x in range(N)) for y in range(N)) for d in (0, 1)))
    rows = range(N) if sheet else [6]
    cells = {((4 + t) % N, y): EAST for y in rows}
    bg = tuple(tuple(-k if x == 4 and y in rows else 0 for x in range(N)) for y in range(N))
    return BackreactingBlock(em, GaugeWalk(links, cells, 1, t, 0, len(rows)), k, bg)


W, H, T = 7, 5, 200


@cache
def draw(tag: str, z: int) -> int:
    return sha256(f"YC-1/{tag}/{z}".encode("ascii")).digest()[0]


def radix(d: str, z: int) -> int:
    return 1 + draw("r" + d, z % (W if d == "x" else H)) % 32


def currents(d: str, z: int, s: int) -> tuple[int, int]:
    return 4 * radix(d, z - s) ** 2, 4 * radix(d, z + 1 + s) ** 2


@cache
def solution(d: str, z: int, t: int) -> tuple[int, int]:
    """R^n = ((a_n,b_n),(-b_n,h_n)). Evaluate the forced convolution."""
    a, b, h = (1, 0, -1, -1, 0, 1), (0, 1, 1, 0, -1, -1), (1, 1, 0, -1, -1, 0)
    p = 4 * (draw("p" + d, z) - 128)
    j = [sum(currents(d, z, s)) for s in range(t)]
    return (
        b[t % 6] * p - sum(a[m % 6] * v for m, v in enumerate(reversed(j))),
        h[t % 6] * p + sum(b[m % 6] * v for m, v in enumerate(reversed(j))),
    )


def delta(d: str, z: int, t: int) -> int:
    return (solution(d, z, t)[1] - solution(d, z, 0)[1]) // 4


def chi(x: int, y: int) -> int:
    return draw("chi", x % W + W * (y % H)) % 4


def arrival(x: int, y: int, tag: str) -> tuple[int, int]:
    horiz = tag in ("e", "w")
    sign = 1 if tag in ("e", "n") else -1
    d, n, end = ("x", W, x) if horiz else ("y", H, y)
    start = (end - sign * T) % n
    u, v = (start, y) if horiz else (x, start)
    phase = draw(tag, u + W * v) + sign * (chi(x, y) - chi(u, v))
    phase += sum(delta(d, (start + sign * s - (sign < 0)) % n, s + 1) for s in range(T))
    return rotate((radix(d, start), 0), phase)


def closed() -> ClosedBlock:
    em = EMState.vacuum(W, H, RULESET_PLASMA)
    em.tick = T
    links = Links(
        tuple(tuple((chi(x + 1, y) - chi(x, y) + delta("x", x, T)) % 4 for x in range(W)) for y in range(H)),
        tuple(tuple((chi(x, y + 1) - chi(x, y) + delta("y", y, T)) % 4 for x in range(W)) for y in range(H)),
    )
    plus, minus = {}, {}
    n0 = 0
    for y in range(H):
        for x in range(W):
            em.pos[y][x] = MASS
            em.ex[y][x], em.px[y][x] = solution("x", x, T)
            em.ey[y][x], em.py[y][x] = solution("y", y, T)
            plus[x, y] = (arrival(x, y, "e"), arrival(x, y, "n"), ZERO, ZERO)
            minus[x, y] = (ZERO, ZERO, arrival(x, y, "w"), arrival(x, y, "s"))
            n0 += radix("x", x) ** 2 + radix("y", y) ** 2
    for y in range(H):
        for x in range(W):
            rho = sum(4 * (radix(d, z - T) ** 2 - radix(d, z + T) ** 2) for d, z in (("x", x), ("y", y)))
            em.neg[y][x] = MASS + rho - em.divergence(x, y)
    wp = wm = energy = 0
    impulse, support = [], []
    for d, n, count in (("x", W, H), ("y", H, W)):
        unit = MASS * count
        p0 = [solution(d, z, 0)[1] for z in range(n)]
        energy += unit * sum(p * p for p in p0)
        impulse.append(2 * unit * sum(p0))
        support.append(2 * unit * (sum(p0) - sum(solution(d, z, T)[1] for z in range(n))))
        for z in range(n):
            for s in range(T):
                field = solution(d, z, s)[0] + solution(d, z, s + 1)[0]
                jp, jm = currents(d, z, s)
                wp += unit * field * jp
                wm += unit * field * jm
    return ClosedBlock(
        em,
        GaugeWalk(links, plus, 1, T, 0, n0),
        GaugeWalk(links, minus, -1, T, 0, n0),
        4,
        Accounts(wp, wm, 0, support[0], support[1]),
        (energy, impulse[0], impulse[1]),
    )


if __name__ == "__main__":
    for name, state in (
        ("packet", packet(1000, 0)),
        ("charged", packet(6, 1024)),
        ("sheet", packet(1000, 1024, True)),
        ("random", closed()),
    ):
        print(f"    {name} {state.em.tick} {state.state_root().hex()}")
