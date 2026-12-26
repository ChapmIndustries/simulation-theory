"""Integer Yee fields on a periodic square lattice. See docs/contracts/CONTRACT_LatticeEM_v0.{1,2,3}.md.

EMState.vacuum(w, h) retains v0.1 drift and its five-grid codec. Pass ruleset=RULESET_PLASMA
for v0.2, a linearized cold electron fluid in a fixed ion background. The two extra grids
are staggered momentum per electron on the +x and +y links. The *granted* number of crossings
enters both the electron and electric-field updates. Neither update involves a division.
v0.3 keeps this law and codec. A prescribed SheetDrive is an optional input to a plasma
transition. Replay of a driven experiment requires the source schedule as well as genesis.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field

DEN = 4
THRESHOLD = 2  # v0.1 only, to avoid immediately following a unit self-field back
RULESET_LATTICE_EM_V0 = 2
RULESET_PLASMA = 0x454D0002  # local draft EM codec
MASS = 1 << 32  # v0.2 electron mass in lattice units

Grid = list[list[int]]
DIRS = ((1, 0), (0, 1), (-1, 0), (0, -1))  # +x, +y, -x, -y (tie order)


def round_half_even_div(x: int, den: int) -> int:
    """x / den rounded to the nearest integer, ties to even. Exact integer arithmetic."""
    q, r = divmod(x, den)
    if 2 * r > den or (2 * r == den and q & 1):
        q += 1
    return q


def _zeros(w: int, h: int) -> Grid:
    return [[0] * w for _ in range(h)]


@dataclass(frozen=True)
class SheetDrive:
    """Add increment to every +y link at one x in Ampere's law (external J_y = -increment).

    The loop closes through the periodic y boundary. No token crosses on behalf of the
    external source. Both ends of each incident pair see the same increment, so div E
    is unchanged by this term even away from a transverse solution.
    """

    column: int
    increment: int

    def __post_init__(self) -> None:
        if type(self.column) is not int or type(self.increment) is not int:
            raise TypeError("expected Python integers for sheet drive")
        if self.column < 0:
            raise ValueError("negative sheet column")
        if not -(1 << 63) <= self.increment < 1 << 63:
            raise OverflowError("sheet increment outside signed int64")


def _check_sheet(sheet: SheetDrive | None, ruleset: int, width: int) -> None:
    if sheet is None:
        return
    if type(sheet) is not SheetDrive:
        raise TypeError("expected SheetDrive or None")
    if ruleset != RULESET_PLASMA or sheet.column >= width:
        raise ValueError("sheet requires a plasma box and an in-range column")


@dataclass
class EMState:
    """Box-mode state. All grids are indexed [j][i] (row j, column i), periodic."""

    width: int
    height: int
    tick: int
    ex: Grid
    ey: Grid
    bz: Grid
    pos: Grid
    neg: Grid
    ruleset: int = RULESET_LATTICE_EM_V0
    px: Grid = field(default_factory=list)
    py: Grid = field(default_factory=list)

    @classmethod
    def vacuum(cls, width: int, height: int, ruleset: int = RULESET_LATTICE_EM_V0) -> EMState:
        if type(width) is not int or type(height) is not int or min(width, height) < 3:
            raise ValueError("lattice must be at least 3 x 3")
        if type(ruleset) is not int or ruleset not in (RULESET_LATTICE_EM_V0, RULESET_PLASMA):
            raise ValueError("unknown EM ruleset")
        z = lambda: _zeros(width, height)  # noqa: E731
        s = cls(width, height, 0, z(), z(), z(), z(), z(), ruleset)
        if ruleset == RULESET_PLASMA:
            s.px, s.py = z(), z()
        return s

    def grids(self) -> tuple[Grid, ...]:
        base = self.ex, self.ey, self.bz, self.pos, self.neg
        if self.ruleset == RULESET_PLASMA:
            return (*base, self.px, self.py)
        if self.ruleset == RULESET_LATTICE_EM_V0 and not self.px and not self.py:
            return base
        raise ValueError("unknown ruleset or unexpected momenta")

    def validate(self) -> None:
        """Check the encoding domain. No wrapping, clamping or float conversion."""
        w, h = self.width, self.height
        top = 2**63 if self.ruleset == RULESET_LATTICE_EM_V0 else 2**64  # v0.1 contract: header < 2^63
        if any(type(x) is not int or not 0 <= x < top for x in (self.ruleset, w, h, self.tick)):
            raise ValueError("invalid EM header")
        if min(w, h) < 3:
            raise ValueError("lattice must be at least 3 x 3")
        for g in self.grids():
            if len(g) != h or any(len(row) != w for row in g):
                raise ValueError("incorrect grid shape")
            for row in g:
                for x in row:
                    if type(x) is not int:
                        raise TypeError("expected Python integers")
                    if not -(1 << 63) <= x < 1 << 63:
                        raise OverflowError("grid value outside signed int64")
        if any(min(row) < 0 for g in (self.pos, self.neg) for row in g):
            raise ValueError("negative token count")
        if self.ruleset == RULESET_PLASMA:
            for j in range(h):
                for i in range(w):
                    if self.pos[j][i] > MASS:
                        raise ValueError("ion density exceeds MASS")
                    nx, ny = self.link_densities(i, j)
                    if (not nx and self.px[j][i]) or (not ny and self.py[j][i]):
                        raise ValueError("momentum on an inactive link")

    def copy(self) -> EMState:
        c = lambda g: [row[:] for row in g]  # noqa: E731
        return EMState(self.width, self.height, self.tick, c(self.ex), c(self.ey), c(self.bz),
                       c(self.pos), c(self.neg), self.ruleset, c(self.px), c(self.py))

    def link_densities(self, i: int, j: int) -> tuple[int, int]:
        """Equilibrium density is fixed by ions. A vacuum endpoint closes the face."""
        n = self.pos[j][i]
        return min(n, self.pos[j][(i + 1) % self.width]), min(n, self.pos[(j + 1) % self.height][i])

    # --- exact audits -------------------------------------------------------------------------
    def divergence(self, i: int, j: int) -> int:
        w, h = self.width, self.height
        return (self.ex[j][i] - self.ex[j][(i - 1) % w]
                + self.ey[j][i] - self.ey[(j - 1) % h][i])

    def gauss_residuals(self) -> Grid:
        """div E - q at every node. Invariant under step() exactly."""
        return [[self.divergence(i, j) - (self.pos[j][i] - self.neg[j][i])
                 for i in range(self.width)] for j in range(self.height)]

    def token_totals(self) -> tuple[int, int]:
        return sum(map(sum, self.pos)), sum(map(sum, self.neg))

    def energy2(self) -> int:
        """Instantaneous field sum only. Use total_shadow_energy for the v0.2 energy test."""
        sq = lambda g: sum(v * v for row in g for v in row)  # noqa: E731
        return sq(self.ex) + sq(self.ey) + DEN * sq(self.bz)

    def kinetic_energy(self) -> int:
        """v0.2 kinetic contribution, in units of 2*MASS times physical energy."""
        if self.ruleset != RULESET_PLASMA:
            raise ValueError("v0.1 has no momentum")
        result = 0
        for j in range(self.height):
            for i in range(self.width):
                nx, ny = self.link_densities(i, j)
                result += nx * self.px[j][i] ** 2 + ny * self.py[j][i] ** 2
        return result

    def state_root(self) -> bytes:
        """BLAKE2b-256 over the canonical encoding (ruleset, size, tick, then each grid row-major)."""
        self.validate()
        h = hashlib.blake2b(digest_size=32, person=b"st-em-root")
        for v in (self.ruleset, self.width, self.height, self.tick):
            h.update(v.to_bytes(8, "little", signed=False))
        for g in self.grids():
            for row in g:
                for v in row:
                    h.update(v.to_bytes(8, "little", signed=True))
        return h.digest()

    # --- the contract ------------------------------------------------------------------------
    def curl_e(self, i: int, j: int) -> int:
        w, h = self.width, self.height
        return (self.ey[j][(i + 1) % w] - self.ey[j][i]
                - self.ex[(j + 1) % h][i] + self.ex[j][i])

    def outward(self, i: int, j: int) -> tuple[int, int, int, int]:
        """Field along each outgoing link of node (i, j), in DIRS order."""
        w, h = self.width, self.height
        return (self.ex[j][i], self.ey[j][i], -self.ex[j][(i - 1) % w], -self.ey[(j - 1) % h][i])

    def moves(self) -> list[tuple[int, int, int, int]]:
        """Token moves for this tick: (i, j, direction index, sign of the token)."""
        if self.ruleset != RULESET_LATTICE_EM_V0:
            raise ValueError("moves() enumerates v0.1 drift only")
        out = []
        for j in range(self.height):
            for i in range(self.width):
                f = self.outward(i, j)
                if self.pos[j][i]:
                    d = max(range(4), key=lambda k: (f[k], -k))
                    if f[d] >= THRESHOLD:
                        out.append((i, j, d, 1))
                if self.neg[j][i]:
                    d = max(range(4), key=lambda k: (-f[k], -k))
                    if -f[d] >= THRESHOLD:
                        out.append((i, j, d, -1))
        return out

    def _drift_current(self, s: EMState) -> tuple[Grid, Grid]:
        """Original v0.1 one-token drift. Write the arrivals into the fresh state s."""
        w, h = self.width, self.height
        jx, jy = _zeros(w, h), _zeros(w, h)
        for i, j, d, sign in self.moves():
            di, dj = DIRS[d]
            ti, tj = (i + di) % w, (j + dj) % h
            if di:
                jx[j][i if di > 0 else ti] += di * sign
            else:
                jy[j if dj > 0 else tj][i] += dj * sign
            grid = s.pos if sign > 0 else s.neg
            grid[j][i] -= 1
            grid[tj][ti] += 1
        return jx, jy

    def _plasma_current(self, s: EMState) -> tuple[Grid, Grid]:
        """Kick, request signed electron flux, then allocate from each old donor exactly once."""
        w, h = self.width, self.height
        rx, ry = _zeros(w, h), _zeros(w, h)
        for j in range(h):
            for i in range(w):
                nx, ny = self.link_densities(i, j)
                if nx:
                    s.px[j][i] -= self.ex[j][i]
                    rx[j][i] = round_half_even_div(nx * s.px[j][i], MASS)
                if ny:
                    s.py[j][i] -= self.ey[j][i]
                    ry[j][i] = round_half_even_div(ny * s.py[j][i], MASS)

        jx, jy = _zeros(w, h), _zeros(w, h)
        for j in range(h):
            for i in range(w):
                left, down = (i - 1) % w, (j - 1) % h
                remaining = self.neg[j][i]
                requests = rx[j][i], ry[j][i], -rx[j][left], -ry[down][i]
                for (di, dj), request in zip(DIRS, requests, strict=True):
                    if request <= 0 or not remaining:
                        continue
                    sent = min(request, remaining)
                    remaining -= sent
                    s.neg[j][i] -= sent
                    s.neg[(j + dj) % h][(i + di) % w] += sent
                    # J is conventional current, opposite to electron flow.
                    if di:
                        jx[j][i if di > 0 else left] = -di * sent
                    else:
                        jy[j if dj > 0 else down][i] = -dj * sent
        return jx, jy

    def step(self, *, sheet: SheetDrive | None = None) -> EMState:
        self.validate()
        w, h = self.width, self.height
        _check_sheet(sheet, self.ruleset, w)
        s = self.copy()
        for j in range(h):
            for i in range(w):
                s.bz[j][i] -= round_half_even_div(self.curl_e(i, j), DEN)
        if self.ruleset == RULESET_PLASMA:
            jx, jy = self._plasma_current(s)
        else:
            jx, jy = self._drift_current(s)
        for j in range(h):
            for i in range(w):
                s.ex[j][i] += s.bz[j][i] - s.bz[(j - 1) % h][i] - jx[j][i]
                s.ey[j][i] -= s.bz[j][i] - s.bz[j][(i - 1) % w] + jy[j][i]
            if sheet is not None:
                s.ey[j][sheet.column] += sheet.increment
        s.tick += 1
        s.validate()
        return s

    def unstep_vacuum(self) -> EMState:
        """Invert a vacuum step. v0.1 also supports motionless charges."""
        self.validate()
        if self.ruleset == RULESET_PLASMA and self.token_totals() != (0, 0):
            raise ValueError("inverse is vacuum only")
        w, h = self.width, self.height
        s = self.copy()
        for j in range(h):
            for i in range(w):
                s.ex[j][i] = self.ex[j][i] - (self.bz[j][i] - self.bz[(j - 1) % h][i])
                s.ey[j][i] = self.ey[j][i] + (self.bz[j][i] - self.bz[j][(i - 1) % w])
        for j in range(h):
            for i in range(w):
                s.bz[j][i] = self.bz[j][i] + round_half_even_div(s.curl_e(i, j), DEN)
        s.tick = self.tick - 1
        s.validate()
        return s


def total_shadow_energy(before: EMState, after: EMState) -> int:
    """v0.2 adjacent states only. H is 2*MASS times the shadow energy, with no int64 reduction."""
    if (before.ruleset != RULESET_PLASMA or after.ruleset != RULESET_PLASMA
            or after.tick != before.tick + 1 or before.pos != after.pos):
        raise ValueError("expected consecutive v0.2 states with fixed ions")
    field_part = sum(
        DEN * after.bz[j][i] ** 2 + before.ex[j][i] * after.ex[j][i] + before.ey[j][i] * after.ey[j][i]
        for j in range(before.height) for i in range(before.width)
    )
    return MASS * field_part + after.kinetic_energy()


# The array layout is self-describing: 5 grids for v0.1, 7 for v0.2. Tick is kept by the caller.
def to_arrays(s: EMState):  # type: ignore[no-untyped-def]
    import numpy as np

    s.validate()
    return tuple(np.array(g, dtype=np.int64) for g in s.grids())


def _array_ruleset(arrs) -> int:  # type: ignore[no-untyped-def]
    import numpy as np

    if len(arrs) not in (5, 7):
        raise ValueError("expected five or seven grids")
    for a in arrs:
        if not isinstance(a, np.ndarray) or a.dtype != np.int64 or a.ndim != 2:
            raise TypeError("expected int64 matrices")
        if a.shape != arrs[0].shape or min(a.shape) < 3:
            raise ValueError("incorrect grid shape")
    if arrs[3].min() < 0 or arrs[4].min() < 0:
        raise ValueError("negative token count")
    if len(arrs) == 5:
        return RULESET_LATTICE_EM_V0
    pos = arrs[3]
    if pos.max() > MASS:
        raise ValueError("ion density exceeds MASS")
    for p, axis in ((arrs[5], 1), (arrs[6], 0)):
        if ((p != 0) & ((pos == 0) | (np.roll(pos, -1, axis=axis) == 0))).any():
            raise ValueError("momentum on an inactive link")
    return RULESET_PLASMA


def from_arrays(arrs, tick: int) -> EMState:  # type: ignore[no-untyped-def]
    ruleset = _array_ruleset(arrs)
    ex, ey, bz, pos, neg = (a.tolist() for a in arrs[:5])
    s = EMState(len(ex[0]), len(ex), tick, ex, ey, bz, pos, neg, ruleset)
    if ruleset == RULESET_PLASMA:
        s.px, s.py = arrs[5].tolist(), arrs[6].tolist()
    s.validate()
    return s


def shadow_energy(before, after) -> int:  # type: ignore[no-untyped-def]
    """Array field part only, in the original v0.1 units. Widen *before* any products."""
    b = after[2].astype(object)
    return int(DEN * (b * b).sum() + sum((x.astype(object) * y.astype(object)).sum()
                                        for x, y in zip(before[:2], after[:2], strict=True)))


def step_arrays(arrs, *, sheet: SheetDrive | None = None):  # type: ignore[no-untyped-def]
    """One synchronous step on the five- or seven-grid layout, without modifying inputs."""
    import numpy as np

    ruleset = _array_ruleset(arrs)
    _check_sheet(sheet, ruleset, arrs[0].shape[1])
    if ruleset == RULESET_PLASMA:
        return _plasma_arrays(arrs, sheet)

    # v0.1 fast path. At most four terms in curl, two updated B terms in Ampere,
    # and at most four arrivals per species. Use wide arithmetic near the boundary.
    if any(a.max() >= 1 << 59 or a.min() < -(1 << 59) for a in arrs):
        return to_arrays(from_arrays(arrs, 0).step())
    ex, ey, bz, pos, neg = arrs
    r = np.roll
    curl = r(ey, -1, axis=1) - ey - r(ex, -1, axis=0) + ex
    q = curl >> 2  # floor division by DEN = 4
    rem = curl & 3
    q = q + ((rem > 2) | ((rem == 2) & ((q & 1) == 1)))
    bz2 = bz - q
    f = np.stack([ex, ey, -r(ex, 1, axis=1), -r(ey, 1, axis=0)])  # outward field, DIRS order
    dpos = np.argmax(f, axis=0)  # argmax returns the first maximum: the tie order
    mpos = (pos > 0) & (np.take_along_axis(f, dpos[None], 0)[0] >= THRESHOLD)
    dneg = np.argmax(-f, axis=0)
    mneg = (neg > 0) & (np.take_along_axis(-f, dneg[None], 0)[0] >= THRESHOLD)
    jx = np.zeros_like(ex)
    jy = np.zeros_like(ey)
    pos2 = pos - mpos
    neg2 = neg - mneg
    for d, (di, dj) in enumerate(DIRS):
        for mask, dirs, sign, out in ((mpos, dpos, 1, pos2), (mneg, dneg, -1, neg2)):
            m = (mask & (dirs == d)).astype(np.int64)
            if d == 0:
                jx += sign * m
            elif d == 1:
                jy += sign * m
            elif d == 2:
                jx -= sign * r(m, -1, axis=1)
            else:
                jy -= sign * r(m, -1, axis=0)
            out += r(r(m, di, axis=1), dj, axis=0)
    ex2 = ex + (bz2 - r(bz2, 1, axis=0)) - jx
    ey2 = ey - (bz2 - r(bz2, 1, axis=1)) - jy
    return ex2, ey2, bz2, pos2, neg2


def _plasma_arrays(arrs, sheet: SheetDrive | None = None):  # type: ignore[no-untyped-def]
    """Independent v0.2 step. Keep Python integers through every product and sum."""
    import numpy as np

    ex, ey, bz, pos, neg, px, py = (a.astype(object) for a in arrs)
    roll = np.roll

    def nearest_even(x, den):  # type: ignore[no-untyped-def]
        q, rem = x // den, x % den
        up = (2 * rem > den) | ((2 * rem == den) & (q % 2 == 1))
        return q + up.astype(object)

    curl = roll(ey, -1, axis=1) - ey - roll(ex, -1, axis=0) + ex
    bz2 = bz - nearest_even(curl, DEN)

    def kick(p, field, axis):  # type: ignore[no-untyped-def]
        density = np.minimum(pos, roll(pos, -1, axis=axis))
        momentum = np.where(density > 0, p - field, 0)
        return momentum, nearest_even(density * momentum, MASS)

    px2, rx = kick(px, ex, 1)
    py2, ry = kick(py, ey, 0)

    # Align requests at their donors, grant in DIRS order, then restore link indexing.
    left, down = -roll(rx, 1, axis=1), -roll(ry, 1, axis=0)
    grants = []
    remaining = neg
    for request in (rx, ry, left, down):
        sent = np.minimum(remaining, np.maximum(request, 0))
        remaining = remaining - sent
        grants.append(sent)
    right, up, left, down = grants
    fx = right - roll(left, -1, axis=1)
    fy = up - roll(down, -1, axis=0)
    neg2 = neg - fx + roll(fx, 1, axis=1) - fy + roll(fy, 1, axis=0)
    ex2 = ex + bz2 - roll(bz2, 1, axis=0) + fx
    ey2 = ey - bz2 + roll(bz2, 1, axis=1) + fy
    if sheet is not None:
        # Still object dtype. Check the complete Ampere sum only, never wrap it.
        ey2[:, sheet.column] += sheet.increment

    # Object -> int64 converts each Python int with overflow checking.
    return tuple(a.astype(np.int64) for a in (ex2, ey2, bz2, pos, neg2, px2, py2))


def _currents(before: EMState, after: EMState) -> tuple[Grid, Grid]:
    """Link currents of the tick before -> after, recovered exactly from Ampere's law (v0.1 only)."""
    w, h = before.width, before.height
    jx = [[before.ex[j][i] + (after.bz[j][i] - after.bz[(j - 1) % h][i]) - after.ex[j][i]
           for i in range(w)] for j in range(h)]
    jy = [[before.ey[j][i] - (after.bz[j][i] - after.bz[j][(i - 1) % w]) - after.ey[j][i]
           for i in range(w)] for j in range(h)]
    return jx, jy


