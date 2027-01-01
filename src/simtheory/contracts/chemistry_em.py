"""CHEMISTRY_EM. Formal ions on planar ReactiveMD with a Yee field.

See docs/contracts/PROPOSAL_ChemistryEM_v0.1.md. One atomic step, no
projection, token drift, background, thermal bath or external drive.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from fractions import Fraction
from hashlib import blake2b

from simtheory.contracts import reactive_bend as b
from simtheory.contracts.lattice_em import DEN, RULESET_LATTICE_EM_V0, EMState, Grid, round_half_even_div

RULESET = 0x454D0006
SUBCYCLE32 = 0x454D0007
SUBSTEPS = 32
P_SCALE = 2 * SUBSTEPS
A = 7 * b.Q
D = A // 256
R = 2 * D**2
G = 49
IMPULSE = 2 * b.U * G // A  # exact
SCALE = 2 * R**2
Labels = tuple[int, ...]
Vectors = tuple[b.Vector, ...]
Pair = tuple[int, int]
Plane = tuple[tuple[int, ...], ...]


def _weights(x: int, n: int) -> tuple[Pair, Pair]:
    i, u = divmod(x // 256, D)
    return (i, D - u), ((i + 1) % n, u)


def deposit(frame: b.State, labels: Labels) -> tuple[Grid, Grid]:
    """Scatter both signs independently on a validated box."""
    n = frame.box // A
    pos, neg = ([[0] * n for _ in range(n)] for _ in range(2))
    for (x, y, _), q in zip(frame.x, labels, strict=True):
        if q:
            grid = pos if q > 0 else neg
            for i, a in _weights(x, n):
                for j, c in _weights(y, n):
                    grid[j][i] += 2 * a * c
    return pos, neg


def _legs(start: int, end: int, n: int) -> Iterator[Pair]:
    """Signed lengths on at most two successive links, including the periodic seam."""
    size = n * D
    a = start // 256
    d = (end // 256 - a + size // 2) % size - size // 2
    lo, hi = sorted((a, a + d))
    while lo < hi:
        k = lo // D
        stop = min(hi, (k + 1) * D)
        yield k % n, (stop - lo) if d > 0 else (lo - stop)
        lo = stop


def current(old: b.State, new: b.State, labels: Labels) -> tuple[Grid, Grid]:
    """Average xy and yx paths. Factor 2 in R makes the half contributions integral.

    Route the endpoint record across the one-cell drift first. For each link segment
    the old transverse weights are sent by the old cell and the new weights by the
    new cell. Each sender reaches only its own cell or a direct neighbour.
    """
    n = old.box // A
    jx, jy = ([[0] * n for _ in range(n)] for _ in range(2))
    for (x, y, _), (u, v, _), q in zip(old.x, new.x, labels, strict=True):
        if q:
            for i, dx in _legs(x, u, n):
                for j, w in (*_weights(y, n), *_weights(v, n)):
                    jx[j][i] += q * dx * w
            for j, dy in _legs(y, v, n):
                for i, w in (*_weights(x, n), *_weights(u, n)):
                    jy[j][i] += q * dy * w
    return jx, jy


def _electric(em: EMState, frame: b.State, labels: Labels) -> Vectors:
    out: list[b.Vector] = []
    for (x, y, _), q in zip(frame.x, labels, strict=True):
        i, j = x // A, y // A
        fx = sum(em.ex[k][i] * w for k, w in _weights(y, em.width))
        fy = sum(em.ey[j][k] * w for k, w in _weights(x, em.width))
        out.append((round_half_even_div(q * IMPULSE * fx, R * D),
                    round_half_even_div(q * IMPULSE * fy, R * D), 0))
    return tuple(out)


@dataclass(frozen=True)
class Energy:
    """Exact eV at one boundary. The uncoupled bath is identically zero."""

    field: Fraction
    kinetic: Fraction
    potential: Fraction
    instantaneous: Fraction
    bath: Fraction = Fraction()

    @property
    def total(self) -> Fraction:
        return self.field + self.kinetic + self.potential + self.bath


@dataclass(frozen=True)
class Work:
    """From local impulses, link currents and Faraday rounding, in eV."""

    electric: Fraction
    chemical: Fraction
    delivered: Fraction
    rounding: Fraction

    @property
    def mismatch(self) -> Fraction:
        return self.electric - self.delivered


def _products(frame: b.State, left: Vectors, right: Vectors) -> Fraction:
    sums = [0, 0]
    for e, p, k in zip(frame.species, left, right, strict=True):
        sums[e] += b.dot(p, k)
    return sum((Fraction(v, 4 * m * b.U) for v, m in zip(sums, b.MASS, strict=True)), Fraction())


def _account(frame: b.State, em: EMState, f: b.Evaluation, electric: Vectors, ruleset: int) -> Energy:
    cross = sum(em.bz[j][i] * em.curl_e(i, j) for j in range(em.height) for i in range(em.width))
    raw = Fraction(G * em.energy2(), SCALE)
    instant = _products(frame, frame.p, frame.p)
    if ruleset == SUBCYCLE32:
        instant /= P_SCALE**2
        kinetic = instant
    else:
        kinetic = _products(frame, frame.p, b.plus(frame.p, b.plus(f.kick, electric)))
    v = Fraction(f.potential, b.U)
    return Energy(raw - Fraction(G * cross, SCALE), kinetic, v, raw + v + instant)


def _momentum(em: EMState, frame: b.State, support: Pair, scale: int = 1) -> Pair:
    px, py, _ = frame.momentum()
    x, y = SCALE * px + scale * support[0], SCALE * py + scale * support[1]
    n = em.width
    for j in range(n):
        for i in range(n):
            factor = scale * IMPULSE * DEN * em.bz[j][i]
            x += factor * (em.ey[j][i] + em.ey[j][(i + 1) % n])
            y -= factor * (em.ex[j][i] + em.ex[(j + 1) % n][i])
    return x, y


def _advance(old: EMState, moved: b.State, labels: Labels, jx: Grid, jy: Grid) -> EMState:
    # Invoke only the vacuum part of the existing solver. Its token drift would
    # transport charge a second time. All intermediate fields must fit its codec.
    vacuum = EMState.vacuum(old.width, old.height)
    vacuum.tick, vacuum.ex, vacuum.ey, vacuum.bz = old.tick, old.ex, old.ey, old.bz
    new = vacuum.step()
    new.pos, new.neg = deposit(moved, labels)
    for j in range(old.height):
        for i in range(old.width):
            new.ex[j][i] -= jx[j][i]
            new.ey[j][i] -= jy[j][i]
            dq = new.pos[j][i] - new.neg[j][i] - old.pos[j][i] + old.neg[j][i]
            if dq + jx[j][i] - jx[j][i-1] + jy[j][i] - jy[j-1][i]:
                raise ValueError("continuity")
    if new.token_totals() != old.token_totals():
        raise ValueError("lost tokens")
    return new


def _exchange(old: EMState, new: EMState, jx: Grid, jy: Grid, kicks: Vectors, support: Pair) -> tuple[Pair, int, int]:
    """Sum incident fluxes, not differences of global totals. See closed_system._book."""
    sx = support[0] - SCALE * sum(k[0] for k in kicks)
    sy = support[1] - SCALE * sum(k[1] for k in kicks)
    work = rounding = 0
    n = old.width
    for j in range(n):
        u = (j + 1) % n
        for i in range(n):
            r = (i + 1) % n
            x, y, z = old.ex[j][i], old.ey[j][i], new.bz[j][i]
            defect = DEN * (z - old.bz[j][i]) + old.curl_e(i, j)
            rounding += defect * (z + old.bz[j][i])
            work += jx[j][i] * (x + new.ex[j][i]) + jy[j][i] * (y + new.ey[j][i])
            rho = old.pos[j][i] - old.neg[j][i]
            sx += IMPULSE * (x * (rho + old.pos[j][r] - old.neg[j][r])
                             + DEN * z * (jy[j][i] + jy[j][r]) - defect * (y + old.ey[j][r]))
            sy += IMPULSE * (y * (rho + old.pos[u][i] - old.neg[u][i])
                             - DEN * z * (jx[j][i] + jx[u][i]) + defect * (x + old.ex[u][i]))
    return (sx, sy), work, rounding


def _integer(x: int) -> bytes:
    size = (abs(x).bit_length() + 7) // 8
    return bytes([int(x < 0)]) + size.to_bytes(8, "little") + abs(x).to_bytes(size, "little")


def _subcycle(frame: b.State, electric: Vectors, steps: int = SUBSTEPS) -> tuple[b.State, Fraction, Fraction]:
    """Local Verlet with synchronous p in 1/64 units. Electric is constant per pass.

    A shorter pass represents fewer 1/32 intervals, with electric already
    expressed per original tick. Each drift and the full transit are bounded.
    """
    if type(steps) is not int or not 1 <= steps <= SUBSTEPS:
        raise ValueError("substeps")
    x, p = frame.x, frame.p
    force = frame.forces().kick
    we = wm = Fraction()
    for _ in range(steps):
        half = b.plus(p, b.plus(force, electric))
        moved: list[b.Vector] = []
        for pos, v, kind in zip(x, half, frame.species, strict=True):
            dx, dy, _z = (b.nearest(t, P_SCALE * SUBSTEPS * b.MASS[kind]) for t in v)
            if dx*dx + dy*dy > (b.Q // SUBSTEPS)**2:
                raise ValueError("microdrift exceeds speed limit")
            moved.append(((pos[0] + dx) % frame.box, (pos[1] + dy) % frame.box, 0))
        x = tuple(moved)
        fresh = b.local_evaluation(frame.box, frame.species, x).kick
        end = b.plus(half, b.plus(fresh, electric))
        left, right = b.plus(p, half), b.plus(half, end)
        we += _products(frame, b.plus(left, right), electric)
        wm += _products(frame, left, force) + _products(frame, right, fresh)
        force, p = fresh, end
    return b.State(frame.box, frame.species, x, p, frame.tick + 1), we / P_SCALE**2, wm / P_SCALE**2


@dataclass(frozen=True, init=False)
class State:
    """A committed boundary. Only genesis can choose a new reference energy."""

    frame: b.State
    labels: Labels
    _grids: tuple[Plane, ...]
    support: Pair
    band: Fraction
    reference: Fraction
    chemical: b.Evaluation
    electric: Vectors
    energy: Energy
    ruleset: int

    def __init__(
        self, frame: b.State, labels: Labels, em: EMState, band: Fraction,
        *, support: Pair = (0, 0), reference: Fraction | None = None, ruleset: int = RULESET,
    ) -> None:
        if type(ruleset) is not int or ruleset not in (RULESET, SUBCYCLE32):
            raise ValueError("unknown ChemistryEM ruleset")
        if type(frame) is not b.State or type(em) is not EMState or em.ruleset != RULESET_LATTICE_EM_V0:
            raise TypeError("expected bend and five-grid Yee states")
        frame.__post_init__()
        if any(type(g) is not list or any(type(row) is not list for row in g) for g in em.grids()):
            raise TypeError("plain list grids required")
        em.validate()
        if frame.box != em.width * A or em.width != em.height or em.tick != frame.tick:
            raise ValueError("geometry or clock")
        if any(v[2] for v in (*frame.x, *frame.p)):
            raise ValueError("expected z=pz=0")
        if (type(labels) is not tuple or len(labels) != len(frame.x)
                or any(type(q) is not int or q not in (-1, 0, 1) for q in labels) or sum(labels) != 0):
            raise ValueError("one neutral ensemble of integer labels required")
        if (em.pos, em.neg) != deposit(frame, labels) or em.token_totals() != (
            R * labels.count(1), R * labels.count(-1)
        ):
            raise ValueError("charge binding")
        if any(any(row) for row in em.gauss_residuals()):
            raise ValueError("Gauss")
        if type(support) is not tuple or len(support) != 2 or any(type(v) is not int for v in support):
            raise TypeError("support")
        if type(band) is not Fraction or not 0 <= band <= Fraction(1, 10):
            raise ValueError("exact energy band in [0, 0.1] eV required")
        f = frame.forces()
        kicks = _electric(em, frame, labels)
        energy = _account(frame, em, f, kicks, ruleset)
        if not frame.tick:
            if support != (0, 0) or reference is not None:
                raise ValueError("genesis accounts")
            reference = energy.total
        if type(reference) is not Fraction or abs(energy.total - reference) > band:
            raise ValueError("energy band")
        object.__setattr__(self, "frame", frame)
        object.__setattr__(self, "ruleset", ruleset)
        object.__setattr__(self, "labels", labels)
        object.__setattr__(self, "_grids", tuple(tuple(tuple(row) for row in g) for g in em.grids()))
        object.__setattr__(self, "support", support)
        object.__setattr__(self, "reference", reference)
        object.__setattr__(self, "band", band)
        object.__setattr__(self, "chemical", f)
        object.__setattr__(self, "electric", kicks)
        object.__setattr__(self, "energy", energy)

    @property
    def em(self) -> EMState:
        n = self.frame.box // A
        ex, ey, bz, pos, neg = ([[*row] for row in g] for g in self._grids)
        return EMState(n, n, self.frame.tick, ex, ey, bz, pos, neg)

    def root(self) -> str:
        h = blake2b(digest_size=32, person=b"st-chem-em-v01")
        h.update(self.ruleset.to_bytes(8, "little"))
        h.update(self.frame.root())
        h.update(self.em.state_root())
        h.update(bytes(q + 1 for q in self.labels))
        for x in (*self.support, self.reference.numerator, self.reference.denominator,
                  self.band.numerator, self.band.denominator):
            h.update(_integer(x))
        return h.hexdigest()

    def step(self) -> tuple[State, Work]:
        """Check the complete candidate before returning it. No in-place writes to either input."""
        frame, old = self.frame, self.em
        electric = self.electric
        scale = 1
        if self.ruleset == SUBCYCLE32:
            scale = P_SCALE
            trial, _, _ = _subcycle(frame, electric)
            forecast = _advance(old, trial, self.labels, *current(frame, trial, self.labels))
            predicted = _electric(forecast, frame, self.labels)
            electric = tuple((b.nearest(x + u, 2), b.nearest(y + v, 2), 0)
                             for (x, y, _), (u, v, _) in zip(electric, predicted, strict=True))
            moved, we, wm = _subcycle(frame, electric)
        else:
            p = b.plus(frame.p, b.plus(self.chemical.kick, electric))
            positions = b.move(frame.x, p, frame.species, frame.box, 1)
            moved = b.State(frame.box, frame.species, positions, p, frame.tick + 1)
        jx, jy = current(frame, moved, self.labels)
        new = _advance(old, moved, self.labels, jx, jy)
        support, delivered, rounding = _exchange(old, new, jx, jy, electric, self.support)
        nxt = State(moved, self.labels, new, self.band, support=support, reference=self.reference, ruleset=self.ruleset)
        if _momentum(old, frame, self.support, scale) != _momentum(new, moved, support, scale):
            raise ValueError("momentum")
        if self.ruleset == RULESET:
            we = _products(frame, moved.p, b.plus(electric, nxt.electric))
            wm = _products(frame, moved.p, b.plus(self.chemical.kick, nxt.chemical.kick))
        work = Work(we, wm, Fraction(G * delivered, SCALE), Fraction(G * rounding, SCALE))
        if (nxt.energy.field - self.energy.field != work.rounding - work.delivered
                or nxt.energy.kinetic - self.energy.kinetic != work.chemical + work.electric):
            raise ValueError("work")
        return nxt, work


class ChemistryEMLaw:
    RULESET = RULESET
    SUBCYCLE32 = SUBCYCLE32
    State = State


CHEMISTRY_EM = ChemistryEMLaw()
