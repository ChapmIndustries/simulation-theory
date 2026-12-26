"""RationalPhaseWalk v0.1. Exact 4x4 plane-wave sector, one Hadamard per tick."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field

RULESET_RATIONAL_PHASE_WALK = 0x52500001
PERSON = b"st-rphase-v01"
FULL, FEEDBACK_OFF, PHASE_OFF = range(3)
BASE_Q = 1 << 30
SETTINGS = ((BASE_Q, 17), (2 * BASE_Q, 17), (BASE_Q, 18))
L_BITS = 8193 * 8
GInt = tuple[int, int]
Site = tuple[GInt, GInt, GInt, GInt]
REST: Site = ((1, 0), (0, -1), (1, 0), (0, -1))


def _require(ok: bool, reason: str) -> None:
    if not ok:
        raise ValueError(reason)


def _integers(*values: int) -> None:
    if any(type(x) is not int for x in values):
        raise TypeError("plain integers required")


def tick_cap(Q: int) -> int:
    _integers(Q)
    _require(Q in (BASE_Q, 2 * BASE_Q), "unsupported resolution")
    return (L_BITS - 1) // (2 * Q.bit_length())


def nearest_even(num: int, den: int) -> int:
    _integers(num, den)
    _require(den > 0, "positive divisor required")
    k, r = divmod(num, den)
    return k + int(2 * r > den or (2 * r == den and k % 2 == 1))


def link(Q: int, a: int) -> tuple[int, int, int]:
    """Return real and imaginary numerators and unreduced positive D."""
    _integers(Q, a)
    _require(Q in (BASE_Q, 2 * BASE_Q), "unsupported resolution")
    _require(abs(a) <= Q // 256, "link outside pilot")
    base = 4 * Q * Q
    b, c, D = base - a * a, 4 * Q * a, base + a * a
    _require(b * b + c * c == D * D, "nonunit link")
    return b, c, D


def rotate(z: GInt, turns: int) -> GInt:
    x, y = z
    return ((x, y), (-y, x), (-x, -y), (y, -x))[turns % 4]


def _hop(pair: tuple[GInt, GInt], sign: int, b: int, c: int) -> GInt:
    (x, y), (u, v) = pair
    r, j = x + sign * u, y + sign * v
    return b * r - c * j, b * j + c * r


@dataclass(frozen=True, slots=True)
class Orbit:
    """Four independent arrivals at the origin. Cache squares, never accept them as input."""

    psi: Site
    weights: tuple[int, int, int, int] = field(init=False)

    def __post_init__(self) -> None:
        _require(type(self.psi) is tuple and len(self.psi) == 4, "four channels")
        for z in self.psi:
            _require(type(z) is tuple and len(z) == 2, "Gaussian pair")
            _integers(*z)
            _require(all(v.bit_length() <= L_BITS + 532 for v in z), "amplitude budget")
        e, n, w, s = (r * r + i * i for r, i in self.psi)
        object.__setattr__(self, "weights", (e, n, w, s))

    @property
    def crossing(self) -> tuple[int, int]:
        e, n, w, s = self.weights
        return e - w, n - s


def balance(delta: int, x: int, y: int, left: int, down: int) -> None:
    """All operands in one integer scale. Used for continuity and Gauss."""
    _integers(delta, x, y, left, down)
    _require(delta + x - left + y - down == 0, "local balance")


def encode(v: int) -> bytes:
    _integers(v)
    size = (v.bit_length() + 7) // 8
    return bytes([int(v < 0)]) + size.to_bytes(4, "little") + abs(v).to_bytes(size, "little")


@dataclass(frozen=True, slots=True)
class RationalPhaseWalk:
    """Uniform x-edge values. The y-edge values are their negatives."""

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
    orbit: Orbit
    B: int = field(init=False)

    @classmethod
    def start(cls, s: int, Q: int = BASE_Q, p: int = 17, mode: int = FULL) -> RationalPhaseWalk:
        return cls(s, Q, p, mode, 0, 1, 1, 0, 0, 0, Orbit(REST))

    @property
    def scale(self) -> int:
        return self.s * self.s << (self.p - 8)

    @property
    def background(self) -> int:
        """Pinned density numerator over B."""
        return -self.s * self.s * (self.B >> 6)

    @property
    def rho(self) -> int:
        return self.scale * sum(self.orbit.weights)

    @property
    def current(self) -> tuple[int, int]:
        """Would-be charge flux in B units, also for the disconnected probe."""
        dx, dy = self.orbit.crossing
        return self.scale * dx, self.scale * dy

    def __post_init__(self) -> None:
        _integers(self.s, self.Q, self.p, self.mode, self.t, self.L, self.U, self.V, self.W, self.I)
        _require(self.s in (1, 2, 3) and (self.Q, self.p) in SETTINGS, "pilot parameters")
        _require(self.mode in (FULL, FEEDBACK_OFF, PHASE_OFF), "coupling")
        _require(0 <= self.t <= tick_cap(self.Q), "tick budget")
        bits = 2 * self.Q.bit_length() * self.t
        _require(self.L > 0 and self.L.bit_length() == bits + 1, "denominator length")
        _require(((1 << 18) - self.t) * self.L <= 1 << (bits + 18), "denominator envelope")
        _require(type(self.orbit) is Orbit, "orbit required")
        B = (self.L * self.L) << (self.p + self.t)
        object.__setattr__(self, "B", B)
        if not self.t:
            _require((self.U, self.V, self.orbit.psi) == (1, 0, REST), "wrong injection")
        e, n, w, s = self.orbit.psi
        k = 2 * (self.t % 2)
        _require((w, s) == (rotate(n, 1 + k), rotate(e, -1 + k)), "reflection")
        _require(sum(self.orbit.weights) == B >> (self.p - 2), "norm")
        balance(-self.rho - self.background, self.U, -self.U, self.U, -self.U)
        jx, jy = self.current
        _require(jx == -jy and self.I == -jx, "support impulse")
        pulse = B >> self.p
        _require(abs(self.U) <= pulse + self.t * self.rho, "field envelope")
        _require(2 * self.Q * abs(self.V) <= (2 * (self.Q // 256) + 1) * 904 * B, "unreachable link angle")
        _require(self.W == (pulse - self.U) * (pulse + self.U), "signed work")
        if self.mode != FULL:
            _require(self.U == pulse, "control field")
        if self.mode == PHASE_OFF:
            _require(self.V == jx == 0, "phase-off drift")

    def site(self, x: int, y: int) -> Site:
        _integers(x, y)
        e, n, w, s = self.orbit.psi
        k = x - y
        return rotate(e, k), rotate(n, k), rotate(w, k), rotate(s, k)

    def arrivals(self, x: int, y: int, b: int, c: int) -> Site:
        """Gather from the four neighbours. For y use -a and for reverse hops conjugate."""
        return (
            _hop(self.site(x - 1, y)[:2], 1, b, c),
            _hop(self.site(x, y - 1)[:2], -1, b, -c),
            _hop(self.site(x + 1, y)[2:], 1, b, -c),
            _hop(self.site(x, y + 1)[2:], -1, b, c),
        )

    def step(self) -> RationalPhaseWalk:
        _require(self.t < tick_cap(self.Q), "tick budget")
        h = self.V if self.mode == PHASE_OFF else self.V - 355 * self.U
        a = nearest_even(self.Q * h, 904 * self.B)
        b, c, D = link(self.Q, a)
        f = 2 * D * D
        incoming = Orbit(self.arrivals(0, 0, b, c))
        dx, dy = incoming.crossing
        jx, jy = self.scale * dx, self.scale * dy
        # Both neighbouring edges have the same oriented flux by translation.
        balance(self.scale * sum(incoming.weights) - f * self.rho, jx, jy, jx, jy)
        ax, ay = (0, 0) if self.mode == FEEDBACK_OFF else (jx, jy)
        old = f * self.U
        U = old - ax
        _require(-old - ay == -U, "vertical field")
        # (E_old+E_new).J/2 on both axes, same denominator B'².
        work = f * f * self.W + (old + U) * ax
        impulse = f * self.I + f * self.current[0] - jx
        nxt = RationalPhaseWalk(
            self.s, self.Q, self.p, self.mode, self.t + 1, D * self.L, U, f * h, work, impulse, incoming
        )
        _require(nxt.B == f * self.B, "scale drift")
        return nxt

    def state_root(self) -> bytes:
        header = (
            RULESET_RATIONAL_PHASE_WALK,
            4,
            4,
            355,
            904,
            256,
            L_BITS,
            self.s,
            self.Q,
            self.p,
            self.mode,
            self.s**2,
            256,
            -(self.s**2),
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
        )
        h = hashlib.blake2b(digest_size=32, person=PERSON)
        for value in header:
            h.update(encode(value))
        for pair in self.orbit.psi:
            for value in pair:
                h.update(encode(value))
        return h.digest()
