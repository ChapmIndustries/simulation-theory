"""RationalPhaseWalk v0.3. Driven, exact Yee links with a signed work ledger."""

from __future__ import annotations

from dataclasses import dataclass, field
from hashlib import blake2b

from simtheory.contracts.rational_phase_walk import FEEDBACK_OFF, FULL, PHASE_OFF, Orbit, encode
from simtheory.contracts.walk_waves import (
    CAP,
    D,
    Edges,
    Ints,
    Mesh,
    Setup,
    bar,
    flux,
    integers,
    mul,
    phase,
    require,
    shaped,
    transport,
    vectors,
)

RULE = 0x52500003
__all__ = ["FEEDBACK_OFF", "FULL", "PHASE_OFF", "Light", "Mesh", "Setup"]


class _Stripe(Mesh):
    """r=x+y, unlike the v0.2 longitudinal quotient. Inherit the three Yee stencils."""

    __slots__ = ()

    def __post_init__(self) -> None:
        require(self.w == self.h, "stripe needs a square")
        near = []
        for r in range(self.w):
            a, b = (r + 1) % self.w, (r - 1) % self.w
            near.append((a, a, b, b))
        object.__setattr__(self, "near", tuple(near))

    def index(self, x: int, y: int) -> int:
        return (x + y) % self.w


def dot(a: Edges, b: Edges) -> int:
    return sum(x * u + y * v for (x, y), (u, v) in zip(a, b, strict=True))


