"""RationalPhaseWalk v0.2. Positive links at their tails, plaquettes at lower left."""

from __future__ import annotations

from dataclasses import dataclass, field
from hashlib import blake2b
from math import prod

from simtheory.contracts.rational_phase_walk import (
    FEEDBACK_OFF,
    FULL,
    PHASE_OFF,
    REST,
    SETTINGS,
    GInt,
    Orbit,
    encode,
    link,
    nearest_even,
    rotate,
)

RULE = 0x52500002
CAP = 136
RADII = tuple(3**j for j in range(17, 5, -1))
D = prod(r * r + 1 for r in RADII)
LIMIT = (3 ** len(RADII) - 1) // 2
Vec = tuple[int, int]
Edges = tuple[Vec, ...]
Ints = tuple[int, ...]
Links = tuple[tuple[GInt, GInt], ...]
Around = tuple[int, int, int, int]


def require(ok: bool, why: str) -> None:
    if not ok:
        raise ValueError(why)


def integers(*values: int) -> None:
    if any(type(v) is not int for v in values):
        raise TypeError("plain integers only")


def shaped(value: tuple[object, ...], n: int) -> None:
    require(type(value) is tuple and len(value) == n, "immutable shape")


def vectors(data: Edges, size: int) -> None:
    shaped(data, size)
    for pair in data:
        shaped(pair, 2)
        integers(*pair)


def mul(a: GInt, b: GInt) -> GInt:
    x, y = a
    u, v = b
    return x * u - y * v, x * v + y * u


def bar(a: GInt) -> GInt:
    return a[0], -a[1]


def norm(a: GInt) -> int:
    x, y = a
    return x * x + y * y


def ternary(a: int) -> GInt:
    """Unit numerator over fixed D. All twelve positions participate, including zeros."""
    integers(a)
    require(abs(a) <= LIMIT, "phase overflow")
    z = (1, 0)
    for r in RADII:
        a, digit = divmod(a + 1, 3)
        d = digit - 1
        z = mul(z, (r * r + 1 - 2 * d * d, 2 * r * d))
    require(a == 0 and norm(z) == D * D, "rotation")
    return z


@dataclass(frozen=True, slots=True)
class Mesh:
    w: int
    h: int
    diagonal: int = 0
    near: tuple[Around, ...] = field(init=False)

    def __post_init__(self) -> None:
        integers(self.w, self.h, self.diagonal)
        require(all(4 <= n <= 128 and n % 4 == 0 for n in (self.w, self.h)), "carrier box")
        require(self.diagonal == 0 or (self.diagonal == 1 and self.w == self.h), "quotient")
        near = []
        for y in range(1 if self.diagonal else self.h):
            for x in range(self.w):
                i = self.index
                near.append((i(x + 1, y), i(x, y + 1), i(x - 1, y), i(x, y - 1)))
        object.__setattr__(self, "near", tuple(near))

    def index(self, x: int, y: int) -> int:
        integers(x, y)
        return (x - y) % self.w if self.diagonal else x % self.w + self.w * (y % self.h)

    def div(self, a: Edges, i: int) -> int:
        _, _, left, down = self.near[i]
        return a[i][0] - a[left][0] + a[i][1] - a[down][1]

    def curl(self, a: Edges, i: int) -> int:
        right, up, _, _ = self.near[i]
        return a[right][1] - a[i][1] - a[up][0] + a[i][0]

    def dual(self, b: Ints, i: int) -> Vec:
        _, _, left, down = self.near[i]
        return b[i] - b[down], b[left] - b[i]