@dataclass(frozen=True)
class PlasmaWork:
    """Signed terms in the 2*MASS units of total_shadow_energy. Never serialized.

    For granted electron crossings F, let D0 = N p' - MASS F.
    flux_before and flux_after are the two endpoint fields dotted with D0.
    The source terms use MASS times the inferred sheet instead. faraday
    is the signed magnetic rounding contribution to the shadow increment.
    """

    faraday: int
    flux_before: int
    flux_after: int
    source_before: int
    source_after: int
    sheet: SheetDrive | None

    @property
    def source_work(self) -> int:
        return self.source_before + self.source_after

    @property
    def heat(self) -> int:
        """Full signed correction for the cumulative account, including external work."""
        return self.flux_before + self.flux_after - self.source_work - self.faraday

    @property
    def correction(self) -> int:
        """Part charged against this half-tick shadow before adding the cumulative account."""
        return self.flux_before - self.source_before - self.faraday


def _check_pair(before: EMState, after: EMState, ruleset: int) -> None:
    before.validate()
    after.validate()
    if (before.ruleset != ruleset or after.ruleset != ruleset or after.tick != before.tick + 1
            or (before.width, before.height) != (after.width, after.height)):
        raise ValueError("expected consecutive EM states of the same shape and ruleset")


def plasma_work(before: EMState, after: EMState) -> PlasmaWork:
    """Verify one v0.2/v0.3 transition and separate grant, rounding and sheet terms.

    Recompute grants from old stock, independently of Ampere. A nonzero
    residual must be one complete y sheet. A zero drive is indistinguishable
    from None. Compare the inferred sheet with the intended external schedule
    separately. All arithmetic, including the unsourced field, is wide.
    """
    _check_pair(before, after, RULESET_PLASMA)
    replay = before.copy()
    jx, jy = before._plasma_current(replay)  # conventional current = -F
    if (replay.pos, replay.neg, replay.px, replay.py) != (after.pos, after.neg, after.px, after.py):
        raise ValueError("inconsistent plasma tokens or momenta")

    sheet = None
    faraday = f0 = f1 = s0 = s1 = 0
    for j in range(before.height):
        for i in range(before.width):
            b, bp = before.bz[j][i], after.bz[j][i]
            curl = before.curl_e(i, j)
            if bp != b - round_half_even_div(curl, DEN):
                raise ValueError("inconsistent Faraday update")
            faraday += MASS * (b + bp) * (curl + DEN * (bp - b))
            ex, ey = before.ex[j][i], before.ey[j][i]
            xp, yp = after.ex[j][i], after.ey[j][i]
            if xp != ex + bp - after.bz[j - 1][i] - jx[j][i]:
                raise ValueError("inconsistent x current")
            source = yp - (ey + after.bz[j][i - 1] - bp - jy[j][i])
            if j == 0 and source and sheet is None:
                sheet = SheetDrive(i, source)
            if source != (sheet.increment if sheet is not None and i == sheet.column else 0):
                raise ValueError("expected at most one complete sheet drive")
            nx, ny = before.link_densities(i, j)
            dx = nx * after.px[j][i] + MASS * jx[j][i]
            dy = ny * after.py[j][i] + MASS * jy[j][i]
            f0 += ex * dx + ey * dy
            f1 += xp * dx + yp * dy
            s0 += MASS * ey * source
            s1 += MASS * yp * source
    return PlasmaWork(faraday, f0, f1, s0, s1, sheet)


