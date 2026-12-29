"""ReactiveMD v0.6. Certified free flight and exact local eight-step dynamics."""

from __future__ import annotations

from dataclasses import dataclass
from functools import cache
from hashlib import blake2b
from importlib import import_module
from itertools import product
from types import ModuleType

from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_md_v04 as law
from simtheory.contracts import reactive_subcycle as sub

RULESET = 0x434D0006
N = law.N
SKIN = b.Q // 8
DEN = law.DEN
_RADIUS = 2 * b.Q + 1 + 2 * SKIN
_CANDIDATE = tuple((p[4] * b.Q + 100 * (1 + 2 * SKIN)) ** 2 for p in b.PARAM)
_STENCIL = tuple((p[4] * b.Q + 100) ** 2 for p in b.PARAM)
Ints = tuple[int, ...]
Pairs = tuple[b.Edge, ...]
Evolution = tuple[sub.Vecs, sub.Vecs, Ints, Ints]

_rm8: ModuleType | None
try:
    _rm8 = import_module("simtheory._rm8")
except ModuleNotFoundError as exc:
    if exc.name != "simtheory._rm8":
        raise
    _rm8 = None


def native_available() -> bool:
    return _rm8 is not None


@cache
def _tables() -> tuple[object, ...]:
    return tuple(b.table(i) for i in range(3))


def _free(r: b.Vector, e: int) -> b.Vector:
    m = 2 * N * N * b.MASS[e]
    return b.nearest(r[0], m), b.nearest(r[1], m), b.nearest(r[2], m)


def _plan(frame: b.State) -> tuple[Ints, Pairs]:
    """One periodic bin halo. A pair promotes just its two endpoints."""
    if type(frame) is not b.State:
        raise ValueError("invalid frame")
    box = frame.box
    n = box // _RADIUS  # n >= 3 even at the minimum permitted box
    half = box // 2
    cells: dict[b.Vector, list[int]] = {}
    pairs: list[b.Edge] = []
    counts = [1] * len(frame.x)
    for j, (x, y, z) in enumerate(frame.x):
        e = frame.species[j]
        d = _free(frame.p[j], e)
        if N * N * b.dot(d, d) > SKIN * SKIN:
            counts[j] = N
        home = x * n // box, y * n // box, z * n // box
        axes = [((q - 1) % n, q, (q + 1) % n) for q in home]
        for key in product(*axes):
            for i in cells.get(sub.vector(*key), ()):
                u, v, w = frame.x[i]
                dx = (u - x + half) % box - half
                dy = (v - y + half) % box - half
                dz = (w - z + half) % box - half
                if 10000 * (dx * dx + dy * dy + dz * dz) <= _CANDIDATE[e + frame.species[i]]:
                    counts[i] = counts[j] = N
                    pairs.append((i, j))
        cells.setdefault(home, []).append(j)
    return tuple(counts), tuple(sorted(pairs))


def schedule(frame: b.State) -> Ints:
    return _plan(frame)[0]


@dataclass(frozen=True)
class Receipt:
    state: law.State
    parent: str
    counts: Ints
    energies: Ints
    bounds: Ints

    def root(self) -> str:
        """Commit to both v0.4 boundary roots, the schedule and the entire audit."""
        _shape(self)
        h = blake2b(digest_size=32, person=b"st-chem-v06")
        h.update(RULESET.to_bytes(8, "little"))
        h.update(bytes.fromhex(self.parent))
        h.update(bytes.fromhex(self.state.root()))
        h.update(len(self.counts).to_bytes(8, "little"))
        h.update(bytes(self.counts))
        for value in self.energies + self.bounds:
            h.update(law._integer(value))
        return h.hexdigest()


def _shape(r: Receipt) -> None:
    # bool, float and Fraction can compare equal to an integer.
    if type(r) is not Receipt or type(r.state) is not law.State:
        raise ValueError("invalid receipt or child")
    if type(r.parent) is not str or len(r.parent) != 64 or any(c not in "0123456789abcdef" for c in r.parent):
        raise ValueError("invalid parent")
    for row, size in ((r.counts, len(r.state.cycle.frame.x)), (r.energies, N + 1), (r.bounds, N)):
        if type(row) is not tuple or len(row) != size or any(type(x) is not int for x in row):
            raise ValueError("invalid audit shape or type")
    if any(c not in (1, N) for c in r.counts) or any(h < 0 for h in r.bounds):
        raise ValueError("invalid count or bound")


def _positions(frame: b.State, active: tuple[int, ...], x: sub.Vecs, free: dict[int, b.Vector], k: int) -> sub.Vecs:
    out = list(frame.x)
    for i, pos in zip(active, x, strict=True):
        out[i] = pos
    for i, (a, c, d) in free.items():
        u, v, w = frame.x[i]
        out[i] = (u + k * a) % frame.box, (v + k * c) % frame.box, (w + k * d) % frame.box
    return tuple(out)


