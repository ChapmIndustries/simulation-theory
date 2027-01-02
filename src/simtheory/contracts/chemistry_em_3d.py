"""ChemistryEM3D. Integer carriers on periodic LatticeEM3D.

No independent token motion. The sparse scatter and electric sampler
are also used by the RM-50 experiment. See CONTRACT_ChemistryEM3D_v0.1.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import blake2b
from itertools import product

from simtheory.contracts import chemistry_em as ce
from simtheory.contracts import reactive_bend as md
from simtheory.contracts.lattice_em_3d import RULESET_EDGE_CURL_3D, RULESET_LATTICE_EM_3D, Cube, EMState3D

RULESET = 0x454D000A
EDGE_CURL = 0x454D000B
CIC = 0x454D000C
A, D, R = ce.A, ce.D, ce.R
UNIT = F(ce.G, ce.SCALE)
Vec = tuple[int, int, int]
Flux = dict[tuple[int, int, int, int], int]
Sampler = Callable[[int, int, int, int], int]
Frozen = tuple[ce.Plane, ...]


def _split(v: int, z: int) -> tuple[ce.Pair, ce.Pair]:
    layer, u = divmod(z // 256, D)
    high = md.nearest(v * u, D)
    return (layer, v - high), (layer + 1, high)


def cloud(p: Vec, n: int) -> Iterator[tuple[Vec, int]]:
    """Unwrapped z indices preserve the direction at a seam."""
    x, y, z = p
    for (i, u), (j, v) in product(ce._weights(x, n), ce._weights(y, n)):
        for k, w in _split(2 * u * v, z):
            yield (i, j, k), w


def deposit(frame: md.State, labels: ce.Labels) -> tuple[Cube, Cube]:
    n = frame.box // A
    pos, neg = ([[[0] * n for _ in range(n)] for _ in range(n)] for _ in range(2))
    for p, q in zip(frame.x, labels, strict=True):
        if q:
            g = pos if q > 0 else neg
            for (x, y, z), amount in cloud(p, n):
                g[z % n][y][x] += amount
    return pos, neg


def current(old: md.State, new: md.State, labels: ce.Labels) -> Flux:
    """Signed J keyed by (axis,x,y,z). Close vertical flow per carrier."""
    n = old.box // A
    links: defaultdict[tuple[int, int, int, int], int] = defaultdict(int)
    for start, stop, q in zip(old.x, new.x, labels, strict=True):
        if not q:
            continue
        half = old.box // 2
        delta = tuple((b - a + half) % old.box - half for a, b in zip(start, stop, strict=True))
        if md.dot(delta, delta) > md.Q**2:
            raise ValueError("endpoint drift")
        end = (stop[0], stop[1], start[2] + delta[2])
        residue: defaultdict[Vec, int] = defaultdict(int)
        for point, sign in ((start, -q), (end, q)):
            for node, amount in cloud(point, n):
                residue[node] += sign * amount
        for axis in range(2):
            for index, length in ce._legs(start[axis], end[axis], n):
                for point in (start, end):
                    for other, w in ce._weights(point[1 - axis], n):
                        x, y = (index, other) if axis == 0 else (other, index)
                        for z, v in _split(q * length * w, point[2]):
                            links[axis, x, y, z % n] += v
                            residue[x, y, z] += v
                            residue[(x + (axis == 0)) % n, (y + axis) % n, z] -= v
        lo, hi = sorted((start[2] // A, end[2] // A))
        for i, j in sorted({(i, j) for i, j, _ in residue}):
            flow = 0
            for k in range(lo, hi + 1):
                flow -= residue[i, j, k]
                links[2, i, j, k % n] += flow
            if flow != residue[i, j, hi + 1]:
                raise ValueError("column continuity")
    return {k: v for k, v in links.items() if v}


def gather(frame: md.State, labels: ce.Labels, sample: Sampler) -> ce.Vectors:
    n = frame.box // A
    result: list[Vec] = []
    for p, q in zip(frame.x, labels, strict=True):
        v = [0, 0, 0]
        for i in range(3):
            j, k = (i + 1) % 3, (i + 2) % 3
            r = [0, 0, 0]
            r[i] = p[i] // A
            total = 0
            for (u, a), (w, b) in product(ce._weights(p[j], n), ce._weights(p[k], n)):
                r[j], r[k] = u, w
                total += a * b * sample(i, r[0], r[1], r[2])
            v[i] = md.nearest(q * ce.IMPULSE * total, R * D * D)
        result.append((v[0], v[1], v[2]))
    return tuple(result)


def cic_sum(p: Vec, n: int, sample: Sampler) -> Vec:
    """Twice the unnormalised transpose scatter, on vertex-centred E.

    Keep the exact eight deposited weights, including the rounded z split.
    All edge origins lie in the owner's one-cell halo, also at a seam.
    """
    sx = sy = sz = 0
    for (x, y, layer), w in cloud(p, n):
        z = layer % n
        sx += w * (sample(0, x, y, z) + sample(0, (x - 1) % n, y, z))
        sy += w * (sample(1, x, y, z) + sample(1, x, (y - 1) % n, z))
        sz += w * (sample(2, x, y, z) + sample(2, x, y, (z - 1) % n))
    return sx, sy, sz


def gather_cic(frame: md.State, labels: ce.Labels, sample: Sampler, *, denominator: int = 1) -> ce.Vectors:
    """Round once. The offline Poisson oracle supplies a common field denominator."""
    if type(denominator) is not int or denominator <= 0:
        raise ValueError("field denominator")
    result: list[Vec] = []
    for p, q in zip(frame.x, labels, strict=True):
        sx, sy, sz = cic_sum(p, frame.box // A, sample)
        c, d = q * ce.IMPULSE, ce.SCALE * denominator
        result.append((md.nearest(c * sx, d), md.nearest(c * sy, d), md.nearest(c * sz, d)))
    return tuple(result)


def electric(em: EMState3D, frame: md.State, labels: ce.Labels, *, ruleset: int = RULESET) -> ce.Vectors:
    fields = em.grids()
    sampler = gather_cic if ruleset == CIC else gather
    return sampler(frame, labels, lambda i, x, y, z: fields[i][z][y][x])


def subcycle(frame: md.State, kick: ce.Vectors) -> tuple[md.State, F, F]:
    """Synchronous velocity Verlet with a frozen, fully 3D electric impulse."""
    x, p = frame.x, frame.p
    force = frame.forces().kick
    we = wm = F()
    for _ in range(ce.SUBSTEPS):
        half = md.plus(p, md.plus(force, kick))
        moved: list[Vec] = []
        for pos, v, kind in zip(x, half, frame.species, strict=True):
            dx, dy, dz = (md.nearest(t, ce.P_SCALE * ce.SUBSTEPS * md.MASS[kind]) for t in v)
            if dx * dx + dy * dy + dz * dz > (md.Q // ce.SUBSTEPS) ** 2:
                raise ValueError("microdrift")
            moved.append(((pos[0] + dx) % frame.box, (pos[1] + dy) % frame.box, (pos[2] + dz) % frame.box))
        x = tuple(moved)
        fresh = md.local_evaluation(frame.box, frame.species, x).kick
        end = md.plus(half, md.plus(fresh, kick))
        left, right = md.plus(p, half), md.plus(half, end)
        we += ce._products(frame, md.plus(left, right), kick)
        wm += ce._products(frame, left, force) + ce._products(frame, right, fresh)
        p, force = end, fresh
    return md.State(frame.box, frame.species, x, p, frame.tick + 1), we / ce.P_SCALE**2, wm / ce.P_SCALE**2


def corrected(before: ce.Vectors, forecast: ce.Vectors) -> ce.Vectors:
    return tuple(
        (md.nearest(x + u, 2), md.nearest(y + v, 2), md.nearest(z + w, 2))
        for (x, y, z), (u, v, w) in zip(before, forecast, strict=True)
    )


def advance(em: EMState3D, old: md.State, moved: md.State, labels: ce.Labels) -> tuple[EMState3D, Flux]:
    n = em.width
    vacuum = em.copy()
    vacuum.pos, vacuum.neg = deposit(old, (0,) * len(labels))
    new = vacuum.step()
    links = current(old, moved, labels)
    fields = new.grids()[:3]
    for (i, x, y, z), v in links.items():
        fields[i][z][y][x] -= v
    new.pos, new.neg = deposit(moved, labels)
    new.validate()
    for x, y, z in em._sites():
        dj = (
            links.get((0, x, y, z), 0)
            - links.get((0, (x - 1) % n, y, z), 0)
            + links.get((1, x, y, z), 0)
            - links.get((1, x, (y - 1) % n, z), 0)
            + links.get((2, x, y, z), 0)
            - links.get((2, x, y, (z - 1) % n), 0)
        )
        if dj + new.pos[z][y][x] - new.neg[z][y][x] - em.pos[z][y][x] + em.neg[z][y][x]:
            raise ValueError("continuity")
    return new, links


def _field(em: EMState3D) -> tuple[F, F, Vec]:
    cross = 0
    momentum = [0, 0, 0]
    g = em.grids()
    n = em.width
    for x, y, z in em._sites():
        curl = em.curl_e(x, y, z)
        for i in range(3):
            j, k = (i + 1) % 3, (i + 2) % 3
            cross += curl[i] * g[i + 3][z][y][x]
            u, v, w = (x + (i == 0)) % n, (y + (i == 1)) % n, (z + (i == 2)) % n
            momentum[i] += (
                4
                * ce.IMPULSE
                * (
                    g[k + 3][z][y][x] * (g[j][z][y][x] + g[j][w][v][u])
                    - g[j + 3][z][y][x] * (g[k][z][y][x] + g[k][w][v][u])
                )
            )
    raw = em.energy2()
    return (raw - cross) * UNIT, raw * UNIT, (momentum[0], momentum[1], momentum[2])


def _receipt(old: EMState3D, new: EMState3D, links: Flux, kick: ce.Vectors, support: Vec) -> tuple[Vec, F, F]:
    g, h, n = old.grids(), new.grids(), old.width
    s = [u - ce.SCALE * sum(v[i] for v in kick) for i, u in enumerate(support)]
    work = error = 0
    for x, y, z in old._sites():
        curl, back = old.curl_e(x, y, z), new.curl_b(x, y, z)
        for i in range(3):
            j, k = (i + 1) % 3, (i + 2) % 3
            current_i = links.get((i, x, y, z), 0)
            work += current_i * (g[i][z][y][x] + h[i][z][y][x])
            b, bn = g[i + 3][z][y][x], h[i + 3][z][y][x]
            defect = 4 * (bn - b) + curl[i]
            error += defect * (bn + b)
            # Faraday impulse on old edges, Ampere impulse on new faces.
            # Keep div B defects: never assume independent face rounding is solenoidal.
            for a, t, sign in ((j, k, 1), (k, j, -1)):
                u, v, w = (x + (a == 0)) % n, (y + (a == 1)) % n, (z + (a == 2)) % n
                e_sum = g[t][z][y][x] + g[t][w][v][u]
                face_sum = h[t + 3][z][y][x] + h[t + 3][z - (a == 2)][y - (a == 1)][x - (a == 0)]
                s[a] -= sign * ce.IMPULSE * ((defect - curl[i]) * e_sum - 4 * (back[i] - current_i) * face_sum)
    return (s[0], s[1], s[2]), work * UNIT, error * UNIT


@dataclass(frozen=True, init=False)
class State:
    frame: md.State
    labels: ce.Labels
    _data: tuple[Frozen, ...]
    band: F
    reference: F
    steps: int
    ruleset: int
    support: Vec
    chemical: md.Evaluation
    electric: ce.Vectors
    energy: ce.Energy
    momentum: Vec

    def __init__(
        self,
        frame: md.State,
        labels: ce.Labels,
        em: EMState3D,
        band: F,
        *,
        steps: int = 1,
        ruleset: int = RULESET,
        support: Vec = md.ZERO,
        reference: F | None = None,
    ) -> None:
        if type(frame) is not md.State or type(em) is not EMState3D:
            raise TypeError("expected bend and LatticeEM3D states")
        frame.__post_init__()
        em.validate()
        if type(ruleset) is not int or ruleset not in (RULESET, EDGE_CURL, CIC):
            raise ValueError("ChemistryEM3D ruleset")
        if em.ruleset != (RULESET_EDGE_CURL_3D if ruleset != RULESET else RULESET_LATTICE_EM_3D):
            raise ValueError("incompatible field law")
        if ruleset != RULESET and any(any(row) for plane in em.magnetic_divergence() for row in plane):
            raise ValueError("magnetic divergence")
        if not (em.width == em.height == em.depth and frame.box == em.width * A and frame.tick == em.tick):
            raise ValueError("geometry or clock")
        if type(steps) is not int or steps not in (1, 32):
            raise ValueError("matter schedule")
        if (
            type(labels) is not tuple
            or len(labels) != len(frame.x)
            or any(type(q) is not int or abs(q) > 1 for q in labels)
            or sum(labels) != 0
        ):
            raise ValueError("neutral label tuple")
        if type(support) is not tuple or len(support) != 3 or any(type(v) is not int for v in support):
            raise TypeError("support")
        if type(band) is not F or not 0 <= band <= F(1, 10):
            raise ValueError("band")
        if (em.pos, em.neg) != deposit(frame, labels) or em.token_totals() != (
            R * labels.count(1),
            R * labels.count(-1),
        ):
            raise ValueError("charge binding")
        if any(any(row) for p in em.gauss_residuals() for row in p):
            raise ValueError("Gauss")
        force = frame.forces()
        e = electric(em, frame, labels, ruleset=ruleset)
        field, raw, pf = _field(em)
        scale = ce.P_SCALE if steps == 32 else 1
        instant = ce._products(frame, frame.p, frame.p) / scale**2
        kinetic = instant if steps == 32 else ce._products(frame, frame.p, md.plus(frame.p, md.plus(force.kick, e)))
        potential = F(force.potential, md.U)
        energy = ce.Energy(field, kinetic, potential, raw + instant + potential)
        momentum = tuple(ce.SCALE * p + scale * (q + s) for p, q, s in zip(frame.momentum(), pf, support, strict=True))
        if not frame.tick:
            if support != md.ZERO or reference is not None:
                raise ValueError("genesis accounts")
            reference = energy.total
        if type(reference) is not F or abs(energy.total - reference) > band:
            raise ValueError("energy band")
        data = tuple(tuple(tuple(tuple(row) for row in plane) for plane in g) for g in em.grids())
        for key, value in (
            ("frame", frame),
            ("labels", labels),
            ("_data", data),
            ("band", band),
            ("reference", reference),
            ("steps", steps),
            ("ruleset", ruleset),
            ("support", support),
            ("chemical", force),
            ("electric", e),
            ("energy", energy),
            ("momentum", momentum),
        ):
            object.__setattr__(self, key, value)

    @property
    def em(self) -> EMState3D:
        n = self.frame.box // A
        ex, ey, ez, bx, by, bz, pos, neg = ([[list(row) for row in p] for p in g] for g in self._data)
        field_law = RULESET_EDGE_CURL_3D if self.ruleset != RULESET else RULESET_LATTICE_EM_3D
        return EMState3D(n, n, n, self.frame.tick, ex, ey, ez, bx, by, bz, pos, neg, field_law)

    def root(self) -> str:
        person = b"st-chem-em3d-02" if self.ruleset == EDGE_CURL else b"st-chem-em3d-01"
        if self.ruleset == CIC:
            person = b"st-chem-em3d-03"
        h = blake2b(digest_size=32, person=person)
        h.update(self.ruleset.to_bytes(8, "little") + bytes([self.steps]))
        h.update(self.frame.root() + self.em.state_root())
        h.update(bytes(q + 1 for q in self.labels))
        for v in (
            *self.support,
            self.reference.numerator,
            self.reference.denominator,
            self.band.numerator,
            self.band.denominator,
        ):
            h.update(ce._integer(v))
        return h.hexdigest()

    def step(self) -> tuple[State, ce.Work]:
        old, frame, kick = self.em, self.frame, self.electric
        if self.steps == 32:
            trial, _, _ = subcycle(frame, kick)
            pred, _ = advance(old, frame, trial, self.labels)
            kick = corrected(kick, electric(pred, frame, self.labels, ruleset=self.ruleset))
            moved, we, wm = subcycle(frame, kick)
        else:
            p = md.plus(frame.p, md.plus(self.chemical.kick, kick))
            moved = md.State(
                frame.box, frame.species, md.move(frame.x, p, frame.species, frame.box, 1), p, frame.tick + 1
            )
        new, links = advance(old, frame, moved, self.labels)
        support, w, r = _receipt(old, new, links, kick, self.support)
        nxt = State(
            moved, self.labels, new, self.band, steps=self.steps, ruleset=self.ruleset,
            support=support, reference=self.reference,
        )
        if self.steps == 1:
            we = ce._products(frame, moved.p, md.plus(kick, nxt.electric))
            wm = ce._products(frame, moved.p, md.plus(self.chemical.kick, nxt.chemical.kick))
        if nxt.momentum != self.momentum:
            raise ValueError("momentum")
        if nxt.energy.field - self.energy.field != r - w or nxt.energy.kinetic - self.energy.kinetic != wm + we:
            raise ValueError("work")
        return nxt, ce.Work(we, wm, w, r)


class ChemistryEM3DLaw:
    RULESET = RULESET
    EDGE_CURL = EDGE_CURL
    CIC = CIC
    State = State


CHEMISTRY_EM_3D = ChemistryEM3DLaw()
