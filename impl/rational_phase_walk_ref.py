"""Independent RationalPhaseWalk v0.1. Only the contract and XB-3 registration.

Scatter all 64 channels, measure at edge endpoints, then verify and compress
the carrier. The two passive accounts never take part in the scatter.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from hashlib import blake2b
from struct import pack

Pair = tuple[int, int]
Cell = tuple[Pair, Pair, Pair, Pair]
Grid = tuple[Cell, ...]
Edges = tuple[Pair, ...]
INJECTION = ((1, 0), (0, -1), (1, 0), (0, -1))
PULSES = ((1 << 30, 17), (1 << 31, 17), (1 << 30, 18))
UPPER = 65544
SITES = range(16)


def require(ok: bool, what: str) -> None:
    if not ok:
        raise ValueError(what)


def whole(*values: int) -> None:
    if any(type(x) is not int for x in values):
        raise TypeError("plain integers required")


def nearest_even(n: int, d: int) -> int:
    whole(n, d)
    require(d > 0, "divisor")
    k, r = divmod(n, d)
    return k + int(2 * r > d or (2 * r == d and k % 2 == 1))


def rotation(Q: int, a: int) -> tuple[int, int, int]:
    whole(Q, a)
    require(Q in (1 << 30, 1 << 31) and 256 * abs(a) <= Q, "bin")
    u = 2 * Q
    b, c, D = (u - a) * (u + a), 2 * a * u, u * u + a * a
    require(b * b + c * c == D * D, "rotation norm")
    return b, c, D


def site(x: int, y: int) -> int:
    return x % 4 + 4 * (y % 4)


def adjacent(u: int, dx: int, dy: int) -> int:
    return site(u % 4 + dx, u // 4 + dy)


RIGHT, UP, LEFT, DOWN = (
    tuple(adjacent(u, dx, dy) for u in SITES)
    for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1))
)


def expand(origin: Cell) -> Grid:
    phases = [origin]
    for _ in range(3):
        phases.append(tuple((-im, re) for re, im in phases[-1]))
    return tuple(phases[(u % 4 - u // 4) % 4] for u in SITES)


def scatter(grid: Grid, b: int, c: int) -> Grid:
    arrivals = [[] for _ in SITES]
    # Iterate channels first. Each translation is a permutation, so every
    # receiver appends exactly one pair per channel, including at the seam.
    for k, heads in enumerate((RIGHT, UP, LEFT, DOWN)):
        j = 2 * (k // 2)
        sign = 1 if k % 2 == 0 else -1
        imag = c if k in (0, 3) else -c
        for sender, head in enumerate(heads):
            (x, y), (v, w) = grid[sender][j : j + 2]
            X, Y = x + sign * v, y + sign * w
            arrivals[head].append((b * X - imag * Y, imag * X + b * Y))
    return tuple(tuple(row) for row in arrivals)


def magnitudes(grid: Grid) -> tuple[tuple[int, ...], ...]:
    # Pure arithmetic memoization within this call. No normalization or
    # reuse of an edge measurement. Signed rotations share scalar squares.
    squares = {}

    def square(x: int) -> int:
        k = abs(x)
        if k not in squares:
            squares[k] = k * k
        return squares[k]

    return tuple(tuple(square(x) + square(y) for x, y in row) for row in grid)


def crossings(weights: tuple[tuple[int, ...], ...], C: int) -> Edges:
    return tuple(
        (
            C * (weights[RIGHT[u]][0] - weights[u][2]),
            C * (weights[UP[u]][1] - weights[u][3]),
        )
        for u in SITES
    )


def divergence(edges: Edges, u: int) -> int:
    x, y = edges[u]
    return (x - edges[LEFT[u]][0]) + (y - edges[DOWN[u]][1])


def encode(x: int) -> bytes:
    whole(x)
    size = (x.bit_length() + 7) // 8
    return pack("<BI", int(x < 0), size) + abs(x).to_bytes(size, "little")


@dataclass(frozen=True, slots=True)
class Slice:
    s: int
    Q: int
    p: int
    mode: int
    t: int
    L: int
    U: int
    V: int
    W: int
    I: int
    origin: Cell
    B: int = field(init=False, repr=False)
    weights: tuple[int, ...] = field(init=False, repr=False)
    rho: int = field(init=False, repr=False)
    beta: int = field(init=False, repr=False)
    j: Pair = field(init=False, repr=False)

    @classmethod
    def start(cls, s: int, Q: int, p: int, mode: int = 0) -> Slice:
        return cls(s, Q, p, mode, 0, 1, 1, 0, 0, 0, INJECTION)

    @property
    def increment(self) -> int:
        return 2 * self.Q.bit_length()

    @property
    def C(self) -> int:
        return (self.s * self.s) << (self.p - 8)

    def __post_init__(self) -> None:
        whole(
            self.s,
            self.Q,
            self.p,
            self.mode,
            self.t,
            self.L,
            self.U,
            self.V,
            self.W,
            self.I,
        )
        require(self.s in (1, 2, 3) and (self.Q, self.p) in PULSES, "setting")
        require(self.mode in (0, 1, 2), "mode")
        t = self.t
        require(0 <= t <= (UPPER - 1) // self.increment, "clock")
        bits = self.increment * t
        require(self.L > 0 and self.L.bit_length() == bits + 1, "L width")
        # Check the stated geometric envelope without constructing a power
        # with a denominator for every past step.
        require(self.L * (262144 - t) <= 1 << (bits + 18), "L envelope")
        wave = self.origin
        require(type(wave) is tuple and len(wave) == 4, "channels")
        for pair in wave:
            require(type(pair) is tuple and len(pair) == 2, "Gaussian pair")
            whole(*pair)
            require(max(x.bit_length() for x in pair) <= UPPER + 532, "component")
        if t == 0:
            require(
                (self.L, self.U, self.V, self.W, self.I, wave)
                == (1, 1, 0, 0, 0, INJECTION),
                "injection",
            )
        (ex, ey), (nx, ny), west, south = wave
        r = (-1) ** t
        require(west == (-r * ny, r * nx) and south == (r * ey, -r * ex), "reflection")
        H = (self.L * self.L) << t
        B = H << self.p
        weights = magnitudes((wave,))[0]
        require(sum(weights) == 4 * H, "norm")
        rho = self.C * sum(weights)
        beta = -self.s * self.s * (B >> 6)
        j = (self.C * (weights[0] - weights[2]), self.C * (weights[1] - weights[3]))
        require(rho == -beta and j[0] == -j[1], "charge or opposite flux")
        require(abs(self.U) <= H + t * rho, "field bound")
        require(
            2 * self.Q * abs(self.V) <= (self.Q // 128 + 1) * 904 * B, "angle bound"
        )
        require(self.W + self.U * self.U == H * H, "energy")
        require(self.I + j[0] == 0, "impulse")
        if self.mode:
            require(self.U == H and self.W == 0, "constant control field")
        if self.mode == 2:
            require(self.V == j[0] == 0 and self.L == 1 << bits, "phase-off")
        if self.mode == 1:
            require(self.V == -355 * t * H, "feedback-off link")
        for name, value in (
            ("B", B),
            ("rho", rho),
            ("beta", beta),
            ("weights", weights),
            ("j", j),
        ):
            object.__setattr__(self, name, value)

    def root(self) -> bytes:
        s2 = self.s**2
        fields = (
            0x52500001,
            4,
            4,
            355,
            904,
            256,
            UPPER,
            self.s,
            self.Q,
            self.p,
            self.mode,
            s2,
            256,
            -s2,
            64,
            4,
            64,
            self.t,
            self.t,
            self.L,
            self.U,
            self.V,
            self.W,
            self.I,
            *(z for pair in self.origin for z in pair),
        )
        payload = b"".join(map(encode, fields))
        return blake2b(payload, digest_size=32, person=b"st-rphase-v01").digest()

    def step(self) -> Step:
        require((self.t + 1) * self.increment < UPPER, "clock exhausted")
        h = self.V if self.mode == 2 else self.V - 355 * self.U
        a = nearest_even(self.Q * h, 904 * self.B)
        b, c, D = rotation(self.Q, a)
        f = 2 * D * D
        grid = scatter(expand(self.origin), b, c)
        weights = magnitudes(grid)
        edges = crossings(weights, self.C)
        F = f * self.U
        applied = edges if self.mode != 1 else ((0, 0),) * 16
        fields = tuple((F - ax, -F - ay) for ax, ay in applied)
        # Signed work on both axes. Neither this nor the support impulse
        # determines the field or any outgoing amplitude.
        x, y = fields[0]
        ax, ay = applied[0]
        work2 = (F + x) * ax + (y - F) * ay
        require(work2 % 2 == 0, "fractional credit")
        new = Slice(
            self.s,
            self.Q,
            self.p,
            self.mode,
            self.t + 1,
            self.L * D,
            x,
            f * h,
            f * f * self.W + work2 // 2,
            f * (self.I + self.j[0]) - edges[0][0],
            grid[0],
        )
        require(new.B == f * self.B, "field scale")
        require(grid == expand(new.origin), "carrier")
        require(fields == ((x, -x),) * 16, "field geometry")
        require(edges == (new.j,) * 16, "crossing geometry")
        densities = tuple(self.C * sum(row) for row in weights)
        old = f * self.rho
        continuity = tuple(densities[u] - old + divergence(edges, u) for u in SITES)
        gauss = tuple(divergence(fields, u) - densities[u] - new.beta for u in SITES)
        require(not any(continuity), "continuity")
        require(not any(gauss), "Gauss")
        return Step(new, a, b, c, D, f, grid, edges, fields, gauss, continuity)


@dataclass(frozen=True, slots=True)
class Step:
    state: Slice
    a: int
    b: int
    c: int
    D: int
    f: int
    grid: Grid
    currents: Edges
    fields: Edges
    gauss: tuple[int, ...]
    continuity: tuple[int, ...]
