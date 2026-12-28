"""Independent, integer WalkSlab v0.1. Source: CONTRACT_WalkSlab_v0.1.md.

All fields and onboard energy are unreduced numerators over 4**n.
Settings are static. The sole positional state is the port number.
"""
from dataclasses import dataclass
from typing import NamedTuple

LAW = 0x5250000A
M = 1 << 32
Row = tuple[int, ...]


@dataclass(frozen=True, slots=True)
class Settings:
    period: int
    length: int
    fuel: int
    width: int
    origin: int
    start: int

    def __post_init__(self):
        if any(type(v) is not int for v in self.record()):
            raise TypeError("integer settings required")
        if self.period % 2 or not 4 <= self.period <= 64:
            raise ValueError("invalid period")
        if self.fuel < 0 or self.width < 2 or not 0 <= self.length <= self.width:
            raise ValueError("invalid fuel, width or length")
        if not (0 <= self.origin < self.width and 0 <= self.start < self.width):
            raise ValueError("noncanonical column")
        if self.active(self.origin) and self.active(self.origin + 1):
            raise ValueError("both track endpoints in plasma")

    def record(self):
        return self.period, self.length, self.fuel, self.width, self.origin, self.start

    def active(self, i):
        return (i - self.start) % self.width < self.length

    def xy(self, m):
        return ((self.origin + (m >= self.period // 2)) % self.width,
                min(m, self.period - 1 - m))


@dataclass(frozen=True, slots=True)
class State:
    n: int
    m: int
    k: int
    X: Row
    Y: Row
    B: Row
    p: Row

    @property
    def D(self):
        return 1 << (2 * self.n)

    def header(self, c):
        return self.n, self.m, *c.xy(self.m), self.k

    def records(self, c):
        """Six LF-terminated decimal records, in the contract's order."""
        rows = c.record(), self.header(c), self.X, self.Y, self.B, self.p
        return ''.join(' '.join(map(str, row)) + '\n' for row in rows).encode('ascii')


def genesis(c: Settings) -> State:
    zero = (0,) * c.width
    return State(0, 0, c.fuel, zero, zero, zero, zero)


class Energy(NamedTuple):
    """Doubled energy numerators with common denominator 4 D^2."""
    ex: int
    ey: int
    magnetic: int
    curl: int
    kinetic: int
    stagger: int
    onboard: int

    @property
    def field(self):
        return self.ex + self.ey + self.magnetic + self.curl

    @property
    def total(self):
        return sum(self)


def energy(c: Settings, a: State) -> Energy:
    ex = ey = b2 = by = pp = py = 0
    for i, (x, y, b, p) in enumerate(zip(a.X, a.Y, a.B, a.p, strict=True)):
        ex += x*x
        ey += y*y
        b2 += b*b
        by += b * (y - a.Y[(i+1) % c.width])
        if c.active(i):
            pp += p*p
            py -= p*y
    return Energy(4*ex, 4*ey, 16*b2, 4*by, pp, py, 4*a.D*a.k)


def local_h(c: Settings, a: State, i: int) -> int:
    """H_i only. K is handled at the occupied column in the audit."""
    x, y, b, p = a.X[i], a.Y[i], a.B[i], a.p[i]
    ce = a.Y[(i+1) % c.width] - y
    return 4*(x*x + y*y + b*(4*b - ce)) + (p*(p-y) if c.active(i) else 0)


def step(c: Settings, a: State) -> State:
    """Trusted parent. Gather from the two nearest neighbours, then pay."""
    w = c.width
    d = 4*a.D
    b = tuple(4*a.B[i] + a.Y[i] - a.Y[(i+1) % w] for i in range(w))
    # Store p'/4 at successor scale until the final write.
    kick = tuple(a.p[i] - a.Y[i] if c.active(i) else 0 for i in range(w))
    x = [4*v for v in a.X]
    y = [4*v + b[i-1] - b[i] + kick[i] for i, v in enumerate(a.Y)]

    h = c.period // 2 - 1
    letter = ('N'*h + 'E' + 'S'*h + 'W')[a.m]
    s = 1 if letter in 'NE' else -1
    if letter in 'EW':
        j, old, free = c.origin, a.X, x
    else:
        j, old, free = c.xy(a.m)[0], a.Y, y
    proposed = free[j] - s*d
    budget = 4*a.k + s*(4*old[j] + proposed)
    m, k = a.m, 4*a.k
    if budget >= 0:
        free[j] = proposed
        m, k = (m+1) % c.period, budget
    result = State(a.n+1, m, k, tuple(x), tuple(y), b, tuple(4*v for v in kick))
    audit(c, a, result)
    return result


class Violation(ValueError):
    """A failed transition identity, including the column when applicable."""


def audit(c: Settings, a: State, z: State) -> None:
    """Check difference equations and both local balances without replaying step."""
    w = c.width
    if z.n != a.n+1 or z.k < 0 or any(type(t) is not int for t in (z.n, z.m, z.k)):
        raise Violation("header")
    if any(type(r) is not tuple or len(r) != w for r in (z.X, z.Y, z.B, z.p)):
        raise Violation("row shape")
    d = z.D
    nxt = (a.m+1) % c.period
    if z.m not in (a.m, nxt):
        raise Violation("port")
    moved = z.m == nxt
    ox, oy = c.xy(a.m)
    tx, ty = c.xy(nxt)
    nx = tx if moved else ox
    horiz = oy == ty
    tail = c.origin if horiz else ox
    sign = (1 if ox == c.origin else -1) if horiz else ty-oy
    old = 4*(a.X if horiz else a.Y)[tail]
    new = (z.X if horiz else z.Y)[tail]
    # On refusal, the observed new field lacks the proposed current.
    cost_adjusted = 4*a.k + sign*(old + new) - (0 if moved else d)
    if moved != (cost_adjusted >= 0):
        raise Violation("affordability")
    j = sign if moved else 0
    work = 4*d*j*(old+new)
    if 4*d*(z.k - 4*a.k) != work:
        raise Violation("onboard work")
    before, after = 4*d*(4*a.k), 4*d*z.k
    transport = 0
    if horiz and moved:
        transport = after if sign > 0 else -before

    def flux(i):
        r = (i+1) % w
        return 4*z.B[i]*(4*a.Y[r] + z.Y[r])

    left = flux(w-1)
    total = after - before
    for i in range(w):
        x, y, b, p = z.X[i], z.Y[i], z.B[i], z.p[i]
        if any(type(v) is not int for v in (x, y, b, p)):
            raise Violation(("row type", i))
        if b - 4*a.B[i] != a.Y[i] - a.Y[(i+1) % w]:
            raise Violation(("Faraday", i))
        if p != (4*(a.p[i]-a.Y[i]) if c.active(i) else 0) or abs(p) > M*d:
            raise Violation(("kick or donor bound", i))
        current = d*j if i == tail else 0
        if x - 4*a.X[i] != (-current if horiz else 0):
            raise Violation(("X", i))
        if 4*(y - 4*a.Y[i] + b - z.B[i-1] + (0 if horiz else current)) != p:
            raise Violation(("Y", i))
        if x - z.X[i-1] != d*((i == nx) - (i == c.origin)):
            raise Violation(("Gauss", i))
        delta = local_h(c, z, i) - 16*local_h(c, a, i)
        total += delta
        right = flux(i)
        balance = delta + right - left
        if balance + (work if i == tail else 0):
            raise Violation(("field and plasma work", i))
        balance += after*(i == nx) - before*(i == ox)
        balance += transport*((i == c.origin) - ((i-1) % w == c.origin))
        if balance:
            raise Violation(("combined local energy", i))
        left = right
    if total or sum(z.B) != 4*sum(a.B):
        raise Violation("row energy or magnetic sum")