@dataclass(frozen=True, slots=True)
class Light:
    cfg: Setup
    stripe: int
    t: int
    L: int
    psi: tuple[Orbit, ...]
    e: Edges
    b: Ints
    v: Edges
    work: int
    external: int
    mesh: Mesh = field(init=False)
    B: int = field(init=False)
    rho: Ints = field(init=False)
    j: Edges = field(init=False)
    energy: int = field(init=False)

    @classmethod
    def start(cls, cfg: Setup, stripe: int = 0) -> Light:
        require(type(cfg) is Setup, "full setup required")
        n = cfg.mesh.w if stripe else len(cfg.mesh.near)
        e = tuple((x * cfg.F**2, y * cfg.F**2) for x, y in cfg.pulse[:n])
        return cls(cfg, stripe, 0, cfg.F, cfg.initial()[:n], e, (0,) * n, ((0, 0),) * n, 0, 0)

    def __post_init__(self) -> None:
        c = self.cfg
        require(type(c) is Setup and not c.q and not c.mesh.diagonal, "use full v0.2 ternary setup")
        integers(self.stripe, self.t, self.L, self.work, self.external)
        require(self.stripe in (0, 1) and 0 <= self.t <= CAP, "stripe or clock")
        require(self.L == c.F * (D * c.F**2) ** self.t, "amplitude scale")
        m = _Stripe(c.mesh.w, c.mesh.h) if self.stripe else c.mesh
        n = len(m.near)
        if self.stripe:
            for i, (g, a) in enumerate(zip(c.frames, c.pulse, strict=True)):
                r = m.index(i % m.w, i // m.w)
                require(g == c.frames[r] and a == c.pulse[r], "broken translation symmetry")
        shaped(self.psi, n)
        require(all(type(o) is Orbit for o in self.psi), "spinors")
        vectors(self.e, n)
        vectors(self.v, n)
        shaped(self.b, n)
        integers(*self.b)
        B = (self.L * self.L) << (self.t + c.p)
        unit = c.s**2 << (c.p - 8)
        rho = tuple(unit * sum(o.weights) for o in self.psi)
        object.__setattr__(self, "mesh", m)
        object.__setattr__(self, "B", B)
        object.__setattr__(self, "rho", rho)
        object.__setattr__(self, "j", flux(self.psi, m, unit))
        mobile = c.s**2 * (B >> 6)
        require(sum(rho) == n * mobile and sum(self.b) == 0, "norm or flux")
        if self.t == 0:
            require(self.psi == c.initial()[:n] and not any(self.b), "initial walk or magnetism")
            require(not self.work and not self.external and not any(x or y for x, y in self.v), "genesis")
            require(self.e == tuple((x * c.F**2, y * c.F**2) for x, y in c.pulse[:n]), "pulse")
        for i in range(n):
            net = m.div(c.pulse, i) * (B >> c.p)
            if c.mode != FEEDBACK_OFF:
                net += rho[i] - mobile
            require(m.div(self.e, i) == net, "Gauss")
            if c.mode == PHASE_OFF:
                require(self.v[i] == (0, 0), "phase disabled")
            else:
                require(m.curl(self.v, i) == 1420 * self.b[i], "link circulation")
            for h in self.v[i]:
                phase(0, h, B)  # reject even a terminal out-of-range angle
        # Direct staggered energy, independent of the step's work accumulation.
        magnetic = sum(z * (4 * z - m.curl(self.e, i)) for i, z in enumerate(self.b))
        energy = self.copies * (dot(self.e, self.e) + magnetic)
        object.__setattr__(self, "energy", energy)
        initial = dot(c.pulse, c.pulse) * (B >> c.p) ** 2
        require(energy + self.work + self.external == initial, "signed energy")

    @property
    def copies(self) -> int:
        return self.cfg.mesh.w if self.stripe else 1

    def step(self, source: Edges | None = None) -> Light:
        """Subtract a divergence-free external current in pulse units, in addition to walk feedback."""
        require(self.t < CAP, "tick budget")
        c, m = self.cfg, self.mesh
        n = len(m.near)
        if source is None:
            source = ((0, 0),) * n
        vectors(source, n)
        for i, pair in enumerate(source):
            require(all(abs(x) <= 1 << c.p for x in pair), "applied range")
            require(m.div(source, i) == 0, "applied divergence")
        M = D * c.F**2
        f = 2 * M**2
        gain = 0 if c.mode == PHASE_OFF else 355
        v, links, b = [], [], []
        for i, (r, u, _, _) in enumerate(m.near):
            x, y = self.e[i]
            hx, hy = self.v[i][0] - gain * x, self.v[i][1] - gain * y
            v.append((f * hx, f * hy))
            tail = bar(c.frames[i])
            a = mul(mul(c.frames[r], phase(0, hx, self.B)[0]), tail)
            d = mul(mul(c.frames[u], phase(0, hy, self.B)[0]), tail)
            # psi(x,y)=(-1)^y psi(x+y,0). Both y hops change the carrier sign.
            links.append((a, (-d[0], -d[1]) if self.stripe else d))
            drop, rem = divmod(f * m.curl(self.e, i), 4)
            require(rem == 0, "Faraday division")
            b.append(f * self.b[i] - drop)
        mag, hops = tuple(b), tuple(links)
        psi = tuple(transport(self.psi, hops, adj, i) for i, adj in enumerate(m.near))
        j = flux(psi, m, c.s**2 << (c.p - 8))
        factor = f * self.B >> c.p
        work = applied = 0
        e = []
        for i, (ex, ey) in enumerate(self.e):
            dx, dy = m.dual(mag, i)
            ax, ay = (0, 0) if c.mode == FEEDBACK_OFF else j[i]
            sx, sy = factor * source[i][0], factor * source[i][1]
            x, y = f * ex + dx - ax - sx, f * ey + dy - ay - sy
            e.append((x, y))
            work += (x + f * ex) * ax + (y + f * ey) * ay
            applied += (x + f * ex) * sx + (y + f * ey) * sy
        out = Light(
            c,
            self.stripe,
            self.t + 1,
            self.L * M,
            psi,
            tuple(e),
            mag,
            tuple(v),
            f**2 * self.work + self.copies * work,
            f**2 * self.external + self.copies * applied,
        )
        audit(self, out, source)
        return out

    def state_root(self) -> bytes:
        """Representation-specific snapshot. Replay requires the external current history."""
        h = blake2b(digest_size=32, person=b"st-walk-light03")
        c = self.cfg
        for value in (
            RULE,
            c.mesh.w,
            c.mesh.h,
            self.stripe,
            c.p,
            c.s,
            c.mode,
            c.F,
            self.t,
            self.L,
            self.work,
            self.external,
        ):
            h.update(encode(value))
        for i, o in enumerate(self.psi):
            for a, b in (c.frames[i], c.pulse[i], self.e[i], self.v[i], *o.psi):
                h.update(encode(a))
                h.update(encode(b))
            h.update(encode(self.b[i]))
        return h.digest()


def audit(old: Light, new: Light, source: Edges) -> None:
    """Use independently indexed differences. Work is checked against the direct field energy."""
    c, m = old.cfg, old.mesh
    f = 2 * (D * c.F**2) ** 2
    require(
        new.cfg == c and new.stripe == old.stripe and new.t == old.t + 1 and new.B == f * old.B, "transition header"
    )
    factor = new.B >> c.p
    unit = c.s**2 << (c.p - 8)
    px = py = 0
    for i, (_, _, left, down) in enumerate(m.near):
        require(new.rho[i] + m.div(new.j, i) == f * old.rho[i], "continuity")
        require(4 * (new.b[i] - f * old.b[i]) == -f * m.curl(old.e, i), "Faraday")
        z = new.b[i]
        a, b = new.j[i]
        e, n, w, s = new.psi[i].weights
        px += a - unit * (e - w)
        py += b - unit * (n - s)
        if c.mode == FEEDBACK_OFF:
            a = b = 0
        for axis, rhs in enumerate((z - new.b[down] - a, new.b[left] - z - b)):
            kick = old.e[i][axis] * (0 if c.mode == PHASE_OFF else 355)
            require(new.v[i][axis] == f * (old.v[i][axis] - kick), "potential")
            require(new.e[i][axis] - f * old.e[i][axis] + factor * source[i][axis] == rhs, "Ampere")
    require(px == py == 0, "streaming momentum")