def tick_heat(before: EMState, after: EMState) -> int:
    """Derived account increment. For drift this is A4 resistor work in field units.

    Plasma already includes kinetic energy. Book the signed residual in
    2*MASS units, including Faraday rounding and subtracting source work.
    This can be negative and has no thermodynamic interpretation.
    """
    if before.ruleset == RULESET_PLASMA:
        return plasma_work(before, after).heat
    _check_pair(before, after, RULESET_LATTICE_EM_V0)
    jx, jy = _currents(before, after)
    return sum((before.ex[j][i] + after.ex[j][i]) * jx[j][i] + (before.ey[j][i] + after.ey[j][i]) * jy[j][i]
               for j in range(before.height) for i in range(before.width))


def work_adjusted_energy(before: EMState, after: EMState, heat_before: int) -> int:
    """Use the sum of tick_heat strictly before this transition, in the same ruleset.

    Drift retains A5, including its Faraday drift. In plasma, write D = N p'
    - MASS (F + S) and R = faraday. Then H[n]-H[n-1] = R[n] - E[n] dot
    (D[n]+D[n-1]). Adding E[n] dot D[n] - R[n] and the previous signed
    bookings makes the adjusted value exactly constant, even with limiting.
    """
    if type(heat_before) is not int:
        raise TypeError("expected an integer heat account")
    if before.ruleset == RULESET_PLASMA:
        work = plasma_work(before, after)
        return total_shadow_energy(before, after) + heat_before + work.correction
    _check_pair(before, after, RULESET_LATTICE_EM_V0)
    jx, jy = _currents(before, after)
    w, h = before.width, before.height
    shadow = sum(DEN * after.bz[j][i] ** 2 + before.ex[j][i] * after.ex[j][i] + before.ey[j][i] * after.ey[j][i]
                 for j in range(h) for i in range(w))
    return shadow + heat_before + sum(before.ex[j][i] * jx[j][i] + before.ey[j][i] * jy[j][i]
                                      for j in range(h) for i in range(w))