@dataclass(frozen=True, slots=True)
class Setup:
    mesh: Mesh
    p: int
    s: int
    mode: int
    frames: Edges
    F: int
    pulse: Edges
    q: int = 0

    def __post_init__(self) -> None:
        require(type(self.mesh) is Mesh, "mesh")
        integers(self.p, self.s, self.mode, self.F, self.q)
        require(8 <= self.p <= 64 and 1 <= self.s <= 3, "charge units")
        require(self.mode in (FULL, FEEDBACK_OFF, PHASE_OFF), "mode")
        n = len(self.mesh.near)
        vectors(self.frames, n)
        vectors(self.pulse, n)
        require(1 <= self.F < 65536 and all(norm(g) == self.F**2 for g in self.frames), "gauge frame")
        require(all(abs(v) <= 1 << self.p for edge in self.pulse for v in edge), "initial field")
        if self.q:
            require((self.q, self.p) in SETTINGS and self.mesh == Mesh(4, 4), "legacy mesh")
            require(self.frames == ((1, 0),) * n and self.pulse == ((1, -1),) * n, "legacy preparation")

    def initial(self) -> tuple[Orbit, ...]:
        sites = []
        for i, g in enumerate(self.frames):
            k = i % self.mesh.w - i // self.mesh.w
            a, b, c, d = (mul(g, rotate(z, k)) for z in REST)
            sites.append(Orbit((a, b, c, d)))
        return tuple(sites)

    def start(self) -> Box:
        n = len(self.frames)
        e = tuple((x * self.F**2, y * self.F**2) for x, y in self.pulse)
        return Box(self, 0, self.F, self.initial(), e, (0,) * n, ((0, 0),) * n)


def mixed(a: GInt, b: GInt, sign: int) -> GInt:
    return a[0] + sign * b[0], a[1] + sign * b[1]


def transport(psi: tuple[Orbit, ...], links: Links, near: Around, i: int) -> Orbit:
    r, u, l, d = near
    return Orbit(
        (
            mul(mixed(*psi[l].psi[:2], 1), links[l][0]),
            mul(mixed(*psi[d].psi[:2], -1), links[d][1]),
            mul(mixed(*psi[r].psi[2:], 1), bar(links[i][0])),
            mul(mixed(*psi[u].psi[2:], -1), bar(links[i][1])),
        )
    )


def flux(psi: tuple[Orbit, ...], mesh: Mesh, scale: int) -> Edges:
    return tuple(
        (scale * (psi[r].weights[0] - psi[i].weights[2]), scale * (psi[u].weights[1] - psi[i].weights[3]))
        for i, (r, u, _, _) in enumerate(mesh.near)
    )


@dataclass(frozen=True, slots=True)
class Box:
    cfg: Setup
    t: int
    L: int
    psi: tuple[Orbit, ...]
    e: Edges
    b: Ints
    v: Edges
    B: int = field(init=False)
    rho: Ints = field(init=False)
    j: Edges = field(init=False)

    def __post_init__(self) -> None:
        require(type(self.cfg) is Setup, "setup")
        c = self.cfg
        m = c.mesh
        n = len(m.near)
        integers(self.t, self.L)
        require(0 <= self.t <= CAP and 0 < self.L and self.L.bit_length() <= 64000, "budget")
        if c.q:
            bits = 2 * c.q.bit_length() * self.t
            require(
                self.L.bit_length() == bits + 1 and ((1 << 18) - self.t) * self.L <= 1 << (bits + 18), "legacy scale"
            )
        else:
            require(self.L == c.F * (D * c.F**2) ** self.t, "common scale")
        shaped(self.psi, n)
        require(all(type(o) is Orbit for o in self.psi), "spinors")
        vectors(self.e, n)
        vectors(self.v, n)
        shaped(self.b, n)
        integers(*self.b)
        B = (self.L * self.L) << (self.t + c.p)
        object.__setattr__(self, "B", B)
        scale = c.s**2 << (c.p - 8)
        rho = tuple(scale * sum(o.weights) for o in self.psi)
        object.__setattr__(self, "rho", rho)
        object.__setattr__(self, "j", flux(self.psi, m, scale))
        mobile = c.s**2 * (B >> 6)
        require(sum(rho) == n * mobile, "total norm")
        for i, density in enumerate(rho):
            initial = m.div(c.pulse, i) * (B >> c.p)
            net = initial if c.mode == FEEDBACK_OFF else initial + density - mobile
            require(m.div(self.e, i) == net, "Gauss")
            for h in self.v[i]:
                phase(c.q, h, B)
        if c.mode == PHASE_OFF:
            require(not any(x or y for x, y in self.v), "phase switch")
        if self.t == 0:
            require(self.psi == c.initial() and not any(self.b) and not any(x or y for x, y in self.v), "genesis")
            require(self.e == tuple((x * c.F**2, y * c.F**2) for x, y in c.pulse), "pulse")

    def kick(self) -> tuple[Edges, Links, int]:
        """All positive links, with the physical phase between the two gauge frames."""
        c = self.cfg
        gain = 0 if c.mode == PHASE_OFF else 355
        h = tuple((a - gain * x, b - gain * y) for (a, b), (x, y) in zip(self.v, self.e, strict=True))
        links = []
        # General transport always uses the compile-time product. Only the
        # uniform XB-3 encoding has a changing (provably equal) local D.
        den = phase(c.q, h[0][0], self.B)[1] if c.q else D
        for i, (r, u, _, _) in enumerate(c.mesh.near):
            x, dx = phase(c.q, h[i][0], self.B)
            y, dy = phase(c.q, h[i][1], self.B)
            require(dx == dy == den, "incompatible legacy link")
            tail = bar(c.frames[i])
            links.append((mul(mul(c.frames[r], x), tail), mul(mul(c.frames[u], y), tail)))
        return h, tuple(links), den * c.F**2

    def step(self) -> Box:
        require(self.t < CAP, "tick budget")
        c = self.cfg
        m = c.mesh
        h, links, den = self.kick()
        f = 2 * den**2
        psi = tuple(transport(self.psi, links, near, i) for i, near in enumerate(m.near))
        j = flux(psi, m, c.s**2 << (c.p - 8))
        b = []
        for i, old in enumerate(self.b):
            drop, rem = divmod(f * m.curl(self.e, i), 4)
            require(rem == 0, "Faraday scale")
            b.append(f * old - drop)
        mag = tuple(b)
        e = []
        for i, (x, y) in enumerate(self.e):
            ax, ay = (0, 0) if c.mode == FEEDBACK_OFF else j[i]
            cx, cy = m.dual(mag, i)
            e.append((f * x + cx - ax, f * y + cy - ay))
        v = tuple((f * x, f * y) for x, y in h)
        out = Box(c, self.t + 1, den * self.L, psi, tuple(e), mag, v)
        audit(self, out, f)
        return out

    def state_root(self) -> bytes:
        c = self.cfg
        m = c.mesh
        digest = blake2b(digest_size=32, person=b"st-rphase-wave02")
        for value in (RULE, m.w, m.h, m.diagonal, c.p, c.s, c.mode, c.q, c.F, self.t, self.L):
            digest.update(encode(value))
        for i, spin in enumerate(self.psi):
            for pair in (c.frames[i], c.pulse[i], self.e[i], self.v[i], *spin.psi):
                digest.update(encode(pair[0]))
                digest.update(encode(pair[1]))
            digest.update(encode(self.b[i]))
        return digest.digest()


