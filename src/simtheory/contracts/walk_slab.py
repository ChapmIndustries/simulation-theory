"""XB-10, a guided charged walk and a cold slab in the row-invariant sector.

One identical walker per row. Positions refer to the representative that
started at y=0. All fields, momenta and onboard K have divisor 4**tick.
No material grant rounding, external pulse, field projection or work sink.
"""
from __future__ import annotations

from dataclasses import dataclass

from .lattice_em import MASS

RULE = 0x5250000A
HEIGHT = 32
Row = tuple[int, ...]


class Violation(ValueError):
    """A transition is outside the registered sector or violates its law."""


def check(ok: bool, label: str) -> None:
    if not ok:
        raise Violation(label)


@dataclass(frozen=True)
class Setup:
    period: int
    length: int
    fuel: int = 4096
    width: int = 1320
    origin: int = 650
    start: int = 670

    def __post_init__(self) -> None:
        check(all(type(i) is int for i in vars(self).values()), "integer settings")
        check(4 <= self.period <= 2 * HEIGHT and self.period % 2 == 0, "track period")
        check(self.fuel >= 0 and self.length >= 0 and self.width >= 5, "domain")
        check(0 <= self.origin < self.width - 1 and 0 <= self.start <= self.width - self.length,
              "track or slab outside row")
        # Any horizontal crossing is on a zero-density link. Vertical
        # crossings may overlap plasma, including the left slab face.
        check(not (self.start <= self.origin and self.origin + 1 < self.start + self.length),
              "longitudinal plasma outside sector")

    def active(self, x: int) -> bool:
        return self.start <= x < self.start + self.length


@dataclass(frozen=True)
class State:
    tick: int
    phase: int
    x: int
    y: int
    k: int
    ex: Row
    ey: Row
    b: Row
    p: Row

    @property
    def d(self) -> int:
        return 1 << (2 * self.tick)


def initial(g: Setup) -> State:
    z = (0,) * g.width
    return State(0, 0, g.origin, 0, g.fuel, z, z, z, z)


def port(period: int, phase: int) -> tuple[int, int]:
    half = period // 2
    if phase == half - 1:
        return 1, 0
    if phase == period - 1:
        return -1, 0
    return (0, 1) if phase < half else (0, -1)