def _separation(frame: b.State, x: sub.Vecs, counts: Ints) -> None:
    """On a lost displacement certificate, test actual ownership before accepting."""
    for (i, j), d in b.neighbours(frame.box, x).items():
        if counts[i] != counts[j] and 10000 * b.dot(d, d) <= _STENCIL[frame.species[i] + frame.species[j]]:
            raise ValueError("contact with free flight")


def _python(state: law.State, counts: Ints) -> Evolution:
    frame = state.cycle.frame
    if all(c == N for c in counts):
        full = law.audit_block(state)
        end = full.state.cycle.frame
        return end.x, end.p, full.energies, full.bounds

    active = tuple(i for i, c in enumerate(counts) if c == N)
    free = {i: _free(frame.p[i], frame.species[i]) for i, c in enumerate(counts) if c == 1}
    offset = sum((sub.BASE // b.MASS[frame.species[i]]) * b.dot(frame.p[i], frame.p[i]) for i in free)
    if not active:
        return _positions(frame, active, (), free, N), frame.p, (offset,) * (N + 1), (0,) * N

    species = tuple(frame.species[i] for i in active)
    start = b.State(frame.box, species, tuple(frame.x[i] for i in active), tuple(frame.p[i] for i in active), frame.tick)
    cycle = sub.Subcycle(N, start)
    momentum = start.momentum()
    moved = (b.ZERO,) * len(active)
    f = law.fast_forces(start)
    energies = [offset + cycle.numerator(f)]
    bounds: list[int] = []
    for k in range(1, N + 1):
        cycle, shifts = cycle._advance(f)
        now = cycle.frame
        if cycle.n != N or now.tick != start.tick + k or now.box != start.box:
            raise ValueError("clock or box")
        if now.species != species or now.momentum() != momentum:
            raise ValueError("species or momentum")
        moved = b.plus(moved, shifts)
        if any(b.dot(d, d) > SKIN * SKIN for d in moved):
            _separation(frame, _positions(frame, active, now.x, free, k), counts)
        g = law.fast_forces(now)
        value = offset + cycle.numerator(g)
        bounds.append(law._increment(f, g, now, shifts, value - energies[-1]))
        energies.append(value)
        f = g
    p = list(frame.p)
    for i, r in zip(active, cycle.frame.p, strict=True):
        p[i] = r
    return _positions(frame, active, cycle.frame.x, free, N), tuple(p), tuple(energies), tuple(bounds)


def _audit(state: law.State, fast: bool, force: bool) -> Receipt:
    if type(state) is not law.State or type(fast) is not bool:
        raise ValueError("invalid block argument")
    frame = state.cycle.frame
    counts, pairs = _plan(frame)
    if force:
        counts = (N,) * len(frame.x)
    result: Evolution | None = None
    if fast and _rm8 is not None:
        result = _rm8.evolve(frame.box, frame.species, frame.x, frame.p, counts, pairs, _tables())
    if result is None:
        # No resolution change. Rebuild active neighborhoods on every fine step.
        result = _python(state, counts)
    x, p, energies, bounds = result
    end = b.State(frame.box, frame.species, x, p, frame.tick + N)
    if end.momentum() != frame.momentum():
        raise ValueError("momentum")
    child = law.State(sub.Subcycle(N, end), state.reference, state.band)
    receipt = Receipt(child, state.root(), counts, energies, bounds)
    _shape(receipt)
    if frame.tick == 0 and energies[0] != state.reference:
        raise ValueError("genesis reference")
    limit = state.band.numerator * DEN
    for value in energies:
        if abs(value - state.reference) * state.band.denominator > limit:
            raise ValueError("energy band")
    for k, bound in enumerate(bounds):
        if 8 * abs(energies[k + 1] - energies[k]) > law.FACTOR * bound:
            raise ValueError("increment bound")
    return receipt


def audit_block(state: law.State, *, fast: bool = True) -> Receipt:
    return _audit(state, fast, False)


def apply_block(state: law.State, *, fast: bool = True) -> law.State:
    return audit_block(state, fast=fast).state


def forced_fine(state: law.State) -> Receipt:
    """Timing control only. Verification always derives counts from the actual parent."""
    return _audit(state, True, True)


def verify(state: law.State, receipt: Receipt) -> law.State:
    _shape(receipt)
    if type(state) is not law.State or receipt.parent != state.root():
        raise ValueError("wrong parent")
    replay = audit_block(state, fast=False)
    if receipt != replay:
        raise ValueError("block replay mismatch")
    return replay.state


def undo(receipt: Receipt) -> law.State:
    """Invert the physical map, then authenticate the parent and its forward schedule."""
    _shape(receipt)
    end = receipt.state
    s = end.cycle.frame
    if s.tick < N:
        raise ValueError("no predecessor")
    for _ in range(N):
        x = sub.wrap(s.x, sub.drift(s.p, s.species, N), s.box, -1)
        prev = b.State(s.box, s.species, x, s.p, s.tick - 1)
        p = b.plus(s.p, sub.scale(law.fast_forces(prev).kick, 2), -1)
        s = b.State(s.box, s.species, x, p, prev.tick)
    parent = law.State(sub.Subcycle(N, s), end.reference, end.band)
    verify(parent, receipt)
    return parent
