"""Independent CoupledBlock 0.4 model from §§1-7 and YA-1 alone.

Immutable row-major sites, positive links, Gaussian integer pairs. One tuple
of bodies in tag-first order. The enclosing experiment supplies the inherited
v0.1 codec (including its range checks), unspecified in those two texts.
No production imports, replay data, or measured inputs to the dynamics.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace
from functools import lru_cache
from hashlib import blake2b
from typing import NamedTuple

M, G, D = 1 << 32, 1 << 64, 1 << 34
Pair = tuple[int, int]
Triple = tuple[int, int, int]
Packet = tuple[Pair, Pair, Pair, Pair]
Grid = tuple[tuple[int, ...], ...]
EMPTY: Packet = ((0, 0),) * 4


class Site(NamedTuple):
    ex: int = 0
    ey: int = 0
    b: int = 0
    pos: int = 0
    neg: int = 0
    px: int = 0
    py: int = 0
    ax: int = 0
    ay: int = 0
    plus: Packet = EMPTY
    minus: Packet = EMPTY

    def walk(self, sign: int) -> Packet:
        return self.plus if sign == 1 else self.minus


class Body(NamedTuple):
    x: int
    y: int
    mass: int
    fuel: int
    px: int = 0
    py: int = 0
    rx: int = 0
    ry: int = 0

    def kinetic(self) -> int:
        return (G // self.mass) * (self.px**2 + self.py**2)

    def advance(self, width: int, height: int, credit: int, q: Pair) -> Body:
        m = self.mass
        u, v = self.px + q[0], self.py + q[1]
        require(max(abs(u), abs(v)) <= 2 * m, "speed")
        hx, rx = divmod(m + self.rx + u, 2 * m)
        hy, ry = divmod(m + self.ry + v, 2 * m)
        cost = (G // m) * (q[0] * (self.px + u) + q[1] * (self.py + v))
        require(self.fuel + credit >= cost, "fuel")
        new = Body(
            (self.x + hx) % width,
            (self.y + hy) % height,
            m,
            self.fuel + credit - cost,
            u,
            v,
            rx - m,
            ry - m,
        )
        require(new.kinetic() - self.kinetic() == cost, "body work")
        return new


def require(ok: bool, what: str) -> None:
    if not ok:
        raise ValueError(what)


def integers(items: tuple[int, ...]) -> bool:
    return all(type(x) is int for x in items)


def weight(a: Pair) -> int:
    return a[0] ** 2 + a[1] ** 2


def norm(packet: Packet) -> int:
    return sum(map(weight, packet))


def turn(a: Pair, power: int) -> Pair:
    x, y = a
    return ((x, y), (-y, x), (-x, -y), (y, -x))[power % 4]


def nearest(n: int) -> int:
    """Round n/M to the nearest even integer on ties, including negatives."""
    lower, rem = divmod(n, M)
    return lower + 1 if 2 * rem + lower % 2 > M else lower


@lru_cache(maxsize=64)
def stencil(w: int, h: int) -> tuple[tuple[int, int, int, int], ...]:
    return tuple(
        (
            (i // w) * w + (i + 1) % w,
            (i + w) % (w * h),
            (i // w) * w + (i - 1) % w,
            (i - w) % (w * h),
        )
        for i in range(w * h)
    )


Sites = tuple[Site, ...]


def lift(w: int, h: int, cells: Sites) -> Sites:
    """One periodic lift. Put all horizontal holonomy on the last column."""
    out = []
    seam = 0
    for y in range(h):
        prefix = 0
        for x in range(w):
            s = cells[y * w + x]
            out.append(s._replace(ax=seam if x == w - 1 else 0, ay=prefix % 4))
            prefix += s.b
        seam = (seam - prefix) % 4
    require(seam == 0, "net flux")
    return tuple(out)


def density(c: Site, k: int) -> int:
    return c.pos - c.neg + k * (norm(c.plus) - norm(c.minus))


def counts(c: Site, r: Site, u: Site) -> Pair:
    return min(c.pos, r.pos), min(c.pos, u.pos)


def curl(c: Site, r: Site, u: Site) -> int:
    return r.ey - c.ey + c.ex - u.ex


def shadow(c: Site, r: Site, u: Site) -> Pair:
    nx, ny = counts(c, r, u)
    field = M * (c.ex**2 + c.ey**2 + c.b * (4 * c.b - curl(c, r, u)))
    plasma = nx * c.px * (c.px - c.ex) + ny * c.py * (c.py - c.ey)
    return field, plasma


class Books(NamedTuple):
    field: Triple
    plasma: Triple
    plus: Triple
    minus: Triple
    tag: Triple
    grains: Triple
    total: Triple


def account(state: World) -> Books:
    """Energy in 8G units and both doubled momentum components by sector."""
    f = [0, 0, 0]
    p = [0, 0, 0]
    walks = [[0, 0, 0], [0, 0, 0]]
    cells = state.cells
    for c, (east, north, _, _) in zip(cells, stencil(state.w, state.h), strict=True):
        r, u = cells[east], cells[north]
        a, b = shadow(c, r, u)
        nx, ny = counts(c, r, u)
        f[0] += D * a
        p[0] += D * b
        f[1] += 4 * c.b * (c.ey + r.ey)
        f[2] -= 4 * c.b * (c.ex + u.ex)
        p[1] += 2 * nx * c.px
        p[2] += 2 * ny * c.py
        for book, packet in zip(walks, (c.plus, c.minus), strict=True):
            for axis in (0, 1):
                book[1 + axis] += 2 * state.k * (weight(packet[axis]) - weight(packet[axis + 2]))

    def bodies(group: tuple[Body, ...]) -> Triple:
        return (
            sum(a.kinetic() + a.fuel for a in group),
            sum(a.px for a in group),
            sum(a.py for a in group),
        )

    parts = [(v[0], v[1], v[2]) for v in (f, p, *walks)]
    parts.extend((bodies(state.bodies[:1]), bodies(state.bodies[1:])))
    total = [sum(column) for column in zip(*parts, strict=True)]
    return Books(
        parts[0], parts[1], parts[2], parts[3], parts[4], parts[5], (total[0], total[1], total[2])
    )


def wide(n: int) -> bytes:
    require(type(n) is int, "wide integer")
    size = (abs(n).bit_length() + 7) // 8
    return (
        (b"\x01" if n < 0 else b"\x00")
        + size.to_bytes(8, "little")
        + abs(n).to_bytes(size, "little")
    )


@dataclass(frozen=True, slots=True)
class World:
    w: int
    h: int
    cells: Sites
    k: int
    select: int
    bodies: tuple[Body, ...]
    tick: int
    n0: int
    origin: Triple | None = None

    @classmethod
    def start(
        cls,
        w: int,
        h: int,
        cells: Sites,
        k: int,
        site: Pair,
        mass: int,
        select: int = 1,
        tag_fuel: int = 1 << 104,
        grain_fuel: int = 1 << 128,
        *,
        explicit_links: bool = True,
    ) -> World:
        require(integers((w, h)) and min(w, h) >= 3 and len(cells) == w * h, "shape")
        tag = Body(*site, mass, tag_fuel)
        grains = tuple(Body(i % w, i // w, G, grain_fuel) for i in range(w * h))
        if not explicit_links:
            require(all(type(s.b) is int for s in cells), "magnetic integers")
            cells = lift(w, h, cells)
        return cls(w, h, cells, k, select, (tag, *grains), 0, sum(norm(c.plus) for c in cells))

    def __post_init__(self) -> None:
        w, h, c = self.w, self.h, self.cells
        require(integers((w, h, self.k, self.select, self.tick, self.n0)), "metadata")
        require(0 < self.k < 2**63 and self.select in (-1, 0, 1), "selection/units")
        require(self.tick >= 0 and self.n0 > 0, "clock/norm")
        require(min(w, h) >= 3 and type(c) is tuple and len(c) == w * h, "shape")
        require(type(self.bodies) is tuple and len(self.bodies) == 1 + w * h, "body count")
        for j, a in enumerate(self.bodies):
            require(type(a) is Body and integers(a), "body integers")
            m = a.mass
            require(0 <= a.x < w and 0 <= a.y < h and a.fuel >= 0, "cell/fuel")
            require(1 <= m <= G and not m & (m - 1) and (not j or m == G), "mass")
            require(max(abs(a.px), abs(a.py)) <= 2 * m, "speed")
            require(-m <= a.rx < m and -m <= a.ry < m, "remainder")
            if not self.tick:
                require(not any(a[4:]) and (not j or a.y * w + a.x == j - 1), "initial body")
        for s in c:
            require(type(s) is Site and integers(s[:9]), "link integers")
            require(min(s.pos, s.neg) >= 0 and 0 <= s.ax < 4 and 0 <= s.ay < 4, "stock/Z4")
            for packet in (s.plus, s.minus):
                require(type(packet) is tuple and len(packet) == 4, "channels")
                for z in packet:
                    require(type(z) is tuple and len(z) == 2 and integers(z), "amplitude")
            if not self.tick:
                require(norm(s.plus) == norm(s.minus), "local neutrality")
        for s, (r, u, l, d) in zip(c, stencil(w, h), strict=True):
            require(s.ex - c[l].ex + s.ey - c[d].ey == density(s, self.k), "Gauss")
            require((c[r].ay - s.ay + s.ax - c[u].ax - s.b) % 4 == 0, "link curl")
            nx, ny = counts(s, c[r], c[u])
            require((nx > 0 or s.px == 0) and (ny > 0 or s.py == 0), "inactive")
        require(sum(norm(s.plus) for s in c) == self.n0 == sum(norm(s.minus) for s in c), "norm")
        book = account(self).total
        if self.origin is None:
            require(self.tick == 0, "missing origin")
            object.__setattr__(self, "origin", book)
        else:
            require(
                type(self.origin) is tuple and integers(self.origin) and self.origin == book,
                "totals",
            )

    def root(self, joint01: Callable[[World, int], bytes]) -> bytes:
        """§7. The callback encodes just one EM/walk pair at a time."""
        h = blake2b(digest_size=32, person=b"st-coupled-v04")
        for charge in (1, -1):
            raw = joint01(self, charge)
            require(type(raw) is bytes and len(raw) == 32, "joint01")
            h.update(raw)
        h.update(self.k.to_bytes(8, "little", signed=True))
        h.update(self.select.to_bytes(1, "little", signed=True))
        if self.origin is None:
            raise ValueError("missing origin")
        for item in (self.origin, *self.bodies):
            for n in item:
                h.update(wide(n))
        return h.digest()

    def step(self, temporal: Grid | None = None) -> World:
        w, h, old = self.w, self.h, self.cells
        if temporal is None:
            temporal = ((0,) * w,) * h
        require(type(temporal) is tuple and len(temporal) == h, "temporal grid")
        for row in temporal:
            require(
                type(row) is tuple
                and len(row) == w
                and integers(row)
                and all(0 <= n < 4 for n in row),
                "temporal phase",
            )
        t = tuple(n for row in temporal for n in row)
        adj = stencil(w, h)
        tag = self.bodies[0]
        here = tag.y * w + tag.x
        hit = old[here].walk(self.select)
        kick = 4 * self.k * (weight(hit[0]) - weight(hit[2])) if self.select else 0
        half = []
        requests = []
        for i, (r, u, _, _) in enumerate(adj):
            s = old[i]
            require(s.ex % 4 == s.ey % 4 == 0, "divisibility")
            nx, ny = counts(s, old[r], old[u])
            px, py = s.px - s.ex if nx else 0, s.py - s.ey if ny else 0
            requests.append((nearest(nx * px), nearest(ny * py)))
            half.append(
                s._replace(
                    px=px,
                    py=py,
                    b=s.b - curl(s, old[r], old[u]) // 4,
                    ax=(s.ax - s.ex // 4 + t[r] - t[i]) % 4,
                    ay=(s.ay - s.ey // 4 + t[u] - t[i]) % 4,
                )
            )

        # Pull each incoming channel from its unique sender. A negative
        # direction sees the conjugate of the destination's positive link.
        def arrive(i: int, sign: int) -> Packet:
            r, u, l, d = adj[i]
            paths = ((l, half[l].ax), (d, half[d].ay), (r, -half[i].ax), (u, -half[i].ay))
            z = []
            for j, (sender, exponent) in enumerate(paths):
                a = old[sender].walk(sign)
                swap = sender == here and self.select == sign and j in (0, 2)
                z.append(turn(a[2 - j if swap else j], sign * (t[sender] + exponent)))
            return z[0], z[1], z[2], z[3]

        moved = [s._replace(plus=arrive(i, 1), minus=arrive(i, -1)) for i, s in enumerate(half)]
        flux = [[0, 0] for _ in old]
        for i, (_, _, l, d) in enumerate(adj):
            stock = old[i].neg
            for j, axis, direction in ((i, 0, 1), (i, 1, 1), (l, 0, -1), (d, 1, -1)):
                qty = min(stock, max(0, direction * requests[j][axis]))
                flux[j][axis] += direction * qty
                stock -= qty

        currents = []
        for i, (r, u, _, _) in enumerate(adj):
            pair = []
            for sign in (1, -1):
                pair.append(
                    (
                        sign
                        * self.k
                        * (weight(moved[r].walk(sign)[0]) - weight(moved[i].walk(sign)[2])),
                        sign
                        * self.k
                        * (weight(moved[u].walk(sign)[1]) - weight(moved[i].walk(sign)[3])),
                    )
                )
            currents.append(pair)
        jx = [a[0] + b[0] - f[0] for (a, b), f in zip(currents, flux, strict=True)]
        jy = [a[1] + b[1] - f[1] for (a, b), f in zip(currents, flux, strict=True)]
        new = []
        for i, (_, _, l, d) in enumerate(adj):
            a = moved[i]
            for j, sign in enumerate((1, -1)):
                div = sum(currents[i][j]) - currents[l][j][0] - currents[d][j][1]
                require(
                    sign * self.k * (norm(a.walk(sign)) - norm(old[i].walk(sign))) + div == 0,
                    "walk continuity",
                )
            div_f = sum(flux[i]) - flux[l][0] - flux[d][1]
            new.append(
                a._replace(
                    ex=a.ex + a.b - moved[d].b - jx[i],
                    ey=a.ey + moved[l].b - a.b - jy[i],
                    neg=a.neg - div_f,
                )
            )
        for i, (r, u, l, d) in enumerate(adj):
            s, a = old[i], new[i]
            nx, ny = counts(s, old[r], old[u])
            require(
                s.pos == a.pos and a.neg - s.neg == flux[l][0] + flux[d][1] - sum(flux[i]),
                "carrier continuity",
            )
            require(
                a.px + (s.ex if nx else 0) == s.px and a.py + (s.ey if ny else 0) == s.py, "kick"
            )
        require(sum(s.neg for s in old) == sum(s.neg for s in new), "tokens")
        rho = [density(s, self.k) for s in old]
        ex = [s.ex + a.ex for s, a in zip(old, new, strict=True)]
        ey = [s.ey + a.ey for s, a in zip(old, new, strict=True)]
        receivers: dict[int, int] = {}
        for j, grain in enumerate(self.bodies[1:], 1):
            receivers.setdefault(grain.y * w + grain.x, j)
        grants: dict[int, tuple[int, Pair]] = {0: (0, (kick, 0))}
        for i, (r, u, l, d) in enumerate(adj):
            s, a = old[i], new[i]
            nx, ny = counts(s, old[r], old[u])
            work = ex[i] * (M * jx[i] + nx * a.px) + ey[i] * (M * jy[i] + ny * a.py)
            qx = s.ex * (rho[i] + rho[r] + 2 * nx) + 4 * a.b * (jy[i] + jy[r])
            qy = s.ey * (rho[i] + rho[u] + 2 * ny) - 4 * a.b * (jx[i] + jx[u])
            delta = sum(shadow(a, new[r], new[u])) - sum(shadow(s, old[r], old[u]))
            div_phi = M * (a.b * (ey[r] - ex[u]) - new[l].b * ey[i] + new[d].b * ex[i])
            require(delta + work + div_phi == 0, "local shadow")
            if work or qx or qy:
                require(i in receivers, "empty grain site")
                grants[receivers[i]] = (D * work, (qx, qy))
        # Body movement only consumes the credit of the old resident.
        updated = tuple(
            a.advance(w, h, *grants.get(j, (0, (0, 0)))) for j, a in enumerate(self.bodies)
        )
        return replace(
            self,
            cells=tuple(new),
            bodies=updated,
            tick=self.tick + 1,
            select=-self.select if kick else self.select,
        )