def phase(q: int, h: int, B: int) -> tuple[GInt, int]:
    integers(q, h, B)
    if q:
        x, y, d = link(q, nearest_even(q * h, 904 * B))
        return (x, y), d
    return ternary(nearest_even(RADII[0] * h, 1808 * B)), D


def audit(old: Box, new: Box, f: int) -> None:
    """Check the signed local balances and the factored shadow-energy identity."""
    c = old.cfg
    m = c.mesh
    require(new.cfg == c and new.t == old.t + 1 and new.B == f * old.B, "clock or scale")
    residual = 0
    sx = sy = 0
    for i, (_, _, l, d) in enumerate(m.near):
        jx, jy = new.j[i]
        require(new.rho[i] - f * old.rho[i] + m.div(new.j, i) == 0, "continuity")
        x, y = old.e[i]
        nx, ny = new.e[i]
        z = new.b[i]
        require(4 * (z - f * old.b[i]) == -f * m.curl(old.e, i), "Faraday")
        gain = 355 if c.mode != PHASE_OFF else 0
        vx, vy = old.v[i]
        require(new.v[i] == (f * (vx - gain * x), f * (vy - gain * y)), "unrounded kick")
        require(m.curl(new.v, i) == 4 * gain * z, "phase circulation")
        a, b = (0, 0) if c.mode == FEEDBACK_OFF else (jx, jy)
        dx, dy = nx - f * x + a, ny - f * y + b
        require((dx, dy) == (z - new.b[d], new.b[l] - z), "Ampere")
        residual += (nx + f * x) * dx + (ny + f * y) * dy
        residual -= z * (m.curl(new.e, i) + f * m.curl(old.e, i))
        # Total oriented flux equals momentum in the arriving streaming channels.
        east, north, west, south = new.psi[i].weights
        unit = c.s**2 << (c.p - 8)
        sx += jx - unit * (east - west)
        sy += jy - unit * (north - south)
    require(residual == 0 and sx == sy == 0, "work or streaming momentum")