def propose(g: Setup, s: State) -> State:
    """Pure stencil and local funded shift. No verifier totals enter the map."""
    d = s.d * 4
    y = s.ey
    b = tuple(4 * v + y[i] - y[(i + 1) % g.width] for i, v in enumerate(s.b))
    p = tuple(4 * (v - y[i]) if g.active(i) else 0 for i, v in enumerate(s.p))
    ex = [v * 4 for v in s.ex]
    ey = [4 * v + b[i - 1] - b[i] + p[i] // 4 for i, v in enumerate(y)]
    dx, dy = port(g.period, s.phase)
    edge = s.x + min(dx, 0)
    old, free = (s.ex, ex) if dx else (y, ey)
    sign = dx + dy
    candidate = free[edge] - sign * d
    k = 4 * s.k + sign * (4 * old[edge] + candidate)
    if k < 0:
        k, dx, dy, phase = 4 * s.k, 0, 0, s.phase
    else:
        free[edge] = candidate
        phase = (s.phase + 1) % g.period
    return State(s.tick + 1, phase, s.x + dx, (s.y + dy) % HEIGHT, k,
                 tuple(ex), tuple(ey), b, p)


def _site_energy(x: int, y: int, right: int, b: int, p: int) -> int:
    # Numerator of doubled field plus kinetic energy in units of 1/(4 D²).
    # p is zero outside the slab. The final product includes the stagger.
    return 4 * (x * x + y * y + b * (4 * b + y - right)) + p * (p - y)


def accounts(s: State) -> tuple[int, int, int, int]:
    """Onboard, field, bare kinetic, kinetic stagger, all over 4 D²."""
    field = sum(_site_energy(x, y, s.ey[(i + 1) % len(s.ey)], b, 0)
                for i, (x, y, b) in enumerate(zip(s.ex, s.ey, s.b, strict=True)))
    return (4 * s.d * s.k, field, sum(v * v for v in s.p),
            -sum(v * y for v, y in zip(s.p, s.ey, strict=True)))


def _validate(g: Setup, s: State) -> None:
    check(all(type(v) is int for v in (s.tick, s.phase, s.x, s.y, s.k)), "integer header")
    check(s.tick >= 0 and s.k >= 0 and 0 <= s.phase < g.period, "clock or credit")
    half = g.period // 2
    check(s.x == g.origin + int(s.phase >= half) and
          s.y == (s.phase if s.phase < half else g.period - 1 - s.phase), "orbit")
    for row in (s.ex, s.ey, s.b, s.p):
        check(type(row) is tuple and len(row) == g.width and all(type(v) is int for v in row),
              "integer plane")
    check(sum(s.b) == 0, "magnetic flux")
    d = s.d
    for i, v in enumerate(s.ex):
        if v - s.ex[i - 1] != d * ((i == s.x) - (i == g.origin)):
            raise Violation("Gauss")
        if s.p[i] and (not g.active(i) or abs(s.p[i]) > MASS * d):
            raise Violation("carrier domain")


def audit(g: Setup, s: State, t: State) -> None:
    """Verify one edge from a trusted parent, including stationary refusals.

    Work and transport are priced from the crossing, independently of the
    observed energy change. Verification does not call propose() or port().
    """
    _validate(g, s)
    _validate(g, t)
    check(t.tick == s.tick + 1, "tick")
    d = t.d
    half = g.period // 2
    east, west = s.phase == half - 1, s.phase == g.period - 1
    hx = int(east) - int(west)
    hy = 0 if hx else (1 if s.phase < half else -1)
    edge = min(s.x, s.x + hx)
    # Reconstruct the cost with an independent second-difference stencil.
    if hx:
        cost = d - 8 * hx * s.ex[edge]
    else:
        y = s.ey[edge]
        lap = s.ey[edge - 1] + s.ey[(edge + 1) % g.width] - 2 * y
        grant = s.p[edge] - y if g.active(edge) else 0
        cost = d - hy * (8 * y + 4 * (s.b[edge - 1] - s.b[edge]) + lap + grant)
    move = 4 * s.k >= cost
    check(t.phase == (s.phase + move) % g.period, "funding")
    dx, dy = (hx, hy) if move else (0, 0)
    check((t.x, t.y) == (s.x + dx, (s.y + dy) % HEIGHT), "shift")
    work = dx * (4 * s.ex[edge] + t.ex[edge]) + dy * (4 * s.ey[edge] + t.ey[edge])
    check(t.k - 4 * s.k == work, "walker work")
    # Flux for a westbound charge carries OLD K to the tail before work.
    # An eastbound charge carries NEW K away from its tail after work.
    transport = 4 * d * (t.k if dx == 1 else -4 * s.k if dx == -1 else 0)
    total = 4 * d * t.k
    before = 16 * d * s.k
    w = g.width
    flux_in = 4 * t.b[-1] * (t.ey[0] + 4 * s.ey[0])
    for i in range(w):
        r = (i + 1) % w
        jx, jy = (dx, dy) if i == edge else (0, 0)
        if (i == t.x) - (i == s.x) + jx - (dx if i - 1 == edge else 0):
            raise Violation("continuity")
        if t.b[i] - 4 * s.b[i] != s.ey[i] - s.ey[r]:
            raise Violation("Faraday")
        if t.p[i] != (4 * (s.p[i] - s.ey[i]) if g.active(i) else 0):
            raise Violation("kick")
        if t.ex[i] != 4 * s.ex[i] - jx * d:
            raise Violation("Ampere x")
        if 4 * (t.ey[i] - 4 * s.ey[i] - t.b[i - 1] + t.b[i] + jy * d) != t.p[i]:
            raise Violation("Ampere y")
        old = 16 * _site_energy(s.ex[i], s.ey[i], s.ey[r], s.b[i], s.p[i])
        new = _site_energy(t.ex[i], t.ey[i], t.ey[r], t.b[i], t.p[i])
        outgoing = 4 * t.b[i] * (4 * s.ey[r] + t.ey[r])
        residual = new - old + outgoing - flux_in
        if residual != (-4 * d * work if i == edge else 0):
            raise Violation("local field and plasma work")
        if i == t.x:
            residual += 4 * d * t.k
        if i == s.x:
            residual -= 16 * d * s.k
        residual += transport * ((i == edge) - (i - 1 == edge))
        if residual:
            raise Violation("local total including transport")
        total += new
        before += old
        flux_in = outgoing
    check(total == before == 4 * d * d * g.fuel, "global energy")


def step(g: Setup, s: State) -> State:
    t = propose(g, s)
    audit(g, s, t)
    return t
