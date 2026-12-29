"""ReactiveMD 0x434D0002. Cell list and exact, sparse edge-energy updates."""

from __future__ import annotations

from functools import lru_cache
from itertools import combinations, product

from simtheory.contracts import reactive_bend as m
from simtheory.contracts.reactive_bend import PARAM, Q, S, Edge, Evaluation, State, Vector

Row = tuple[int, int, int, int]
Pair = tuple[int, int, int]
INNER = tuple((p[3]*Q)**2 for p in PARAM)
HALO = tuple((p[4]*Q+100)**2 for p in PARAM)
_order = lru_cache(maxsize=8192)(m.order)


@lru_cache(maxsize=1024)
def _near(x: int, n: int) -> tuple[int, int, int]:
    # n >= 3, including the smallest admissible box.
    return (x-1) % n, x, (x+1) % n


def _edges(s: State):
    """Yield each oriented pair once, including the one-integer stencil margin."""
    box = s.box
    half = box//2
    n = box//(2*Q+1)
    cells: dict[Vector, list[int]] = {}
    for j, (x, y, z) in enumerate(s.x):
        a, b, c = x*n//box, y*n//box, z*n//box
        for key in product(_near(a, n), _near(b, n), _near(c, n)):
            for i in cells.get(key, ()):
                u, v, w = s.x[i]
                dx = (u-x+half) % box - half
                dy = (v-y+half) % box - half
                dz = (w-z+half) % box - half
                square = dx*dx+dy*dy+dz*dz
                kind = s.species[i]+s.species[j]
                if 10000*square <= HALO[kind]:
                    yield (i, j), (dx, dy, dz), kind, square
        cells.setdefault((a, b, c), []).append(j)


def _arm(d: Vector, reverse: bool) -> Vector:
    return (-d[0], -d[1], -d[2]) if reverse else d


class _Stencil:
    """All rows are immutable during a stencil. Both signs use the same base."""

    def __init__(self, state: State):
        self.sp = state.species
        self.edges = list(_edges(state))
        self.raw: dict[Edge, Row] = {}
        self.arms: dict[Edge, list[tuple[Vector, int]]] = {}
        self.triangles: dict[Edge, list[tuple[Edge, Edge]]] = {}
        self.screens: dict[Edge, list[Edge]] = {}
        oxygen: dict[int, dict[int, tuple[Edge, Vector]]] = {}
        self.incident: list[list[Edge]] = [[] for _ in self.sp]
        for e, d, kind, square in self.edges:
            i, j = e
            self.raw[e] = m.radial(kind, square)
            self.incident[i].append(e)
            self.incident[j].append(e)
            if kind == 1:
                o, h = (i, j) if self.sp[i] else (j, i)
                oxygen.setdefault(o, {})[h] = (e, _arm(d, o == i))

        self.energy = 0
        for o in sorted(oxygen):
            arms = oxygen[o]
            for a, b in combinations(sorted(arms), 2):
                left, u = arms[a]
                right, vec = arms[b]
                wa, wb = self.raw[left][2], self.raw[right][2]
                self.energy += m.angle(u, vec, wa, wb)
                self.arms.setdefault(left, []).append((vec, wb))
                self.arms.setdefault(right, []).append((u, wa))
                if (a, b) in self.raw:
                    self.triangles.setdefault((a, b), []).append((left, right))
                    self.screens.setdefault(left, []).append((a, b))
                    self.screens.setdefault(right, []).append((a, b))

        self.z = [-el*S for el in self.sp]
        self.pairs: dict[Edge, Pair] = {}
        for e, _, kind, _ in self.edges:
            i, j = e
            p = self.effective(e, kind, self.raw[e])
            self.pairs[e] = p
            self.z[i] += p[2]
            self.z[j] += p[2]

        self.orders: dict[Edge, int] = {}
        self.base: dict[Edge, int] = {}
        self.bonds: list[Edge] = []
        for e, _, kind, square in self.edges:
            i, j = e
            v, a, w = self.pairs[e]
            order = _order(self.z[i]-w)*_order(self.z[j]-w) >> 96
            self.orders[e] = order
            self.base[e] = m.pair_energy(v, a, order)
            self.energy += self.base[e]
            if 10000*square < INNER[kind] and order > S//2:
                self.bonds.append(e)

    def effective(self, e: Edge, kind: int, row: Row, changed: Edge | None = None, new_w: int = 0) -> Pair:
        v, a, w, onset = row
        if kind == 2:
            return v, a, 2*w
        if onset and e in self.triangles:
            mask = S
            for left, right in self.triangles[e]:
                x = new_w if left == changed else self.raw[left][2]
                y = new_w if right == changed else self.raw[right][2]
                mask = mask*(S-(x*y >> 96)) >> 96
            f = S - (onset*(S-mask) >> 96)
            return v*f >> 96, a*f >> 96, w*f >> 96
        return v, a, w

    def sample(self, e: Edge, d: Vector, kind: int, square: int) -> int:
        """Pair energy delta plus the absolute incident angles (same set for ±)."""
        row = m.radial(kind, square)
        p = self.effective(e, kind, row)
        angle = 0
        if e in self.arms:
            arm = _arm(d, self.sp[e[0]] == m.O)
            for other, weight in self.arms[e]:
                angle += m.angle(arm, other, row[2], weight)
        if p[2] == self.pairs[e][2] or (len(self.incident[e[0]]) == len(self.incident[e[1]]) == 1):
            # Even an isolated changing switch cannot change its own order.
            return angle + m.pair_energy(p[0], p[1], self.orders[e]) - self.base[e]

        changed = {e: p}
        for hh in self.screens.get(e, ()):
            changed[hh] = self.effective(hh, 0, self.raw[hh], e, row[2])
        dz: dict[int, int] = {}
        for edge, pair in changed.items():
            dw = pair[2] - self.pairs[edge][2]
            if dw:
                for node in edge:
                    dz[node] = dz.get(node, 0) + dw
        touched = set(changed)
        for node in dz:
            touched.update(self.incident[node])
        total = angle
        for edge in touched:
            i, j = edge
            v, a, w = changed.get(edge, self.pairs[edge])
            bi = _order(self.z[i]+dz.get(i, 0)-w)
            bj = _order(self.z[j]+dz.get(j, 0)-w)
            total += m.pair_energy(v, a, bi*bj >> 96) - self.base[edge]
        return total

    def evaluate(self) -> Evaluation:
        kick = [[0, 0, 0] for _ in self.sp]
        for e, d, kind, square in self.edges:
            i, j = e
            for axis, q in enumerate(d):
                if not q and kind != 1:
                    continue
                x = list(d)
                x[axis] -= 1
                low = self.sample(e, (x[0], x[1], x[2]), kind, square-2*q+1)
                x[axis] += 2
                high = self.sample(e, (x[0], x[1], x[2]), kind, square+2*q+1)
                kick[i][axis] += low-high
                kick[j][axis] -= low-high
        return Evaluation(self.energy, tuple((x, y, z) for x, y, z in kick), tuple(sorted(self.bonds)))


def forces(state: State) -> Evaluation:
    return _Stencil(state).evaluate()


def step(state: State) -> State:
    return state._advance(forces(state))


def unstep(state: State) -> State:
    x = m.move(state.x, state.p, state.species, state.box, -1)
    previous = State(state.box, state.species, x, state.p, state.tick-1)
    return State(state.box, state.species, x, m.plus(state.p, forces(previous).kick, -1), previous.tick)
