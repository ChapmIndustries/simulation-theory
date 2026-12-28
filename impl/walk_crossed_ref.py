"""Independent XB-8 state evolution (FB). Python integers, no project imports.

A state is a full map from centred (X,Y) to four tuples of 128 coefficients,
in E,N,W,S order. Entry k multiplies z**k. The common denominator relative
to the launch is implicit, 2**t. This module never evaluates a complex float.
"""
from dataclasses import dataclass
from operator import add, neg, sub

Poly = tuple[int, ...]
Site = tuple[int, int]
Cell = tuple[Poly, Poly, Poly, Poly]
State = dict[Site, Cell]
ZERO = (0,) * 128
DIRECTIONS = ((1, 0), (0, 1), (-1, 0), (0, -1))


@dataclass(frozen=True)
class Case:
    L: int
    e: int
    b: int
    w: int

    def __post_init__(self):
        if self.L not in (16, 32) or self.b * self.L % 256:
            raise ValueError("unsupported box or nonperiodic links")
        if self.w != {16: 20, 32: 28}[self.L]:
            raise ValueError("unexpected window")

    def sites(self):
        axis = range(-self.L // 2, self.L // 2)
        for y in axis:
            for x in axis:
                yield x, y

    def move(self, point: Site, d: int) -> Site:
        x, y = point
        dx, dy = DIRECTIONS[d]
        h = self.L // 2
        return (x + dx + h) % self.L - h, (y + dy + h) % self.L - h


CASES = (
    Case(16, 1, 16, 20), Case(16, 2, 16, 20), Case(16, -1, 16, 20),
    Case(16, 1, -16, 20), Case(32, 1, 8, 28), Case(16, 0, 16, 20),
    Case(32, 0, 8, 28), Case(16, 1, 0, 20), Case(16, 0, 0, 20),
)


def phase(p: Poly, k: int) -> Poly:
    """Multiply by z**k. A wrapped prefix acquires one extra minus."""
    if p is ZERO:
        return ZERO
    blocks, shift = divmod(k, 128)
    cut = 128 - shift
    if blocks % 2:
        return p[cut:] + tuple(map(neg, p[:cut]))
    return tuple(map(neg, p[cut:])) + p[:cut]


def _monomial(a: int, c: int, k: int) -> Poly:
    """(a + i*c) z**k. Form both signed powers directly."""
    out = [0] * 128
    for power, value in ((k, a), (k + 64, c)):
        q, r = divmod(power, 128)
        out[r] += -value if q % 2 else value
    return tuple(out)


def _seeds(case: Case, point: Site) -> tuple[Poly, Poly]:
    """Combine levels before streaming. Return 1000*(h0+h1), l0*h0+l1*h1."""
    x, y = point
    n = 2 * case.L
    r2 = x*x + y*y
    a = ((1 << 16) * (n - 3)**r2) // n**r2
    m, u, v, p, q = {
        16: (274, 907, 422, 729, 685),
        32: (187, 952, 306, 859, 513),
    }[case.L]
    k = (case.b * x * y) // 2
    h0 = 1000 * a
    re = m * x * a
    im = -m * y * a * (1 if case.b > 0 else -1)
    local = _monomial(1000 * (h0 + re), 1000 * im, k)
    remote = _monomial(u*h0 + p*re - q*im, v*h0 + p*im + q*re, k)
    return local, remote


def link(case: Case, gauge: str, t: int, point: Site, d: int) -> int:
    """Exponent of a directed hop, using the positive edge's tail."""
    if gauge not in ("A", "B") or t < 0:
        raise ValueError("invalid gauge or tick")
    forward = d < 2
    x, y = point if forward else case.move(point, d)
    electric = -case.e * t
    if gauge == "A":
        value = (electric, case.b * x)[d % 2]
    else:
        value = (electric - case.b * y, 0)[d % 2]
    return value if forward else -value


def reframe(case: Case, state: State) -> State:
    return {(x, y): tuple(phase(p, -case.b * x * y) for p in cell)
            for (x, y), cell in state.items()}


def launch(case: Case, gauge: str) -> State:
    if gauge not in ("A", "B"):
        raise ValueError("invalid gauge")
    if not case.b:
        state = {r: (ZERO,) * 4 for r in case.sites()}
        state[0, 0] = (_monomial(1, 0, 0),) * 4
        return state
    seeds = {r: _seeds(case, r) for r in case.sites()}
    state = {}
    for r, (local, _) in seeds.items():
        # For arrival slot d its source lies in direction d. Invert the
        # link leaving r to get the phase back to r. S alone has no coin.
        cell = []
        for d in range(4):
            src = case.move(r, d)
            incoming = phase(seeds[src][1], -link(case, "A", 0, r, d))
            cell.append(tuple(map(sub, local, incoming)))
        state[r] = tuple(cell)
    return state if gauge == "A" else reframe(case, state)


def reflect(cell: Cell) -> Cell:
    """Raw 2G via opposite-pair sums and differences, independent per power."""
    e, n, w, s = cell
    horizontal = tuple(map(add, e, w))
    vertical = tuple(map(add, n, s))
    ew = tuple(map(sub, e, w))
    ns = tuple(map(sub, n, s))
    return (tuple(map(sub, vertical, ew)), tuple(map(sub, horizontal, ns)),
            tuple(map(add, vertical, ew)), tuple(map(add, horizontal, ns)))


def step(case: Case, gauge: str, t: int, state: State) -> State:
    """Simultaneously scatter the old slice into a new, fully occupied map."""
    if len(state) != case.L ** 2:
        raise ValueError("expected a full slice")
    arrivals = {r: [None] * 4 for r in case.sites()}
    for r in case.sites():
        for d, outgoing in enumerate(reflect(state[r])):
            dest = case.move(r, d)
            slot = (d + 2) % 4
            k = link(case, gauge, t, r, d)
            arrivals[dest][slot] = phase(outgoing, k)
    return {r: tuple(cell) for r, cell in arrivals.items()}
